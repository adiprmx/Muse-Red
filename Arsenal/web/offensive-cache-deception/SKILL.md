---
name: offensive-cache-deception
description: Web cache deception and web cache poisoning testing for authorized assessments: path-confusion deception against authenticated pages, unkeyed-input poisoning, parameter cloaking, and cache-key analysis across CDNs, shared proxies, and origin shields. Use when an authorized target sits behind a caching layer and you need to test whether responses can be stored under the wrong key or served to the wrong user.
---

# Web Cache Deception & Poisoning

> Two ways a shared cache betrays the application behind it: deception tricks the cache into storing a private response as if it were public, and poisoning tricks it into storing an attacker-shaped response as if it were the real one. Both live in the gap between what the origin thinks it served and what the cache thinks it stored.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Almost every production web application sits behind at least one cache, and usually several: the visitor's browser cache, a shared forward or reverse proxy, a CDN edge network, and sometimes an origin shield tier between the edge and the application. Each layer decides, independently, two things: whether a response may be stored, and under what key it will be retrieved later. The application developer rarely controls all of those decisions, and the layers rarely agree with each other in every detail. Web cache attacks are what happens inside that disagreement.

This skill treats the two classic cache attack classes as standalone methodologies, because they have different root causes, different testing disciplines, and different fixes:

- **Web cache deception** is a *path interpretation* flaw. The attacker lures an authenticated victim to a URL that the origin resolves to a private page (an account page, a settings page, a profile export) but that the cache classifies as a static asset — because the URL ends in `.css`, `.js`, `.png`, or another cacheable-looking suffix. The cache stores the victim's private response under that URL. The attacker then requests the same URL and reads the victim's data out of the shared cache. No input is poisoned; the victim's own genuine response is the payload.
- **Web cache poisoning** is a *cache key* flaw. The attacker sends a request containing an input the origin uses when building its response but the cache does not include in the cache key — an unkeyed header, an unkeyed query parameter, an unkeyed cookie. The response, now containing attacker-influenced content, is stored under a key that ordinary victim requests also match. Every subsequent visitor to that URL receives the poisoned response until the entry expires or is purged.

> **The principle:** The two classes share infrastructure and testing discipline — cache busters, harmless markers, victim simulation — but they must not be conflated in a report. Deception exposes *one victim's* data per stored entry and requires social delivery of a link. Poisoning affects *every visitor* to the poisoned URL and requires no victim interaction beyond browsing. Their severity models, their remediation, and their authorization implications are different, and this skill keeps them separate throughout.

Historically, poisoning was often taught as a side-effect of request smuggling: desync the front-end and back-end, and a poisoned response lands in the cache. That route exists and is covered by the request smuggling skill in this library. But the larger and more reliable poisoning surface is the one James Kettle documented in "Practical Web Cache Poisoning" (2018): perfectly well-formed requests, no framing ambiguity at all, where the flaw is purely that the cache key and the origin's response generation disagree about which inputs matter. That is the poisoning methodology taught here. Where a finding genuinely depends on two parsers disagreeing about request boundaries, it is a smuggling finding and is routed there — see "When to use".

| Item | Detail |
|---|---|
| Slug | offensive-cache-deception |
| Title | Web Cache Deception & Poisoning |
| Level | Operator |
| Primary flaw classes | Cache deception (path confusion), cache poisoning (unkeyed inputs), cache-key exhaustion (CPDoS, survey depth) |
| Layers in scope | Browser cache (context only), shared proxies, CDN edge, origin shield, application-level full-page caches |
| Founding research | Omer Gil, web cache deception (2017); James Kettle, "Practical Web Cache Poisoning" (2018) |
| Governing specification | RFC 9111 (HTTP Caching) |
| Weakness mappings | CWE-525 (browser cache containing sensitive information, deception-adjacent), CWE-349 (acceptance of extraneous untrusted data with trusted data, poisoning-adjacent) — see Evidence & reporting for honest mapping notes |
| Proof standard | Harmless unique markers only; self-victim simulation; no real user data harvested, no live malicious payloads left in shared caches |
| Companion skill | offensive-request-smuggling — desync-based poisoning and response queue poisoning live there |

Key terms used throughout:

| Term | Meaning |
|---|---|
| Cache key | The tuple of request attributes (typically method, host, path, selected headers/query parameters) that identifies a stored response |
| Keyed input | An input included in the cache key; varying it produces a separate cache entry |
| Unkeyed input | An input the cache ignores for keying but the origin may use when generating the response — the poisoning primitive |
| Cache buster | A unique, tester-controlled keyed value (usually a query parameter) added to every probe so probes never collide with real users' entries |
| HIT / MISS | Cache status signals, often exposed via `X-Cache`, `CF-Cache-Status`, `Age`, or vendor headers |
| TTL | Time to live: how long a stored entry is served before revalidation or expiry |
| Origin shield | A mid-tier cache layer that collapses edge requests so the origin sees fewer fetches |
| Path confusion | Origin and cache resolve the same URL path differently (suffixes, delimiters, normalization) |
| Parameter cloaking | Smuggling an extra parameter past one layer by exploiting delimiter parsing differences (`;`, encoded separators) |
| CPDoS | Cache Poisoned Denial of Service: poisoning or error-caching techniques used to make a resource unavailable |
| PoP | Point of presence: one regional cache location of a CDN; entries are stored per PoP unless the platform replicates them |

## When to use

Use this skill when any of the following applies during an authorized assessment:

- The target is served through a CDN, shared reverse proxy, API gateway with caching, or an application full-page cache, and response headers (`X-Cache`, `Age`, `CF-Cache-Status`, `Via`, vendor cache headers) confirm stored responses are being served.
- Authenticated pages return `200` and cacheable-looking behaviour when a static suffix, delimiter, or path parameter is appended to their URLs.
- The application reflects request headers or parameters into responses — absolute URLs built from `Host`-family headers, redirects, canonical links, Open Graph tags, or script/style URLs — and those inputs are not obviously part of the cache key.
- A bug bounty program or engagement scope names cache poisoning, cache deception, or CDN configuration in scope.
- Static and dynamic content share a hostname and a single cache configuration, which is the precondition for both attack classes.
- A previous finding showed a response varying by a header (for example a redirect target changing with `X-Forwarded-Host`) and the caching consequence was never tested.
- Retesting a cache finding after remediation: key changes, CDN rule changes, or origin `Cache-Control` changes all need re-verification with fresh cache busters.

Do not use this skill as the primary method when:

- The suspected flaw is a *request boundary* disagreement — CL.TE, TE.CL, HTTP/2 downgrade desync, response queue poisoning. Those are request smuggling findings; poisoning achieved through desync is reported under the request smuggling skill, with this skill cited only for cache-impact context. If your probe only works when two parsers frame the byte stream differently, stop and switch skills.
- The cache in question is a single user's browser cache with no shared layer; that is a local `Cache-Control` hygiene issue (CWE-525 territory), reported as a low-severity configuration note, not a deception or poisoning finding.
- The target has no caching layer at all: responses are always `MISS`/uncached and no shared store exists. Record the negative result and move on.
- The engagement does not authorize testing that could store content in a cache shared with real users. Poisoning tests, even with harmless markers, write to shared infrastructure; without explicit authorization for that, limit work to read-only key analysis and report the theoretical exposure.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single deception or poisoning probe until this record exists.

Cache work needs a stricter gate than most web testing because the blast radius is different in kind, not just degree. A normal injection probe affects the tester's own session. A successful poisoning probe writes attacker-influenced content into infrastructure that serves *other people*. A successful deception probe stores *another person's private data* in a retrievable location. Both facts must be explicit in the authorization record and in the rules the tester works under.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Hostnames, base URLs, CDN properties/distributions, and environments in scope |
| Scope | Included paths, hostnames sharing the same cache configuration, and cache layers (edge, shield, app cache) |
| Exclusions | Hostnames or paths on the same CDN account that are out of scope — cache rules are often shared across properties |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Cache-write authorization | Explicit statement that storing harmless marker responses in shared caches is permitted, and on which hostnames |
| Accounts | At least two test accounts for deception work (attacker and victim roles), supplied or created for the assessment |
| Marker convention | The unique marker format to embed in probes, identifying traffic as authorized testing |
| Purge access | Who can purge cache entries (tester via CDN API, client contact, support ticket) and the expected purge path |
| Rate limits | Request-rate ceiling; cache probing is low-volume by design and should stay that way |
| Stop conditions | Any indication a probe affected a real user, unexpected error rates, or client contact |
| Contacts | Technical contact able to purge entries out of hours, and escalation contact |

Authorization rules:

- Authorized use only. Test only systems, accounts, and cache configurations named in scope.
- **Harmless markers only.** Every poisoning proof uses a unique, inert marker string — never a working script payload, never a redirect to a real external site, never content that would harm or deceive a real user who received it. The marker proves storability and retrievability; that is the entire proof.
- **Never harvest a real victim.** Deception is proven with two tester-controlled accounts: the "victim" account is yours. If a test accidentally stores a real user's response, do not read it beyond the minimum needed to confirm the incident, stop, and escalate immediately.
- **Purge discipline.** Every confirmed poisoned or deceptive entry is purged (or its exact URL and TTL recorded for the client to purge) before moving on, and its expiry is noted in the evidence. Leaving test entries in a production cache "to check later" is a finding against the tester, not the target.
- **Cache busters on everything exploratory.** Until the moment of a deliberate poisoning confirmation, every probe carries a unique cache buster so it can only ever affect the tester's own requests. Removing the buster is a conscious, logged step.
- Prefer staging environments that sit behind the same CDN configuration; where staging bypasses the CDN, say so in the report — the result does not transfer to production.
- If the cache is shared with out-of-scope hostnames (common on multi-tenant CDN configurations), treat key-affecting tests on those keys as out of scope and stop.
- Respect the cache's real users: schedule confirmation tests in lower-traffic windows where the client asks for it, keep volumes minimal, and never run CPDoS techniques beyond the survey-level error-caching checks described in this skill, and only where explicitly authorized.

## Workflow

```mermaid
flowchart LR
    A["1 · Map the caching architecture"] --> B["2 · Establish cache-key behaviour"] --> C["3 · Deception testing (path confusion)"] --> D["4 · Poisoning surface discovery (unkeyed inputs)"] --> E["5 · Poisoning confirmation (victim simulation)"] --> F["6 · Variants, exhaustion checks, and edge cases"] --> G["7 · Document, purge, report, retest"]
```

### Phase 1 - Map the caching architecture

1. Identify every cache layer between the tester and the origin: browser (context only), CDN edge, origin shield, reverse proxy, application page cache. Use response headers, error pages, DNS/CNAME chains, and TLS certificate signals as evidence, not guesses.
2. Record the cache-status vocabulary of each layer: which headers report HIT/MISS, how `Age` behaves, and whether status differs between first and second identical requests.
3. Determine what is cached at all: fetch a static asset twice, a dynamic page twice, and an authenticated page twice; compare cache status and `Age` progression for each.
4. Extract the declared policy: `Cache-Control`, `Expires`, `Vary`, `Surrogate-Control` / `CDN-Cache-Control` where present, and any vendor rule headers. Note where the origin's declared policy and the observed behaviour disagree — that disagreement is itself a lead.
5. Establish a reliable HIT: repeat a request until the cache status and `Age` show a stored entry being served, and record how many requests that took (some configurations only cache after multiple requests, or only cache at the shield tier).
6. Note the TTL empirically: how long `Age` climbs before resetting, for one static and one dynamic URL.

