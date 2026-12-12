---
name: session-cookie-security
description: Test session management and cookie security for fixation, weak flags, unsafe token storage, and broken lifecycle controls on authorized web applications.
---
# Session & Cookie Security

Hunt the session flaws that turn a valid login into someone else's session: fixation, leaky cookies, tokens stored where scripts can steal them, and sessions that never really die.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

A session is the application's memory of authentication. After a user
proves who they are, the application issues a session identifier or
token and then trusts whoever presents it. Every weakness in how
that identifier is created, transported, stored, rotated, and
destroyed is therefore an authentication weakness, even when the
login form itself is flawless.

This skill covers three linked surfaces:

- The session identifier itself: how predictable it is, whether it
  changes at privilege transitions, how long it lives, and whether
  the server truly invalidates it at logout or password change.
- The cookie that carries it: the flags and attributes that decide
  which sites, schemes, scripts, and subdomains can read, send, or
  overwrite it.
- Token storage in the browser: where access tokens, refresh tokens,
  and identifiers are kept by single-page applications, and what a
  single script-injection or third-party script compromise can take.

Typical impact, in ascending order:

| Weakness | Typical impact |
|---|---|
| Missing cookie flags | Token sent over plaintext, read by scripts, or sent cross-site |
| Predictable or short session IDs | Guessing or brute-forcing a live session |
| No rotation at login | Session fixation, pre-auth session carried into an account |
| Token in persistent script-readable storage | Theft via any script execution, surviving browser restarts |
| No server-side invalidation at logout | Stolen or shared session keeps working after "logout" |
| Overly broad Domain or Path scope | Subdomain compromise or sibling application steals the session |
| Weak remember-me tokens | Long-lived, low-visibility account takeover |

> **The principle:** A finding is proven when your own test session is fixed, replayed, retained, or exposed in a way the design says it should not be - never by taking over a real user's live session.

The testing stance throughout is proof-of-concept with accounts and browsers you control.



## When to use

Use this skill when any of the following are in scope:

- A web or mobile-web application logs users in and maintains state
  with cookies, bearer tokens, or both.
- A single-page application stores tokens in the browser and calls
  APIs with them.
- The application has privilege transitions beyond login: step-up
  authentication, role elevation, tenant switching, checkout,
  password change, or account recovery.
- Subdomains, sibling applications, or third-party integrations
  share a parent domain with the target.
- Remember-me, persistent login, refresh tokens, or "keep me signed
  in" features exist.
- A previous finding involved script execution, cross-site request
  forgery, or subdomain takeover, and its session impact needs to
  be characterized honestly.

Do not use this skill when:

- There is no authenticated state at all - confirm the session model
  first instead of inventing one.
- The only available session belongs to a real user. Request or
  create test accounts; a borrowed live session is not a fixture.
- Scope forbids a second browser profile, device, or network vantage
  point that a test needs. Record the untested case as untested
  rather than approximating it.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following:

- Target: hosts, subdomains, applications, API bases, and identity
  providers in scope, including which subdomains may be tested for
  cookie-scope issues.
- Scope: session features that may be tested - login, logout,
  rotation, remember-me, refresh, concurrent sessions, recovery -
  and any features explicitly excluded.
- Permission: the written authorization, its owner, its expiry, and
  the permitted testing window.
- Test identities: at least two accounts you control, at two
  privilege levels if the application has them, with credentials
  kept separate per browser profile.
- Test environment: browser profiles, devices, and network points
  used, including a clean profile with no extensions for storage
  and flag observations.
- Data limits: only your own test sessions are fixed, replayed,
  decoded, or stored. If a probe returns another user's session
  material, stop, do not use it, and report immediately.
- Stop conditions: account lockout, real user sessions appearing in
  results, rate limiting, or any effect on availability.

Rules that apply throughout:

- Authorized use only. No session is fixed, replayed across
  accounts, or retained past logout before the gate above is
  recorded and complete.
- Never attempt to guess or brute-force a real user's session
  identifier. Predictability is proven against your own issued
  identifiers and stated statistically.
- Fixation proofs use your own account as the victim in a second
  profile. The "attacker" and the "victim" are both you.
- Captured session material is evidence: store it labelled, redact
  it in reports, and destroy test copies at close.
- Respect agreed request rates. Session entropy and lifecycle
  questions need small, controlled samples, not volume.

## Workflow

1. Phase 1 - Map the session model.
   - Log in as a test account and record every cookie and token set
     before, during, and after authentication.
   - Identify which value actually authorizes requests by removing
     or altering one value at a time in your own session.
   - Note the model: server-side session with an opaque ID, signed
     token, encrypted token, or hybrid with a refresh token.

2. Phase 2 - Inventory cookies and attributes.
   - Record name, value shape, Domain, Path, Expires or Max-Age,
     Secure, HttpOnly, SameSite, and any name prefix for every
     cookie in the authenticated state.
   - Repeat for the pre-authentication state so changes at login
     are visible.
   - Record which cookies are set by which host, including identity
     providers and subdomains in scope.

3. Phase 3 - Establish baselines.
   - Capture a normal login, an authenticated request, a logout,
     and a post-logout request with the old session value.
   - Capture the unauthenticated response for a protected resource.
   - These baselines are the comparison point for fixation,
     rotation, and invalidation tests.

4. Phase 4 - Test issuance and entropy.
   - Collect a small sample of session IDs issued to your own
     accounts across repeated logins.
   - Inspect length, character set, structure, and any embedded
     data such as timestamps, user IDs, or counters.
   - Decode any encoded parts of your own tokens and record what
     claims or fields they expose.

5. Phase 5 - Test rotation and fixation.
   - Record the session ID before login, then after login, after
     privilege elevation, and after password change.
   - Attempt the fixation sequence in the Techniques section using
     two of your own profiles.
   - A session ID that survives a privilege transition unchanged is
     a finding candidate; confirm it still authorizes requests.

6. Phase 6 - Test cookie transport and scope.
   - Check whether the session cookie is ever sent over plain HTTP
     and whether the HTTP site redirects before or after sending.
   - Check which subdomains receive the cookie and which can set a
     cookie for the parent domain.
   - Check cross-site sending behaviour against the SameSite value
     actually observed, not the value a policy document claims.

7. Phase 7 - Test browser token storage.
   - Inspect local storage, session storage, IndexedDB, and cookies
     in the authenticated state and list every token-like value.
   - Determine what a script running in the page could read, and
     how long each stored value remains usable.
   - Test whether stored tokens survive browser restart, logout,
     and password change.

8. Phase 8 - Test lifecycle and termination.
   - Measure idle and absolute lifetime by replaying your own
     session after controlled waiting periods within the window.
   - Test logout invalidation, password-change invalidation, and
     behaviour of concurrent sessions on a second device profile.
   - Test remember-me and refresh-token rotation and reuse.

9. Phase 9 - Report and retest.
   - Write findings in Evidence -> Finding -> Path format, pairing
     each flawed behaviour with its baseline.
   - After a fix, retest the same transitions: rotation must occur,
     old values must fail, and flags must appear on every response
     that sets the cookie, not only the login response.

## Techniques

### Session fixation

Fixation means an attacker chooses a session ID, plants it in a
victim's browser, and the application keeps using that same ID
after the victim logs in - so the attacker, who already knows the
ID, shares the authenticated session.

| Variant | How the ID is planted | Condition that makes it work |
| URL session ID accepted | ID carried in a link the victim opens | Server accepts IDs from the URL and does not rotate at login |
| Cookie planted from a subdomain | A sibling host sets a cookie for the parent domain | Session cookie has a broad Domain and no protective prefix |
| Pre-auth ID retained | Attacker obtains an anonymous ID from the site itself | The same ID is upgraded in place at login |
| Login form carries the ID | Hidden field or parameter echoes the ID through login | Server trusts the submitted ID after authentication |
| Cross-application planting | A weaker app on the same domain sets the session cookie | Shared cookie name and domain, uneven hardening |

Bounded proof sequence, both roles played by your test profiles:

1. As the attacker profile, obtain or choose a session ID by the
   variant under test and record it.
2. Plant it in the victim profile by the same route a real victim
   would follow, changing nothing else.
3. As the victim profile, log in with a test account.
4. Record the session ID after login. If it equals the planted ID,
   replay that ID from the attacker profile.
5. If the attacker profile now reaches the victim account's
   authenticated pages, fixation is proven.

Signals and edge cases:

- Rotation at login defeats every variant; test rotation first,
  because a positive rotation result closes this whole family.
- Rotation that issues a new cookie but still accepts the old ID
  server-side is not a fix. Replay the old ID explicitly.
- Some frameworks rotate only on full login, not on step-up
  authentication or social-login return. Test each entry point.

### Cookie flags and attributes

Each attribute answers a different attack. Test them one by one;
a cookie can pass four checks and fail the fifth decisively.

