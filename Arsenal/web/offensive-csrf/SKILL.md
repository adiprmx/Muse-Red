---
name: offensive-csrf
description: Cross-Site Request Forgery testing for authorized assessments: prove forged cross-site state changes, token, SameSite, and content-type bypasses, and account-takeover chains. Use when validating CSRF defences on cookie-authenticated web applications and APIs.
---

# Cross-Site Request Forgery

Cross-Site Request Forgery (CSRF) is the abuse of a browser's willingness to do exactly what it was designed to do: attach a user's credentials to requests for a site the user is logged into, no matter which site caused the request to be sent. An attacker page open in one tab — or a link, an image, or a redirect on a site the victim merely visits — causes the victim's browser to issue a request to a target application, and the application processes it as if the victim had intended it, because from the server's point of view the request carries the victim's valid session.

The vulnerability is not that the attacker can read anything. In classic CSRF the attacker cannot see the response at all; the Same-Origin Policy sees to that. The vulnerability is that reading was never necessary. Changing an email address, adding an administrator, transferring funds, disabling a security control, or posting content all require only that a well-formed request arrive with the right cookies attached. CSRF is therefore a write-side, integrity-and-authority flaw: the server confuses "this request arrived with valid credentials" with "this request was intended by the credential holder," and those two statements are only equivalent if the application adds a check that a cross-site page cannot satisfy.

Modern browsers and frameworks have narrowed the classic attack considerably — SameSite cookies by default, framework-issued anti-CSRF tokens, and Fetch Metadata policies each close part of the surface — but none of them closes it completely, and each fails in specific, testable ways. Tokens are deployed but not validated, or validated but not bound to the session. SameSite is set to Lax and the state change is reachable by GET, or reachable by POST inside the Lax-Allow-Unsafe window, or reachable from a sibling subdomain that is cross-origin but same-site. This skill is the dedicated methodology for finding those gaps: mapping every state-changing request, characterising the defence actually deployed on each one, and proving the forgery with a minimal, self-contained proof of concept hosted on a different origin.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Prove, on authorized targets, that a cross-site page can cause a victim's browser to perform a state-changing action the victim did not intend, and characterise exactly which defence failed |
| Primary anchor | OWASP CSRF Prevention Cheat Sheet — the defence model (synchronizer tokens, double-submit, SameSite, custom headers, Fetch Metadata) that findings and fixes are judged against |
| Other anchors | OWASP WSTG-SESS-05 (Testing for Cross Site Request Forgery); CWE-352; PortSwigger Web Security Academy — CSRF; RFC 6265bis and the schemeful same-site model |
| Core tension | The browser attaches credentials automatically and indiscriminately, while the server must distinguish intended requests from forged ones using only signals a cross-site attacker cannot forge |
| Core discipline | Prove the state change on a test account from a genuinely different origin; never claim CSRF from a missing token alone, and never demonstrate impact on a real user's account |

Cross-Site Request Forgery, catalogued as CWE-352, sits in the session-management family of the OWASP Web Security Testing Guide (WSTG-SESS-05) because the flaw lives at the boundary between authentication and intent. Authentication in a cookie-based application answers one question: whose session cookie arrived with this request? It says nothing about who caused the request, from which page, or whether the user saw, understood, or approved the action. CSRF exists in the gap between those two questions.

Three conditions must all hold for a classic CSRF attack to work, and the testing method in this skill is organised around checking each one:

1. **A relevant action exists.** There is a state-changing request worth forging: a profile change, a credential change, a permission grant, a purchase, a message sent, a setting toggled. Read-only requests are not CSRF targets, however sensitive their responses are, because the attacker gains nothing by causing them.
2. **Session handling relies on automatically attached credentials.** The application identifies the user by a cookie (or by HTTP Basic/Digest credentials, a client certificate, or an ambient network identity) that the browser attaches without the requesting page's involvement. If the only credential is a bearer token held in JavaScript memory and attached by first-party code, a cross-site page cannot cause it to be attached, and classic CSRF does not apply.
3. **The attacker can predict everything the request needs.** Every parameter of the forged request must be known or guessable in advance. A single unpredictable value that the server actually validates — a correctly implemented anti-CSRF token is exactly this — breaks the attack, because the attacker page cannot read the value from the target origin.

Every defence is an attempt to break one of these three conditions, and every bypass in this skill is a case where the attempted break does not hold: the token exists but is not validated (condition 3 restored for the attacker), the token is validated but its value is obtainable or plantable (condition 3 restored), SameSite is present but the action is a top-level GET navigation (condition 2 survives), or the application accepts a simpler content type than the defence assumed (condition 3 never actually held for that content type).

> **The principle:** A finding is complete only when the tester can name the forged action, the credential the browser attached, the defence that was present or absent, the precise reason the defence did not stop the forgery, and a reproduced state change on a tester-controlled account observed from the server side. "No CSRF token was present in the form" is a lead. "A page served from a different registrable domain changed the test account's email address, verified by logging in with the new address" is a finding.

Key distinctions the tester must hold throughout:

- **CSRF is not XSS.** XSS executes attacker script inside the target origin and can read responses and tokens; CSRF executes no script in the target origin at all and reads nothing. If script execution in the origin is available, CSRF defences that rely on token secrecy are moot, and the finding is XSS first.
- **CSRF is not CORS.** CORS governs whether a cross-origin page may *read* a response (and whether non-simple requests are preflighted). CSRF is about whether a cross-site request is *sent and acted on*. A permissive CORS policy does not by itself create CSRF, and a strict CORS policy does not by itself prevent it, because simple requests are sent without any preflight. CORS questions route to the CORS skill; this skill covers the write path.
- **CSRF is write-only, and that is enough.** The attacker is blind to the response. Impact reasoning must therefore be built on actions whose effect is valuable without feedback, or on chains where a later, attacker-visible step confirms the first one succeeded.
- **Same-site is not same-origin.** SameSite cookies, Fetch Metadata, and several token-bypass paths turn on the *site* boundary — scheme plus registrable domain — which is wider than the origin boundary. Sibling subdomains are cross-origin but same-site, and that difference decides whole classes of findings.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- The application authenticates with cookies (or Basic/Digest auth, client certificates, or IP-based ambient identity) and exposes any state-changing functionality: profile and credential changes, settings, content creation, moderation and admin actions, purchases, transfers, invitations, or API keys.
- HTML forms or state-changing endpoints are observed without an anti-CSRF token, with a token whose behaviour has not been characterised, or behind a framework whose CSRF protection can be disabled per-route.
- Session cookies lack a `SameSite` attribute, carry `SameSite=None`, or carry `SameSite=Lax`/`Strict` while state-changing GET endpoints or sibling subdomains exist.
- A cookie-authenticated API accepts `application/x-www-form-urlencoded`, `multipart/form-data`, or `text/plain` bodies, or does not require a custom header on state-changing calls.
- A login page accepts credentials by cross-site POST, making login CSRF a candidate.
- The application opens WebSocket connections authenticated only by cookies, making cross-site WebSocket hijacking a candidate.
- A fix is being retested: a token was added, `SameSite` was set, or Origin checking was introduced, and the tester must verify the control covers every method, content type, and sibling route, not only the reported one.
- Code review shows token validation middleware that can be skipped, a token comparison that accepts empty or missing values, or a double-submit implementation whose cookie the attacker might be able to set.

When NOT to use / what to use instead:

- **Reading cross-origin responses, preflight behaviour, `Access-Control-Allow-*` policy errors** — that is CORS, not CSRF. Use the CORS skill. Test CSRF only for the separate question of whether a forged request is *acted on*.
- **Session fixation, cookie flags, session timeout, token generation quality, logout behaviour** — session and cookie mechanics belong to the session-cookie-security skill. This skill touches cookies only where `SameSite`, scope, and subdomain writability decide CSRF exploitability.
- **Executing script in the target origin** — that is XSS. If a stored or reflected XSS exists in the origin, report it as the primary finding; note that it also defeats token-based CSRF defence, but do not file the same root cause twice.
- **Missing authorization on an action the attacker performs with their own session** — that is broken access control or IDOR, not CSRF. CSRF requires the *victim's* browser and credentials to perform the action.
- **Server-side request forgery** — similar name, unrelated flaw. SSRF makes the *server* issue a request; CSRF makes the *victim's browser* issue one. Route SSRF candidates to the SSRF skill.
- **Clickjacking** — tricking a user into clicking a disguised element of the real page is a framing flaw with different defences (`frame-ancestors`, `X-Frame-Options`). It is not CSRF, although the two are occasionally chained.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not host or trigger a single forgery proof until this record exists. CSRF proofs are unusual in one respect: the proof *is* a real state change performed through a real browser session, so the account discipline below is not bureaucracy — it is what separates a test from an incident.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Hostnames, base URLs, applications, subdomains in scope, and the attacker-origin host the proofs will be served from |
| Scope | Included state-changing endpoints, methods, roles, and tenant boundaries |
| Exclusions | Actions explicitly out of scope: real fund movements, real outbound email/SMS, destructive admin actions, third-party integrations |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Victim test accounts (per role), attacker test accounts, their credentials handling, and how each account's state is reset between proofs |
| State-change limits | Which actions may be executed for real on test accounts, which must be proven on staging or against canary records only, and the maximum number of repetitions |
| Notification side effects | Whether forged actions trigger email, SMS, webhooks, or audit alerts, and who has been told to expect them |
| Stop conditions | Any effect on a non-test account, any irreversible change, any third-party notification leaving the test population |
| Contacts | Technical and escalation contacts for suspected out-of-scope impact |