### Phase 2 - Establish cache-key behaviour

1. Pick a cacheable URL and confirm a stable HIT with an unchanged request.
2. Vary one input at a time — query parameter value, header value, cookie value, method-adjacent attributes — and observe whether the response is a fresh MISS (input is keyed) or the same HIT (input is unkeyed or ignored).
3. Test the standard keyed-by-default set first: full query string, `Host`, `Accept-Encoding`. Then test commonly unkeyed inputs: individual query parameters, `X-Forwarded-*` family, cookies, `Accept-Language`, `Origin`, referer-family headers.
4. Record a key map for the target: for each input tested, keyed / unkeyed / normalized (value transformed before keying, e.g. lowercased or reordered). This map drives every later phase.
5. Test query parameter ordering and duplication: whether `?a=1&b=2` and `?b=2&a=1` share an entry, and whether repeated parameters collapse.
6. Test normalization: trailing slashes, case in path segments, encoded versus decoded characters, and default-document behaviour. Record where the cache's normalization differs from the origin's — deception lives here.

### Phase 3 - Deception testing (path confusion)

1. Select authenticated pages that return private, account-specific data: account home, settings, profile, order history, API-key or export pages. Use the tester-owned victim account.
2. Confirm the plain URL is not cached (or is only cached per-session, which shared caches cannot do safely) — a private page that is already cached without any trickery is a direct finding; record it and continue.
3. Append static-looking suffixes and path parameters to the authenticated URL (see Techniques) and request each variant *as the victim*, looking for two simultaneous signals: the origin returns the private page content, and the cache stores the response (HIT on repeat, climbing `Age`).
4. Log out (or switch to the attacker account / an unauthenticated client) and request the exact same variant URL. If the private content is served, deception is confirmed.
5. For each confirmation, record the exact variant, the cache headers, the TTL, and a redacted excerpt proving the content was account-specific. Purge or record for purge.
6. Test the delimiter and normalization variants systematically, not just suffixes: semicolons, encoded delimiters, trailing slash, case changes, and framework-specific path handling for the target's stack.

### Phase 4 - Poisoning surface discovery (unkeyed inputs)

1. From the Phase 2 key map, list every unkeyed input. For each, determine whether the origin *uses* it: send a distinctive marker value and check whether the marker appears anywhere in the response (body, headers, redirect target, generated URLs).
2. Reflection points that matter most: absolute URL generation (host-family headers), scheme selection (`http` vs `https` in generated links), redirect `Location` headers, canonical and Open Graph URLs, JSONP callbacks, and any response header built from request data.
3. Use an automated miner (Param Miner class tooling — see Tooling) to sweep large header and parameter candidate lists against a cache-busted URL, then hand-verify every candidate it flags.
4. Distinguish "reflected but harmless in this response type" from "reflected into an executable or navigational context". A marker inside an HTML comment is a weaker proof than a marker inside a script `src` or a `Location` header; record the context precisely.
5. Check fat GET and method behaviour: whether a GET with a body, or a request with an unusual but accepted method, produces a storable response that differs from the plain response.

### Phase 5 - Poisoning confirmation (victim simulation)

1. Choose the confirmed unkeyed, origin-reflected input and a target URL that real users visit and that is reliably cached.
2. Send the poisoning request **with** a cache buster first: confirm the marker is reflected and the response is storable, in an entry only the tester can reach.
3. Remove the cache buster as a deliberate, logged step and send the poisoning request against the real key.
4. From a clean, unauthenticated client with no shared cookies, request the target URL normally — no special headers, no buster. If the marker is served with a HIT status, poisoning is confirmed: a victim-shaped request received the attacker-shaped response.
5. Record the poisoned URL, the unkeyed input, the marker, the TTL, and the cache headers. Purge immediately after evidence capture and verify the purge by re-requesting.
6. Estimate reach honestly: the poisoned entry affects visitors to that URL on the cache nodes that stored it, for its TTL. Do not inflate a single-PoP result into a global claim.

### Phase 6 - Variants, exhaustion checks, and edge cases

1. Test parameter cloaking where delimiter parsing may differ between cache and origin (see Techniques).
2. Test `Vary` mismatch cases: responses whose `Vary` header names an input the cache does not actually key on, and the reverse.
3. Where authorized, run the survey-level CPDoS checks: oversized headers, unusual methods, and meta-character URLs that may cause error responses to be cached for a URL. Stop at demonstrating a cached error for a tester-chosen URL with a buster; production availability attacks are out of scope unless the engagement says otherwise in writing.
4. Test host-header and scheme variants against redirect and password-reset style flows only at marker level (poisoned host in a generated link), never by triggering a real reset email to a real user.

### Phase 7 - Document, purge, report, retest

1. Assemble evidence per finding: key map excerpt, request/response pairs, cache headers, timestamps, TTL, and victim-simulation proof.
2. Verify every test entry is purged or expired; list any entry that could not be purged and its worst-case expiry.
3. Report deception and poisoning as separate findings with separate root causes and fixes, even when found on the same hostname.
4. On retest, use fresh cache busters and fresh markers; a fix that only blocks the original marker string is not a fix.

## Techniques

### Reading cache behaviour from the outside

Before any attack technique, the tester needs reliable answers to three questions for a given URL: *was this response stored, was it served from store, and how old is the stored copy?* The signals, in rough order of reliability:

- **`Age` header**: seconds since the response was generated at (or validated by) the origin. A response with `Age: 0` or no `Age` that then shows a climbing `Age` on repeats is being served from cache. `Age` resetting to a low value marks revalidation or expiry.
- **Vendor status headers**: `X-Cache: HIT` / `MISS` (Varnish, CloudFront and many proxies), `CF-Cache-Status: HIT` (Cloudflare; also `DYNAMIC` for deliberately uncached, `EXPIRED`, `REVALIDATED`), `X-Cache-Hits`, Akamai's `X-Cache` variants, Fastly's `X-Served-By` / `X-Cache` pair. Learn the target vendor's vocabulary from its documentation during Phase 1.
- **Timing**: a HIT from a nearby edge is usually markedly faster than an origin fetch. Timing corroborates headers; it never proves caching alone.
- **Content stability**: dynamic origin content that normally changes per request (timestamps, request IDs, rotating banners) freezing across repeats indicates a stored copy. Conversely, a per-request nonce changing on every response indicates no shared caching of that response — or a key that includes something per-request.

> [!WARNING]
> Two traps: some CDNs strip or rewrite cache headers at the edge, so absence of headers is not absence of caching — fall back on `Age`-equivalents, timing, and content stability. And some configurations cache only at an origin-shield tier, so the edge reports a MISS while the shield serves a stored response; the origin still sees one request shape, which is enough for several poisoning variants. Record which layer each observation belongs to.

### Cache buster discipline

A cache buster is a unique value in a *keyed* part of the request — conventionally a query parameter such as `?cb=8f3ka91` — that guarantees the probe creates its own cache entry and touches no one else's. The discipline:

- Generate a fresh random buster for every probe or probe set. Never reuse busters across targets or days.
- Confirm the buster parameter is actually keyed before trusting it (Phase 2). If the target's cache ignores the query string entirely on that path, a query buster protects nobody — use a path-based buster (a unique path segment in a wildcard-matched area) or do not probe that URL actively.
- Keep the buster in place through all discovery work. The only probe without a buster is the deliberate Phase 5 poisoning confirmation, and deception retrieval checks, where sharing the victim's exact key is the point of the test.
- Use a recognizable buster parameter name (e.g. `museprobe=`) where the client wants test traffic identifiable in logs — agree this in the authorization record.

### Deception primitive 1: static suffix on an authenticated path

The founding pattern. The origin's routing ignores (or treats as decoration) an appended path segment, while the cache's rules key on file extension:

```text
Victim visits:   GET /account/settings/nonexistent.css
Origin sees:     the /account/settings page (routing strips or ignores the extra segment, or a path-parameter mechanism absorbs it)
Cache sees:      a URL ending in .css — a static asset, cacheable by rule
Result:          victim's private settings page stored under that URL
Attacker fetches the same URL unauthenticated and reads the stored page
```

Suffixes to test, chosen because cache rules and CDN defaults commonly whitelist them: `.css`, `.js`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.svg`, `.ico`, `.woff`, `.woff2`, `.txt`, `.json` (only where the cache treats it as static), and generic segments such as `/static`, `/assets`, `/anything`. Also test a bare extra segment with no extension (`/account/settings/anything`) — some frameworks route it identically and some cache rules key on path prefixes rather than extensions.

Frameworks differ in *why* the origin cooperates. Servlet containers historically treated everything after a semicolon as a path parameter, so the suffix never reached routing at all. Several MVC frameworks resolve `/account/settings/anything` to the settings controller with `anything` as an unused parameter or wildcard remainder. Some applications serve the same page for any sub-path of a section. The tester does not need the origin to be "wrong" in an interesting way — only to return the private page for a URL the cache finds cacheable.

### Deception primitive 2: delimiter tricks

Delimiters create a seam where the cache and the origin cut the URL in different places:

- **Semicolon path parameters**: `/account/settings;.css`, `/account/settings;.js`, `/account/settings;foo.css`. Java/servlet-style origins strip `;param` segments before routing; many caches treat the whole string, extension included, as the path. Also test the semicolon *before* a real extension on a dynamic segment: `/account;.css/settings`-style rearrangements where the stack supports them.
- **Question-mark confusion**: `/account/settings%3f.css` — an encoded `?` that the origin decodes into its path handling (starting a "query" it then ignores for routing, or normalizing away) while the cache treats `.css` as the end of the path. Variants: `%3F` in different positions, and a literal second `?` inside the query string.
- **Encoded slashes and dots**: `%2f` inside a segment, `%2e%2e` sequences, and `..;`-style combinations where one layer decodes and the other does not, so the cache keys the entry under a static-looking path while the origin resolves it to the dynamic page.
- **Fragment-style and hash tricks** rarely reach the server (fragments are client-side), so they are not a server-cache vector; do not waste probes on `#` variants for shared caches — but note them for browser-cache-only observations.
- **Null and control characters** (`%00`, `%0a`, `%0d`) in the path: legacy stacks truncate or normalize at these characters differently per layer. Test sparingly; these overlap with general normalization testing in Phase 2.

For every delimiter variant, the test is always the same two-signal check: origin returns the private content *and* cache stores it. A variant that returns the content but is never stored is a routing curiosity, not deception.

### Deception primitive 3: normalization mismatches

Where suffixes and delimiters fail, normalization differences may still open the seam:

- **Trailing slash**: `/account/settings/` versus `/account/settings`. Some origins serve the same page for both (or redirect in a way the cache mishandles); some cache rule sets cache only the slashed form, or key them identically while the origin treats one as static directory content.
- **Case sensitivity**: file systems and some servers treat `/Account/Settings` and `/account/settings` as the same resource; caches are usually case-sensitive in keys but case-insensitive in some rule matching. Test case-flipped paths against both the "origin serves it" and "cache stores it" signals.
- **Duplicate and dot segments**: `//account//settings`, `/account/./settings`, `/./account/settings`. Proxies and origins normalize these inconsistently; a cache rule written against the normalized form may match a request the origin resolves to the private page.
- **Default documents**: `/account/` resolving to a dynamic index page that a cache treats as static directory content.
- **Extension on directory-style URLs**: `/account/settings.css/` and similar orderings where one layer reads the extension mid-path.