| Attribute | Correct pattern | Flaw signal | What the flaw enables |
|---|---|---|---|
| Secure | Set on every session cookie | Absent, or set only on the login response | Cookie sent over HTTP, network capture |
| HttpOnly | Set on session cookies | Absent | Script access to the cookie value |
| SameSite | Lax or Strict for session cookies | Absent or None without need | Cross-site sending, request forgery exposure |
| Domain | Host-only (attribute omitted) | Set to the parent domain without need | Every subdomain receives the session |
| Path | Narrowest path that works | Set to the root for a scoped app | Sibling applications on the domain receive it |
| Expires / Max-Age | Matches the stated session policy | Far-future date on a session cookie | Session survives long past intended lifetime |
| Name prefix __Host- | Used for the main session cookie | Prefix present but rules violated | Browser rejects it - or a weaker cookie shadows it |
| Name prefix __Secure- | Used where Domain is needed | Prefix present without Secure | Prefix is decoration, not enforcement |

Testing notes:

- Record attributes from the actual Set-Cookie headers on login,
  on session refresh, and on any response that re-issues the
  cookie. Applications often set flags on one path only.
- A missing Secure flag only matters if some HTTP surface exists.
  Check the HTTP version of the host and any subdomain that
  receives the cookie before grading severity.
- SameSite=None requires Secure in modern browsers; a cookie that
  sets None without Secure is rejected, which can mask a design
  that intended cross-site sending.
- Check for duplicate cookies: the same name set with different
  Domain or Path values. Servers often read the first or last
  inconsistently, which is a shadowing risk.

### Cookie tossing and shadowing

A host that can set cookies for a parent domain can sometimes
overwrite or shadow the target's session cookie: a subdomain sets
the same name for the parent domain, a duplicate cookie with a
different scope confuses which value the server reads, a planted
unprefixed cookie is read instead of a prefixed one, or a cookie
with a longer Path is sent first. Plant only from subdomains in
scope, into your own victim profile, and record both the planted
header and what the target server actually accepted.

### Session ID quality

| Property | Strong pattern | Weak signal |
| Length | Long enough that guessing is infeasible | Short numeric or incremental IDs |
| Entropy source | Server-side random generator | Derived from time, user ID, or counters |
| Structure | Opaque, no embedded meaning | Decodes to a user ID, role, or timestamp |
| Uniqueness | Never reissued across logins | Same ID returns after logout and re-login |
| Binding | Optionally bound to client signals with graceful handling | Hard binding that breaks mobile users, or none where claimed |
| Acceptance | Server accepts only IDs it issued | Server accepts arbitrary well-formed IDs |

Entropy testing method:

- Gather IDs only from your own logins, in the sample size agreed
  in scope.
- Look for sequences, shared prefixes, timestamps, and check-digit
  patterns before reaching for statistical claims.
- Decode base64, hex, or other encodings; many "random-looking"
  IDs are encoded counters.
- State conclusions at the level proven: "IDs issued in one minute
  share a 6-character prefix consistent with a timestamp" is a
  finding; a full entropy estimate from a tiny sample is not.

### Token storage in the browser

Where a token lives decides which attacks can reach it.

| Storage location | Script can read it | Survives restart | Sent automatically | Main risk |
|---|---|---|---|---|
| Memory only (JS variable) | Yes, while page runs | No | No, code adds it | Lost on refresh, so apps add risky persistence |
| Session storage | Yes | No, per tab session | No | Script theft during the tab's life |
| Local storage | Yes | Yes | No | Script theft plus long persistence |
| Cookie with HttpOnly | No | Per its expiry | Yes | Cross-site request forgery, needs SameSite care |
| Cookie without HttpOnly | Yes | Per its expiry | Yes | Both theft and forgery exposure |
| IndexedDB | Yes | Yes | No | Same script exposure as local storage, less often audited |
| Mobile WebView storage | Depends on bridge | Often yes | Varies | Bridge APIs may expose tokens to native-layer flaws |

Tests to run:

- List every token-like value per storage area in the authenticated
  state, with its decoded lifetime and claims.
- Confirm whether a refresh token is stored anywhere script-
  readable. A short-lived access token in memory plus a refresh
  token in an HttpOnly cookie is a defensible pattern; a long-lived
  refresh token in local storage is not.
- Check whether third-party scripts loaded by the page share the
  origin's storage access. Tag managers and chat widgets inherit
  everything script-readable.
- Verify what happens to stored tokens at logout: cleared, left in
  place but revoked server-side, or left in place and still valid.
  Only the first two are acceptable, and the second needs the
  replay test to prove revocation.

### Refresh tokens and remember-me

Long-lived credentials deserve their own test pass because they
outlive the session they were issued alongside.

| Check | Strong pattern | Flaw signal |
| Rotation | Each use issues a new refresh token and retires the old | Same refresh token works repeatedly |
| Reuse detection | Presenting a retired token revokes the whole family | Retired token works, or works alongside the new one |
| Storage | HttpOnly cookie, scoped path for the refresh endpoint | Script-readable storage, broad path |
| Remember-me basis | Separate random token, stored hashed server-side | Derived from the password or user ID |
| Remember-me rotation | New token after each auto-login | One static token for months |
| Revocation | Password change and "sign out everywhere" kill all tokens | Old remember-me token survives a password change |
| Scope | Refresh yields the same or lesser privilege | Refresh silently restores elevated privilege |

Bounded proof: use a retired refresh or remember-me token from
your own account after rotation or password change. Acceptance of
the retired value, proven by one authenticated response, is the
complete finding - no further use of it is needed.

### Lifecycle: timeout, logout, and concurrency

| Control | Test | Flaw signal |
| Idle timeout | Wait the stated idle period, replay the session | Session still valid well past the stated period |
| Absolute timeout | Keep a session active past the stated maximum | No forced re-authentication at the cap |
| Logout invalidation | Replay the exact pre-logout value after logout | Authenticated response with the "logged out" value |
| Password change | Replay sessions from other profiles after a change | Other sessions survive unchanged |
| Password reset | Replay a pre-reset session after completing a reset | Reset secures the password but not the live sessions |
| Account disable | Replay a session after an admin disables the test account | Disabled account's session keeps working |
| Concurrent sessions | Log in on two profiles, act on one | No visibility or control, where policy claims one |
| Elevation rotation | Step up to a privileged action | Same session ID before and after elevation |

Notes:

- Measure timeouts against the application's stated policy where
  one exists. Where none exists, report the observed lifetime as
  a fact and grade against the sensitivity of the application.
- Token-based systems need the same tests. A self-contained token
  that cannot be revoked will fail logout and password-change
  tests by design; that design fact belongs in the finding.
- Check server-side and client-side logout separately. Clearing
  local storage while the token stays valid server-side is a
  cosmetic logout.




## Tooling

> [!TIP]
> Use ordinary, realistic tooling; no specialized local setup is assumed.

- Browser: two or more separate profiles or containers - attacker,
  victim, and clean observer - with developer tools for cookie,
  storage, and network inspection.
- Burp Suite via Burp MCP: intercept login, refresh, and logout
  exchanges; replay recorded session values in Repeater to test
  rotation, fixation, and invalidation precisely.
- Terminal: `curl` with cookie jars per profile to script login
  sequences, diff Set-Cookie headers across transitions, and
  replay retired values in a controlled way.
- Token decoder: any local tool or browser console decoding of
  your own token's header and payload; never paste live session
  material into third-party online decoders.
- Notes register: one row per issued session value - account,
  transition, value fingerprint (a short hash, not the raw value),
  issued time, and the test result for that value.

Tooling rules:

- Fingerprint session values in notes rather than storing raw
  values longer than the test needs.

## Cookie attribute failure matrix in depth

The table in Techniques is the checklist. This section is what
each failure actually does in a real browser, and the exact
condition that turns a hardening note into an exploitable flaw.

### Secure

- `Secure` restricts sending to HTTPS. Without it, the cookie is
  sent to the same host over `http://` whenever anything causes an
  HTTP request to that host: a typed bare domain, an old bookmark,
  an HTTP subresource on a subdomain page, or an attacker-influenced
  link opened on a hostile network.
- HSTS changes the grade, not the test. With `Strict-Transport-
  Security: max-age=63072000; includeSubDomains; preload` served
  on HTTPS and the host preloaded, modern browsers upgrade before
  sending. Without preload, the first visit and any non-preloaded
  subdomain remain a window, and HSTS is not sent over HTTP at all.
- Test both directions: request `http://app.example.test/` and
  record whether the cookie left the browser (network log, or a
  listener you control), and whether the HTTP response redirects
  to HTTPS before or after any `Set-Cookie` is issued. A session
  cookie set on an HTTP response is already exposed on the wire.
- A `Secure` cookie can still be *set* (overwritten) from an
  insecure origin in some legacy paths historically; the modern
  defence is `__Host-`/`__Secure-` plus HSTS, not `Secure` alone.

### HttpOnly

- `HttpOnly` removes the cookie from `document.cookie` and from
  JavaScript cookie APIs. It does not stop a script running in the
  origin from *using* the session: injected script can issue
  same-origin `fetch()` calls with credentials and read the
  responses, even though it cannot read the raw value.