Authorization rules:

- Authorized use only. Forge requests only against applications, endpoints, and accounts named in scope.
- The victim in every proof is a test account you control, logged in on a browser profile you control. Never send a proof link to, or leave a proof page where, a real user could trigger it against their own session.
- Host proof pages on infrastructure you control, on a genuinely different origin — and, where SameSite behaviour is being tested, on a genuinely different *site* (different registrable domain). A proof served from a sibling subdomain or a different port of the same host proves a narrower claim than its page suggests; label it accordingly.
- Prefer reversible actions for proofs: change a display name before changing an email; change an email on an account whose original credentials you hold and can restore. Plan the rollback before the proof, not after.
- Never complete a credential-change or email-change proof on an account you cannot recover. A successful proof that locks the team out of the only admin test account is a self-inflicted incident.
- Suppress or pre-agree side effects: if the forged action sends email, provisions resources, charges a payment method, or calls a third party, use test-mode integrations and test recipients, or stop at the last safe step and reason the remainder explicitly in the report.
- Preserve the proof page, the browser profile state (cookie attributes as observed), and the server-side before/after evidence together. A CSRF proof that cannot be replayed by the report reader is an anecdote.
- If a proof affects any account, tenant, or system outside the test population, stop, preserve evidence, and notify the authorizer before any further step.

## Workflow

```mermaid
flowchart LR
    A["1 · Map the state-changing surface"] --> B["2 · Characterise the defence on each endpoint"] --> C["3 · Establish what a cross-site page can actually send"] --> D["4 · Build and run the proof of concept"] --> E["5 · Probe the bypass classes systematically"] --> F["6 · Chain, rate, and report"]
```

### Phase 1 — Map the state-changing surface

1. Enumerate every request that changes server-side state: form posts, API mutations, settings toggles, admin actions, file uploads, invitation and sharing flows, credential and contact-detail changes, and anything reachable by GET that writes.
2. For each endpoint record: method, path, parameters and their predictability, content types accepted, authentication mechanism, role required, and the observable effect that proves the change happened.
3. Capture a clean, legitimate baseline request and response for each endpoint from the real UI, plus the before-state of the test account as shown by the application itself.
4. Record the session cookie's attributes exactly as set: `SameSite`, `Secure`, `HttpOnly`, `Domain`, `Path`, name, and whether more than one session cookie exists. Use the browser's cookie view and the raw `Set-Cookie` header; do not trust documentation.
5. Rank endpoints by impact and by defence posture: credential and email changes, privilege grants, and financial actions first; endpoints with no visible token and GET-reachable effects before well-defended POST forms.
6. Note every sibling subdomain that serves content, accepts uploads, or reflects input. The site boundary, not the origin boundary, decides several later phases.

### Phase 2 — Characterise the defence on each endpoint

1. Identify which defence, if any, each endpoint relies on: synchronizer token, double-submit cookie, `SameSite` attribute, custom-header requirement, `Origin`/`Referer` validation, Fetch Metadata policy, re-authentication, or none.
2. For token-bearing endpoints, fill in the token behaviour matrix from the Techniques section: token absent, token empty, token from another session, token from another user, token reused after rotation events, token removed from one field position but present in another.
3. Vary one property at a time using an intercepting proxy replay of the *legitimate* request first. Proxy replay establishes whether the server validates the property at all, without any browser or SameSite variable confounding the result.
4. Test method and content-type flexibility at the proxy level: does the endpoint accept GET for a POST action, `text/plain` for a JSON action, form encoding for an API action? Frameworks frequently route all of these to the same handler with the same (or weaker) checks.
5. Record per-endpoint results in a single table. CSRF posture is almost never uniform across an application; a report that says "the application has CSRF protection" without the per-endpoint table has not answered the question.

### Phase 3 — Establish what a cross-site page can actually send

1. For each candidate endpoint, determine the strongest request a cross-site page can construct: full form POST with chosen field names and values, form GET, `img`/navigation GET, `fetch` with `mode: "no-cors"` and a simple content type, or a form whose `enctype` shapes the body.
2. Apply the simple-request rules: a request is sent without preflight only if its method is GET, HEAD, or POST, its headers are CORS-safelisted, and its content type is one of `application/x-www-form-urlencoded`, `multipart/form-data`, or `text/plain`. Anything requiring a custom header or `application/json` will preflight — and the preflight, not the application's CSRF code, is then the control to evaluate.
3. Check the SameSite consequence for each construction: cross-site subresource POST (form in an iframe, `fetch`) versus cross-site top-level navigation (form targeting the top window, link click). Under `Lax`, these two have opposite outcomes, and confusing them manufactures both false findings and false all-clears.
4. Decide the delivery vehicle per endpoint: auto-submitting form, form submitted on a plausible user gesture, top-level navigation, or script-driven `fetch`. Record which user interaction, if any, the proof requires; interaction requirements change severity, not existence.

### Phase 4 — Build and run the proof of concept

1. Write the proof as a complete, self-contained HTML page (see the Deep dive: working proof-of-concept forms) served from the attacker origin recorded in the scope. The page must need no resources from the target origin.
2. Log the victim test account in, in a clean browser profile. Confirm the session cookie's attributes in that profile and confirm the account's before-state.
3. Visit the proof page exactly as a victim would. Do not hand-edit the outgoing request in a proxy during the proof run; proxy-edited proofs demonstrate proxy capability, not browser capability. Proxy observation (logging only) is fine.
4. Verify the effect server-side: reload the target application as the victim and observe the changed state, or query the API with the victim's session. A request leaving the browser is not a finding; the state change is.
5. Run the negative control: repeat the visit with the victim logged out, or with the defence correctly configured where a configuration toggle exists. The effect must disappear. A proof that "works" while logged out is measuring something else.
6. Repeat the proof once for stability, then reset the test account to its before-state.

### Phase 5 — Probe the bypass classes systematically

1. **Token failures:** replay the Phase 2 matrix through the browser proof, not only the proxy, for the endpoints where the matrix showed weakness — token not validated, token not tied to session, token accepted from a cookie alone.
2. **SameSite failures:** test GET-reachable state changes under `Lax`; test POST proofs issued within two minutes of the session cookie being set (the Lax-Allow-Unsafe window) where cookie-set timing is attacker-influenceable; test delivery from a sibling subdomain for both `Lax` and `Strict`.
3. **Validation-header failures:** where `Origin`/`Referer` checking is the defence, test requests with the header absent (some stacks fall through to allow), and requests from origins the check mishandles (subdomain match errors, prefix match errors, `null` origin).
4. **Content-type failures:** for JSON APIs, test the `text/plain` shaped-body construction and form-encoded equivalents from the content-type deep dive; confirm at the server whether the body was parsed as JSON, as form data, or rejected.
5. **Login and pre-auth endpoints:** test the login form and other pre-session state changes (language, cart merge, password-reset initiation where in scope) separately; defences are routinely absent before authentication because there is "no session to protect yet."
6. **WebSocket endpoints:** where cookie-authenticated sockets exist, run the CSWSH check from its deep dive: cross-origin handshake with victim cookies, then observe whether attacker script can drive the socket.

### Phase 6 — Chain, rate, and report