### Deception delivery shapes: how the victim reaches the decorated URL

Deception's confirmation (Phase 3) plays the victim manually, but a complete finding also shows the delivery is realistic — that a real victim can be brought to the decorated URL while authenticated. The shapes an attacker uses, and which the tester demonstrates in a lab or with tester accounts only:

- **A plain link** in a message, post, or email: the victim clicks, their browser sends their session cookies to the application domain (the decorated URL is on the real domain — that is the point), the response is stored. The attacker needs no site of their own for this shape.
- **An embedded resource on an attacker page**: an `<img src="https://victim.example/account/settings;.css">` (or a stylesheet/script tag) on a page the victim visits causes the victim's browser to fetch the decorated URL with their cookies, storing the response even though the "image" fails to render. This shape needs no click on the target domain at all — only a visit to any attacker-influenced page. Whether the browser attaches cookies depends on the cookies' `SameSite` attributes and the tag used; record which shape actually stored the entry in your test, because `SameSite=Lax` blocks some cross-site subresource shapes while leaving top-level navigation (the plain link) fully functional.
- **A redirect chain**: an attacker-controlled short link that redirects to the decorated URL inherits the plain link's properties with better camouflage.

For the report, name the delivery shape demonstrated and any cookie-attribute friction observed. A deception finding whose only delivery requires the victim to manually type a bizarre URL is a much weaker finding than one deliverable by a single click, and the report should not blur that difference.

### Poisoning primitive 1: unkeyed headers that build URLs

The highest-yield poisoning family, because applications routinely build absolute URLs from forwarding headers that caches routinely ignore:

- **`X-Forwarded-Host`**: the classic. If the origin builds absolute links, canonical tags, script sources, or redirects from this header and the cache does not key on it, one request poisons the page's URLs for every visitor:

```http
GET / HTTP/1.1
Host: victim.example
X-Forwarded-Host: marker-8f3ka91.example
```

A stored response containing `https://marker-8f3ka91.example/...` URLs proves the primitive. In a real attack the host would be attacker-controlled and the poisoned links would harvest credentials or serve malicious scripts; in authorized testing the marker host proves the point and is never a live phishing page.

- **`X-Forwarded-Scheme` / `X-Forwarded-Proto`**: flips generated URLs between `http` and `https`. Poisoning a page's asset URLs to `http` downgrades security for all visitors; poisoning to a nonexistent scheme variant can break the page (availability impact).
- **`X-Forwarded-Port`**, **`X-Forwarded-For`** (occasionally reflected or used for geo/localization content selection), **`Forwarded`** (the RFC 7239 combined form — test it separately; stacks that ignore `X-Forwarded-*` sometimes honour `Forwarded` and vice versa).
- **`X-Original-URL` / `X-Rewrite-URL`**: on some stacks (notably IIS and certain Java filters) these headers override the path the *origin* routes on, while the cache keys on the request-line path. The origin serves a different resource than the key suggests — a poisoning and access-control primitive in one.
- **Custom application headers**: `X-Forwarded-Server`, vendor-specific routing headers, A/B and geo headers set by upstream layers (`X-Country-Code` style). If an upstream normally sets them, the cache may treat them as trusted and unkeyed while the origin personalizes content with them — and an external attacker can often set them directly.
- **Host header itself**: on virtual-hosted origins behind a cache that keys on path only for some rules, or where the origin builds URLs from `Host` while an intermediate normalizes it. Test with marker subdomains only on authorized hostnames.

### Poisoning primitive 2: unkeyed query parameters and parameter cloaking

- **Unkeyed parameters**: analytics and framework parameters are frequently excluded from cache keys by explicit rule (`utm_*`, `fbclid`, `gclid`) — correctly, for cache efficiency. The flaw appears when the *origin* also uses one of those parameters to shape the response: a `utm_campaign` reflected into the page, a `callback` parameter naming a JSONP function, a `lang` or `returnUrl` parameter the key-exclusion rule also strips. Enumerate the target's key-excluded parameters (Phase 2) and test each for reflection.
- **Parameter cloaking**: the cache and origin disagree about where one parameter ends and the next begins, letting the attacker hide a parameter from the key while the origin still parses it:

```text
Cache parses:    ?utm_content=x        (keyed or excluded as a whole, innocuous)
Origin parses:   ?utm_content=x;cb=ATTACKER_MARKER   (semicolon is a parameter delimiter in the origin's parser)
```

Servlet containers treat `;` as a parameter separator in some parsing paths; several frameworks accept `&` encoded as `%26` inside a value and split later; duplicate parameters (`?a=1&a=2`) are resolved first-wins by some stacks and last-wins by others, while the cache keys the raw string. Each combination is tested by placing the marker in the "hidden" parameter and checking whether the stored response reflects it under the clean key.

- **Query string exclusion**: some cache configurations ignore the entire query string for static-looking paths. Any origin behaviour driven by parameters on those paths (error messages, reflected search terms on a `.html` page) is then poisonable by definition.

### Poisoning primitive 3: fat GET requests and method behaviour

A **fat GET** is a GET request carrying a body. Many origins (and some frameworks) parse body parameters on GET exactly as they would on POST, merging them with query parameters — while caches key on the URL and ignore bodies entirely. If a body parameter is reflected or changes the response, a fat GET stores the altered response under the plain URL's key:

```http
GET /search HTTP/1.1
Host: victim.example
Content-Type: application/x-www-form-urlencoded
Content-Length: 22

q=marker-8f3ka91-probe
```

Related checks: HEAD versus GET storage behaviour, and whether a response to an unusual method is stored under the GET key by a misconfigured layer. Keep these probes at marker level; fat GET is also a known smuggling-adjacent shape, so if the *only* reason a fat GET works is a front/back-end framing disagreement, the finding routes to the smuggling skill per "When to use".

### Poisoning primitive 4: Vary and key-design mismatches

The `Vary` header is the origin's declaration of which request headers its response depends on. Failures run in both directions:

- **Origin varies, cache does not listen**: the origin sends `Vary: X-Forwarded-Host` (or relies on framework defaults) but the CDN's key ignores the header anyway because its rule set overrides `Vary`. RFC 9111 requires a cache to use `Vary` when selecting a stored response; a layer that strips or ignores it manufactures unkeyed inputs wholesale.
- **Cache keys, origin hides dependence**: the response depends on a header the origin never lists in `Vary` (common with `Cookie`-driven personalization on nominally public pages). A shared cache that keys only on the URL will serve one user's variant to everyone — this shades into deception territory when the variant is private, and is reported by its dominant effect.
- **Vary star / Vary on volatile headers**: `Vary: *` correctly prevents reuse; `Vary` on `User-Agent` or `Cookie` fragments the cache into near-uselessness and tempts operators into "fixes" that remove keying entirely. Note these as design risks during review even when no live poisoning is demonstrated.
- **Compression variants**: `Accept-Encoding` mishandling — a stored gzip body served to a client that cannot decode it, or vice versa — is the historically common Vary failure (and the reason RFC 9111 discusses it explicitly). Test by storing with one encoding and retrieving with another.

### Poisoning primitive 5: unkeyed cookies

Cookies are usually treated as automatically safe from poisoning because caches either bypass on cookie presence or key on selected cookies. The failures are in the selections:

- **Partial cookie keying**: the cache keys on one named cookie (say, a session or consent cookie) while the application personalizes the response using a *different* cookie — a language, region, or experiment cookie. The first variant stored under the shared key is then served to everyone whose keyed cookie matches, regardless of their other cookies. Test by storing a bustered entry with one cookie combination and retrieving it with another, changing one cookie at a time.
- **Reflected cookie values**: applications that echo a cookie value into the page (a stored "last search", a greeting name, a tracking identifier rendered into analytics markup) hand the attacker a poisoning input they fully control — set the cookie, request the page, and the value is baked into the stored response. The reflection-context classification from the poisoning deep dive applies unchanged.
- **Cookie parsing differences**: duplicate cookie names, `;`-separated values, and quoted-string handling differ between cache key extraction and origin parsing in the same way query delimiters do — the cloaking family, one header down.

### Poisoning primitive 6: redirect and host poisoning in generated flows

Some responses are not pages but *instructions*: redirects, password-reset links, invitation URLs, canonical tags. Poisoning them requires no script context at all:

- **Open-redirect-by-cache**: an endpoint like `/go?to=...` or a locale redirector that builds its `Location` from an unkeyed host/scheme input stores a redirect to the attacker's location under the site's own URL. Every visitor — and every link shortener, scanner, or preview bot that follows it — is sent onward. Confirm with a marker host in a tester-triggered flow only.
- **Password-reset poisoning (cache-assisted form)**: where the reset-request page or the email-generation trigger passes through a cacheable response that embeds the host, a poisoned host can end up in the reset link emailed to a victim who later requests a reset. The classic form of this flaw needs no cache at all (direct host-header injection); the cache's role, when present, is persistence — one poisoned response keeps generating bad links for its TTL. Test only against tester accounts and tester mailboxes, and report the cache's contribution separately from the host-trust flaw so each gets its own fix.
- **Canonical and hreflang poisoning**: stored canonical tags pointing at a marker (later, attacker) host quietly transfer the page's search identity. Low drama, long tail: the entry expires, but the indexed canonical can outlive it. Worth one probe wherever absolute URLs are generated on cached pages — the same probe that tests asset URLs usually covers it.

### The poisoning / smuggling boundary, stated precisely

Both classes can end with a poisoned cache, which is why they are confused. The boundary is the *mechanism*:

- **Poisoning (this skill)**: every request is well-formed and every layer parses it identically. The flaw is semantic: the cache key does not cover an input the response depends on. One request, one stored response, served to matching keys.
- **Smuggling (companion skill)**: two layers disagree about *where a request ends*. Attacker bytes are left in a connection buffer and prefix the *next* request, or responses shift in a queue so a user receives a response generated for someone else's request (response queue poisoning). The poisoned cache entry, when it happens, is a downstream consequence of a framing bug.
- **Test for classification**: if the effect reproduces with a single request sent over a fresh connection, with no second request and no timing dependence, it is poisoning. If the effect needs a second request, a reused connection, or a race, it is smuggling. Report accordingly; do not double-report the same root cause in both skills.


## Deep dive: cache architecture — the four layers and what each one decides

Every cache attack is an argument between layers. This section is the primer the rest of the skill assumes: what each layer is, what it keys on, and which attack class each layer enables.

### Layer 1: the browser cache

The browser's private cache stores responses for one user on one device, governed by RFC 9111 semantics and the origin's `Cache-Control`. It is *not* shared, so classic deception and poisoning do not apply: an attacker cannot read another user's browser cache through the web platform, and cannot write to it except by causing the victim's own browser to fetch attacker content under the victim's own URLs — which the browser keys correctly.

The browser layer still matters to this skill in three ways:

- **Sensitive data at rest**: an authenticated page sent without `Cache-Control: no-store` may persist in the browser cache (and in some cases on disk), readable to anyone with later access to the device and resurfaced by back-button navigation after logout. That is CWE-525 territory: a real but *local* weakness, reported as hygiene, not as cache deception.
- **Heuristic caching**: where a response carries no explicit freshness headers, RFC 9111 permits caches to apply heuristic freshness (commonly a fraction of the time since `Last-Modified`). Origins that "never set cache headers on private pages" have not opted out of caching; they have delegated the decision. This is how private pages end up stored by *shared* layers too, and it is why Phase 1 records observed behaviour rather than trusting the absence of headers.
- **Verification hygiene**: the tester's own browser cache will happily serve stale copies and fake both HITs and fixes. All confirmation work in this skill is done with tooling that bypasses or explicitly controls the local cache (curl, Burp), never by eyeballing a browser tab.

### Layer 2: shared forward and reverse proxies

Shared proxies — corporate forward proxies, ISP caches (now rare), and the reverse proxies operators place in front of applications (Nginx `proxy_cache`, Varnish, Apache `mod_cache`, HAProxy-adjacent setups) — are where deception and poisoning were first demonstrated and where key design is most often hand-rolled and wrong.

- **Nginx `proxy_cache`** keys on a configurable string, classically `$scheme$proxy_host$request_uri`. Anything not in `proxy_cache_key` is unkeyed by construction; `proxy_cache_valid` sets TTLs per status code, including error codes — a CPDoS-relevant default when 404/500 responses are cached for paths that later become valid.
- **Varnish** keys via its VCL: `vcl_hash` defaults to URL + Host (or server IP), and `vcl_recv` frequently strips cookies and query parameters for "static" paths. Every hand-written VCL rule that normalizes the URL for keying (`regsub` calls, query sorting, parameter stripping) is a candidate seam between the key the cache computes and the URL the origin routes on.
- **Forward proxies** serving many users make deception catastrophic (any user's stored page is retrievable by any other user of the proxy) but are now uncommon in front of HTTPS, since TLS hides content from intermediaries unless they terminate it.

### Layer 3: the CDN edge

The modern centre of gravity for both attack classes. A CDN terminates the user's connection at a nearby point of presence (PoP), serves stored content from that PoP's cache, and fetches from origin (often via a shield) on a miss. Properties that matter for testing:

- **Rules are configuration, not code.** Cache behaviour is set by page rules, cache rules, worker logic, or tiered-cache settings in a control panel. Developers frequently do not know the effective rule set; the person who configured "cache everything, respect TTL" in a performance sprint three years ago has left. Phase 1's empirical mapping exists because the declared configuration is so often unavailable or wrong.
- **Per-PoP storage.** An entry poisoned at one PoP affects that PoP's visitors, not the world. Confirmation reports must name the PoP/region where the effect was observed (vendor headers often expose it) and must not claim global reach without multi-region evidence.
- **Extension- and path-based default rules.** Many CDN defaults decide cacheability by file extension or path prefix — the exact assumption deception exploits. "Cache everything" rule sets and "bypass cache on cookie" exceptions with subtle matching (cookie *name* lists, path globs) are recurring root causes.
- **Query-string modes.** CDNs commonly offer "ignore query string", "standard", and "full" modes, plus per-parameter exclusion lists. Ignore/exclusion modes manufacture unkeyed parameters at scale and must be inventoried in Phase 2.
- **Header handling.** CDNs forward, strip, or synthesize forwarding headers inconsistently; several synthesize `X-Forwarded-Host` from the request in ways the origin trusts. The vendor's documentation for the specific product in scope is required reading during an engagement, not optional background.

### Layer 4: the origin shield and application caches

- **Origin shield**: a designated mid-tier PoP or proxy through which all edge misses pass, collapsing duplicate origin fetches. A response poisoned *at the shield* propagates outward to every edge that fetches it — shield-level findings have wider reach than edge-level ones, and Phase 5 evidence should identify which tier stored the entry when headers allow.
- **Application full-page caches**: frameworks and CMSs (WordPress page-cache plugins, Rails fragment/page caching, Drupal's Internal Page Cache, Django's per-site cache) store rendered pages keyed by URL — sometimes by URL alone, ignoring cookies and headers the application itself used during rendering. Anonymous-page-cache modules that key on path while the theme or block layer personalizes by header or cookie are a recurring deception/poisoning source on CMS targets. Drupal's page cache poisoning history and WordPress plugin cache-key bugs are the pattern: the "CDN" in the finding may be a plugin.
- **API gateways** with response caching (a documented feature of several major gateways) key on path + selected parameters and are frequently enabled for "GET endpoints" wholesale, including endpoints whose responses depend on `Authorization` — which the gateway may not include in the key. Any gateway-cached authenticated GET is a priority deception target.

### The cache key, precisely

RFC 9111 defines the stored-response selection model: a cache stores responses and later selects one for a request primarily by the *target URI* and the headers named in the stored response's `Vary`. Vendor "cache keys" extend this with scheme, normalized host, query components, and operator-chosen headers/cookies. Three consequences drive all testing:

1. **The key is a projection.** It always contains less information than the full request. Every projected-away input is a question: does the response depend on it?
2. **Normalization is part of the key.** Lowercasing, percent-decoding, dot-segment removal, query sorting, and default-port removal all happen *somewhere*; if the cache normalizes differently from the origin, two URLs can share a key while routing differently, or route identically while keying differently. Deception needs the first shape; several poisoning variants need the second.
3. **`Vary` is the origin's only standard channel for correcting the projection** — and several major layers override or ignore it under common configurations. A correct `Vary` from the origin is therefore necessary but not sufficient evidence of safety; Phase 2 tests keying empirically.

### TTL, freshness, and why they bound every finding

A poisoned or deceptive entry only harms while it is fresh. Record for each finding: the observed TTL (from `Cache-Control: max-age` / `s-maxage`, vendor headers, and `Age` behaviour), whether hits *refresh* the entry's lifetime on this platform (most do not extend `Age`-based freshness, but some "cache lock"/revalidation behaviours differ), and whether the origin can be forced to revalidate early. A 60-second TTL on a low-traffic URL is a different risk conversation from a 24-hour TTL on a home page, and honest reports say which one was measured — measured, not copied from a config screenshot.

`stale-while-revalidate` and `stale-if-error` (RFC 9111's extensions) deserve one specific note: under `stale-if-error`, an origin outage causes the cache to keep serving the last stored response — including a poisoned one the operator believes has "aged out". Note the directive when present in Phase 1.

## Deep dive: web cache deception — the Omer Gil disclosure and what it proved

In 2017, Omer Gil published the web cache deception attack, demonstrated against PayPal and other major properties. The disclosure is the founding case study of this skill because it isolated the flaw class cleanly: no injection, no malformed request, no victim error beyond clicking a link.

The mechanics, as disclosed: PayPal account pages lived under paths such as the account home and settings URLs. Appending a nonexistent static-looking resource to the path — requesting the account URL with an extra segment ending in a static extension — still returned the account page, because the server's path handling resolved the decorated URL to the same resource. The caching layer in front of the application, applying rules that treated such extensions as static assets, stored the response. An attacker who first persuaded a logged-in user to visit the decorated URL could then request the identical URL themselves and be served the stored copy of the victim's account page — names, email addresses, and account details included — with no session, no credentials, and no further interaction.

Three lessons from the disclosure structure everything in this skill's deception methodology:

1. **The victim delivers the payload.** Unlike poisoning, deception cannot be seeded by the attacker alone, because the stored content is generated with the *victim's* session. The attack chain therefore always includes a delivery step (a link sent to the victim, an `<img>` tag on an attacker page the victim visits, a redirect). Testing mirrors this: the victim role and attacker role are played by two separate tester accounts, and a finding is not confirmed until the attacker role retrieves the victim role's content.
2. **The seam is path interpretation, not caching policy alone.** PayPal's cache behaved "correctly" for static assets; the origin behaved "reasonably" in resolving the decorated path. The vulnerability is the *composition*. Fixes that only tighten one side (block the suffix at the origin, or refuse to cache extension URLs that return dynamic content types) work; assessments that test only one side miss the class.
3. **Content-Type is a witness.** In many deception setups the stored response carries `Content-Type: text/html` under a `.css` URL. Caches that check the response's declared type against the extension expectation would refuse the store; most do not. Recording the stored response's `Content-Type` is standard evidence, and a mismatch is often the fastest triage signal during Phase 3.

Post-disclosure, the same pattern was reported against numerous large platforms and CDN configurations, and the technique generalized beyond "append `.css`": any mechanism by which the origin returns a private page for a URL the cache is willing to store qualifies — delimiters, normalization gaps, framework wildcard routing, and cached authenticated API responses behind gateways. The variants in the Techniques section are ordered roughly by historical yield: suffix first, then semicolon/delimiter forms (which predate Gil in servlet stacks but were folded into the deception model by his work), then normalization mismatches.

A boundary worth stating in every deception report: deception exposes the *specific page* the victim was lured to, for the *specific victim* who visited, for the entry's TTL, to *anyone who knows the exact URL*. It does not give the attacker a session, and it does not expose pages the victim never visited in decorated form. Reports that claim "full account takeover" from deception alone are overstating; reports that note the stored page may *contain* session-adjacent secrets (CSRF tokens, email addresses enabling targeted reset flows, partial payment data) are describing the real escalation paths, which are assessed case by case.

## Deep dive: web cache poisoning — the unkeyed-input methodology

James Kettle's "Practical Web Cache Poisoning" (PortSwigger research, 2018) reframed poisoning from a smuggling side-effect into a systematic discipline. Its core observation: caches must simplify requests into keys, applications must personalize responses from the full request, and the set difference between the two is enumerable and testable. The research demonstrated poisonings against real, high-traffic sites using nothing but well-formed requests with overlooked unkeyed inputs — most famously `X-Forwarded-Host` reflections that rewrote every asset URL on a page.

The methodology this skill adopts from that research, expanded into the workflow above:

### Step 1: find a cacheable target that reflects *something*

Start from pages that are (a) heavily cached and (b) generate content from request data. Home pages, landing pages, and shared templates are ideal because they aggregate URL-generation helpers: canonical links, social tags, asset includes, redirect logic, and localization. A page that reflects nothing is not a poisoning target no matter how cached it is.

### Step 2: enumerate unkeyed inputs exhaustively, then filter by use

The catalogue of candidate inputs is large — the Techniques section lists the proven families. The research-grade point is the *filter*: an unkeyed input only matters if the origin's response depends on it. Reflection hunting is therefore done response-side: send a canary value in one input, search the entire response (headers included) for the canary, and record *where* it landed. Automated mining (Param Miner class tooling) exists precisely because the candidate list is too long for manual one-by-one testing across many targets; manual verification exists because miners produce false positives from inputs that are reflected only into the tester's own uncached variant.

### Step 3: classify the reflection context

Not all reflections are equal. In descending order of typical impact:

1. **Redirect `Location`** built from an unkeyed host/scheme input: every visitor to the cached URL is redirected to the attacker's location — credential phishing and malware delivery at the site's own URL reputation.
2. **Script/style URLs** built from an unkeyed host: stored XSS-equivalent — the victim's browser executes attacker script in the site's origin. This is the "stored XSS at scale" outcome: one poisoned entry, every visitor, no per-victim delivery.
3. **Form actions and canonical/OG URLs**: credential posting to attacker endpoints, search/social poisoning.
4. **Body text reflection** into HTML: classic stored-XSS-shaped impact if the reflection is unencoded; content defacement if it is encoded but visible.
5. **Response headers** built from unkeyed inputs (custom headers, `Content-Type` influence, CORS headers): ranges from cache-served header injection to complete response-splitting in broken stacks.

### Step 4: prove it the way a victim would meet it

The confirmation standard from the research, adopted in Phase 5: after poisoning, retrieve the URL with a *bare* request — no special headers, no buster, fresh client state — and show the marker in the response alongside a cache HIT. Any proof that requires the victim to send the attacker's header is not poisoning; it is reflection. This single discipline eliminates most false positives in cache work.

Kettle's 2020 follow-up research ("Web Cache Entanglement") extended the same discipline to less obvious input families — including inputs carried in cookies and in the request's path handling — reinforcing the methodological point rather than replacing it: the catalogue of candidate inputs keeps growing, but the test never changes. Enumerate what the cache ignores, check what the origin uses, and confirm with a bare victim request.

### Step 5: mind the second-order victims

Poisoned entries propagate: edge fetches from shield, shield from origin, scrapers and uptime monitors fetch and sometimes re-store, and search engines may index a defaced page. The report should note which of these were actually observed. It should also note the remediation asymmetry the research highlighted: the *code* fix (key the input, or stop trusting it) is small, but every already-poisoned entry survives until TTL or purge — so incident response for a confirmed poisoning always includes a purge step, which is why this skill's authorization gate demands a purge path before testing begins.

## Deep dive: CPDoS — cache-poisoned denial of service, at survey depth

CPDoS (documented by Ho, et al., 2019) is the availability branch of the family: instead of storing attacker *content*, the attacker causes the cache to store an *error* response for a URL, so subsequent visitors receive the error instead of the resource. Three canonical trigger shapes:

- **HHO (HTTP Header Oversize)**: a request with an oversized header that the cache forwards but the origin rejects with an error (commonly 400/431); if the cache stores error responses for that URL, the error is served to everyone.
- **HMC (HTTP Method Confusion)**: a request with a method the cache treats as equivalent to GET for keying but the origin rejects (or vice versa), caching the error under the GET key.
- **HMO (HTTP Meta Character)**: URLs containing characters (e.g. certain control or line-terminator characters) that one layer accepts and the origin errors on, with the error cached.

The honest survey position for this skill: CPDoS is real, its precondition (caching of error statuses per URL) is common, and a tester can demonstrate the *precondition* safely — show, against a cache-busted tester URL, that an error response is stored and re-served. Demonstrating impact against a real production URL means deliberately degrading a live resource for its TTL; that is an availability attack on shared infrastructure and is performed only where the engagement authorizes it explicitly, against an agreed low-value URL, with purge access proven beforehand. Anything broader is out of scope for this skill and for ordinary engagements. Report CPDoS as a configuration risk (error caching + layer disagreement) with the busted-URL proof attached, and let the client decide whether a live demonstration is wanted.

## Worked walkthroughs

### Walkthrough 1 — Deception against an authenticated settings page

Target profile: application behind a CDN with extension-based cache rules; servlet-style origin.

1. Log in as the victim test account. Baseline: `GET /account/settings` returns `200`, private content, `CF-Cache-Status: DYNAMIC` (not stored). Good — the plain page is protected.
2. As victim, request `GET /account/settings;.css`. Response: `200`, the same private settings content, `Content-Type: text/html`. Second identical request: `CF-Cache-Status: HIT`, `Age` climbing. Both deception signals present.
3. In a clean curl session with no cookies, request the same URL. The settings page returns, including the victim account's email address. Deception confirmed.
4. Evidence: both request/response pairs, cache headers, TTL from `Cache-Control` on the stored response. Purge the URL via the agreed path; verify a fresh request is a MISS/DYNAMIC and returns a login redirect.
5. Report root cause precisely: origin strips `;` path parameters before routing; CDN rule caches by extension without regard to the decorated path or the response's `Content-Type`.

### Walkthrough 2 — Poisoning a home page via X-Forwarded-Host

Target profile: marketing home page, heavily cached, absolute asset URLs generated server-side.

1. Key mapping (Phase 2): `GET /?museprobe=aaa` MISS then HIT. Adding `X-Forwarded-Host: marker-one.invalid` with a fresh buster still returns the *busted* entry's behaviour as expected, but the response body contains `https://marker-one.invalid/assets/app.js` — the header is unkeyed and reflected into script URLs.
2. Bustered poisoning proof: fresh buster + marker header → response stored under the busted key, marker present, HIT on repeat. Primitive proven without touching the real key.
3. Deliberate confirmation: `GET /` with `X-Forwarded-Host: marker-two.invalid`, no buster. Then a bare `GET /` from a clean client: HIT, and the page's script tags point at the marker host. Poisoning confirmed.
4. Purge immediately; verify the bare request returns origin-true URLs. Report: unkeyed `X-Forwarded-Host` trusted by the URL generator; impact class = stored script-URL poisoning for all home-page visitors per PoP for the measured TTL.

### Walkthrough 3 — Parameter cloaking through a semicolon

Target profile: origin framework parses `;` as a parameter separator; CDN keys the raw query string but excludes `utm_*` parameters from the key.

1. Baseline: `GET /landing?utm_content=spring` is cached; the page reflects a `ref` parameter into a tracking script block when present (`?ref=CANARY` reflects, and `ref` is keyed — varying it produces a MISS, so direct poisoning fails).
2. Cloaking probe with buster: `GET /landing?utm_content=spring;ref=marker-9c2&utm_content=spring` — the cache sees an excluded `utm_content` parameter; the origin's parser splits at `;` and processes `ref=marker-9c2`. Response reflects the marker and is stored under the busted key whose *effective* key ignores the cloaked part.
3. Confirm the key equivalence: a bare `GET /landing?utm_content=spring` retrieves the entry created by the cloaked request shape (adjusting the probe until the cache's key for both shapes provably collides — this equivalence check is the heart of the walkthrough and the step most often skipped).
4. Only then run the Phase 5 victim simulation on the real key, purge, and report the parser disagreement (cache query parsing vs origin query parsing) as the root cause.

### Walkthrough 4 — A negative result, reported properly

Target profile: authenticated app behind a CDN; engagement asked specifically for deception testing.

1. Phase 1 shows authenticated responses carry `Cache-Control: private, no-store` and the CDN reports `DYNAMIC` for all account paths.
2. Phase 3 variants (suffixes, semicolons, encoded delimiters, trailing slash, case) each return either the login redirect or the private page with `DYNAMIC` status — origin returns content for some decorated paths, but no variant is ever stored; repeat requests never HIT.
3. Poisoning surface: `X-Forwarded-Host` is ignored by the origin (URLs are relative); miner sweep finds no reflected unkeyed input on cached pages.
4. Report: no deception or poisoning confirmed; the origin's decorated-path tolerance is recorded as a low-severity robustness note (it becomes deception the day a future cache rule caches those paths), with a recommendation to reject decorated authenticated paths outright. A clean negative with the variant matrix attached is a complete deliverable — it is what lets the client trust the next engagement's positive.


## Deep dive: deception variants by framework and stack

The decorated-path tolerance that deception needs comes from specific, knowable framework behaviours. Test the rows that match the target's stack first; this table is a prioritization aid, not a substitute for the two-signal check (origin serves private content *and* cache stores it).

### Servlet containers and Java stacks (Tomcat, Jetty, Spring)

- Path parameters are a servlet-spec feature: `/account/settings;jsessionid=...` is legal, and containers strip `;`-parameters before mapping the request to a servlet. `/account/settings;.css` and `/account/settings;foo.css` are therefore first-line probes on any Java target.
- Spring MVC historically matched extensions as part of content negotiation (suffix pattern matching), so `/account/settings.json`-style decorated paths could resolve to the same handler while looking static or API-like to a cache rule. Modern Spring versions have deprecated and removed suffix matching by default — record the framework version signal when available, and test anyway: version banners lie and legacy applications persist.
- Reverse proxies in front of Java stacks (mod_proxy, Nginx `proxy_pass` with URI parts) perform their own path normalization, adding a second interpretation layer. A path the proxy normalizes *after* the cache-key decision is a classic seam.

### ASP.NET and IIS

- `X-Original-URL` / `X-Rewrite-URL` honoured by URL-rewrite modules changes the routed path after the cache has keyed on the request line — primarily a poisoning/access-control primitive, tested in Phase 4.
- IIS serves default documents for directory paths and has its own kernel-mode cache (http.sys) plus output caching with rule-based keying; trailing-slash and case variants behave differently here than on Linux stacks, so the normalization matrix from Phase 2 is mandatory rather than optional on IIS targets.
- ASP.NET path handling of semicolons differs from servlet stacks (semicolon is not a path-parameter delimiter), which is itself useful intelligence: a semicolon variant that fails on IIS may succeed as a literal path segment the application ignores via wildcard routing.

### PHP applications and CMSs

- PHP itself routes on the literal path, but the surrounding machinery creates the seams: Apache `mod_rewrite` rules that map pretty URLs, `PATH_INFO` handling (`/index.php/account/settings` shapes), and `.htaccess`-level caching rules written against extensions.
- WordPress and similar CMSs add plugin page caches (see Layer 4 in the architecture deep dive) whose exclusion lists ("never cache URLs containing…", "never cache cookies named…") are the deception control — and are frequently misaligned with the paths and cookies the site actually uses for logged-in users. Test the plugin's exclusions, not just the CDN's.
- PHP's handling of encoded characters in paths depends on the SAPI and server in front of it; `%2f` and `%00` behaviours must be measured per target rather than assumed.

### Python and Ruby frameworks (Django, Rails, Flask)

- Django's `APPEND_SLASH` and URL resolver behaviour, Rails' wildcard/glob routes, and Flask/Werkzeug routing with `strict_slashes` off all create applications that serve the same page for decorated paths — often deliberately, for user-friendliness. None of that is a flaw until a shared cache stores the result; the assessment's job is to test the composition.
- These stacks commonly sit behind Nginx or a CDN with hand-written cache rules, so the seam is usually *rule versus resolver*: the rule caches by extension/prefix, the resolver ignores the decoration. Semicolon tricks are low-yield here; suffix and extra-segment tricks are high-yield.

### Single-page applications and API backends

- SPA catch-all routing means *every* path returns the application shell — which is public and harmless. Deception against SPAs targets the API behind them: gateway-cached authenticated GET endpoints (profile, account, export) are the modern equivalent of the settings page, and the decorated path is whatever the gateway's cache rules find cacheable.
- JSON responses change the impact shape, not the existence of the flaw: a stored JSON profile response under a `.css`-suffixed key is still the victim's data, retrievable by anyone with the URL, and often richer (emails, phone numbers, internal IDs) than the HTML page it replaced.

## Deep dive: impact — what each class actually buys an attacker

Impact claims in cache findings are routinely inflated and routinely under-explained. This section is the calibration reference for the Evidence & reporting severity reasoning.

### Deception impact: session data exposure without a session

- **Direct exposure**: the stored page's contents — profile data, email addresses, order history, messages, financial fragments, API keys displayed in dashboards. The attacker needs the exact decorated URL and one request inside the TTL window; no authentication, no rate-limit surface worth the name.
- **Token leakage**: pages that embed CSRF tokens, one-time links, or signed URLs hand the attacker live tokens bound to the victim's session. A leaked CSRF token plus the victim's session is *not* directly usable (the attacker lacks the session cookie), but tokens that act as standalone capabilities — email-change confirmations, share links, password-reset URLs rendered into account pages — are immediately spendable. Assess per page, token by token.
- **Chained identity attacks**: an exposed email address plus partial personal data enables targeted password-reset social engineering and credential phishing that references real account details. This is a plausible chain to describe, labelled as a chain — not a direct consequence to assert.
- **What deception does not do**: it does not hand over the victim's session cookie (cookies are not in response bodies), does not expose pages the victim never visited in decorated form, and does not persist beyond the entry's TTL unless the victim is re-lured. Reports must keep this boundary; it is what separates a credible high from an incredible critical.

### Poisoning impact: one request, every visitor

- **Stored script execution at scale**: when the poisoned reflection lands in script URLs or unencoded HTML, every visitor to the URL executes attacker script in the origin's context for the entry's TTL. Unlike reflected XSS (one victim, one crafted link) or stored XSS in a database (persistent until cleaned), cache-stored script execution is *transient but total*: it vanishes at expiry or purge, and while it lives it hits the URL's entire audience, including users who arrived by typing the address themselves. Session theft, skimming, and drive-by actions are all in scope of that primitive; the report names the primitive and the demonstrated context, not a fantasy payload.
- **Defacement and misinformation**: visible-content poisoning defaces the page for its full audience — reputational and, for news/commerce, materially harmful even with zero script execution. Search engines and social scrapers that fetch during the window can extend the defacement into indexes and link previews beyond the TTL.
- **Redirection at scale**: a poisoned `Location` or host-reflecting canonical/asset infrastructure redirects the site's own audience to attacker infrastructure under the site's reputation — the highest-conversion phishing primitive short of full compromise, and the reason host-header poisoning is tested on every engagement even though it is "only" a reflection.
- **Password-reset and email-flow poisoning**: where reset or invitation emails are generated from a request whose host input is unkeyed-and-trusted (or the generating page is itself cached), poisoned hosts end up inside emails sent to real users. This variant crosses from web cache into the mail channel; testing stops at demonstrating the marker host in a *tester-triggered* email to a *tester* mailbox.
- **Availability**: CPDoS shapes (survey section above) and scheme/port poisoning that breaks asset loading are the availability branch — real, but always reported separately from content poisoning because the fix owners and urgency differ.

### Blast-radius arithmetic every report should show

Reach = (visitors to the poisoned/deceived URL per TTL window) × (PoPs or cache tiers where the entry was proven) × (fraction of the entry's life before detection/purge). The tester rarely knows the first term; the client does. Provide the measured terms (TTL, tiers, reflection context) and let the client's traffic numbers complete the product — and say that is what you are doing. A report that writes "millions of users affected" from a single-PoP, 300-second-TTL proof has failed this skill's evidence standard even if the client is a very large site.

## Deep dive: vendor and platform behaviour notes

Behaviour differs enough between platforms that Phase 1 must identify the vendor before Phase 2's key map is interpreted. The notes below are orientation — stable, documented platform characteristics — not substitutes for the target's own measured behaviour.

- **Cloudflare**: cache decisions are driven by Cache Rules / Page Rules and origin `Cache-Control`, with `CF-Cache-Status` as the primary observable (`HIT`, `MISS`, `DYNAMIC`, `EXPIRED`, `REVALIDATED`, `STALE`, `UPDATING`). Default behaviour does not cache HTML for most plans unless rules say otherwise — which means a HIT on an HTML page is itself evidence of a deliberate rule, and that rule is the finding's root-cause neighbourhood. Query-string handling and "cache everything" rules are configurable per rule; tiered caching changes which PoP observations mean.
- **Amazon CloudFront**: behaviour is set per cache behaviour in the distribution: forwarded headers, cookies, and query strings define the key, and the "forward all" versus "whitelist" choices are exactly the unkeyed-input decisions this skill tests. `X-Cache` (`Hit from cloudfront`, `Miss from cloudfront`, `RefreshHit`) and `X-Amz-Cf-Pop` expose tier and PoP. Origin shield, when enabled, adds the second tier.
- **Akamai**: configuration lives in property rules; `X-Cache` and debug headers (available via Pragma headers to authorized testers) expose key and tier behaviour. Feature-store style options (query parameter ignoring, header-based key components) mirror the same decision points.
- **Fastly**: VCL-driven; `X-Served-By`, `X-Cache` (`HIT`/`MISS` with hit counts), and `X-Timer` expose the path a request took. Custom VCL `vcl_hash` logic is the key-design surface, and shielding is a first-class concept — a Fastly target almost always has two tiers to reason about.
- **Varnish (self-hosted)**: `X-Varnish` (one ID = hit on this tier, two IDs = the second is the earlier fetch) and `Age` are the observables; the VCL is fully custom, so every assumption must be measured. `vcl_recv` cookie-stripping for static paths is the classic deception enabler here.
- **Nginx `proxy_cache` (self-hosted)**: status via `$upstream_cache_status` exposed only if the operator adds a header (`X-Cache-Status` by convention) — its absence is common, so `Age`-equivalents may not exist either; fall back on timing and content stability, and say in the report that observability was limited. Key and TTL are set by `proxy_cache_key` / `proxy_cache_valid`, including per-status-code TTLs relevant to CPDoS.

Across all vendors, one pattern repeats: the dangerous configurations are the *performance* configurations — cache everything, ignore query strings, strip cookies, long TTLs, cache errors briefly "to protect the origin". The assessment report that names the performance motivation alongside the flaw gets fixed faster, because the fix conversation becomes a trade-off discussion instead of a blame discussion.

## Deep dive: the key-probing protocol — a worked session

Phases 1–2 compress into a repeatable session pattern. This walkthrough shows the actual request rhythm on a generic target (`victim.example`), so the method survives contact with a real engagement. All values are illustrative; the sequence is the content.

### Session step 1: prove the URL caches at all

```bash
# Three identical requests; watch status + Age across the set
for i in 1 2 3; do
  curl -sS -o /dev/null -D - "https://victim.example/landing" \
    | grep -iE '^(age|x-cache|cf-cache-status):'
done
# Expected learning: request 1 MISS, requests 2-3 HIT with Age increasing.
# If all three MISS: try more repeats, check for per-request cookies the
# client is sending, and consider shield-only caching before concluding.
```

### Session step 2: prove the buster works on this path

```bash
# Two requests with the SAME buster must HIT each other;
# a request with a DIFFERENT buster must MISS.
curl -sS -o /dev/null -D - "https://victim.example/landing?museprobe=probe-a" | grep -i age
curl -sS -o /dev/null -D - "https://victim.example/landing?museprobe=probe-a" | grep -i age
curl -sS -o /dev/null -D - "https://victim.example/landing?museprobe=probe-b" | grep -i age
# If probe-b also HITs probe-a's entry, the query string is NOT keyed on
# this path: stop and switch to a path-based buster or a different URL.
```

### Session step 3: classify one input at a time

```bash
# Baseline entry under buster K. Then vary exactly one input.
curl -sS "https://victim.example/landing?museprobe=K" -o /tmp/base.html

# Header candidate: same buster, marker header added.
curl -sS "https://victim.example/landing?museprobe=K" \
  -H "X-Forwarded-Host: probe-marker.invalid" -o /tmp/hdr.html

# Interpretation:
# - /tmp/hdr.html differs from baseline AND a repeat of the BASELINE
#   request now serves the marker version  => header is UNKEYED + USED.
# - /tmp/hdr.html differs, baseline repeat still serves baseline
#   => header is keyed (or the response was never stored). Safe either way.
# - /tmp/hdr.html identical to baseline    => header unused by origin
#   for this response. Record and move on.
```

The middle interpretation is the one testers most often get wrong: a differing response to the probe request alone proves only *reflection*. The baseline-repeat check — does the shared entry now contain the probe's variant? — is what separates an unkeyed input from a keyed one. Every candidate from an automated miner goes through this same three-request pattern before it is called unkeyed.

### Session step 4: normalization probes

```bash
# Each pair: does the second form serve the first form's entry (same key)?
# And does the origin return the same resource for both forms?
curl -sS -o /dev/null -D - "https://victim.example/landing"        | grep -iE '^(age|x-cache):'
curl -sS -o /dev/null -D - "https://victim.example/landing/"       | grep -iE '^(age|x-cache):'
curl -sS --path-as-is -o /dev/null -D - "https://victim.example//landing" | grep -iE '^(age|x-cache):'
curl -sS --path-as-is -o /dev/null -D - "https://victim.example/%6canding" | grep -iE '^(age|x-cache):'
# A form that (a) returns the dynamic resource and (b) shares or creates
# a cacheable key differently from the canonical form is a deception
# candidate; carry it into Phase 3 with an authenticated page.
```

### Session step 5: read the session honestly

A completed session produces the key map rows for one URL class, e.g.:

| Input | Result on /landing | Meaning |
|---|---|---|
| Query string (whole) | Keyed | Buster discipline valid on this path |
| `utm_*` parameters | Excluded from key | Test each for origin reflection |
| `X-Forwarded-Host` | Unkeyed, reflected in asset URLs | Poisoning primitive — Phase 4/5 |
| `X-Forwarded-Scheme` | Unkeyed, not reflected | Record; retest on redirect endpoints |
| `Cookie` (session) | Bypasses cache | Deception via cookie confusion unlikely here |
| Trailing slash | Separate key, same resource | Note for deception variant matrix |
| `%6c` encoded segment | Origin 404, cache stores 404 briefly | Error-caching observed; CPDoS precondition note |

Rows like these, per URL class, are the engagement's real working asset: they tell the tester exactly which three or four probes deserve the deliberate, buster-free confirmation — and they tell the client exactly which key decisions to change.

## Deep dive: revalidation, staleness, and conditional requests

Freshness is only half the cache contract. The other half is what
happens when an entry goes stale: revalidation with validators
(`ETag`/`If-None-Match`, `Last-Modified`/`If-Modified-Since`),
stale-serving directives, and error behaviour. Each is a distinct
test surface because each can resurrect content the origin has
already changed or withdrawn.

### Validators and the 304 path

- A cache holding a stale entry revalidates by sending the stored
  `ETag` in `If-None-Match`; a `304 Not Modified` refreshes the
  stored response's headers without a body. Probe whether the
  origin honours validators from *clients* on authenticated or
  personalized URLs: if a guessed or leaked `ETag` for another
  test account's resource yields `304` versus `200`, the validator
  is an existence/change oracle even when the body stays private.
- Check weak versus strong validators: a `W/`-prefixed weak `ETag`
  must not be used where byte identity matters (range requests).
  If the origin issues the same `ETag` for two different
  personalized variants (for example the same `ETag` for both test
  accounts' settings pages), a shared cache that keys correctly
  can still serve a `304`-refreshed wrong variant after
  revalidation — record the pair of responses as the evidence.
- Header merging on `304` is a poisoning-adjacent surface: headers
  in the `304` update the stored response. If an unkeyed input can
  influence a header the origin emits on the revalidation response
  (for example a reflected `Link` or `Location`), the stored entry
  is mutated without a fresh `200` ever being stored. Test by
  revalidating a bustered entry with the marker input present,
  then fetching bare and diffing headers, not only the body.

### Stale-serving directives

RFC 5861 defines `stale-while-revalidate` (serve stale while
refreshing in the background) and `stale-if-error` (serve stale
when the origin errors). Both are legitimate performance tools;
both extend the life of a poisoned or private entry beyond its
nominal TTL, so measure them rather than assuming `max-age` is
the whole story:

| Directive observed | What to measure | Reporting consequence |
|---|---|---|
| `stale-while-revalidate=N` | Whether a request after `max-age` returns the stale body immediately (and whether the *next* request is refreshed) | Poisoned-entry lifetime is `max-age + N` for at least the first requester in each window |
| `stale-if-error=N` | Behaviour when origin returns 5xx for a bustered URL with a stored entry (only where error induction is in scope) | An origin outage can extend exposure; state it as a bound, not a demonstrated outage |
| `must-revalidate` / `proxy-revalidate` | Whether stale is ever served without successful revalidation | Its presence caps several findings; its absence on sensitive content is a hardening note |
| `s-maxage` differing from `max-age` | Shared-cache lifetime versus browser lifetime, read separately | Deception exposure follows `s-maxage`; do not quote `max-age` as the shared-cache TTL |
| `private` / `no-store` on personalized responses | Whether the shared layer honours it (probe with two test accounts) | Honoured `no-store` refutes deception for that URL class — record the negative |

### Authorization, Set-Cookie, and Vary: * — the three hard rules

- RFC 9111 §3.5: a shared cache must not store a response to a
  request carrying `Authorization` unless the response explicitly
  permits it (`Cache-Control: public`, `s-maxage`, or
  `must-revalidate`). If a target emits `public` on an
  authenticated API response, that single header converts every
  deception variant into a plain store — test it directly with
  two accounts before trying path tricks.
- A response carrying `Set-Cookie` is storable by some caches and
  stripped-or-refused by others; behaviour is implementation
  defined in practice. If a personalized page sets a cookie *and*
  is stored, later visitors may receive both the body and the
  victim's cookie header — check the bare retrieval's headers for
  `Set-Cookie`, not only the body for account data.
- `Vary: *` means the stored response must never be reused
  without revalidation. Its presence on a response that still
  shows HIT behaviour is a cache-conformance finding worth
  reporting plainly, because every keying assumption downstream
  of it is void.

### Method and range behaviour

- **HEAD versus GET.** A `HEAD` response can update a stored
  `GET` entry's headers in some caches. Probe: store a bustered
  `GET`, send `HEAD` with an unkeyed marker header, then fetch
  `GET` bare and diff. Conversely, a `HEAD`-only stored entry
  must never satisfy a `GET` with an empty body presented as the
  page.
- **Range requests.** `Range: bytes=0-99` produces `206 Partial
  Content`; caches may store partial responses and later assemble
  or serve them for full requests. Test whether a ranged request
  against a decorated authenticated path stores a slice of private
  content retrievable without credentials, and whether a poisoned
  slice (marker in the ranged region) is served inside an
  otherwise clean full response. Record `Content-Range` and
  `Accept-Ranges` in the evidence; a `206` served to a request
  with no `Range` header is itself the anomaly to quote.
- **Unsafe methods.** A successful `POST`/`PUT`/`DELETE` to a URL
  should invalidate cached `GET` entries for that URL in a
  conforming cache (RFC 9111 §4.4). If a test account updates its
  profile via `POST` and the old profile page keeps serving from
  cache to the bare request, invalidation is broken — that is both
  a correctness bug and a deception amplifier, since it defeats
  the victim's own remediation of changing the exposed data.

### Variant negotiation as a key dimension

`Vary` on `Accept-Encoding`, `Accept-Language`, or `Accept`
creates one stored variant per value. Two failure shapes matter:
the origin varies content on a header the cache does not key
(classic poisoning, covered earlier), and the cache keys a header
the origin ignores, fragmenting the cache (performance only —
do not inflate it into a security finding). The subtle middle
case is *normalization*: the cache keys `Accept-Language: en-US`
and `en-us` as different variants while the origin treats them
identically, or the reverse. Probe case and whitespace variants
of a keyed header under one buster; whichever direction the
mismatch runs determines whether it is a poisoning primitive or
merely wasted storage, and the report must say which.

```python
def parse_cache_control(value: str) -> dict[str, str | None]:
    """Split a Cache-Control header into directive -> argument/None."""
    directives: dict[str, str | None] = {}
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        name, sep, arg = part.partition("=")
        directives[name.strip().lower()] = \
            arg.strip().strip('"') if sep else None
    return directives

def shared_ttl_seconds(cc: dict[str, str | None]) -> int | None:
    """Shared-cache freshness lifetime: s-maxage wins over max-age."""
    for key in ("s-maxage", "max-age"):
        if cc.get(key) is not None:
            return int(cc[key])  # type: ignore[arg-type]
    return None
```

Use the parser on every confirmation response and quote the
directives verbatim in the finding; TTL claims derived from
`Age` alone, without the directives that produced them, do not
survive a defender's first question.


## Tooling

> [!TIP]
> Capability first: cache work needs (1) precise control over raw request shape — headers, bodies on GET, unusual delimiters, no silent normalization; (2) reliable cache-status observation across repeats; (3) large-scale candidate-input sweeping with reflection detection; (4) clean, session-free retrieval for victim simulation. Any toolset that provides those four is sufficient; the named tools below are the ones this skill's commands assume.

### curl — the baseline instrument

curl is the primary probe tool because it sends exactly what it is told and shows exactly what came back. Core patterns:

```bash
# Baseline with full header visibility and timing; repeat to observe HIT behaviour
curl -sS -D - -o /dev/null "https://victim.example/assets/app.css"
curl -sS -D - -o /dev/null "https://victim.example/assets/app.css"

# Cache-busted probe: unique buster per probe set
curl -sS -D - "https://victim.example/?museprobe=$(date +%s%N)" -o /tmp/probe.html

# Watch Age and status evolve across five repeats
for i in 1 2 3 4 5; do
  curl -sS -o /dev/null -D - "https://victim.example/landing?museprobe=fixed-buster-01" \
    | grep -iE '^(age|x-cache|cf-cache-status|cache-control|vary):'
  sleep 2
done

# Unkeyed-header reflection probe (bustered)
curl -sS "https://victim.example/?museprobe=h1" \
  -H "X-Forwarded-Host: marker-8f3ka91.invalid" -o /tmp/r.html
grep -o "marker-8f3ka91[^\"' ]*" /tmp/r.html | head

# Fat GET probe: body parameters on a GET, bustered
curl -sS "https://victim.example/search?museprobe=fat1" \
  -X GET --data "q=marker-fat-get" \
  -H "Content-Type: application/x-www-form-urlencoded" -D -

# Deception check: victim-authenticated fetch of a decorated path
curl -sS "https://victim.example/account/settings;.css" \
  -H "Cookie: session=VICTIM_TEST_SESSION" -D - -o /tmp/victim.html

# Attacker retrieval: no cookies, same URL — the confirmation request
curl -sS "https://victim.example/account/settings;.css" -D - -o /tmp/attacker.html
grep -i "victim-test-account@example" /tmp/attacker.html && echo "DECEPTION CONFIRMED"
```

Notes on curl discipline for cache work:

- Use `--path-as-is` whenever the probe contains dot segments, duplicate slashes, or encoded characters that curl would otherwise normalize before sending — a normalized probe tests a request the attacker never sent:

```bash
curl -sS --path-as-is "https://victim.example/account/./settings%3f.css" -D -
```

- Send raw semicolons and encoded delimiters literally; do not let a shell or the tool re-encode them between probe design and delivery.
- `--http1.1` / `--http2` flags matter when comparing layers: record which protocol each observation used, because edge behaviour can differ per protocol even within this skill's (non-smuggling) scope.
- Save full responses (`-D headers.txt -o body.html`) for every confirmation; terminal scrollback is not evidence.

### Burp Suite and Param Miner

Burp Suite (with Repeater and Comparer) is the hand-verification bench: Repeater for iterating one variable at a time against a bustered URL, Comparer for diffing baseline versus probe responses to spot a single reflected marker in a large page.

**Param Miner** (PortSwigger's BApp extension, by James Kettle) automates the unkeyed-input sweep from the poisoning research: it issues large batches of candidate headers and parameters against a target URL with cache busters, and flags inputs that alter the response. Operating notes:

- Run it against a *bustered, low-value* URL first to learn its noise level on this target; its "cache poisoning" verdicts are candidates, not findings — every one is hand-confirmed through Phase 5 before reporting.
- Its header list is the practical catalogue of `X-Forwarded-*` and vendor variants; supplement it with target-specific candidates (headers seen in the application's own responses, headers the upstream stack is known to set).
- Configure its cache buster to match the engagement's marker convention so miner traffic is identifiable in logs.
- Param Miner also ships a "guess params" mode for discovering hidden parameters generally; the cache-relevant output is the intersection: parameter is reflected *and* the response is storable *and* the parameter is unkeyed.

### Supporting instruments

- **Vendor purge/validation tooling**: the CDN's own API or CLI for the in-scope property — used for the purge step and for confirming which PoP served a response. Access is arranged in the authorization phase, never improvised mid-test.
- **A second network vantage point** (different egress region) to check whether a poisoned entry exists at more than one PoP before making reach claims.
- **Plain log discipline**: a probe journal (timestamp, URL, buster, input varied, status headers, outcome) kept as the test runs. Cache findings are notoriously hard to reconstruct afterwards because the evidence expires with the TTL; the journal is what makes the report writable.

## Evidence & reporting

A cache finding report must let a defender reproduce the flaw and a reader judge its reach without trusting adjectives. Per finding, include:

| Element | What to record |
|---|---|
| Class | Deception, poisoning, or CPDoS-precondition — one finding, one class |
| Target URL(s) | Exact URL and cache key shape (including the buster used in discovery and the real key used in confirmation) |
| Layer | Which cache tier stored the entry (edge PoP identifier where exposed, shield, app cache) |
| Root cause | The specific disagreement: unkeyed input X used by origin; or origin resolves decorated path P while cache rule caches extension E |
| Request/response pairs | Full pairs for: discovery probe (bustered), confirmation (real key), victim-simulation retrieval (bare request) |
| Cache evidence | Status headers and `Age` progression showing store + HIT, with timestamps |
| TTL | Measured time the entry remained servable, and the directive it came from |
| Reach | PoP/region scope actually observed; victim preconditions (for deception: victim must visit the decorated URL while authenticated) |
| Impact evidence | Redacted excerpt proving account-specific content (deception) or the marker in its execution/navigation context (poisoning) |
| Purge record | How and when the test entry was purged, and the post-purge verification result |
| CWE mapping | See below — map honestly, note when the fit is approximate |

On CWE mapping, honesty matters more than tidiness:

- **CWE-525 (Use of Web Browser Cache Containing Sensitive Information)** maps to the browser-cache end of the deception family: sensitive responses left readable in a cache because the origin failed to prohibit storage. It is the closest standard mapping for "private response stored in a cache and later exposed", but it was written for browser caches; say so when applying it to shared-cache deception.
- **CWE-349 (Acceptance of Extraneous, Untrusted Data With Trusted Data)** is sometimes used for poisoning — the cache accepts and redistributes data shaped by untrusted input as if it were the trusted origin response. The fit is approximate; several taxonomies instead treat cache poisoning as a configuration/key-design weakness without a precise CWE. Report the mechanism in plain language first and the CWE second; never let a forced mapping replace the mechanism description.
- Do not map poisoning to XSS CWEs unless the demonstrated impact was actually script execution; map the *root cause* (key design) and describe the *impact* (stored script execution, redirect, defacement) separately.

Severity reasoning, stated plainly:

- **Deception** severity turns on the page exposed and the delivery realism: a settings page with email + phone behind a link the victim must click while logged in is typically high for confidentiality of that page's data, bounded per-victim. Session-bearing pages, API-key pages, and financial records raise it; a page with only a display name lowers it.
- **Poisoning** severity turns on the reflection context and the URL's traffic: script-URL poisoning of a home page is critical-shaped (stored XSS for every visitor, no interaction); a defacement-only reflection on a low-traffic page is moderate. Always state TTL and PoP scope — they are part of the severity, not footnotes.
- **CPDoS preconditions** are reported as availability *risk*, with the error-caching evidence, not as a demonstrated outage unless one was authorized and performed.

## Defence notes

Defence is organized by the same split as the attacks: stop private responses being stored (deception), stop responses depending on unkeyed inputs (poisoning), and govern the cache configuration as code (both).

### Never cache authenticated or personalized responses

- Origins must send `Cache-Control: private, no-store` on every authenticated or session-dependent response — belt and braces: `private` tells shared caches not to store it for others; `no-store` tells every cache not to store it at all. Relying on "the CDN knows this path is dynamic" is how deception happens.
- CDN rules must bypass cache when a session cookie is present, matched on the cookie *names the application actually uses*, reviewed whenever authentication changes. A bypass rule listing the wrong cookie name is a deception vulnerability with extra steps.
- Treat any stored response whose `Content-Type` contradicts its URL's expected type (HTML under `.css`) as a defensive signal: caches and CDN rules that can reject extension/content-type mismatches should; at minimum, alert on them in logs.
- Authenticated APIs behind gateways: response caching must be off by default and enabled per-endpoint only after confirming the response depends on nothing outside the key — including `Authorization`.

### Cache-key design

- **Key on everything the response depends on, or stop depending on it.** The durable fix for poisoning is usually at the origin: build absolute URLs from configured canonical host/scheme, never from `X-Forwarded-*` unless the deployment genuinely sits behind a trusted proxy that *overwrites* those headers — and then the cache must key on the result or the header must be stripped from external reachability.
- Honour `Vary` end-to-end (RFC 9111 requires caches to use it in stored-response selection). Audit CDN settings that override or ignore `Vary`; treat each override as a deliberate creation of unkeyed inputs and review it as such.
- Inventory key exclusions (ignored parameters, stripped headers) as security configuration. Every excluded parameter must be one the origin provably ignores. Analytics-parameter exclusions (`utm_*`) are safe only while no developer reflects those parameters — add a regression test, not a hope.
- Normalize once, at the outermost layer, and make every inner layer see the normalized form: delimiter handling (`;` path parameters), percent-decoding, dot-segment and case handling must be identical at cache and origin. Where a framework offers to reject decorated paths (unknown suffixes, path parameters on routes that do not accept them), enable rejection for authenticated routes.
- Include scheme and canonical host in keys wherever content differs by them; never let a redirect response generated for one host be keyed under another.

### CDN and proxy rule review

- Review cache rules as a set, looking for the compositions attackers use: "cache everything" + cookie-bypass exceptions + extension whitelists + query exclusions. Each rule is defensible alone; the finding lives in the combination, so the review must be combinatorial too.
- Cache error responses deliberately or not at all: decide per status code, per path class, whether errors are stored, and for how long. Default error caching is the CPDoS precondition.
- Keep a tested purge runbook: who can purge, how fast, and how a purge is verified. A poisoning incident without a purge path is an outage of trust for the full TTL.
- Log cache-key-relevant data: log the inputs the origin used (forwarded headers as received *and* as trusted), so an incident can be reconstructed after entries expire.
- Regression-test the cache after every rule or origin change with the bustered probe set from the last assessment: deception variants against one authenticated page, unkeyed-input probes against one cached page. Cache regressions are silent; only scheduled probes find them.

### Framework and application notes

- URL-generation helpers should have exactly one source of truth for host and scheme (deployment configuration). Any code path reading `Host`, `X-Forwarded-Host`, or `X-Forwarded-Proto` from the live request to build a stored-response URL is a poisoning candidate until proven keyed.
- JSONP and callback parameters on cacheable endpoints are guilty until proven innocent: key them, restrict the callback alphabet, or remove the feature.
- Personalization on public pages (geo banners, A/B variants) must either be keyed on its inputs or moved client-side; server-side personalization under a URL-only key is a poisoning/deception hybrid waiting for its first variant mismatch.

## Common mistakes

- **Probing without a cache buster.** The single worst error in this discipline: early "harmless" probes against real keys can poison real users before the tester knows the input is unkeyed. Buster first, always, and verify the buster is actually keyed on that path.
- **Confirming poisoning with the attacker's own request shape.** If retrieval required resending the special header, nothing was proven except reflection. The bare-request victim simulation is the finding; everything else is a lead.
- **Reading a MISS as "not cached, therefore safe".** Many stacks cache on the second request, at the shield only, or only under traffic. Phase 1's persistence (repeat until behaviour stabilizes) exists because first-request observations lie.
- **Trusting stripped headers.** No `X-Cache` header does not mean no cache; CDNs can hide status while still storing. Corroborate with `Age`, timing, and content stability.
- **Testing deception only with `.css`.** Suffix whitelists, delimiter handling, and normalization differ per stack; a one-variant test produces false negatives. Work the variant matrix.
- **Reading a real victim's stored data.** If a deception probe surfaces a non-test account's content, the test has already gone wrong. Stop, do not scroll, escalate, and let the incident process decide handling.
- **Leaving entries behind.** Unpurged markers deface the client's site for the TTL and can be mistaken for a real attack in the client's own monitoring. Purge and verify, every time, and journal it.
- **Claiming global reach from one PoP.** CDN caches are regional. Report the PoP observed; test a second vantage point before widening the claim.
- **Conflating poisoning with smuggling in the report.** If the proof needed connection reuse or a second request, it is a smuggling finding; double-reporting the same root cause under two skills inflates the report and confuses remediation owners.
- **Treating `Vary` as a fix by itself.** A correct `Vary` header that the CDN overrides changes nothing. Verify keying empirically after any fix.
- **Ignoring the shield tier.** Edge-only testing can miss shield-stored entries that later propagate outward; check headers for multi-tier signals and test through the full chain.
- **Fat-GET and error-caching probes on production home pages.** Variant and CPDoS-precondition checks belong on bustered, low-value URLs; the production home page is for the single deliberate confirmation, nothing else.

## Self-check

Before closing a cache engagement, the tester can answer yes to each of these:

- [ ] Authorization record explicitly covers storing harmless marker responses in shared caches, names the purge path, and lists out-of-scope hostnames sharing the cache configuration.
- [ ] Every cache layer in the chain was identified with evidence (headers, DNS, behaviour), and each observation is attributed to a layer.
- [ ] A key map exists for each tested URL class: keyed, unkeyed, and normalized inputs are recorded, not remembered.
- [ ] Every exploratory probe carried a verified cache buster; the only buster-free requests were deliberate, logged confirmations.
- [ ] Deception was confirmed (or refuted) with two tester accounts: victim-role storage, attacker-role retrieval, no real user's data read.
- [ ] Poisoning was confirmed with a bare victim-simulation request showing the marker in a HIT response — not by resending the attacker's input.
- [ ] Reflection contexts were classified (redirect, script URL, body, header) and severity follows the context actually demonstrated.
- [ ] TTL and PoP scope were measured and are stated in every finding; no global claims from single-region evidence.
- [ ] Smuggling-shaped results were classified by the single-request test and routed to the request smuggling skill, not double-reported.
- [ ] CPDoS work stopped at bustered precondition proof unless a live demonstration was explicitly authorized.
- [ ] Every test entry was purged and the purge verified, or is listed with its worst-case expiry.
- [ ] Defence recommendations address both sides of each seam: origin behaviour *and* cache configuration.
- [ ] Retest used fresh busters and fresh markers, and verified keying empirically rather than trusting a config change.

## Sources & references

- PortSwigger Web Security Academy — Web cache poisoning. Lab-backed methodology for unkeyed inputs, key behaviour, and victim-simulation confirmation. https://portswigger.net/web-security/cache-poisoning
- PortSwigger Web Security Academy — Web cache deception. Path-confusion deception methodology and lab exercises. https://portswigger.net/web-security/cache-deception
- James Kettle — "Practical Web Cache Poisoning: Redefining 'Unexploitable'" (PortSwigger research, 2018). The founding methodology for unkeyed-input poisoning and the Param Miner tooling. https://portswigger.net/research/practical-web-cache-poisoning
- Omer Gil — "Web Cache Deception Attack" (2017). The original disclosure of the deception class, including the PayPal case study. https://omergil.blogspot.com/2017/02/web-cache-deception-attack.html
- RFC 9111 — HTTP Caching (IETF, 2022). The governing specification: stored-response selection, `Vary`, freshness, `Age`, and heuristic caching. https://www.rfc-editor.org/rfc/rfc9111
- CWE-525 — Use of Web Browser Cache Containing Sensitive Information (MITRE). https://cwe.mitre.org/data/definitions/525.html
- CWE-349 — Acceptance of Extraneous, Untrusted Data With Trusted Data (MITRE). https://cwe.mitre.org/data/definitions/349.html
- Ho, et al. — "CPDoS: Cache Poisoned Denial of Service" (2019). The HHO/HMC/HMO error-caching attack taxonomy. https://cpdos.org/
- James Kettle — "Web Cache Entanglement: Novel Pathways to Poisoning" (PortSwigger research, 2020). Follow-up research extending unkeyed-input poisoning to further input families and target classes. https://portswigger.net/research/web-cache-entanglement
- PortSwigger — Param Miner (BApp extension). Automated unkeyed header/parameter discovery used in the poisoning workflow. https://portswigger.net/bappstore/81f5c86dcdb5451d99ee0c02ee59dfbc
- Black Hat USA 2018 / DEF CON 26 — "Practical Web Cache Poisoning" talk recording and slides (James Kettle). Conference presentation of the 2018 research. https://portswigger.net/research/practical-web-cache-poisoning

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-cache-deception - web cache poisoning / deception probes.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_cache_deception.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py cache-deception --help
```

Sinopsis: `usage: offensive_cache_deception [-h] [--path PATH] [--poison POISON] [--timeout TIMEOUT] [--evidence EVIDENCE] url`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py cache-deception 'https://target.tld/item?id=1'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py cache-deception --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--path PATH` | /account atau /admin/profile |
| `--poison POISON` | host yang lo kontrol, mis https://evil.invalid |
| `--timeout TIMEOUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