- State the finding precisely: missing `HttpOnly` enables
  *exfiltration and off-device replay* of the value; present
  `HttpOnly` only limits theft to in-page riding. Never report
  `HttpOnly` as "prevents XSS impact".
- Check the value is not mirrored elsewhere script-readable: a
  common failure is an `HttpOnly` session cookie plus a
  `/api/me` response, a meta tag, or a non-`HttpOnly` companion
  cookie that echoes the same or an equivalent token.

### SameSite: Lax, Strict, None, and the POST window

| Value | Sent on top-level GET cross-site | Sent on cross-site POST | Sent on subresource / fetch cross-site | Notes |
|---|---|---|---|---|
| `Strict` | No | No | No | Breaks inbound links into authenticated state; users arrive logged-out-looking until a same-site navigation |
| `Lax` (browser default when attribute absent in Chromium) | Yes | No, with the Lax+POST exception below | No | Default is not a policy: Firefox and Safari treat an absent attribute differently and may not apply Lax by default |
| `None; Secure` | Yes | Yes | Yes | Required for genuine cross-site embedding; removes SameSite CSRF protection entirely |
| Attribute absent, server assumes Lax | Browser-dependent | Browser-dependent | Browser-dependent | Finding: protection depends on client, not on the application |

- **Lax+POST window (Lax-Allow-Unsafe):** Chromium sends a cookie
  with `SameSite=Lax` (or defaulted Lax) on a cross-site top-level
  `POST` if the cookie was set within the previous two minutes.
  A login CSRF or a state-changing POST performed immediately
  after the victim's session cookie was (re)issued can therefore
  ride through the window. Test it directly: re-issue the cookie,
  then within 120 seconds submit a cross-site POST form from a
  page you control and record whether the cookie arrived and the
  action executed. Repeat after three minutes; it should not.
- The two-minute window is a Chromium compatibility behaviour, not
  part of RFC 6265bis as a guarantee, and it does not apply to an
  explicit `SameSite=Strict`. Record browser and version with the
  result; do not generalise one browser's window to all clients.
- `SameSite` is scoped to the *site* (registrable domain plus
  scheme in modern "schemeful site" models), not the origin.
  `evil.example.test` and `app.example.test` are same-site. A
  subdomain attacker is therefore not stopped by `SameSite` at
  all — see cookie tossing below.
- Cookies with the same name but different `Path` or `Domain` can
  carry different `SameSite` values; the browser applies the
  attribute of the specific cookie instance it sends.

### Domain scoping and subdomain trust

- Omitting `Domain` makes a host-only cookie: only the exact host
  that set it receives it, and no subdomain can set or overwrite
  it for that host.
- `Domain=example.test` sends the cookie to `example.test` and
  every subdomain, and — critically — lets *any* subdomain set a
  cookie with that `Domain`. Subdomain trust is therefore
  bidirectional: read access for every subdomain, write access
  from every subdomain.
- Grade by the weakest subdomain, not the strongest: user-content
  hosts, legacy marketing sites, third-party SaaS pointed at a
  subdomain by CNAME, and dangling-CNAME takeovers all inherit the
  ability to read or plant the parent-scoped session cookie.
- A leading dot (`Domain=.example.test`) is ignored under
  RFC 6265; its presence signals old configuration, not a
  different scope.
- Public-suffix guard: browsers reject `Domain` values that are
  public suffixes (for example `Domain=co.uk`). Test an attempted
  overly broad value only against your own lab domain; rejection
  is the expected, correct result.

### Path scoping quirks

- `Path` is a prefix match on the request path, not a directory
  boundary in the filesystem sense, and it is a weak boundary:
  pages on the same origin can navigate or frame across paths, and
  script on an allowed path can request a restricted path.
- Directory-match rule: a cookie with `Path=/app` is sent to
  `/app`, `/app/`, and `/app/login`, but not to `/application`
  unless the stored path ends in `/` rules are satisfied — in
  practice the last character and the next character in the
  request path decide the match. Test the sibling-prefix case
  (`/app` vs `/apple` on your lab app) rather than assuming.
- The longest `Path` is sent first in the `Cookie` header.
  Attackers who can set a same-name cookie with a longer path can
  influence which value a naively parsing server reads first —
  that ordering is the mechanism behind several tossing proofs.
- `Path` never separates applications that share an origin for
  script access: `document.cookie` visibility also follows path,
  but same-origin script can open or request the other path.

## Cookie name prefixes: rules and bypass conditions

Prefixes are enforced by the browser at *set* time. A cookie whose
name or attributes violate the prefix rules is rejected outright.

| Prefix | Required conditions for the browser to accept the cookie |
|---|---|
| `__Secure-` | `Secure` must be set; the cookie must be set from a secure (HTTPS) origin |
| `__Host-` | `Secure` must be set; set from HTTPS; `Domain` must be absent (host-only); `Path` must be exactly `/` |

What prefixes actually buy, and what they do not:

- `__Host-session` cannot be set by a subdomain at all, because a
  subdomain-set cookie needs `Domain` to reach the parent, and
  `Domain` disqualifies the prefix. That closes the classic
  subdomain tossing route for that cookie name.
- Bypass condition 1 — *different name, server reads both*: if the
  server also accepts an unprefixed alias (`session` alongside
  `__Host-session`) for legacy or API clients, the protection is
  void. Test by sending only the unprefixed name with a valid
  value from your own account.
- Bypass condition 2 — *duplicate-name parsing*: if an attacker
  plants a second cookie with the exact prefixed name from the
  same host through an application flaw on that host (for example
  a response-splitting or a cookie-setting endpoint on the host
  itself), the prefix does not choose between them; the server's
  duplicate handling does. Prefixes stop *subdomain* writers, not
  same-host writers.
- Bypass condition 3 — *prefix present, enforcement absent*: a
  cookie named `__Host-` set over HTTP, without `Secure`, or with
  `Domain` present is rejected by conforming browsers, so its
  presence in a capture from a non-conforming client or a proxy
  log does not prove browser enforcement happened. Verify in a
  real browser's cookie store, not only in the header.
- Prefixes are case-sensitive in the name as specified
  (`__Host-` and `__Secure-` exactly). A look-alike such as
  `__host-` receives no special enforcement.
- Migration trap: renaming a cookie to a prefixed name while an
  old unprefixed cookie with the same base name still exists in
  users' browsers leaves both being sent. Servers that read the
  first match can keep honouring the old, tossable cookie.

## Cookie tossing and fixation via subdomain control

Cookie tossing is the write-side attack: a party who controls any
host under a parent domain sets a cookie scoped to that parent,
and the victim's browser then presents the planted value to the
target application. It needs no script execution on the target.

Preconditions, all of which must be recorded for the finding:

1. The attacker position controls a subdomain: a delegated
   subdomain, user-content hosting, a compromised or forgotten
   host, or a dangling CNAME claimed at a third-party service.
2. The target session cookie is scoped `Domain=<parent>`, or the
   server accepts a cookie value regardless of which host set it
   (the normal case — servers cannot see which host set a cookie).
3. The session cookie lacks the `__Host-` prefix, which would have
   made a parent-scoped plant impossible for that name.

Bounded lab proof (all hosts and accounts are yours):

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Set-Cookie: session=ATTACKER_KNOWN_VALUE; Domain=example.test; Path=/
```

1. In the victim profile, visit the subdomain page that sets the
   cookie above, then visit the target application and log in.
2. If the application does not rotate at login, the victim's
   authenticated session is now bound to a value the attacker
   profile already knows. Replay it there, as in the fixation
   sequence in Techniques.
3. If the application does rotate, test the second tossing effect:
   *shadowing*. Plant a duplicate `session` cookie with a longer
   `Path` (for example `Path=/account`) from the subdomain and
   record, in the raw `Cookie` header the server receives, which
   value appears first and which value the application honours on
   `/account/settings`.

Related write-side variants to test on the same setup:

- **Cookie jar overflow / eviction:** browsers cap cookies per
  domain (commonly around 180 per registrable domain in Chromium,
  with a global cap in the thousands; exact numbers are browser
  and version specific). Flooding a parent domain with junk
  cookies from a subdomain can evict the victim's session cookie,
  forcing a fresh login — a denial of service and, combined with
  fixation, a way to clear a rotated value so a planted one is
  used. Test only in a lab profile: the flood destroys the
  profile's other cookies for that domain.
- **Session fixation by URL plus tossing:** where the application
  accepts a session ID from a query parameter and then sets it as
  a cookie, a subdomain page can redirect the victim to that URL
  with an attacker-chosen ID, combining both planting routes.
- **Fixation through a sibling application:** two applications on
  different subdomains sharing a session-cookie name and a shared
  server-side store (a common single-sign-on shortcut). Fix the
  ID in the weaker application, then use it in the stronger one;
  uneven rotation between the two is the finding.

Defence that actually closes tossing: host-only `__Host-`
session cookies, rotation at every privilege transition, and a
server that accepts only session IDs it issued and recorded.

## Session token entropy assessment

### Length and charset mathematics

Entropy is a property of the generation process; length and
charset only give an upper bound. Compute that bound explicitly
and report it as a bound, never as measured entropy:

```text
bits = length × log2(charset_size)