1. Establish the impact chain honestly: what does the single forged action give the attacker, and what second step (attacker-visible, or performed with the attacker's own session) converts it into account takeover, privilege escalation, or stored content under the victim's identity?
2. Test self-CSRF candidates and label them as such; a flaw exploitable only against one's own account is a defence-in-depth note unless a chain (login CSRF, stored delivery to an admin view, support workflows) carries it to another user.
3. Assign severity from the action's impact, the interaction required, the defence failure's breadth (one endpoint or application-wide), and the population exposed — not from the mere existence of a forgeable form.
4. Assemble the evidence pack per Evidence & reporting, including the proof page source, the before/after state, the cookie attributes, and the defence matrix.
5. Define retest steps: the original proof, its bypass variants, and the sibling endpoints sharing the handler or middleware, with the expected blocked outcome for each.

## Techniques

### The token behaviour matrix

For every token-bearing endpoint, replay the legitimate request with exactly one token property changed at a time. The matrix below is the minimum set. Record the server response (status, state change observed or not) for each row — a token defence is only as strong as its weakest row.

| # | Variation | Secure behaviour | Vulnerable signal |
|---|---|---|---|
| 1 | Token omitted entirely | Reject, no state change | State changes: token is decorative |
| 2 | Token present but empty string | Reject | State changes: empty accepted as valid |
| 3 | Token replaced with a fixed junk value of the right length | Reject | State changes: value never compared |
| 4 | Token taken from a different session of the same user | Reject (if per-session) or accept with note | Accept is expected only if the design is per-user; record which |
| 5 | Token taken from a different user's session | Reject | State changes: token not tied to user |
| 6 | Attacker's own valid token sent with the victim's cookies | Reject | State changes: token not tied to session — classic bypass |
| 7 | Token sent in the wrong position (body token moved to a header, or the reverse) | Reject or ignore consistently | Accepted: validation reads a position the defence design did not intend |
| 8 | Token duplicated with two different values | Reject | First or last value wins in a way an attacker can control |
| 9 | Token from before login sent after login | Reject after session rotation | Still accepted: token survives the session lifecycle it should be bound to |
| 10 | Token from before a password change sent after it | Reject after credential rotation | Still accepted: rotation events do not invalidate tokens |
| 11 | Token with a single character altered | Reject | Accepted: comparison is prefix-based or otherwise partial |
| 12 | Token delivered only as a cookie (double-submit) with no body/header value | Reject | Accepted: server compares cookie to itself or never compares at all |

Reading the matrix:

- Rows 1–3 test whether validation exists at all. A failure here is the most common real-world CSRF finding: the framework renders a token, the route or middleware never checks it.
- Rows 4–6 test binding. An unbound token is not a defence against CSRF at all, because the attacker can obtain a valid token for their own account and embed it in the proof page; the victim's browser will present the attacker's token alongside the victim's cookies, and the server must reject the mismatch.
- Rows 9–10 test lifecycle. Tokens that survive login or credential changes extend the window in which a leaked or planted token remains useful.
- Row 12 is the double-submit trap and gets its own treatment in the token deep dive below.

### Forgery primitives: what a cross-site page can send

A cross-site page has no general-purpose request factory. It has a small set of primitives, each with hard limits. Knowing the limits precisely is what separates a real proof from a proxy fantasy.

| Primitive | Methods | Content types | Custom headers | Response readable | SameSite=Lax cross-site POST |
|---|---|---|---|---|---|
| `<img>`, `<script>`, `<link>` subresource | GET only | None (no body) | No | No (load event only) | Cookies withheld (subresource) |
| `<a>` click / top-level navigation | GET only | None | No | Page replaces current view | Cookies sent (top-level GET) |
| HTML form, target = self/top | GET or POST | urlencoded, multipart, text/plain | No | Page navigates | GET: sent. POST: withheld (outside the 2-minute window) |
| HTML form, target = named iframe | GET or POST | urlencoded, multipart, text/plain | No | No (stays on attacker page) | Cookies withheld |
| `fetch` with `mode: "no-cors"`, `credentials: "include"` | GET, HEAD, POST (simple only) | Simple types only | Safelisted only | No (opaque response) | Cookies withheld |
| `fetch` / XHR, CORS mode | Any, if preflight passes | Any, if preflight passes | If preflight allows | Only if CORS allows reading | Preflight usually blocks the forgery first |
| `navigator.sendBeacon` | POST | Simple types, `Blob` with type | No | No | Cookies withheld |
| WebSocket constructor | GET handshake (Upgrade) | n/a | No custom headers possible | Full duplex if handshake succeeds | See the CSWSH deep dive — cookie rules differ |

Consequences the tester must internalise:

- If the only forgery primitive that fits an endpoint is a form POST and the session cookie is `SameSite=Lax` or `Strict`, the classic cross-site proof will fail in a current browser. The remaining avenues are GET conversion, the Lax-Allow-Unsafe window, same-site delivery, or a token/validation flaw exercised from a context where cookies do flow. Report which avenue applies; do not report the endpoint as simply "vulnerable" or simply "safe."
- If an endpoint requires `Content-Type: application/json` *and* verifies that strictly, no simple-request primitive can forge it, because JSON is not a simple content type and the preflight will fail on a cross-origin page without CORS permission. The content-type deep dive covers the parser differentials that sometimes reopen this.
- A required custom header (for example `X-Requested-With` genuinely enforced, or any application-specific header) has the same preflight effect. This is why "require a custom header" is a real defence for APIs — and why the test is to check the header is *required*, not merely *usually present*.

### State-changing GET

> [!WARNING]
> The HTTP specification is unambiguous: GET is a safe method and must not change state. Applications violate this constantly, and every violation is a CSRF primitive that `SameSite=Lax` does not stop, because Lax deliberately sends cookies on top-level cross-site GET navigations.

Hunt for:

- "Action links" in the UI and in emails: `/account/disable`, `/item/delete?id=`, `/admin/approve?user=`, unsubscribe and confirm links that execute rather than render a confirmation form.
- Toggle endpoints: `GET /settings/notifications?enabled=false`.
- Endpoints that accept both methods because the framework routes by path alone, or because a handler reads merged request parameters regardless of method. Test by replaying the legitimate POST as a GET with the parameters moved to the query string.
- JSONP-style and callback endpoints that mutate, and legacy API versions kept alive beside the defended current version.

Proof for a GET flaw needs nothing more than an `<img>` for subresource delivery where cookies flow (no SameSite, or same-site), or a plain link / top-level navigation where they do not. Record which delivery the cookie policy required — that detail is the severity story.

### Referer and Origin validation probing

Some applications defend CSRF by checking where the request claims to come from. The test surface is the check's edge cases, not its happy path:

| Probe | What it tests | Vulnerable signal |
|---|---|---|
| Omit `Referer` entirely (proxy replay; note browsers limit how a real page suppresses it) | Missing-header fall-through | Request accepted with no header |
| Omit `Origin` on a POST | Same fall-through on the other header | Request accepted |
| `Referer` from a sibling subdomain | Host-match breadth | Accepted from any subdomain |
| `Referer` with the target host as a prefix of the attacker host (`target.example.attacker.test`) | Prefix string matching | Accepted |
| `Referer` with the target host in the path or query of the attacker URL | Substring matching | Accepted |
| `Origin: null` (sent for sandboxed iframes, some redirects, `file:` pages) | Null handling | Accepted |
| Spoofed `Referer` via a same-site open redirect or hosted page | Check trusts a host the attacker can write to | Accepted from attacker content on a trusted host |

Browser reality check: a cross-site page cannot set an arbitrary `Referer` or `Origin` header — both are forbidden headers controlled by the browser. Every row above therefore works either by making the header *absent*, by making its *browser-computed* value satisfy a sloppy check, or by placing attacker content where the computed value is trusted. A proxy replay with a hand-typed `Referer` proves the server *would* accept that value; it does not prove a browser can produce it. The report must say which of the two was demonstrated.

### Re-authentication and confirmation steps

Some sensitive actions require the current password, a confirmation click rendered by the real UI, or a step-up check. These reduce CSRF impact only if:

- The secret required is one the attacker cannot predict (a password qualifies; a username, email address, or any value visible in the UI does not).
- The confirmation is a server-side step bound to the session and the specific action, not a client-side dialog that the forged request can skip.
- The step cannot itself be forged — a password-confirmation endpoint without CSRF protection merely moves the target.

Test by forging the final action directly. If the server executes it without the confirmation step having occurred in that session, the step is decoration.

## Deep dive: the browser trust model and ambient authority

### Cookies are attached by address, not by intent

When a browser holds a cookie for a domain, it attaches that cookie to every request whose URL falls inside the cookie's `Domain` and `Path` scope and whose scheme satisfies the `Secure` attribute — regardless of which page, script, or subresource initiated the request. This behaviour, standardised in RFC 6265 and its successor draft RFC 6265bis, is called *ambient authority*: the credential travels with the request automatically, so possession of the channel is treated as proof of the principal's intent.

The Same-Origin Policy does not contradict this. The SOP restricts what a page may *read* from another origin and what it may *do* to another origin's DOM. It has never restricted what requests a page may *cause*. An `<img>` may point anywhere; a form may post anywhere; `fetch` in `no-cors` mode may post anywhere. The web platform deliberately allows cross-origin writes while restricting cross-origin reads, and CSRF is the security consequence of that asymmetry for any application that treats a write as authorised merely because it arrived authenticated.

### The three questions a server actually has to answer

For every state-changing request, a correct server establishes:

1. **Authentication** — whose credentials are these? (The cookie answers this.)
2. **Intent** — did that user mean to perform this action from this context? (Nothing in the base protocol answers this; the application must add a signal: a secret token, a same-site guarantee, a custom header that only same-origin code can add, or a Fetch Metadata policy.)
3. **Authorization** — is that user permitted to perform this action on this object? (A separate check; CSRF testing assumes it passes for the victim, because the victim is performing an action on their own account.)

CSRF is the exploitation of question 2 being silently assumed from question 1. Every defence in this skill is a mechanism for answering question 2, and every bypass is a demonstration that the mechanism's answer can be produced by an attacker who does not know the victim's secrets.

### Other ambient credentials

Cookies are the common case, not the only one:

- **HTTP Basic and Digest authentication.** The browser caches credentials per realm and attaches the `Authorization` header automatically to requests for that origin, including cross-site-triggered ones. There is no SameSite equivalent for the `Authorization` header; the defence must be tokens or header/origin checks.
- **TLS client certificates.** Presented during the handshake for the target origin regardless of the initiating page. Intranet applications behind certificate authentication are fully CSRF-exposed unless separately defended.
- **Network-position identity.** Applications that trust requests "because they come from inside the network" hand ambient authority to any page a user visits while inside that network — including pages that target router, printer, and appliance admin interfaces on private addresses.
- **Cached NTLM / Kerberos (SPNEGO) credentials** in enterprise browsers behave the same way for intranet origins.

When scoping an assessment, record which ambient credential applies. A finding written against cookies may understate the issue if the same application also accepts Basic auth with no SameSite-like mitigation at all.

### Why the attacker does not need to read the response

Beginners underrate CSRF because the attacker is blind. Experienced testers look for actions where blindness does not matter:

- **Deterministic writes.** "Set email to X" needs no feedback.
- **Attacker-observable side effects.** A password or email change is confirmed by attempting a login or a password reset with attacker-known values. A content post is confirmed by viewing the public page. A webhook or notification setting is confirmed when the attacker receives the traffic.
- **Idempotent retries.** The proof page can fire the forged request repeatedly or on every visit; the attacker does not need to know which attempt landed.
- **Error tolerance.** If the forged request fails because the victim was not logged in, nothing is lost. CSRF is cheap to attempt at scale, which is why per-victim reliability matters less than the absence of a real defence.

## Deep dive: token defences and their failure modes

### The synchronizer token pattern, stated precisely

The synchronizer token pattern (the OWASP Cheat Sheet's primary recommendation) works like this: the server generates a random value, binds it to the user's session, embeds it in every state-changing form (and exposes it to first-party JavaScript for API calls), and on every state-changing request compares the submitted value against the session's value using a constant-time comparison, rejecting the request if the value is missing or unequal.

The security argument is narrow and strong: the attacker can cause the victim's browser to send the victim's cookies, but cannot *read* any page from the target origin (SOP), therefore cannot learn the token, therefore cannot include the correct value in the forged request. Every failure mode below is a break in one clause of that argument.

### Failure mode 1 — token present, validation absent

The form renders a token; the handler never compares it. Detection is matrix rows 1–3: omit, empty, and junk tokens all succeed. Common causes: the token is emitted by a template helper while the validation middleware is registered for a different route group; a framework upgrade moved validation behind a flag; an API route was added outside the web middleware stack. This is the single most frequent token failure in real assessments.

### Failure mode 2 — validation present, binding absent

The server checks that the submitted token is *a* valid token — for anyone. The attacker logs into their own account, copies their own token, and embeds it in the proof page; the victim's browser submits the attacker's token with the victim's cookies and the server accepts. Detection is matrix row 6. Causes: tokens stored in a global pool, tokens derived from non-session data (a hash of a static secret and a timestamp with a wide acceptance window), or validation performed by a service that checks token *format and signature* but not the session the token was minted for. A signed token is not automatically a bound token: an HMAC over an empty or user-independent payload proves only that the server issued the token to *someone*.

### Failure mode 3 — token tied to the wrong lifecycle

Tokens minted per-request, per-session, and per-user behave differently:

- **Per-request tokens** that are also accepted after use, or that are issued predictably in sequence, weaken the model without obviously breaking it.
- **Per-session tokens** are the standard. They must rotate when the session rotates — above all at login — or a token planted or learned pre-authentication remains valid in the authenticated session (see login CSRF).
- **Per-user tokens** that persist across sessions and devices are long-lived secrets: any leak (below) has a long exploitation window, and matrix row 4 will show cross-session acceptance that the design must then defend as intentional.

### Failure mode 4 — double-submit cookie, done wrong

In the double-submit pattern the server sets the token as a cookie and expects the same value back in a form field or header; first-party JavaScript or the form reads the cookie value and submits it. The server compares the two copies. No server-side storage is needed, which is its appeal — and its trap:

- **The naive comparison proves nothing if the attacker can set the cookie.** Cookies can be set for a parent domain by any sibling subdomain. If the application (or any application on a sibling subdomain) lets an attacker plant a cookie value for the target's domain — through a cookie-setting endpoint, a subdomain the attacker controls, or an injection flaw — the attacker plants a known token cookie and submits the same known value in the body. Both copies match; neither came from the server. The OWASP Cheat Sheet's hardened variant therefore *signs* the token (HMAC with a server secret, bound to the session) so a planted value cannot validate.
- **Comparing the cookie to itself.** Some implementations read both values from locations the browser populates from the same cookie, or the framework echoes the cookie into the form automatically in a way a cross-site POST also triggers. Matrix row 12 detects this: a request carrying only the cookie must fail.
- **`HttpOnly` confusion.** A double-submit token cookie must be readable by first-party JavaScript to be submitted, so it cannot be `HttpOnly`. That is acceptable for a CSRF token (its job is unforgeability-by-knowledge, not XSS-resistance), but it means any XSS in the origin exposes the token — one more reason XSS and CSRF findings interact.

### Failure mode 5 — token leakage

A correctly bound token still fails if the attacker can learn the victim's value. Leakage paths to check:

- **Referer leakage.** If a page containing the token (in a form or a URL) loads third-party subresources or the user follows an external link, the full URL — token included, if the token is carried in URLs — can leave in the `Referer` header. Tokens belong in POST bodies and headers, never in GET URLs. Check the application's `Referrer-Policy` and whether any token-bearing page embeds third-party content.
- **Third-party resources on token-bearing pages.** Analytics, tag managers, and error trackers with DOM access can read form fields. This is a supply-chain observation: record which third-party scripts execute on pages that render tokens.
- **Token in responses readable cross-origin.** A token endpoint that returns the value with permissive CORS headers hands the token to any origin — converting a CORS misconfiguration into a full CSRF bypass. Test token endpoints for `Access-Control-Allow-Origin` behaviour explicitly.
- **Token reflected into an XSS or open-redirect chain.** Any flaw that lets the attacker read a target-origin page as the victim collapses the token model. Cross-reference findings rather than re-proving.

### Failure mode 6 — validation logic errors

- Accepting a missing token when the session "looks like an API client."
- Skipping validation for requests without an `Origin` header (non-browser clients send none — and so do some forged browser requests; see the header probing table).
- Validating only when a token field is present (an attacker simply omits it).
- Comparing with a non-constant-time, prefix, or case-insensitive comparison where the token alphabet makes partial matching meaningful.
- Validating on the UI route but not on the functionally identical API route, mobile route, or legacy route that shares the handler.

## Deep dive: SameSite in depth

### What SameSite actually promises

The `SameSite` cookie attribute (RFC 6265bis) instructs the browser when to attach a cookie to a request whose *site* differs from the site that set the cookie. A site is the scheme plus the registrable domain (effective TLD + 1) — so `app.example.com` and `api.example.com` are the same site, while `example.com` and `example.org` are different sites, and `http://example.com` and `https://example.com` are different sites under the schemeful model now used by major browsers.

| Value | Cross-site subresource / fetch / form POST | Cross-site top-level GET navigation | Cross-site top-level POST navigation | Same-site request (any context) |
|---|---|---|---|---|
| `Strict` | Withheld | Withheld | Withheld | Sent |
| `Lax` (default in Chromium browsers when no attribute is set) | Withheld | **Sent** | Withheld, except the Lax-Allow-Unsafe window below | Sent |
| `None` (requires `Secure`) | Sent | Sent | Sent | Sent |
| No attribute, pre-default browser or non-Chromium engine | Behaviour varies; historically sent everywhere | Sent | Sent | Sent |

SameSite is a browser-enforced, defence-in-depth control. It is not a substitute for tokens, for three structural reasons: it does nothing against same-site attackers, it deliberately permits cross-site top-level GET, and its coverage depends on every browser in the user population implementing the same model.

### The Lax default and what it does not do

Since Chrome 80 (2020), cookies without a `SameSite` attribute are treated as `Lax` by Chromium browsers. Testers must therefore distinguish three states that look identical in a form inspection: no attribute set (Lax by browser default — and *not* Lax in any engine that never adopted the default), an explicit `Lax`, and an explicit policy chosen by the application. Record the raw `Set-Cookie` header and name the browser used for the proof; a proof run in Chromium does not characterise behaviour in an embedded WebView with its own cookie policy.

### The Lax-Allow-Unsafe window (Lax + POST, two minutes)

Chromium's Lax default includes a temporary compatibility carve-out: a cookie set *without* an explicit `SameSite` attribute will still be sent on cross-site top-level POST requests for two minutes after the cookie is set. This exists to avoid breaking single-sign-on and payment-return flows that set a cookie and immediately receive a cross-site POST.

Testing consequences:

- A session cookie issued at login — with no explicit `SameSite` attribute — can be CSRF-able by POST for roughly the first two minutes of its life, even though the same proof fails minutes later. A tester who logs in, builds a proof slowly, and tests at minute ten will record a false all-clear.
- The window is attacker-relevant when the attacker can influence *when* the victim's cookie is set: a login CSRF that establishes a fresh session and immediately follows with a forged POST is the natural chain.
- An explicit `SameSite=Lax` attribute does **not** get the carve-out in Chromium — only the *defaulted* Lax does. "No attribute" and "Lax" are therefore different findings, and the report must state which was observed.
- Test protocol: log in, note the time, fire the POST proof immediately; then repeat after the window. Record both results and the cookie-set timestamp.

### Strict: stronger, and still not complete

`Strict` withholds the cookie from *all* cross-site requests, including top-level GET navigations. Costs and gaps:

- **Usability cost:** a user following a legitimate external link to the application arrives apparently logged out until a same-site navigation occurs. Applications respond by pairing a Strict session cookie with a looser secondary cookie — and the tester must check what the looser cookie alone authorises.
- **Same-site gap (the important one):** `Strict` does nothing at all against an attacker who can place content on *any* sibling subdomain. Every request from `evil.example.com` to `app.example.com` is same-site, so the cookie flows under Lax and Strict alike. See the sibling-subdomain treatment below.
- **Redirect gap:** a cross-site request to a same-site open redirect, or a same-site page that navigates onward, can launder the delivery context. Evaluate redirect chains as delivery vehicles, not only as their own finding.

### Sibling-subdomain attacks against SameSite

Because the site boundary is the registrable domain, SameSite's threat model explicitly trusts every subdomain equally. Real estates do not deserve that trust. For every target, inventory sibling subdomains and classify each:

| Sibling property | Why it matters for CSRF |
|---|---|
| Hosts user content (uploads served as HTML, preview/render services) | Attacker content served same-site can issue same-site form posts and fetches with full cookie flow |
| Has any XSS, however minor | Same-site script can read tokens and call the API directly — CSRF defences collapse into the XSS finding |
| Is a forgotten or dangling subdomain (takeover candidate) | Attacker gains a same-site origin outright |
| Sets cookies for the parent domain | Enables the double-submit planting attack and session-cookie injection |
| Runs a different, weaker application (old CMS, staging copy) | Its flaws inherit the main application's site trust |
| Reflects a redirect target | Launders cross-site delivery into same-site navigation |

A CSRF report against a `SameSite=Strict` application that never inventoried the subdomains has skipped the control's documented blind spot.

### Schemeful same-site and downgrade notes

Under schemeful same-site, `http://app.example.com` is cross-site with `https://app.example.com`. Two testing consequences: a proof delivered from an HTTP sibling does not demonstrate what an HTTPS sibling can do (and vice versa), and any flow that sets session cookies over HTTP or redirects through HTTP deserves explicit attention, because cookie scope and site computation interact there. Record the scheme of both the delivery origin and the target URL in every proof.

### Redirect chains as delivery

Redirects change the request's context mid-flight:

- A cross-site GET to the target that answers with a redirect to a state-changing GET endpoint: the second request is a same-site navigation from the browser's perspective in the ways that matter for cookie attachment in several engines — test the chain as delivered, not each hop in isolation.
- A same-site open redirect used as the proof's first hop converts attacker delivery into same-site delivery.
- A POST that redirects (307/308 preserve method and body; 301/302/303 convert to GET in browsers) can move parameters from a defended POST surface onto an undefended GET surface. Observe the final request that reaches the handler.

The rule for all three: the unit of testing is the whole chain exactly as a victim's browser would traverse it.

## Deep dive: login CSRF

Login CSRF forges the one request testers most often forget: the login itself. The victim is not yet authenticated to the target, so the usual reasoning — "there is no session to abuse" — inverts. The forged login authenticates the victim's browser to the *attacker's* account. The victim then uses the application believing they are in their own account, and everything they enter or generate lands where the attacker can read it later.

The canonical chain:

1. The attacker creates an ordinary account on the target.
2. The proof page auto-submits the target's login form with the *attacker's* credentials from the victim's browser. The server sets a session cookie for the attacker's account in the victim's browser.
3. The victim, now silently logged in as the attacker, uses the site: enters personal data, saves payment details, uploads documents, links other accounts, or generates content — depending on the application, any of these may be recoverable by the attacker logging in normally afterwards.
4. Variants with sharper teeth: logging the victim into an account the attacker controls on a service where later activity is sensitive by design (search history, health or finance portals, support desks where the victim may disclose credentials or personal data to "support" inside the session).

Why login CSRF survives defences that protect the rest of the application:

- Pre-authentication endpoints are routinely exempted from token middleware, because the token is assumed to be a property of an established session.
- The login response *sets* a fresh cookie, which interacts with the Lax-Allow-Unsafe window: a session created by a forged login may, for two minutes, accept cross-site POSTs that a long-established session would not.
- OAuth and SSO return flows involve cross-site POSTs and redirects by design, so blanket blocking of cross-site posts to authentication endpoints is genuinely hard for the application — which is why the correct defence is a per-flow unpredictable value (the OAuth `state` parameter is precisely a CSRF token for the login flow) and why its absence or non-validation is a finding in its own right.

Testing protocol:

1. Capture the legitimate login request. Note every field, including hidden ones, and whether any value is unpredictable per attempt.
2. Build the auto-submit proof with the attacker's credentials (see the PoC deep dive). Visit it in a clean browser profile with no existing session.
3. Confirm the resulting session belongs to the attacker's account by visiting the application and reading the account identity from the UI.
4. Record what a victim could plausibly do in that session that benefits the attacker on *this* application. Generic "could be logged in as attacker" claims without an application-specific consequence are weak findings.
5. Check the adjacent pre-auth surface with the same rigour: registration, password-reset request, email-change confirmation links that act on GET, and SSO initiation and callback endpoints (missing or unvalidated `state`).

Defence summary for the report: an unpredictable, session-bound token (or equivalent `state` value) on the login form, validated before credentials are processed; session identifier rotation at authentication; and no exemption of pre-auth endpoints from the application's CSRF middleware.

## Deep dive: content-type tricks and simple requests

### The simple-request contract

A cross-origin request avoids a CORS preflight — it is simply sent — when all of the following hold (the Fetch standard's "simple request" conditions, now termed CORS-safelisted requests):

- Method is GET, HEAD, or POST.
- Every header is CORS-safelisted (in practice: no custom headers; `Content-Type` restricted to the three values below; a small set of benign headers).
- `Content-Type`, if set, is exactly one of `application/x-www-form-urlencoded`, `multipart/form-data`, or `text/plain`.

The CSRF consequence: any state-changing endpoint that can be driven through this contract can be driven from any origin, subject to cookie policy. Any endpoint that demands more — a JSON content type, a custom header — forces a preflight, and a cross-origin page that cannot pass the preflight cannot send the request at all. Content-type handling is therefore a CSRF boundary, and parser differentials are CSRF bypasses.

### Forging JSON-shaped bodies with text/plain

An HTML form with `enctype="text/plain"` produces a body with a predictable, attacker-influenceable shape. For a field named `N` with value `V`, the body contains a line of the form:

```text
N=V
```

Field names and values cannot contain raw `=` or newlines without encoding consequences, but by choosing the split point carefully the attacker controls one `=` sign's position and can embed quotes, braces, colons, and commas freely. The classic construction names the field so that name + `=` + value parses as JSON once the server is induced to treat the body as JSON:

```html
<form action="https://target.example/api/profile" method="POST" enctype="text/plain">
  <input type="hidden" name='{"displayName":"pwned","x":"' value='"}'>
</form>
```

The submitted body is:

```text
{"displayName":"pwned","x":"="}
```

That is valid JSON: an object whose `x` property has the value `"="}`-completed string — in this construction the value field supplies the closing quote and brace, and the `=` from the name/value separator lands *inside* the string value of `x`. The extra property is ignored by most JSON binders. The forgery succeeds only if the server parses the body as JSON despite the `Content-Type: text/plain` header. That happens more often than designers expect:

- Frameworks that bind the body by inspecting its first character or by trying parsers in sequence.
- Handlers that read the raw body and call a JSON parser unconditionally.
- APIs fronted by a gateway that normalises or ignores content type before routing.
- Endpoints that accept "JSON or form" through a permissive parser for client convenience.

Test protocol: send the construction, then verify server-side state. Also test the honest variants — true `application/json` (expect a preflight failure from a browser; a proxy success here proves nothing about browsers) and form encoding against the same endpoint. Report which content type the *browser* used and which parser the *server* applied; the differential is the finding.

### Form-encoding a JSON API

The mirror-image trick: many JSON APIs also bind form-encoded bodies, because the underlying framework merges request parameters from query string, form body, and sometimes JSON into one parameter map. If the handler reads `displayName` from that merged map, a plain `application/x-www-form-urlencoded` form post — the simplest primitive of all — drives the "API" endpoint, token and header assumptions notwithstanding. Test every API endpoint with a form-encoded replay before concluding its content type protects it.

### Multipart specifics

`multipart/form-data` is simple-request eligible and fully form-constructible, including file fields with attacker-chosen filenames and content:

- Endpoints that accept an avatar, document, or import file by multipart POST are forgeable in full, including the file payload — relevant where the stored file later renders in an admin or victim context (the CSRF-to-stored-content chain).
- A `fetch` with a `FormData` body sends multipart with a browser-generated boundary; a hand-written form gives the attacker filename and per-part `Content-Type` control. Choose the primitive that matches the endpoint's parser expectations.
- Parsers differ on duplicate part names, missing boundaries, and oversized parts. Where a token is carried as a multipart field, test omission and duplication here too — the token matrix applies per content type, not once per endpoint.

### What does not work, stated plainly

- A cross-site page cannot set `Content-Type: application/json` without a preflight. Claims of "CSRF with JSON" must name the mechanism: parser differential, same-site delivery, permissive CORS that also exposes the token, or a non-browser client. If none applies, there is no browser CSRF.
- A cross-site page cannot add an `Authorization: Bearer` header from the victim's storage — it does not have the value. Header-authenticated APIs are not CSRF-vulnerable through the victim's browser unless the credential is itself ambient (Basic, certificates, cookies by another name).

## Deep dive: CSRF against cookie-authenticated APIs

Modern single-page applications call JSON APIs with the session cookie plus first-party JavaScript that attaches a token or custom header. Testers sometimes conclude "API, therefore no CSRF." The correct conclusion is narrower: *that call pattern* is not forgeable. The API's full acceptance surface is the test target:

| API property to test | Forgeable if | Test |
|---|---|---|
| Requires a custom header on mutations | Header is checked only when present, or a parallel route omits the check | Replay without the header at the proxy; then via a simple-request primitive |
| Requires `Content-Type: application/json` strictly | A permissive parser accepts form or text/plain equivalents | Content-type constructions from the previous deep dive |
| Token in a header (`X-CSRF-Token`) | Token endpoint leaks the value cross-origin, or the token is unbound | CORS check on the token endpoint; matrix row 6 |
| Cookie is `SameSite=Lax`/`Strict` | A sibling subdomain can host the delivery, or a GET mutation exists | Subdomain inventory; method-flexibility replay |
| Separate API host (`api.example.com`) | API host is same-site with a content-hosting sibling; CORS is permissive for reads but the write path is simple | Simple-request POST to the API host from the attacker origin and from a sibling |
| Bearer tokens in `localStorage` plus a cookie fallback | The cookie fallback path exists for legacy clients and accepts mutations | Replay with cookie only, no `Authorization` header |
| GraphQL endpoint over POST | It also answers GET with a `query` parameter, or accepts form-encoded `query` fields — mutations included | Replay the mutation as GET and as form POST; many GraphQL stacks historically allowed both |
| Batch / bulk endpoints | The batch envelope is form- or text/plain-parseable | Shape the envelope through the text/plain construction |

Two API-specific notes:

- **GET-based mutations in APIs** are common in internal and mobile-facing APIs ("`GET /api/v1/device/restart`") because non-browser clients are assumed. Browsers do not care what the designer assumed; an `<img>` tag reaches the endpoint with the user's cookies wherever cookie policy allows.
- **Version and channel skew** is where API CSRF lives: the web UI's routes get the framework's CSRF middleware; the mobile API, the v1 compatibility layer, and the webhook-replay or admin API frequently do not. Enumerate API surfaces independently of the UI surface in Phase 1.

## Deep dive: cross-site WebSocket hijacking (CSWSH)

WebSocket connections begin as an HTTP GET handshake with an `Upgrade` header. The Same-Origin Policy does not govern WebSocket connections: any origin's script may open a socket to any host, and — decisively — the browser attaches the target's cookies to the handshake whenever cookie policy allows, because the handshake is an ordinary HTTP request. If the server authenticates the socket *only* by those cookies and never validates the `Origin` header of the handshake, an attacker page can open a fully functional socket *as the victim*: sending commands and, unlike classic CSRF, reading every response. This is cross-site WebSocket hijacking, and its impact is typically worse than the equivalent HTTP CSRF because the channel is bidirectional and long-lived.

Testing protocol:

1. Identify socket endpoints and capture a legitimate handshake: URL, cookies sent, `Origin` header value, any token in the URL or first message, and the subprotocol negotiated.
2. From an attacker origin, open the socket with the victim test account's browser profile (script in the PoC deep dive). Observe whether the handshake succeeds (HTTP 101) cross-origin.
3. If it succeeds, send the application's ordinary read command first and confirm victim data returns to the attacker page. Then, within scope, confirm one state-changing command.
4. Characterise the defence precisely: is `Origin` checked (exact match, allow-list, absent-header behaviour)? Is a token required — in the URL (leakage-prone), in the first frame (must be unpredictable and bound), or as a cookie alone (which proves nothing)? Is authentication actually the `Authorization` header set by first-party code (not forgeable cross-origin, therefore not CSWSH)?
5. Apply the SameSite analysis to the handshake: it is a GET subresource-style request from the socket's perspective — under `Lax`, cross-site socket handshakes generally do *not* receive cookies, which mitigates CSWSH from cross-site origins but not from same-site siblings. Record the cookie attributes and the delivery site relationship for the result, as with HTTP.

Defences to name in the report: strict `Origin` validation on the handshake, an unpredictable session-bound token presented in the handshake or first frame, and — as depth only — SameSite cookies. "WebSockets are not subject to CORS" is a statement about the platform, not a defence.

## Deep dive: impact chains

A single forged request is rarely the end of the story. Severity lives in the chain. Build chains explicitly, prove each link on test accounts, and label any link that is reasoned rather than demonstrated.

### Email or password change to full account takeover

The highest-value single-action chain:

1. Forge a change of the account's email address to an attacker-controlled address. Preconditions to check: does the endpoint require the current password (if so, this chain is closed and the finding's impact drops — record that honestly), and does it require confirmation via the *old* address (a control that, if present and enforced server-side, breaks the chain)?
2. From the attacker's own browser, run the ordinary password-reset flow for the victim's account. The reset link now goes to the attacker's mailbox.
3. Set a new password. The attacker now holds the account with its history, saved data, and privileges — a complete takeover achieved with one forged request and one legitimate feature.

The direct variant — forging a password change to an attacker-known password — requires the endpoint to accept a new password without the current one. Test both endpoints; report which link of which chain held.

### CSRF to stored XSS through administrative and profile actions

Forged actions that *store* content convert a blind write into a later execution in a more privileged context:

- Forge an administrator (or trick a privileged victim) into creating or editing content — an announcement, a template, a product description, a support reply macro — whose rendering is not fully encoded in an admin or helpdesk view. The stored payload then executes for staff.
- Forge a profile-field change (display name, bio, signature) on a victim whose fields render in a moderator queue. The CSRF delivers the payload; the XSS fires in the moderator's browser; the report should file the XSS as primary if the encoding flaw is the root cause, with the CSRF as the delivery vector that removes the attacker's need for an account in good standing.
- The honest boundary: if the stored field is correctly encoded everywhere it renders, the chain ends at "attacker can set a field's text" — an integrity note, not an XSS chain. Prove the render before claiming the chain.

### Privilege and trust chains

- **Admin creation / role grant.** One forged request by an admin victim that creates an attacker account with privileges is a complete compromise of the application's trust boundary. Interaction requirement (an admin must visit the page) shapes likelihood, not impact.
- **Security-setting downgrade.** Forging the disabling of two-factor authentication, the addition of an attacker API key, the enrolment of an attacker authenticator, or the widening of a session's scope converts CSRF into persistent access that survives the victim changing their password.
- **Financial and transactional actions.** Transfers, purchases, payout-detail changes, and address changes are single-request valuable. Payout-detail change followed by a legitimate scheduled payout is the financial analogue of the email-change chain: the second step is the application's own.
- **Social and reputational actions.** Posting, messaging, following, voting, or endorsing as the victim borrows the victim's reputation. Impact is real but must be argued per application, not asserted generically.

### Self-CSRF, treated honestly

Self-CSRF — a flaw forgeable only against the attacker's own account, because the action requires a secret, a context, or an object only the account holder has — is not exploitable against other users as it stands. Report it as a defence-in-depth observation, and then check the three converters before closing it:

1. **Login CSRF conversion:** can the attacker first log the victim into the attacker's account, making "self" actions land in a session the victim is using? If yes, it was never only self-CSRF.
2. **Stored delivery:** does the self-action store content that other users or staff later render or act on?
3. **Support and social engineering:** can the resulting state (a changed setting, a generated link, a merged account) be handed to a victim or to support as part of a plausible flow?

If none applies, the honest severity is low or informational, and saying so plainly is what keeps the report's high-severity claims credible.

## Deep dive: working proof-of-concept forms

Every proof below is a complete HTML document. Serve it from the attacker origin recorded in the scope, open it in a browser profile logged in as the victim test account, and verify the effect server-side. Replace only the target URL and the field names/values with those captured in Phase 1. Do not add proxy edits to the proof run itself.

### PoC 1 — Classic auto-submitting POST form (hidden iframe)

The workhorse. The form targets a hidden iframe so the victim stays on the attacker page and sees nothing change.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Proof of concept — POST CSRF</title>
</head>
<body>
<iframe name="hidden" style="display:none"></iframe>
<form id="poc" action="https://target.example/account/email" method="POST" target="hidden">
  <input type="hidden" name="email" value="attacker@proof.example">
</form>
<script>
  document.getElementById('poc').submit();
</script>
</body>
</html>
```

Notes: works when the endpoint needs no token (or a broken one), accepts form encoding, and the session cookie flows on a cross-site POST — that is, `SameSite=None`, no attribute in a non-defaulting engine, the Lax-Allow-Unsafe window for a top-level variant, or same-site delivery. If the cookie is `Lax`/`Strict` and none of those applies, this proof *should* fail; that failure is evidence about SameSite, recorded as such.

### PoC 2 — State-changing GET via subresource and via navigation

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Proof of concept — GET CSRF</title>
</head>
<body>
<!-- Subresource delivery: fires on page load, needs cookies on subresource GETs -->
<img src="https://target.example/admin/users/42/role?role=admin" alt="">
<!-- Top-level delivery for SameSite=Lax: use a link the victim clicks, or
     window.location in a real engagement-shaped proof
     <a href="https://target.example/account/notifications?enabled=false">Continue</a> -->
</body>
</html>
```

Notes: keep the two deliveries distinct in the evidence. The `<img>` variant proves subresource cookie flow; the link variant proves the Lax top-level GET behaviour. They support different severity claims.

### PoC 3 — Login CSRF

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Proof of concept — login CSRF</title>
</head>
<body>
<iframe name="hidden" style="display:none"></iframe>
<form id="poc" action="https://target.example/login" method="POST" target="hidden">
  <input type="hidden" name="username" value="attacker-test-account">
  <input type="hidden" name="password" value="attacker-test-password">
</form>
<script>
  document.getElementById('poc').submit();
</script>
<p>After this page loads, visit the target application: the browser is
   authenticated as the attacker's test account.</p>
</body>
</html>
```

Notes: run this in a profile with no existing target session. Use only test credentials created for the engagement, never real ones, and never in a report's public evidence — redact the password value in the archived copy and keep the working copy under the engagement's evidence-handling rules.

### PoC 4 — JSON-shaped body via text/plain form

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Proof of concept — text/plain JSON forgery</title>
</head>
<body>
<iframe name="hidden" style="display:none"></iframe>
<form id="poc" action="https://target.example/api/profile" method="POST"
      enctype="text/plain" target="hidden">
  <input type="hidden" name='{"displayName":"csrf-proof","ignored":"' value='"}'>
</form>
<script>
  document.getElementById('poc').submit();
</script>
</body>
</html>
```

The transmitted body is `{"displayName":"csrf-proof","ignored":"="}` with `Content-Type: text/plain`. Success proves the API parses JSON regardless of the declared content type. Record the raw request from the browser (via a logging proxy in observe-only mode) so the report shows the differential rather than asserting it.

### PoC 5 — Script-driven simple request with fetch

Useful where a form cannot express the needed field structure, or to prove the point in an SPA-shaped target. `no-cors` makes the response opaque — the state change, verified afterwards, is the evidence.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Proof of concept — fetch CSRF</title>
</head>
<body>
<script>
  fetch('https://target.example/api/settings', {
    method: 'POST',
    mode: 'no-cors',
    credentials: 'include',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: 'notifications=off&marketing_opt_in=false'
  });
</script>
</body>
</html>
```

### PoC 6 — Cross-site WebSocket hijacking check

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Proof of concept — CSWSH</title>
</head>
<body>
<pre id="log"></pre>
<script>
  const log = (m) => { document.getElementById('log').textContent += m + '\n'; };
  const ws = new WebSocket('wss://target.example/socket');
  ws.onopen = () => {
    log('handshake accepted from cross-origin page');
    ws.send(JSON.stringify({ type: 'list_notifications' }));
  };
  ws.onmessage = (e) => { log('received as victim: ' + e.data); };
  ws.onerror = () => { log('handshake or socket error'); };
</script>
</body>
</html>
```

Notes: a successful open plus victim data in `onmessage`, from a page on a different origin in a browser profile holding only the victim test session, is the finding. Adapt the first message to the application's real protocol captured in the CSWSH testing protocol.

### Proof hygiene for all PoCs

- One proof page per claim. A page that fires five forgeries at once cannot attribute any single state change.
- The page must be self-contained: no target-origin resources, no external scripts whose failure could silently disable the proof.
- Archive the exact served source (hash it), the browser and version, the cookie attributes observed in that profile, timestamps, and the before/after application state. Burp Suite's CSRF PoC generator (Engagement tools on a captured request) produces the form-based variants quickly; generated or hand-written, the archived source is what the reader replays.

## Tooling

> [!TIP]
> Capability first, tools second. The capabilities this methodology needs are: capturing and replaying legitimate requests with one property changed at a time; observing exactly what a browser sends and which cookies it attaches in each delivery context; generating form-based proof pages from captured requests; and inspecting cookie attributes, request initiators, and redirect chains. Any toolset that provides those honestly is sufficient.

| Capability | Tool | How it is used in this skill |
|---|---|---|
| Intercept, replay, single-variable mutation | Burp Suite Proxy and Repeater (or an equivalent intercepting proxy) | Phase 2 matrix work: token, method, content-type, and header variations against the legitimate request |
| Proof-page generation | Burp Suite — right-click a captured request → Engagement tools → Generate CSRF PoC | Produces the auto-submitting form for PoC 1; choose the auto-submit option, then archive and trim the generated page to the self-contained minimum |
| Cookie and request inspection | Browser developer tools — Application/Storage panel (cookies with attributes), Network panel (initiator, cookies sent, redirect chain) | Phase 1 cookie record; Phase 3 delivery verification; distinguishing subresource from navigation cookie flow |
| Browser-profile isolation | Separate browser profiles or containers per test account | Keeps victim, attacker, and unauthenticated control sessions distinct; prevents cross-contaminated proofs |
| Handshake inspection | Browser developer tools Network panel (WS filter) plus the proxy's WebSocket history | CSWSH protocol: handshake headers, `Origin` handling, first-frame authentication |
| Before/after state capture | The target application's own UI and API, screenshotted or saved as raw responses | The state change is the finding; tool output is supporting material only |

Working notes:

- Generate the PoC from the *captured legitimate request*, not from memory of the form. Field names, hidden fields, and parameter order in the generated page then match the server's expectations, and any subsequent failure is attributable to the defence rather than to a malformed proof.
- Use the proxy in observe-only mode during browser proof runs. If a request was edited in flight, the run is a proxy demonstration and must be repeated cleanly before it can support a finding.
- Check the Network panel's cookie view rather than assuming attachment: for each proof, record which cookies the browser actually sent in that delivery context. SameSite conclusions drawn without this check are guesses.
- Scanner CSRF modules (including Burp Scanner's) are lead generators. They reliably notice missing tokens; they do not run the token behaviour matrix, do not reason about SameSite delivery contexts, and do not verify state changes on test accounts. No finding in this skill rests on a scanner alert.

## Evidence & reporting

Use the Evidence → Finding → Path format for every result.

Evidence: the raw, reproducible artifacts.

- The recorded scope and authorization, the test accounts used, and the attacker origin the proofs were served from.
- The legitimate baseline request for each forged endpoint, and the session cookie's full attribute set as observed in the proof browser profile.
- The proof page source exactly as served (with test credentials redacted in the distributed copy), the browser name and version, and timestamps for the cookie-set moment where the Lax-Allow-Unsafe window is relevant.
- The before-state and after-state of the victim test account, captured from the application itself, showing the forged change and nothing else.
- The token behaviour matrix, completed per endpoint, and the delivery-context record: which cookies the browser actually sent for the successful proof.
- The negative control result: the same proof with the victim logged out (and, where available, with the defence correctly configured) producing no change.

Finding: the interpreted result, written once per forgeable action.

- Title naming the action and the failed defence, for example: "Cross-Site Request Forgery in the email-change endpoint — token issued but not validated."
- Location: method, path, parameters, content type used by the proof, and the authentication context (role of the victim account required).
- Defence analysis: which control was expected (token, SameSite, header check), which was present, and the precise reason it did not stop the forgery, tied to a matrix row, a SameSite rule, or a parser differential.
- Interaction required: none (page visit), a click, a fresh-login window, or a same-site visit — stated plainly, because it shapes likelihood.
- Impact: the proven state change first, then the demonstrated chain (for example to account takeover), with any reasoned-but-unproven link labeled as reasoned.
- Severity rationale tied to the action's value, the exposed population, and the breadth of the defence failure — one endpoint, one route group, or the application's whole CSRF layer.

Path: the attack path and the remediation path.

- Entry point and prerequisites: a page visit by a user with a live session of the stated role, plus any timing or same-site condition the proof needed.
- Steps at a high level: deliver the proof page, the browser attaches the ambient credential, the server executes the action, the attacker confirms or harvests the effect through the stated second step.
- Blast radius: sibling endpoints sharing the handler, middleware gap, or cookie policy; sibling subdomains that inherit the site trust.
- Fix path: the specific control per Defence notes, the sibling locations to audit, and the retest steps that will prove the fix.
- Retest record: date, tester, original proof replayed, variants tried (matrix rows, delivery contexts, content types), and pass or fail outcome.

Redaction rules: remove session cookie values, real tokens, and test-account passwords from distributed evidence; keep unredacted originals only where the engagement rules require them and store them as directed. A redacted proof must remain replayable in structure — redact values, not field names or shapes.

## Defence notes

For developers and for validating fixes. The OWASP CSRF Prevention Cheat Sheet is the reference model; the notes below are its operational form, ordered by reliance.

- **Use a synchronizer token as the primary control.** Generate a cryptographically random token per session (or per request for sensitive actions), bind it to the session server-side, embed it in forms and expose it to first-party JavaScript through a safe channel, and validate it on every state-changing request with a constant-time comparison. Reject missing and empty values identically to wrong values. Rotate tokens when the session rotates, above all at login.
- **If double-submit is used, sign it.** The token cookie must carry an HMAC (or equivalent) over a value bound to the session, so an attacker who can plant cookies from a sibling subdomain cannot mint a matching pair. Never deploy the naive compare-two-copies version on a domain with subdomains you do not fully control.
- **Set `SameSite` deliberately, as depth, not as the control.** `Lax` is the floor for session cookies; `Strict` where the user experience allows it. Always set the attribute explicitly — relying on a browser's Lax default imports the Lax-Allow-Unsafe window and varies by engine. Pair with tokens; SameSite alone leaves GET mutations, same-site attackers, and non-implementing clients uncovered. Any cookie that must be `SameSite=None` for a legitimate cross-site flow should not, by itself, authorize sensitive state changes.
- **Require a custom header on API mutations** (or verify the content type strictly) so that state-changing API calls cannot be expressed as simple requests. Then verify the requirement is enforced when the header is absent, not merely present in the official client.
- **Validate `Origin`, falling back to `Referer`, as an additional layer** on state-changing endpoints: exact-match against an allow-list of the application's own origins, and reject — do not allow — when both headers are absent on requests that should come from a browser. Substring and prefix matching are bypasses waiting for a subdomain.
- **Use Fetch Metadata as a policy layer where supported:** reject state-changing requests whose `Sec-Fetch-Site` is `cross-site` (allowing `same-origin`, and handling `same-site`/`none` according to the application's real navigation patterns), per the resource-isolation policy model. It is cheap, header-based, and independent of token plumbing — and, like SameSite, it is depth behind tokens, not a replacement.
- **Never change state on GET.** Safe methods must be safe. Move the action behind a POST form (with a token), and make confirmation links render a form rather than execute.
- **Protect the login flow.** Issue and validate an unpredictable value on the login form (and the OAuth `state` parameter on SSO flows), and rotate the session identifier at authentication.
- **Validate `Origin` on WebSocket handshakes** and require a session-bound token for socket authentication; cookies alone are not socket credentials.
- **Keep tokens out of URLs**, set a restrictive `Referrer-Policy` on token-bearing pages, and do not expose token values through CORS-readable endpoints.
- **Re-authenticate for the most sensitive actions** (credential changes, payout changes, security-setting changes) with the current password — a secret the forged request cannot supply — in addition to, not instead of, the token.
- **Audit the whole surface on every fix:** all methods, content types, API versions, pre-auth endpoints, and sibling routes that share the handler. CSRF fixes applied to the reported route only are the norm; so are the bypass reports that follow them.

## Common mistakes

- Declaring CSRF from a missing token alone, without a browser proof and a verified state change on a test account.
- Building the "proof" by replaying requests in a proxy with hand-edited headers — demonstrating the proxy's abilities, not a browser's.
- Testing only in one delivery context: a POST form proof fails under `SameSite=Lax`, and the tester reports "not vulnerable" while a GET variant or a same-site variant succeeds.
- Logging in, waiting, and then testing — missing the two-minute Lax-Allow-Unsafe window that a fresh login would have exposed.
- Treating "no `SameSite` attribute" and "`SameSite=Lax`" as the same observation; they differ exactly in that window and in non-Chromium engines.
- Forgetting sibling subdomains, then certifying a `Strict` deployment that any same-site content host defeats.
- Running the token matrix once for "the application" instead of per endpoint, and missing the one route registered outside the middleware.
- Claiming JSON APIs are immune without testing form-encoded and text/plain parser differentials.
- Ignoring login CSRF because "there is no session yet," and ignoring WebSocket handshakes because "WebSockets have no CORS."
- Demonstrating on an account the tester cannot restore, or letting a proof page remain reachable where a real user could trigger it.
- Reporting self-CSRF at the severity of a cross-user flaw — or discarding it without checking the login-CSRF and stored-delivery converters.
- Filing every bypass variant as a separate finding instead of one finding with a defence-failure analysis and a variant table.
- Stating impact as "attacker can perform any action" when the proof covers one action; or, symmetrically, rating an email-change-to-takeover chain as a minor integrity issue because the first request looked small.


## Worked walkthrough: token defence proven in a tester-owned lab

> [!NOTE]
> A CSRF proof is a state change, not a request. This lab makes the
> discipline concrete: the forged request is rejected, the legitimate
> request succeeds, and the final state is read back through the
> application itself.

Save as `csrf_lab.py`. It holds one piece of state
(`display_name`), issues a session-bound token on `GET`, and accepts
`POST` changes only with that token — the synchronizer pattern in
its smallest honest form.

```python
#!/usr/bin/env python3
"""Tester-owned CSRF lab: state change requires a session-bound token."""
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
STATE = {"display_name": "lab-original"}
TOKEN = secrets.token_urlsafe(24)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = f"display_name={STATE['display_name']} token={TOKEN}\n".encode()
        self.send_response(200); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        if form.get("csrf_token", [""])[0] != TOKEN:
            body = b"rejected: bad token\n"; code = 403
        else:
            STATE["display_name"] = form.get("display_name", [""])[0]
            body = b"updated\n"; code = 200
        self.send_response(code); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
if __name__ == "__main__":
    print("lab token:", TOKEN, flush=True)
    HTTPServer(("127.0.0.1", 18082), H).serve_forever()
```

```bash
python3 csrf_lab.py > csrf.log 2>&1 &
sleep 1
TOKEN=$(sed -n 's/lab token: //p' csrf.log)
# Forged cross-site shape: state-changing POST, no token
curl -s -w " [%{http_code}]\n" -X POST \
  -d "display_name=changed-by-forge" http://127.0.0.1:18082/profile
# Legitimate same-site shape: same POST with the session token
curl -s -w " [%{http_code}]\n" -X POST \
  -d "display_name=lab-updated&csrf_token=$TOKEN" \
  http://127.0.0.1:18082/profile
# Read the state back: only the legitimate change landed
curl -s http://127.0.0.1:18082/profile | cut -d' ' -f1
kill %1
```

Expected results, verified against this exact code: `403` with
`rejected: bad token` for the forged shape, `200 updated` for the
token-bearing shape, and `display_name=lab-updated` on read-back. On
a real target, replace the lab token with the application's own
defence and run the token behaviour matrix per endpoint: absent,
empty, wrong-session, and replayed tokens, plus the delivery
contexts that change cookie behaviour (subresource vs navigation,
GET vs POST, explicit `SameSite` vs browser default, sibling
subdomain). A negative control — the same proof with the victim
logged out — must produce no state change before any finding is
filed.

## Self-check

Before closing any CSRF work, confirm every item:

- [ ] Target, scope, permission, test accounts, side-effect limits, and stop conditions were recorded before the first proof was hosted.
- [ ] Every state-changing endpoint in scope was inventoried, including GET-reachable actions, pre-auth endpoints, API variants, and WebSocket handshakes.
- [ ] The session cookie's attributes were recorded from the raw `Set-Cookie` header and the proof browser's cookie view.
- [ ] The token behaviour matrix was completed per endpoint, not once per application.
- [ ] Each proof ran from a genuinely cross-origin page (and, for SameSite claims, a genuinely cross-site one), in a clean profile, with no proxy edits in flight.
- [ ] Each claimed finding shows a server-side state change on a test account, verified through the application itself.
- [ ] A negative control (logged-out victim) produced no state change for every proof.
- [ ] SameSite delivery contexts were distinguished: subresource vs navigation, GET vs POST, explicit attribute vs browser default, and the Lax-Allow-Unsafe timing where relevant.
- [ ] Sibling subdomains were inventoried and their effect on SameSite and double-submit conclusions recorded.
- [ ] Content-type differentials (form, text/plain-shaped JSON, multipart) were tested against API endpoints before any "not forgeable" conclusion.
- [ ] Login CSRF and the SSO `state` parameter were tested separately from authenticated CSRF.
- [ ] Self-CSRF candidates were labeled as such and checked against the three converters before severity was assigned.
- [ ] Impact separates the proven state change from the demonstrated chain, and labels any reasoned link as reasoned.
- [ ] Evidence follows Evidence → Finding → Path, with proof sources archived and secrets redacted.
- [ ] Retest steps cover the original proof, its matrix and delivery variants, and sibling endpoints sharing the handler or middleware.

## Sources & references

Primary references consulted for the technique details in this skill. The standards and cheat sheets are the authority for defence behaviour; the testing references are the authority for methodology.

- OWASP — Cross-Site Request Forgery Prevention Cheat Sheet. The defence model used throughout: synchronizer tokens, signed double-submit cookies, SameSite, custom headers, and Fetch Metadata. https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
- OWASP — Testing for Cross Site Request Forgery (WSTG-SESS-05), OWASP Web Security Testing Guide. The testing methodology this skill's workflow follows. https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/06-Session_Management_Testing/05-Testing_for_Cross_Site_Request_Forgery
- CWE-352 — Cross-Site Request Forgery (CSRF). MITRE. The weakness definition this skill's findings map to. https://cwe.mitre.org/data/definitions/352.html
- PortSwigger Web Security Academy — Cross-site request forgery (CSRF). Lab-backed treatment of token bypasses, SameSite bypasses, Referer validation flaws, and login CSRF. https://portswigger.net/web-security/csrf
- PortSwigger Web Security Academy — SameSite cookies and the schemeful same-site model, including Lax-Allow-Unsafe behaviour and sibling-subdomain bypasses. https://portswigger.net/web-security/csrf/bypassing-samesite-restrictions
- RFC 6265bis — Cookies: HTTP State Management Mechanism (IETF draft, incorporating the SameSite model from RFC 6265bis / the Incrementally Better Cookies work). Cookie sending rules and the `SameSite`, `Secure`, and `__Host-`/`__Secure-` prefix definitions. https://datatracker.ietf.org/doc/html/draft-ietf-httpbis-rfc6265bis
- Fetch Metadata Request Headers — W3C / web.dev resource isolation policy material: `Sec-Fetch-Site`, `Sec-Fetch-Mode`, and the policy pattern used in the Defence notes. https://www.w3.org/TR/fetch-metadata/ and https://web.dev/articles/fetch-metadata
- WHATWG Fetch Standard — the CORS-safelisted ("simple") request conditions that define which cross-origin requests are sent without a preflight. https://fetch.spec.whatwg.org/
- OWASP — Cross-Site WebSocket Hijacking, in the Web Security Testing Guide and cheat sheet series: handshake `Origin` validation and token requirements for socket authentication. https://owasp.org/www-project-web-security-testing-guide/

*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-csrf - token analysis and proof-of-concept generator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_csrf.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py csrf --help
```

Sinopsis: `usage: offensive_csrf [-h] [--url URL] [--action ACTION] [--method METHOD] [--field [FIELD ...]] [--json JSON] [--token-name TOKEN_NAME] [--use-token] [--multipart] [--body BODY] [--test] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py csrf --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py csrf --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | halaman form atau endpoint |
| `--action ACTION` | URL aksi untuk PoC |
| `--method METHOD` | — |
| `--json JSON` | — |
| `--token-name TOKEN_NAME` | — |
| `--use-token` | sertakan token asli di PoC |
| `--multipart` | — |
| `--body BODY` | — |
| `--test` | uji pengiriman tanpa token |
| `--out OUT` | — |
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