32 hex characters:        32 × log2(16)  = 128 bits (upper bound)
22 base64url characters:  22 × log2(64)  = 132 bits (upper bound)
16 decimal digits:        16 × log2(10)  ≈  53 bits (upper bound)
6-digit numeric code:      6 × log2(10)  ≈  20 bits (upper bound)
```

- If the value is a UUID, identify the variant before doing maths:
  a version 4 UUID carries 122 random bits; a version 1 UUID is
  built from a timestamp, a clock sequence, and a node identifier
  and is largely predictable from the time of issuance. Decode the
  version and variant nibbles of your own tokens.
- If the value decodes (base64, base64url, hex) to a shorter byte
  string, do the maths on the decoded bytes, not on the encoded
  character count.
- Structured tokens defeat the bound: a 32-character value made of
  a 10-character timestamp, a 6-character user ID, and a
  16-character random part has at most the entropy of the random
  part, and less if the other parts are known to the attacker.
- Online guessing feasibility depends on rate limiting and lockout
  as much as on bits: state the bound, the server's observed
  throttling on your own account, and the validity window together.
  A 53-bit space is not practically guessable online against a
  throttling server, and is a serious flaw in an offline-verifiable
  token (for example a signed token whose secret can be attacked).

### Structure analysis procedure

1. Collect 20–50 IDs from your own repeated logins, in order, with
   issuance timestamps recorded to the second.
2. Align the values and diff character positions: constant
   positions are structural, monotonically changing positions are
   counters or timestamps, varying positions are candidates for
   randomness.
3. Decode every plausible encoding of a single value and of the
   differing segments alone.
4. Correlate the changing segment with issuance time: if a segment
   equals or tracks Unix time in seconds or milliseconds, in any
   encoding, the token leaks issuance time and its search space
   collapses to the plausible time window.
5. Check for your own account identifiers inside the token: user
   ID, email hash, tenant ID, role. Embedded identity data is an
   information-disclosure finding even when the token is unforgeable.

### Burp Sequencer workflow

Sequencer gives a statistical view of randomness quality; it does
not prove a generator is secure, and a good Sequencer result does
not rescue a token whose structure you have already decoded.

1. Log in repeatedly through Burp Proxy so each login response
   containing a fresh `Set-Cookie` is in Proxy history.
2. Select one login response, right-click, and choose
   **Send to Sequencer**. On the Sequencer **Live capture** tab,
   select the session cookie value as the token location (highlight
   the value inside the `Set-Cookie` header).
3. Set the request count to a sample your scope allows — start
   with 1,000 for a first look; character-level tests become more
   meaningful at 10,000 and above, which needs explicit agreement
   because it means 10,000 login requests against the target.
4. Run the capture, then read the **Analysis Options** results in
   this order: overall randomness summary, character-level
   analysis (which positions fail), then bit-level analysis for
   positions that passed character tests.
5. Cross-check any weak position against your structure analysis:
   a position Sequencer flags as biased that you have identified
   as a timestamp digit confirms the structure finding; a clean
   Sequencer result over a decoded counter means the sample or the
   token location was wrong, not that the counter is random.
6. Save the Sequencer summary and the sample size with the
   finding. Report "no significant deviation found in N tokens"
   rather than "the token is random".

Manual equivalent without Burp: the Python collector in the
inspection-workflows section gathers the same ordered sample into
a file you can diff and count locally.

## Session lifecycle flaws in depth

### No rotation on privilege change

Rotation is required at every transition where the trust level of
the session changes, not only at password login:

- Anonymous → authenticated (login, including social login return).
- Authenticated → elevated (step-up / sudo mode, admin role
  activation, entering a payments or security-settings flow).
- Before → after password change, email change, and MFA enrolment
  or removal.
- Tenant, organisation, or workspace switch in multi-tenant apps.
- Account recovery completion: a recovered account must not keep
  sessions that existed before the recovery, including the
  session that performed the recovery if it was unauthenticated.

For each transition record three values: the ID before, the ID
after, and the result of replaying the *before* value after the
transition. A new ID issued while the old ID still authorises
requests is a rotation failure, not a rotation success.

### Concurrent session handling

- Inventory: log in from three profiles and find the session
  management surface, if any. If the application shows active
  sessions, compare its list with reality — sessions it cannot see
  (remember-me, API, mobile) are sessions the user cannot revoke.
- Policy mismatch: if policy claims one session, test whether a
  second login kills the first, warns, or silently coexists.
  Silent coexistence is not automatically a flaw; claiming a
  limit that is not enforced is.
- Revocation granularity: test "sign out everywhere", single-
  session revoke, and admin-forced sign-out separately; they are
  often three different code paths with three different results.
- Race on logout: start a long-running authenticated request,
  log out in a second profile, and record whether the in-flight
  request and any request started immediately after logout still
  succeed. Server-side invalidation timing is the observation.

### Logout invalidation failures

Distinguish four different things applications call "logout":

| Behaviour | What actually happened | Replay result |
|---|---|---|
| Cookie deleted in browser only | Server session untouched | Old value still authorises — flaw |
| Session flagged logged-out but record kept and re-activatable | Soft delete | Old value may authorise again after a password login elsewhere — test it |
| Server record destroyed | True invalidation | Old value returns the unauthenticated response — correct |
| Token added to a denylist until expiry | Revocation list | Old value fails while denylisted; check the denylist is consulted on every service, including APIs and websockets |

Also test the logout endpoint itself: is logout a `GET` (and
therefore CSRF-able and prefetchable, forcing victim logouts), does
it require the session it is ending, and does it clear companion
cookies (`Domain`-scoped copies, refresh and remember-me cookies)
or only the host-only session cookie on the current path? A logout
that clears `Path=/` but leaves a `Path=/account` duplicate alive
has not ended the session the server honours there.

### Remember-me token weaknesses

Beyond the rotation table in Techniques, test these constructions:

- **Derived tokens:** log in with remember-me on two accounts whose
  passwords you know differ, and on one account before and after a
  password change. A remember-me value that is a hash of the
  username, password, or user ID is recomputable by anyone who
  learns those inputs; the password-change test exposes it because
  a derived value must change (or must stop working) when the
  password does — if the same value survives, it is not derived
  from the password and needs its own revocation test.
- **Series and token model:** the safer pattern stores a series
  identifier plus a random token, hashes the token at rest, and
  rotates the token on each use within the same series. Presenting
  a previously rotated token for a live series is treated as theft
  and invalidates the whole series. Test exactly that: replay the
  previous remember-me value after one successful auto-login and
  record whether the series survives.
- **Scope creep:** after an auto-login via remember-me, attempt a
  sensitive action (password change, payout details). A remembered
  session that silently carries full privilege, with no step-up,
  is a finding graded by the action it reaches.
- **Lifetime honesty:** decode or observe the cookie `Max-Age` and
  compare it with the stated policy; a "remember me for 30 days"
  checkbox issuing a 1-year cookie is a factual mismatch to report.

## JWT in a cookie, briefly

When the session cookie carries a JWT, test both layers: the
cookie attributes and lifecycle in this skill, and the token's
signature, algorithm, claims, and revocation model in the JWT
skill. A `__Host-`, `HttpOnly` cookie does not fix a weak JWT,
and a strong JWT does not fix a tossable cookie.

## Cookie parsing differentials and cookie smuggling

Browsers, proxies, frameworks, and servers do not parse cookies
identically. Where two components in the request path disagree,
the value one component *checked* may not be the value another
component *used* — the session version of request smuggling.

### Duplicate cookies

RFC 6265 allows a request to carry duplicate cookie names (the
browser builds them from different `Domain`/`Path` scopes), and
servers differ in resolution:

| Stack behaviour to determine by test | Typical resolution |
|---|---|
| Servlet containers (`request.getCookies()`) | Array in header order; application code picks, often the first |
| PHP `$_COOKIE` | Last occurrence wins for a given name |
| Django `request.COOKIES` | Last occurrence wins |
| Express `cookie-parser` | First occurrence wins |
| Go `Request.Cookie(name)` | First occurrence wins |
| Nginx / proxy variables (`$cookie_session`) | First occurrence, per variable extraction |

Determine the behaviour of *this* target empirically: send your
own session in duplicate with one valid and one invalid value, in
both orders, and record which order authorises:

```bash
curl -s -o /dev/null -w '%{http_code}\n' \
  -H 'Cookie: session=INVALID_VALUE; session=VALID_OWN_VALUE' \
  https://app.example.test/account

curl -s -o /dev/null -w '%{http_code}\n' \
  -H 'Cookie: session=VALID_OWN_VALUE; session=INVALID_VALUE' \
  https://app.example.test/account
```

A 200 in only the second request means first-wins parsing; a 200
in only the first means last-wins. Record the result — tossing
and shadowing severity depends on it, and a WAF or proxy that
inspects a different occurrence than the application uses is a
check/use mismatch worth reporting on its own.

### Separator, quoting, and whitespace differentials

- RFC 6265 separates pairs with `; ` and uses `=` for name/value;
  real parsers differ on a bare `;`, on whitespace before the name,
  on quoted values (`session="abc"` — some parsers keep the quotes
  as part of the value, some strip them), and on values containing
  `=` (base64 padding) with and without quoting.
- Test your own token in quoted and unquoted form. If the quoted
  form authorises, the server is stripping quotes; if a proxy or
  WAF in front does not, an encoded variant can pass inspection
  and still be honoured by the backend.
- Cookie names are case-sensitive. `Session`, `SESSION`, and
  `session` are three different cookies to the browser and to most
  servers; a security control matching case-insensitively while
  the application matches case-sensitively (or the reverse) is a
  differential.
- Legacy `Cookie: $Version` and `$Path`/`$Domain` attributes from
  RFC 2965 are ignored by modern browsers but still appear in some
  server parsers. Do not build a finding on them without an
  observed authorised response.

### Smuggling a cookie past a front layer

The concrete pattern to test, with your own values only:

1. Put the session cookie where the front layer does not look but
   the backend assembles: for example a second `Cookie` header
   line. Some proxies merge multiple `Cookie` headers, some pass
   only the first, and some backends (notably those built on
   header maps that join values with `; `) see the union.
2. Send a request with two `Cookie` headers — one benign, one
   carrying your valid session — through the proxy, then directly
   to the backend if a lab instance is reachable, and compare.
3. A difference between the proxied and direct result, or a
   session honoured through the proxy that the proxy's own logs
   show under the other value, is the differential finding.

```bash
curl -s -o /dev/null -w '%{http_code}\n' \
  -H 'Cookie: theme=light' \
  -H 'Cookie: session=VALID_OWN_VALUE' \
  https://app.example.test/account
```

## Cache-related session leakage

Shared caches store responses, not intentions. Session leakage
through caching appears in three shapes:

- **Authenticated response cached and served to others:** a page
  rendered for your logged-in account is stored by a shared cache
  (CDN or corporate proxy) and later served to an unauthenticated
  request for the same URL. Test: request a personalised page
  while authenticated, note cache headers and any cache-status
  header, then request the same URL in a clean profile with no
  cookies and compare the body for your account data.
- **Set-Cookie cached:** a login or personalisation response
  carrying `Set-Cookie` is cached, and the next visitor receives
  your session cookie from the cache. This is the severe variant;
  prove it only between two of your own profiles, and stop at the
  first cross-profile cookie receipt.
- **Cache deception:** tricking the cache into storing an
  authenticated response under a static-looking URL (for example
  appending `/style.css` or an encoded path suffix to an account
  page), then retrieving it unauthenticated. The session relevance
  is the personalised body and any tokens it contains.

Headers that decide the risk, and what to record:

```http
Cache-Control: private, no-store
Vary: Cookie
```

- Session-bearing and personalised responses should carry
  `Cache-Control: private` at minimum, and `no-store` for
  sensitive pages. `public` or a long `s-maxage` on such a response
  is the flaw signal.
- `Vary: Cookie` is rarely workable (it fragments the cache per
  cookie value) and its absence is not by itself a finding; the
  finding is a *stored* personalised response served across
  sessions, proven by the two-profile test.
- Check the cookie side too: a session cookie set without thought
  on cacheable static responses can pin a shared cache entry to
  one user's session in caches that key on `Set-Cookie` presence.

## CSRF tokens assessed from the session side

This skill does not replace a CSRF review; it checks how the CSRF
defence interacts with the session it protects.

| Pattern | Session-side checks |
|---|---|
| Synchronizer token (server stores a per-session token, forms embed it) | Token changes when the session rotates at login; a token from session A is rejected in session B; the token is not the session ID itself or a hash of it that leaks the ID |
| Double-submit cookie | The CSRF cookie itself needs the same attribute review: if it is script-readable by design, any script execution defeats it — state that dependency; check it is not accepted from a request parameter alone, which removes the cookie-read requirement entirely |
| Double-submit with signed/HMAC value bound to the session | Verify binding by moving the CSRF cookie and header pair from session A into session B: a correctly bound pair fails in B |
| SameSite as the only CSRF defence | Test the Lax+POST two-minute window above, the same-site subdomain case (SameSite gives no protection there), and non-browser clients that do not enforce SameSite |
| Custom-header requirement (for example `X-Requested-With` on an API) | Confirm the header is required on every state-changing route, including routes added for mobile clients, and that no simple-request fallback (form-encoded POST without the header) is accepted |

Cross-checks that belong in every session report:

- Login CSRF: the pre-authentication session plus an absent or
  unbound login CSRF token lets an attacker log the victim in as
  the attacker's account, after which the victim's later input
  lands in the wrong account. Test with two of your own accounts.
- Token/session coupling after rotation: if the session rotates
  but the CSRF token does not, or the old CSRF token keeps working
  with the new session, record which of the pair the server treats
  as authoritative.
- Where the CSRF token is delivered (HTML form, meta tag, cookie,
  API response) decides its script exposure; a token printed into
  every page for a session is readable by any injected script,
  which is expected for synchronizer tokens and must not be
  confused with session theft.

## Mobile and WebView session handling

Mobile surfaces reuse the same session model with weaker storage
and transport defaults. Test the deltas, not the whole skill again:

- **WebView cookie stores:** in Android WebView, cookies set by the
  web layer persist in `CookieManager` storage, `HttpOnly` is
  honoured for JavaScript access, and third-party cookie acceptance
  is off by default for WebViews — record the actual settings the
  app enables (`setAcceptCookie`, `setAcceptThirdPartyCookies`)
  when the app or its configuration is in scope, and whether the
  session cookie survives app restart, logout, and app-data clear
  as expected. On iOS, contrast `WKWebsiteDataStore` (persistent)
  with a non-persistent data store (ephemeral): a session that
  survives in a persistent store after an in-app logout is the
  mobile form of a logout-invalidation failure.
- **Cookie synchronisation gaps:** hybrid apps often keep one
  session in the native HTTP stack and another in the WebView,
  copying tokens between them at startup. Test login in the native
  flow and observe the WebView state, and the reverse; a stale
  copy re-applied after logout resurrects the session.
- **Custom schemes and deep links:** a login or recovery flow that
  returns through a custom URL scheme or an unverified app link can
  deliver the session or a one-time code to any app that registered
  the scheme. Test with a second test app or a browser page that
  triggers the scheme, using only your own accounts.
- **Token storage on device:** access and refresh tokens in
  Android `SharedPreferences` or plain iOS `UserDefaults` are
  readable on a rooted or jailbroken test device and in unencrypted
  backups; the hardened pattern is Android Keystore-backed
  encrypted storage and iOS Keychain with an appropriate
  accessibility class. Report the storage location observed, not a
  presumed one.
- **Certificate handling in WebViews:** an embedded WebView that
  ignores TLS errors (`onReceivedSslError` proceeding anyway) makes
  every `Secure`-cookie guarantee void on hostile networks. This
  is an observation about the app build in scope, recorded with
  the exact handler behaviour found.
- **Session binding expectations:** IP binding breaks mobile users
  legitimately (carrier NAT, Wi-Fi/cellular handover). If an app
  claims device binding, test the handover case before grading the
  absence of binding as a flaw.

## Inspection workflows

### curl cookie jars, per profile

One jar per profile keeps attacker, victim, and observer state
from contaminating each other. The flags below are the real
workflow used throughout this skill:

```bash
# Log in as the victim test account, saving cookies and headers.
curl -s -c /tmp/victim.jar -b /tmp/victim.jar \
  -D /tmp/victim-login.headers \
  -o /tmp/victim-login.html \
  --data-urlencode 'username=victim@test.local' \
  --data-urlencode 'password=VictimPass!2026' \
  http://127.0.0.1:8000/login

# Show every Set-Cookie issued at login, attributes intact.
grep -i '^set-cookie:' /tmp/victim-login.headers

# Show what the jar stored: domain, path, expiry, secure flag, value.
cat /tmp/victim.jar

# Authenticated request using the stored session.
curl -s -b /tmp/victim.jar http://127.0.0.1:8000/account

# Replay a specific retired value, ignoring the jar entirely.
curl -s -o /dev/null -w '%{http_code}\n' \
  -H 'Cookie: session=RETIRED_OWN_VALUE' \
  http://127.0.0.1:8000/account

# Diff Set-Cookie headers across the login transition.
curl -s -c /tmp/anon.jar -b /tmp/anon.jar -D - -o /dev/null \
  http://127.0.0.1:8000/ | grep -i '^set-cookie:'
```

Notes on the jar format: the Netscape cookie file written by `-c`
has one cookie per line with tab-separated fields — domain,
tail-match flag, path, secure flag, expiry as a Unix timestamp,
name, value. `HttpOnly` cookies are written with an `#HttpOnly_`
prefix on the domain field; a cookie you expected to be
`HttpOnly` that appears without that prefix was not set with the
attribute. Session cookies (no expiry) are written with expiry
`0` and are not persisted by curl between separate runs unless
they were stored in the jar during that run.

### Browser DevTools procedure

1. Open a clean profile, open DevTools before navigating, and in
   the Network panel enable **Preserve log** so the login redirect
   chain is not discarded.
2. Log in. Select the login response and record the full
   `Set-Cookie` header under Headers → Response Headers. Repeat
   for the first authenticated response — some applications only
   set the final cookie there.
3. In Application → Storage → Cookies (Chromium) or Storage →
   Cookies (Firefox), record each cookie's Domain, Path, Expires,
   Size, `HttpOnly`, `Secure`, and `SameSite` columns. This view
   shows what the browser *accepted*: a prefix-violating cookie
   that appears in the header but not here was rejected.
4. In the Console, run `document.cookie` and record what script
   can see. The difference between this output and the cookie
   table is exactly the `HttpOnly` coverage.
5. In Application → Local Storage / Session Storage and IndexedDB,
   list token-like keys and values for the token-storage tests.
6. For the SameSite POST test, use the Network panel on the
   cross-site form submission and inspect the request's `Cookie`
   header directly; the presence or absence of the session cookie
   in that header is the evidence, not the response alone.
7. Use Application → Clear storage only between profiles' runs,
   never as a substitute for server-side logout in a lifecycle
   test — clearing local state is the cosmetic-logout trap.

### Python session-manipulation scripts

These scripts run against a local lab application. Adjust only
the base URL, the credential values for your lab accounts, and
the session cookie name your lab app uses.

Collect an ordered sample of session IDs for entropy work:

```python
#!/usr/bin/env python3
"""Collect session IDs issued to one lab account, in order."""
import time

import requests

BASE = "http://127.0.0.1:8000"
CREDENTIALS = {"username": "victim@test.local", "password": "VictimPass!2026"}
COOKIE_NAME = "session"
SAMPLES = 30

collected = []
for i in range(SAMPLES):
    client = requests.Session()
    response = client.post(f"{BASE}/login", data=CREDENTIALS, timeout=10)
    response.raise_for_status()
    value = client.cookies.get(COOKIE_NAME)
    collected.append(value)
    print(f"{i:02d} {time.strftime('%H:%M:%S')} len={len(value)} {value}")
    client.post(f"{BASE}/logout", timeout=10)

prefix_lengths = []
for left, right in zip(collected, collected[1:]):
    common = 0
    for a, b in zip(left, right):
        if a != b:
            break
        common += 1
    prefix_lengths.append(common)

print("shared-prefix lengths between consecutive IDs:", prefix_lengths)
print("unique IDs:", len(set(collected)), "of", len(collected))
```

Test rotation and post-logout replay in one controlled run:

```python
#!/usr/bin/env python3
"""Check rotation at login and invalidation at logout for a lab app."""
import requests

BASE = "http://127.0.0.1:8000"
CREDENTIALS = {"username": "victim@test.local", "password": "VictimPass!2026"}
COOKIE_NAME = "session"


def status_with_cookie(value):
    response = requests.get(
        f"{BASE}/account",
        cookies={COOKIE_NAME: value},
        timeout=10,
        allow_redirects=False,
    )
    return response.status_code


client = requests.Session()
client.get(f"{BASE}/", timeout=10)
pre_login = client.cookies.get(COOKIE_NAME)
print("pre-login ID present:", pre_login is not None)

client.post(f"{BASE}/login", data=CREDENTIALS, timeout=10)
post_login = client.cookies.get(COOKIE_NAME)
print("rotated at login:", pre_login != post_login)
if pre_login is not None:
    print("pre-login ID still authorises:", status_with_cookie(pre_login))

client.post(f"{BASE}/logout", timeout=10)
print("post-logout ID still authorises:", status_with_cookie(post_login))
```

Test which duplicate value a server honours:

```python
#!/usr/bin/env python3
"""Determine first-wins vs last-wins duplicate cookie handling."""
import requests

BASE = "http://127.0.0.1:8000"
CREDENTIALS = {"username": "victim@test.local", "password": "VictimPass!2026"}

client = requests.Session()
client.post(f"{BASE}/login", data=CREDENTIALS, timeout=10)
valid = client.cookies.get("session")

for label, header in [
    ("valid first", f"session={valid}; session=invalid-value"),
    ("valid last", f"session=invalid-value; session={valid}"),
]:
    response = requests.get(
        f"{BASE}/account",
        headers={"Cookie": header},
        timeout=10,
        allow_redirects=False,
    )
    print(label, "->", response.status_code)
```

`requests` merges a `cookies=` argument with a session's jar;
passing the raw header as above avoids that merge so the server
receives exactly the duplicate string under test.

## Detection and defence configuration per stack

Use these as retest references: the hardened configuration a fix
should converge on, and the default each framework ships, which
is what you will usually find in the target. Version behaviour
changes; record the framework version observed with the finding.

### Express (Node.js, `express-session`)

Default trap: `express-session` with only a `secret` issues a
`connect.sid` cookie with no `Secure`, no `SameSite`, and the
default `HttpOnly: true`, and stores sessions in a memory store
unsuited to production.

```js
const express = require('express');
const session = require('express-session');

const app = express();
app.set('trust proxy', 1); // only behind a proxy that sets X-Forwarded-Proto

app.use(session({
  name: '__Host-session',
  secret: process.env.SESSION_SECRET,
  resave: false,
  saveUninitialized: false,
  cookie: {
    secure: true,
    httpOnly: true,
    sameSite: 'lax',
    path: '/',
    maxAge: 1000 * 60 * 60 * 2, // 2 hours, milliseconds
    // domain intentionally omitted: host-only
  },
}));

// Rotate at login: regenerate destroys the old server-side record.
app.post('/login', (req, res) => {
  req.session.regenerate((err) => {
    if (err) return res.status(500).end();
    req.session.userId = 42; // the authenticated lab user
    res.redirect('/account');
  });
});

// True logout: destroy the record, then clear the cookie.
app.post('/logout', (req, res) => {
  req.session.destroy(() => {
    res.clearCookie('__Host-session', { path: '/' });
    res.redirect('/');
  });
});

app.listen(8000);
```

Retest points: `trust proxy` plus `secure: true` means the cookie
is only set over HTTPS (direct HTTP in a lab will appear to "lose"
the session — that is the control working); `regenerate` must be
called at elevation as well as login.

### Django

Django's defaults are comparatively strong (`SESSION_COOKIE_
HTTPONLY` defaults to `True`), and the failures are usually a
weakened setting or a missing one:

```python
# settings.py — hardened session configuration
SESSION_COOKIE_NAME = "__Host-session"
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_DOMAIN = None  # host-only
SESSION_COOKIE_PATH = "/"
SESSION_COOKIE_AGE = 60 * 60 * 2  # 2 hours, seconds
SESSION_EXPIRE_AT_BROWSER_CLOSE = False
SESSION_SAVE_EVERY_REQUEST = False

CSRF_COOKIE_SECURE = True
CSRF_COOKIE_SAMESITE = "Lax"
# CSRF_COOKIE_HTTPONLY stays False only if JavaScript must read the
# token for the double-submit header pattern this project uses.

SECURE_HSTS_SECONDS = 63072000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_SSL_REDIRECT = True
```

Django rotates by design at login: `django.contrib.auth.login()`
cycles the session key (`request.session.cycle_key()`) when the
user changes, and flushes the session when a different user logs
in. A custom login view that sets `request.session['user_id']`
by hand without calling `cycle_key()` reintroduces fixation —
that omission is the Django-specific test. Logout via
`django.contrib.auth.logout()` flushes the session server-side.

### Ruby on Rails

Rails encrypts and signs the default cookie session store, sets
`HttpOnly` by default, and rotates the session at login when the
application uses `reset_session` as it should:

```ruby
# config/initializers/session_store.rb
Rails.application.config.session_store :cookie_store,
  key: "__Host-session",
  path: "/",
  secure: Rails.env.production?,
  httponly: true,
  same_site: :lax,
  expire_after: 2.hours
  # domain intentionally omitted: host-only
```

```ruby
# app/controllers/sessions_controller.rb
class SessionsController < ApplicationController
  def create
    user = User.find_by(email: params[:email])
    if user&.authenticate(params[:password])
      reset_session # rotate: drops the pre-login session entirely
      session[:user_id] = user.id
      redirect_to account_path
    else
      render :new, status: :unprocessable_entity
    end
  end

  def destroy
    reset_session
    redirect_to root_path
  end
end
```

Rails-specific checks: a session cookie is only as revocable as
the store behind it — the cookie store cannot be invalidated
server-side for a single user, so logout and password-change
tests on a cookie-store application are really expiry tests;
moving sensitive sessions to the database store
(`activerecord-session_store`) is the remediation when true
invalidation is required. `secret_key_base` compromise is session
forgery for the cookie store; treat its handling accordingly.

### Spring (Java, Spring Security)

Spring Security sets `HttpOnly` on the session cookie by default
through the servlet container, rotates the session ID at
authentication by default (`changeSessionId` strategy), and
invalidates at logout when configured to:

```properties
# application.properties — hardened session configuration
server.servlet.session.cookie.name=__Host-session
server.servlet.session.cookie.http-only=true
server.servlet.session.cookie.secure=true
server.servlet.session.cookie.same-site=lax
server.servlet.session.cookie.path=/
# domain intentionally not set: host-only
server.servlet.session.timeout=30m
```

```java
// Security configuration (Spring Security 6, lambda DSL)
@Bean
SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
    http
        .sessionManagement(session -> session
            .sessionFixation(fixation -> fixation.changeSessionId())
            .maximumSessions(1)
            .maxSessionsPreventsLogin(false))
        .logout(logout -> logout
            .logoutUrl("/logout")
            .invalidateHttpSession(true)
            .deleteCookies("__Host-session", "JSESSIONID")
            .clearAuthentication(true));
    return http.build();
}
```

Spring-specific checks: `maximumSessions(1)` only works when the
application registers the session registry (and, for concurrent
control, `HttpSessionEventPublisher` in servlet deployments);
without registration the limit is configured but unenforced —
test the second login rather than trusting the property. If the
application overrides the fixation strategy to `none` or
`newSession` incorrectly, re-run the fixation sequence. Session
timeout in the servlet container is an idle timeout; an absolute
cap needs application-level enforcement.

### Cross-stack retest rule

Whichever stack produced the finding, the retest is identical:
capture `Set-Cookie` at login, elevation, refresh, and logout;
confirm the hardened attributes on *every* one of those responses;
replay the pre-fix session value and require the unauthenticated
response; and confirm rotation with replay of the old value, not
with the presence of a new cookie alone.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format.

Evidence (raw, attributable):

- Set-Cookie headers at each transition: pre-login, login,
  elevation, refresh, and logout, with attributes intact.
- The session-value register showing whether the value changed at
  each transition, by fingerprint.
- For fixation: the planted value, the victim login capture, and
  the attacker-profile replay reaching the victim account.
- For storage: the storage listing showing the token's location,
  with the value redacted beyond recognition.
- For lifecycle: the replay request after logout, timeout, or
  password change and its authenticated response.

Finding (interpretation):

- Which control failed: issuance, rotation, flags, scope, storage,
  refresh handling, or termination.
- The precondition an attacker needs, stated plainly: a subdomain,
  a script execution, a network position, or nothing but a link.
- Which accounts and privilege levels were shown to be affected,
  using your test accounts only.

Path (how the result was reached and what follows):

- The transition sequence from first capture to proof, step by
  step, so a retester can replay it exactly.
- Impact stated at the level proven: a fixed session for your own
  account proves the class; it is not described as a takeover of
  any real user.
- The remediation pointer (see Defence notes) and the retest pairs:
  old value must fail, new value must differ, flags must appear.

Severity guidance:

- Proven fixation or post-logout replay of a session is typically
  high, because both hand a working session to whoever holds a
  value that should be worthless.
- A script-readable long-lived refresh token is typically high
  where any script-execution or third-party-script risk exists,
  and medium as a standalone hardening gap.
- A missing Secure flag with a live HTTP surface is typically
  medium; without any HTTP surface it is low hardening.
- Broad Domain scope is graded by what the subdomains are: a
  user-content subdomain raises it sharply.
- Short or structured session IDs are graded on demonstrated
  predictability, not on length alone.

Redact all session values in the report. A fingerprint plus the
transition record proves the point without publishing a credential.

## Defence notes

For the report's remediation section and for retest criteria:

- Generate session IDs with a server-side cryptographically secure
  generator, long and opaque, and accept only IDs the server
  issued.
- Rotate the session ID at login, at every privilege elevation,
  and after password change; invalidate the previous ID server-
  side at the same moment.
- Set Secure, HttpOnly, and SameSite=Lax or Strict on session
  cookies; omit Domain for host-only scope; use the __Host-
  prefix where the deployment allows it.
- Prefer HttpOnly cookies over script-readable storage for tokens
  that authorize requests. If a single-page application needs a
  token in memory, keep it short-lived and keep the refresh token
  in a scoped HttpOnly cookie with rotation and reuse detection.
- Hash remember-me and refresh tokens at rest server-side, rotate
  them on each use, and revoke whole token families on reuse.
- Invalidate sessions server-side at logout, password change and
  reset, account disable, and "sign out everywhere".
- Enforce idle and absolute timeouts server-side and publish the
  values so they can be tested against.
- Retest must cover every transition and every response that sets
  the cookie; a fix on the login response alone routinely leaves
  refresh and social-login paths unfixed.

## Common mistakes

- Checking cookie flags on the home page only, and missing the
  differently-configured login, refresh, or identity-provider
  responses that actually set the session cookie.
- Declaring rotation fixed because a new cookie appears, without
  replaying the old value to see whether the server still honours
  it.
- Testing fixation with one profile, so the planted and victim
  states are the same browser and the proof means nothing.
- Pasting a live session token into an online decoder or a shared
  note, turning a test artefact into a leaked credential.
- Calling local storage safe because the application "has no XSS"
  - third-party scripts and future flaws share that storage.
- Confusing a self-contained token's expiry with revocation, and
  reporting logout as working because the interface logged out.
- Grading a missing Secure flag without checking whether any HTTP
  surface actually receives the cookie, in either direction.
- Forgetting remember-me and refresh tokens, which routinely
  survive fixes applied to the main session cookie.
- Leaving test sessions, remember-me tokens, and captured values
  alive and unrecorded after the work closes.

## Worked walkthrough

End-to-end on a tester-owned lab app bound to `127.0.0.1`: the same
toy application in a flawed build (accepts a planted session ID,
keeps it across login, sets no cookie flags, never invalidates at
logout) and a hardened build (server-issued IDs only, rotation at
login, `__Host-` + `Secure` + `HttpOnly` + `SameSite=Lax`,
server-side destruction at logout). Attacker and victim are both
the script; no real account or session is involved.

> [!CAUTION]
> **Authorization gate.** Against a real target, the hosts,
> subdomains, test accounts, and permitted transitions come from
> the scope record first, and fixation is proven only between two
> profiles you control — never by planting an ID in a real user's
> browser.

### Step 1 — Run the lab

Save as `session_lab.py` and run `python3 session_lab.py`.
Standard library only; each build starts on an ephemeral loopback
port and is shut down at the end.

```python
#!/usr/bin/env python3
"""Session fixation + logout lab on 127.0.0.1, stdlib only.

Two builds of the same toy app run in turn. The flawed build accepts a
client-planted session ID, keeps it across login, sets no cookie
flags, and never invalidates server-side at logout. The hardened
build only accepts IDs it issued, rotates at login, sets
__Host- + Secure + HttpOnly + SameSite=Lax, and destroys the server
record at logout. Attacker and victim are both this script.
"""
import http.client
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

USERS = {"victim": "lab-password-1"}


def make_handler(hardened, sessions):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _cookie(self):
            for part in self.headers.get("Cookie", "").split(";"):
                name, _, value = part.strip().partition("=")
                if name in ("session", "__Host-session"):
                    return value
            return None

        def _send(self, code, body, set_cookie=None):
            data = body.encode()
            self.send_response(code)
            if set_cookie:
                self.send_header("Set-Cookie", set_cookie)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _issue(self, user):
            sid = secrets.token_urlsafe(32)
            sessions[sid] = user
            if hardened:
                return (f"__Host-session={sid}; Path=/; Secure; "
                        f"HttpOnly; SameSite=Lax")
            return f"session={sid}; Path=/"

        def do_GET(self):
            sid = self._cookie()
            if self.path == "/":
                if sid is None:
                    self._send(200, "anon", self._issue(None))
                else:
                    sessions.setdefault(sid, None)
                    self._send(200, "anon")
            elif self.path == "/account":
                user = sessions.get(sid)
                if user:
                    self._send(200, f"account:{user}")
                else:
                    self._send(401, "login required")
            else:
                self._send(404, "nope")

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            form = parse_qs(self.rfile.read(length).decode())
            sid = self._cookie()
            if self.path == "/login":
                user = form.get("user", [""])[0]
                if USERS.get(user) != form.get("password", [""])[0]:
                    return self._send(401, "bad credentials")
                if hardened:
                    sessions.pop(sid, None)        # kill pre-auth ID
                    return self._send(200, "ok", self._issue(user))
                sessions[sid] = user               # upgrade in place
                return self._send(200, "ok")
            if self.path == "/logout":
                if hardened:
                    sessions.pop(sid, None)        # true invalidation
                return self._send(200, "bye")      # flawed: record kept
            self._send(404, "nope")

    return Handler


def call(port, method, path, cookie=None, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {}
    if cookie:
        headers["Cookie"] = cookie
    if body:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    conn.request(method, path, body=body, headers=headers)
    resp = conn.getresponse()
    result = resp.status, resp.read().decode(), resp.getheader("Set-Cookie")
    conn.close()
    return result


def run(hardened):
    sessions = {}
    server = ThreadingHTTPServer(("127.0.0.1", 0),
                                  make_handler(hardened, sessions))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    name = "__Host-session" if hardened else "session"
    planted = "attacker-chosen-id-0001"
    try:
        # Victim arrives carrying the attacker's planted ID, logs in.
        status, _, set_cookie = call(
            port, "POST", "/login", f"{name}={planted}",
            "user=victim&password=lab-password-1")
        assert status == 200, status
        victim_cookie = (set_cookie.split(";")[0] if set_cookie
                         else f"{name}={planted}")
        # Attacker replays the planted ID from a separate profile.
        fix_status, fix_body, _ = call(port, "GET", "/account",
                                       f"{name}={planted}")
        # Victim logs out; the pre-logout value is replayed.
        call(port, "POST", "/logout", victim_cookie)
        out_status, _, _ = call(port, "GET", "/account", victim_cookie)
        return set_cookie, fix_status, fix_body, out_status
    finally:
        server.shutdown()


def main():
    cookie, fix, body, out = run(hardened=False)
    print(f"flawed:   login Set-Cookie={cookie!r} "
          f"fixation replay={fix} {body!r} post-logout replay={out}")
    assert fix == 200 and "victim" in body and out == 200
    cookie, fix, body, out = run(hardened=True)
    print(f"hardened: login Set-Cookie={cookie!r} "
          f"fixation replay={fix} post-logout replay={out}")
    assert fix == 401 and out == 401
    assert cookie.startswith("__Host-session=") and "HttpOnly" in cookie
    print("PROVEN: fixation + logout replay work only on the flawed build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

### Step 2 — Read the proof

Expected result (the hardened cookie value itself is random per
run; everything else is fixed):

```text
flawed:   login Set-Cookie=None fixation replay=200 'account:victim' post-logout replay=200
hardened: login Set-Cookie='__Host-session=...; Path=/; Secure; HttpOnly; SameSite=Lax' fixation replay=401 post-logout replay=401
PROVEN: fixation + logout replay work only on the flawed build
```

Each line maps to a finding family in this skill:

| Observation | Flaw proven | Baseline that makes it a finding |
|---|---|---|
| Planted ID `attacker-chosen-id-0001` reaches `/account` after the victim logs in | Session fixation: no rotation, arbitrary IDs accepted | The attacker profile never logged in, yet holds the victim's authenticated session |
| Flawed login sends no `Set-Cookie` at all | The pre-auth ID was upgraded in place | Rotation must issue a new value *and* kill the old one server-side |
| Pre-logout value still returns 200 after logout | Cosmetic logout; server record untouched | The same value must return the unauthenticated response after a real logout |
| Hardened build returns 401 for both replays | Rotation + invalidation + prefix/flags working together | The victim's own fresh cookie still works until logout, so the 401s are enforcement, not breakage |

### Step 3 — Carry it to a real target

Repeat the identical sequence with two browser profiles or two
`curl` cookie jars against the in-scope application: record the
session value before login, after login, after elevation, and
after password change; replay every retired value; and inventory
the `Set-Cookie` attributes on *every* response that sets the
cookie, not only the login response. Report as
Evidence -> Finding -> Path with session values fingerprinted,
then retest after the fix: the planted ID must die at login, the
pre-logout value must die at logout, and the hardened cookie
attributes must appear on refresh and social-login returns too.

## Self-check

- [ ] Target, scope, permission, test identities, environment, data
      limits, and stop conditions were recorded before any active step.
- [ ] The session model was identified by removing or altering one
      value at a time in my own session.
- [ ] Every cookie was inventoried with all attributes, pre-login
      and post-login.
- [ ] Baselines were captured for login, authenticated use, logout,
      and post-logout replay.
- [ ] Rotation was tested at login, elevation, and password change,
      including replay of the old value.
- [ ] Fixation was proven or excluded using two separate profiles
      playing attacker and victim.
- [ ] Each cookie attribute was tested individually, including
      duplicate-cookie and subdomain-scope cases.
- [ ] Browser storage was inventoried and every token's location,
      lifetime, and logout behaviour recorded.
- [ ] Refresh and remember-me rotation, reuse, and revocation were
      tested with retired values from my own accounts.
- [ ] Idle, absolute, logout, reset, and disable lifecycle tests
      were run or explicitly recorded as untested.
- [ ] Findings are written as Evidence -> Finding -> Path, with all
      session values redacted or fingerprinted.
- [ ] Test sessions and tokens were revoked or destroyed at close.

## Sources & references

- Barth, A., "HTTP State Management Mechanism", RFC 6265,
  IETF, 2011 — the base cookie specification: `Set-Cookie` and
  `Cookie` syntax, `Domain`/`Path` matching, storage model, and
  the ordering of cookies by path length used in the parsing and
  tossing sections.
  https://www.rfc-editor.org/rfc/inline-errata/rfc6265.html
- RFC 6265bis (IETF HTTP Working Group draft, the revision of
  RFC 6265) — `__Host-` and `__Secure-` name prefixes, `SameSite`
  (`Lax`, `Strict`, `None`), schemeful same-site, and the
  requirement that `SameSite=None` also carry `Secure`.
- OWASP, "Session Management Cheat Sheet" — session ID length and
  entropy guidance, rotation at login and privilege change,
  idle and absolute timeouts, cookie attribute recommendations,
  and remember-me token handling.
  https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- OWASP, "Testing Guide" (WSTG), session management tests:
  WSTG-SESS-01 (testing cookies attributes), WSTG-SESS-02
  (session fixation), WSTG-SESS-03 (exposed session variables),
  WSTG-SESS-04 (CSRF, for the session-side interaction),
  WSTG-SESS-05 (logout functionality), WSTG-SESS-06 (session
  timeout), WSTG-SESS-07 (session puzzling), and WSTG-SESS-08
  (session hijacking).
- OWASP, "Cross-Site Request Forgery Prevention Cheat Sheet" —
  synchronizer and double-submit patterns and their interplay
  with `SameSite`.
- MDN Web Docs, "Using HTTP cookies" and "Secure cookie
  configuration" — browser behaviour for each attribute, prefix
  acceptance rules, and cookie limits; WHATWG and browser vendor
  documentation for implementation behaviour that differs from
  the RFCs, including Chromium's time-limited Lax+POST
  (Lax-Allow-Unsafe) sending and per-domain cookie caps.
  https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies
  https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/Cookies
- Zheng, X., Jiang, J., Liang, J., Duan, H., Chen, S., Wan, T.,
  and Weaver, N., "Cookies Lack Integrity: Real-World
  Implications", USENIX Security Symposium, 2015 — cookie
  injection from subdomains and related origins, integrity
  failures of parent-scoped cookies, and the real-world basis for
  the tossing and shadowing tests.
- West, M., "Cookie Prefixes" (incorporated into RFC 6265bis) —
  the origin of the `__Secure-` and `__Host-` prefix rules and
  their set-time enforcement conditions.
- Jaspan, B., "Improved Persistent Login Cookie Best Practice" —
  the series-plus-token remember-me model: a series identifier
  with a random token that rotates on each use, stored hashed,
  with presentation of a previously rotated token treated as
  theft and grounds to invalidate the whole series.

Verified entry points:

- [RFC 6265: HTTP State Management Mechanism](https://datatracker.ietf.org/doc/html/rfc6265)
- [draft-ietf-httpbis-rfc6265bis: Cookies: HTTP State Management Mechanism](https://datatracker.ietf.org/doc/draft-ietf-httpbis-rfc6265bis/)
- [Cross-Site Request Forgery Prevention Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [Testing for Session Management Schema (OWASP WSTG)](https://wstg.owasp.org/v4.1/4-Web_Application_Security_Testing/06-Session_Management_Testing/01-Testing_for_Session_Management_Schema/)
- [Session Timeout (OWASP WSTG)](https://wstg.owasp.org/latest/10-Session_Management/07-Session_Timeout/)
- [Set-Cookie (MDN Web Docs)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie)
- [CWE-384: Session Fixation](https://cwe.mitre.org/data/definitions/384.html)
- [CWE-614: Sensitive Cookie in HTTPS Session Without 'Secure' Attribute](https://cwe.mitre.org/data/definitions/614.html)
- [CWE-1004: Sensitive Cookie Without 'HttpOnly' Flag](https://cwe.mitre.org/data/definitions/1004.html)
- [NIST SP 800-63B: Authentication and Lifecycle Management](https://pages.nist.gov/800-63-3/sp800-63b.html)

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

session-cookie-security - read session behaviour, not just flags.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/session_cookie.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py session-cookie --help
```

Sinopsis: `usage: session_cookie [-h] [--url URL] [--login LOGIN] [--data DATA] [--poc POC] [--collector COLLECTOR] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py session-cookie --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py session-cookie --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | — |
| `--login LOGIN` | — |
| `--data DATA` | — |
| `--poc POC` | — |
| `--collector COLLECTOR` | — |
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
