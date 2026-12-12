---
name: offensive-open-redirect
description: Find, validate, and report open redirect vulnerabilities and their use in OAuth token theft, phishing, and SSRF pivots during authorized web assessments.
---
# Open Redirect

Methodical, authorized methodology for discovering, validating, and reporting open redirect flaws, from a simple reflected redirect parameter to chained abuse in OAuth flows, phishing, and server-side pivots.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

An open redirect exists when an application redirects a user to a URL supplied, in whole or in part, by the user, without adequately validating that the destination belongs to a trusted set. The victim sees a link on a domain they trust, clicks it, and lands somewhere the attacker chose.

On its own, a redirect to an arbitrary page is often rated low severity. Its real value to an attacker is as a building block:

- It lends a trusted domain's reputation to a phishing link.
- It can carry a victim through an OAuth or single sign-on flow and deliver authorization codes or tokens to an attacker site.
- It can bypass allowlist checks that match on a trusted prefix, host substring, or redirect parameter rather than the final destination.
- It can chain into server-side request forgery when a fetcher follows redirects from an allowed host to an internal target.
- It can defeat URL filters in email gateways, chat previews, and security scanners that stop at the first, trusted hop.

The vulnerability is a validation failure, and validation fails in predictable places:

- The check looks for the trusted domain anywhere in the string, not anchored at the host position.
- The check compares the start of the string, so attacker text appended after a trusted prefix passes.
- The parser used for validation interprets the URL differently from the parser used by the browser or the redirect logic.
- Encoding, backslashes, control characters, or missing scheme handling change which host is actually navigated to.
- The allowlist permits a trusted domain that itself hosts an open redirect or user-controlled pages, enabling a chain.

This skill covers client-side and server-side redirects, meta refresh and JavaScript-driven navigation where the destination is user-controlled, and redirect handling inside OAuth, OIDC, SAML-adjacent, password reset, login return, logout, payment return, and deep-link flows.

> **The principle:** All testing is at proof-of-concept level: demonstrate control of the destination using a tester-controlled, harmless landing page or a benign well-known external site. Do not build live phishing pages, do not harvest credentials or tokens from real users, and do not pivot into internal systems beyond the agreed scope.

Key terms used throughout:

| Term | Meaning |
|---|---|
| Redirector | Endpoint that issues the redirect |
| Destination parameter | Parameter carrying the target URL or path |
| Allowlist | Set of hosts or paths considered trusted |
| Relative redirect | Destination is a path on the same origin |
| Absolute redirect | Destination includes scheme and host |
| Protocol-relative | Destination starts with `//` and inherits scheme |
| Open redirect chain | Trusted redirector leads to another redirector |
| Return URL | Post-login or post-action destination parameter |
| SSRF pivot | Redirect followed server-side to a new target |

## When to use

Use this skill when any of the following conditions apply:

- URLs in scope contain parameters that look like destinations, such as return, next, redirect, url, target, continue, callback, returnTo, redirect_uri, or similar names in any language or naming convention used by the application.
- The application has login, logout, registration, password reset, email verification, or payment flows that return the user somewhere after completion.
- OAuth 2.0 or OpenID Connect flows are in scope, especially authorization code, implicit, or hybrid flows with redirect URIs supplied or influenced by the client.
- Single sign-on, SAML, or magic-link flows pass a relay or return destination through the identity provider.
- The application fetches, previews, imports, or unfurls URLs server-side and follows redirects while doing so.
- Marketing, tracking, click-counting, or link-shortening endpoints redirect based on a stored or supplied value.
- A scanner or prior report flagged a redirect parameter, and manual validation and impact assessment are needed.
- The program or client explicitly lists open redirect, OAuth misconfiguration, or redirect-based phishing in scope.

Do not use this skill when:

- Redirect behaviour is entirely hard-coded with no user input reaching the destination; note that and move on.
- The scope excludes the identity provider or third-party flow that would need to be tested to show OAuth impact.
- The only demonstration possible would require phishing real users or capturing real tokens; use a tester-owned client and test accounts instead.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single crafted redirect probe until this gate is complete.

Record, in the engagement notes, at minimum:

| Field | What to record |
|---|---|
| Target hostnames | Every application and IdP hostname in scope |
| Redirect endpoints | Known or suspected redirector paths to test |
| Permission source | Signed rules of engagement, ticket, or program policy |
| Named authorizer | Person or program that granted permission |
| OAuth scope | Client IDs and test tenants approved for flow testing |
| Test accounts | Tester-owned accounts at app and IdP, clearly labelled |
| Tester landing host | External host the tester controls for proofs |
| Prohibited actions | Phishing real users, token capture, internal access |
| SSRF boundary | Whether server-side redirect following may be probed |
| Data handling | How evidence, codes, and tokens from tests are stored |
| Stop conditions | Lockouts, client contact, or unexpected data exposure |
| Emergency contact | Who to reach if a flow exposes real user data |

Authorization rules for this technique class:

- Authorized use only. Testing redirect and OAuth behaviour on systems without written permission is out of bounds.
- Demonstrate destination control with a tester-controlled landing page or a harmless public page. Never imitate the client's login page or brand to prove phishing potential.
- In OAuth testing, use only tester-owned clients, tenants, and accounts. Any code or token observed must belong to a test account; if a real user's material appears, stop and notify.
- Do not send test links to real users, mailing lists, or public channels to see whether they click.
- Server-side pivot probing stops at the first proof that a redirect is followed to a tester-controlled external host, unless internal SSRF testing is explicitly in scope.
- Respect third-party boundaries: an IdP, payment provider, or shortener being reachable from the flow does not put that third party itself in scope.

## Workflow

```mermaid
flowchart LR
    A["1 · Inventory redirect surface"] --> B["2 · Establish validation baselines"] --> C["3 · Test destination control"] --> D["4 · Test allowlist bypasses"] --> E["5 · Assess OAuth and SSO impact"] --> F["6 · Assess phishing and SSRF relevance"] --> G["7 · Report and hand over for remediation"]
```

### Phase 1 - Inventory redirect surface

1. Crawl the application with test accounts and record every response with a 3xx status and a `Location` header.
2. Record meta refresh tags and JavaScript navigation where the destination varies between requests or accounts.
3. List every parameter whose name or value suggests a URL, path, host, or post-action destination.
4. Map the flows that carry return destinations: login, logout, reset, verification, OAuth, SSO, payment, and unsubscribe.
5. Note endpoints that accept a URL for preview, import, fetch, webhook test, avatar-by-URL, or link unfurling.
6. Record stored redirectors: short links, campaign links, and per-user or per-tenant redirect records.
7. Group findings by endpoint and parameter for systematic tests.
8. Mark which redirectors are reachable unauthenticated.

### Phase 2 - Establish validation baselines

1. For each redirector, request it with no destination value and record the default behaviour.
2. Request it with a legitimate same-origin relative path and record status, `Location`, and final landing page.
3. Request it with a legitimate allowlisted external URL if the feature is designed to leave the site, and record the result.
4. Request it with an obviously unrelated external URL in plain form and record whether it is rejected, sanitised, or followed.
5. Record how rejection looks: error page, fallback destination, status code change, or silent stripping of the parameter.
6. Save raw request and response pairs for every baseline case.
7. Note whether validation appears client-side, server-side, or both, and whether the two agree.
8. Identify the exact comparison the validator seems to perform: exact host, suffix, substring, prefix, or scheme-only.

### Phase 3 - Test destination control

1. Substitute a tester-controlled absolute URL as the value.
2. Substitute a protocol-relative value pointing at the tester host, using the double-slash form.
3. Substitute a relative value that escapes the intended path with parent-directory segments.
4. Test values stored rather than reflected where the feature saves the destination before redirecting to it.
5. For each attempt, record the full `Location` header verbatim and the final destination after following redirects manually.
6. Follow redirect chains one hop at a time; do not let the client auto-follow past the first external hop unnoticed.
7. Confirm the landing page is the tester's by its unique marker.
8. Classify each endpoint: fully open, allowlist-bypassable, relative-only but escapable, or correctly validated.

### Phase 4 - Test allowlist bypasses

1. Work through the bypass families in the Techniques section, changing one element of the value at a time.
2. For each family, first test it against the plain external URL control from Phase 2 to prove the family is the trigger.
3. Test parser differentials: values where the validator and the browser or fetcher disagree on the host.
4. Test encoding variants in layers: single, double, and mixed.
5. Test trusted-domain abuse: user content, subdomains, and known redirectors hosted on allowlisted domains.
6. Record the minimal value that reaches the tester host.
7. Re-test the minimal bypass after login and after logout; validation often differs by authentication state.
8. Stop expanding a bypass once destination control is proven; one clean minimal proof per endpoint is the goal.

### Phase 5 - Assess OAuth and SSO impact

1. Identify every OAuth or OIDC client the application exposes and the redirect URIs registered for each.
2. Test whether the authorization endpoint accepts unregistered redirect URIs, near-matches, or values with added paths, queries, fragments, subdomains, or trailing characters.
3. Run a full flow with a test account and a tester-controlled redirect destination if any near-match is accepted.
4. Record whether an authorization code, access token, or ID token material reaches the tester destination, using only test-account material.
5. Test return-URL handling after login at the IdP and at the application separately; they are different redirectors.
6. Test logout redirects and post-logout return parameters.
7. Check whether state and nonce are present and validated; note their absence as a compounding issue, not the redirect finding itself.
8. Do not complete a flow as a real user or retain any token beyond the screenshot and log evidence the report needs.

### Phase 6 - Assess phishing and SSRF relevance

1. For phishing relevance, show only that a link beginning with the trusted domain lands on the tester host; do not clone any page or collect any input on the landing page.
2. Check how the link renders in email clients, chat previews, and URL scanners where the client has asked for that view.
3. For SSRF relevance, point the redirect at a tester host from any server-side fetcher in scope and confirm from server logs or fetcher output that the redirect was followed.
4. If the fetcher follows redirects, note the pivot potential in the report; probe internal destinations only if SSRF testing is explicitly in scope.
5. Check whether redirect targets can use non-HTTP schemes in contexts that fetch or navigate automatically, and record the result without weaponising it.
6. Rate impact by chain position, not by the redirect alone.

### Phase 7 - Report and hand over for remediation

1. Assemble evidence using the Evidence and reporting format.
2. Include the minimal malicious value and the verbatim `Location` header for each affected endpoint.
3. State the proven chain: phishing support, OAuth delivery, allowlist bypass, or SSRF pivot, with proof level for each.
4. Separate proven impact from plausible impact in the text.
5. Recommend the defence measures from the Defence notes.
6. Agree retest cases: the exact values to re-run after the fix.
7. Remove tester landing pages, test clients, and test accounts or hand them to the client as directed.

## Techniques

### Destination parameter discovery

Parameter names are conventions, not a closed list. Treat any value that looks like a URL, path, host, or encoded URL as a candidate, whatever its name.

| Location | What to look for |
|---|---|
| Query string | URL-like values, encoded URLs, base64-looking blobs |
| POST body | Hidden fields carrying return or callback values |
| Cookies | Saved return destinations set before login |
| Headers | Referer-derived or host-derived redirect targets |
| Path segments | Redirector routes embedding the target in the path |
| Stored records | Profile, tenant, or campaign fields holding URLs |
| OAuth requests | redirect_uri, return, and relay-style parameters |
| Email links | Tracked links wrapping a destination parameter |

### Basic destination control tests

| Test value shape | What it proves if followed |
|---|---|
| Absolute tester URL | No validation at all |
| Protocol-relative tester URL | Scheme handling is missing |
| Tester URL without scheme | Scheme is assumed, host unchecked |
| Backslash form of protocol-relative | Separator normalisation differs |
| Relative path with parent segments | Path escape outside intended area |
| Empty value | Default handling and error behaviour |
| Missing parameter | Default destination and fallback logic |
| Array or duplicate parameter | First-vs-last value parser confusion |
| Overlong value | Truncation before or after validation |

### Allowlist bypass families

Allowlists fail by matching the wrong thing. Each family below targets a specific matching mistake; test them systematically.

| Family | Pattern idea | Validation mistake targeted |
|---|---|---|
| Trusted prefix | Tester host after trusted host in userinfo slot | String prefix check, URL parsed loosely |
| Userinfo confusion | Trusted name as userinfo, tester as host | Validator reads userinfo as host |
| Subdomain lookalike | Tester domain containing trusted name as label | Substring host matching |
| Trusted name as subdomain | Trusted string under tester-controlled domain | Suffix check without dot boundary |
| Trusted name in path | Trusted domain string inside tester URL path | Whole-string substring matching |
| Trusted name in query | Trusted string appended as query to tester URL | Whole-string substring matching |
| Fragment confusion | Trusted string after fragment marker | Validator and browser split differently |
| At-sign confusion | Credentials-style separator before tester host | Host extraction differs per parser |
| Port confusion | Trusted host with attacker-chosen port or suffix | Host and port compared as one string |
| Trailing dot | Fully qualified trusted host with trailing dot | Exact string compare, DNS treats as same |
| Case variation | Mixed-case scheme or host | Case-sensitive comparison |
| Trailing slash or path | Extra path appended to registered URI | Prefix match on full URI |
| Encoded separators | Encoded slashes or backslashes in host area | Decode order differs |
| Double encoding | Value decoded twice after validation | Validation on encoded form only |
| Unicode / IDN lookalike | Confusable or punycode host forms | Display vs resolution mismatch |
| Control characters | Tab or newline embedded in the value | Browsers strip, validators may not |
| Whitespace padding | Spaces around the value | Trimming differs per layer |
| Missing scheme-relative | Value starting with slashes only | Treated as path by one parser, host by other |
| Backslash separators | Backslashes where slashes are expected | Browser normalises, validator does not |
| Scheme tricks | Mixed or partial scheme spellings | Scheme allowlist checked loosely |
| Null byte legacy | Null byte before trusted suffix | Legacy parser truncation |
| Credential fragment mix | Userinfo plus fragment combined | Compound parser differential |

Signals that a bypass family is working:

| Observation | Likely meaning |
|---|---|
| Location header contains tester host verbatim | Destination control achieved |
| Location looks trusted but browser lands elsewhere | Parser differential; record both views |
| Validator error disappears for one family only | That check is the weak comparison |
| Bypass works logged out but not logged in | Separate validation per auth state |
| Bypass works on one hostname only | Per-vhost allowlist configuration drift |

### Parser differentials

The most durable bypasses come from two URL parsers disagreeing. Common pairings to test deliberately:

| Validator side | Navigation side | Differential to probe |
|---|---|---|
| Server framework parser | Browser URL parser | Backslash, control char, userinfo |
| Regex allowlist | Browser URL parser | Anchoring and substring mistakes |
| Mobile deep-link parser | Server validator | Scheme and host handling in apps |
| Server fetcher library | Browser URL parser | Redirect and scheme following rules |
| OAuth library parser | Application string check | Registered URI comparison strictness |

Record, for any differential, what each side believes the host to be. That pair of beliefs is the heart of the finding.

### Encoding and normalisation attacks

| Layer | Variants to test |
|---|---|
| Percent-encoding | Slashes, backslashes, at-sign, colon, host letters |
| Double encoding | Encoded percent signs that decode after validation |
| HTML entity forms | Values passing through templates or email bodies |
| Unicode normalisation | Overlong or confusable forms in host or path |
| Mixed encoding | Part encoded, part plain, split at host boundary |
| Case folding | Scheme and host in upper or mixed case |

Apply encoding tests to the host boundary first; encoding in a path segment rarely changes which host receives the request.

### OAuth and OIDC redirect abuse

Redirect validation is security-critical in OAuth because the redirect carries authorization material.

| Weakness | Consequence if present |
|---|---|
| Unregistered redirect_uri accepted | Code delivered to attacker destination |
| Prefix matching on redirect_uri | Attacker path under trusted prefix receives code |
| Suffix or substring matching | Lookalike host receives code |
| Open redirector on registered host | Code forwarded onward to attacker host |
| Fragment handling errors | Implicit-flow tokens exposed in fragment |
| Missing state validation | Login CSRF compounds the redirect flaw |
| Post-login return URL unchecked | Session lands on attacker page after auth |
| Logout redirect unchecked | Phishing and session-flow confusion |

OAuth testing specifics:

- Compare accepted values against the registered URI character by character; near-matches are the finding, not a detail.
- Test added query, added fragment, added path, changed port, changed scheme, subdomain addition, and trailing dot forms.
- Test whether a code delivered to a tester destination can be redeemed, using only a tester-owned client and test account; delivery alone is already a reportable proof.
- Check every client separately: web, mobile, and legacy clients often have different registered URIs and strictness.
- For mobile flows, test custom scheme and claimed-HTTPS-link handling, where redirect validation is frequently looser.

### Chained and trusted-domain redirects

An allowlisted domain is only as safe as its weakest redirector or user-controlled page.

| Chain source | How it is abused |
|---|---|
| Open redirect on trusted domain | Allowlist passes, second hop is open |
| User profile or content URLs | Attacker page hosted under trusted domain |
| Trusted URL shortener | Stored destination set by the attacker |
| Marketing or tracking redirector | Campaign parameter controls final hop |
| Federated IdP return chain | Each hop trusts the previous hop's value |
| Payment or consent return flow | Return value forwarded across providers |

Map chains hop by hop, record each `Location` in order, and identify which hop loses control of the destination.

### Login, logout, and return-URL flows

| Flow | Parameter pattern | Risk when open |
|---|---|---|
| Post-login return | Next or return path after authentication | Post-auth phishing with live session context |
| Logout redirect | Destination after session ends | Trusted-domain phishing link, no auth needed |
| Password reset return | Continue value in reset email flow | Reset journey diverted after token use |
| Email verification | Redirect after link click | Verified user landed on attacker page |
| Invitation accept | Return value in invite links | Tenant confusion and phishing |
| Payment return | Success or cancel destination | Receipt spoofing and phishing |
| Account switch | Return value across account context | Cross-account destination confusion |

### SSRF pivots through redirects

Server-side fetchers that follow redirects inherit every open redirect they can reach.

| Fetcher behaviour | Pivot potential |
|---|---|
| Follows redirects without revalidation | Allowed host can bounce anywhere |
| Revalidates scheme only | Host can change freely on redirect |
| Revalidates host on first hop only | Second and later hops unchecked |
| Limits redirect count only | Destination still attacker-chosen |
| Blocks private IPs on input only | Redirect target never rechecked |

Proof standard for this family: show the fetcher requesting the tester-controlled redirect and then requesting the tester host it points to. Internal destinations are tested only under an explicit SSRF scope, with the client's agreed target list.

### Scheme and navigation tricks

| Trick | Context where it matters |
|---|---|
| javascript-style scheme values | JavaScript or href-based navigation sinks |
| data-style scheme values | Sinks that assign the value to a location or link |
| Protocol-relative values | Any sink that assumes a same-site path |
| Backslash-only separators | Windows-influenced or lenient parsers |
| Scheme with mixed case or spaces | Loose scheme allowlist checks |
| Custom app schemes | Mobile deep links and desktop protocol handlers |

Test scheme tricks only in sinks that actually navigate; a server-side 3xx with a strict `Location` builder may neutralise values that would be dangerous in a JavaScript sink, and the report should say which sink was proven.

## Tooling

| Tool | Use in this skill |
|---|---|
| Browser with developer tools | Following chains manually, inspecting sinks |
| Terminal with curl | Raw 3xx capture without auto-following |
| Burp Suite via Burp MCP | Request crafting, history, redirect chain records |
| Burp Suite Repeater | Replaying minimal bypass values side by side |
| Burp Suite Sequencer-adjacent logging | Preserving flow evidence for OAuth runs |
| Tester-controlled web host | Landing pages with unique markers and logging |
| DNS and host logs for tester domain | Proving server-side fetchers followed redirects |
| OAuth client tooling | Running authorization flows with test clients |
| Email client and link preview checks | Phishing relevance context when requested |
| Text diff tooling | Comparing validator behaviour across value variants |

Tooling rules:

- Disable automatic redirect following in the primary test client so every hop is observed and recorded individually.
- Give every test a unique marker in the tester URL path or query so landing logs map unambiguously to one request.
- Keep the tester landing page inert: a static marker page that collects nothing from visitors and sets no cookies.
- Where Burp MCP is available, drive Burp Suite through it so request history, flow runs, and evidence stay in one record.
- Never point a test at a third-party site that could log, block, or misinterpret the traffic as a real attack; the tester host exists precisely to avoid that.

## Evidence & reporting

Report every confirmed or probable open redirect in this format:

```text
Evidence -> Finding -> Path
```

Evidence:

- The full request to the redirector, with the malicious value.
- The verbatim response status and `Location` header.
- Each subsequent hop, recorded in order, to the final landing.
- A landing log or screenshot showing the tester marker page.
- For OAuth: the flow requests and the destination at which test-account code or token material arrived, redacted as needed.
- For SSRF pivots: fetcher output or tester-host logs showing both the redirect request and the followed request.

Finding:

- The affected endpoint, parameter, and flow.
- The validation mistake: missing, substring, prefix, parser differential, or chain-based, named precisely.
- The minimal value that achieves destination control.
- What was proven: destination control, code delivery to a test destination, fetcher following, or only a probable bypass.
- Severity with its drivers: authentication flows involved, OAuth material at risk, brand trust, unauthenticated reach.

Path:

- How an attacker constructs the link from public information.
- The victim journey step by step, at a descriptive level.
- Where the chain leads: phishing support, OAuth theft setup, or server-side pivot, with proven and inferred parts labelled.
- The remediation path and the exact retest values agreed.

Reporting cautions:

- Redact real codes and tokens; test-account material should be revoked after capture and noted as revoked in the report.
- Do not include a ready-to-send phishing kit, cloned page, or victim list; the malicious link pattern and the proof suffice.
- State plainly when only the redirect itself was proven and downstream impact is assessed, not demonstrated.

## Defence notes

Defences that address the root cause, for the report:

- Prefer relative paths only: reject any destination containing a scheme, a host, or a protocol-relative prefix.
- Where external destinations are a genuine feature, compare the parsed host against an exact allowlist, anchored and case-normalised, never substring, prefix, or suffix matching on the raw string.
- Parse the URL with the same parser class the browser or fetcher uses, and validate the parsed result, not the input.
- Reject values with backslashes, control characters, embedded credentials, or unexpected schemes before any comparison.
- For OAuth, require exact string matching of registered redirect URIs, per current OAuth security best practice, with no wildcards, prefix rules, or per-request overrides.
- Treat allowlisted domains as attack surface: fix or remove open redirectors and user-content hosting on trusted hosts.
- For server-side fetchers, revalidate every redirect hop against the same policy as the original URL, including scheme, host, and address-range checks.
- Show an interstitial warning when a flow must leave the site, as defence in depth, not as the primary control.
- Log rejected destination values and alert on probing patterns.
- Add regression tests for every bypass family in this skill whenever redirect handling or allowlists change.

## Common mistakes

- Testing only the plain external URL and declaring the endpoint safe when it is rejected.
- Letting the client auto-follow redirects and missing which hop actually lost control of the destination.
- Reporting any 3xx with a parameter as open without proving the final landing host is tester-controlled.
- Ignoring stored, cookie-carried, and header-derived destinations while testing only query parameters.
- Testing logged in only, when the logout and logged-out redirectors are the most shareable phishing links.
- Treating OAuth redirect checks as a string-prefix problem the client can keep, instead of requiring exact matching.
- Demonstrating phishing with a cloned login page or real outreach instead of an inert tester landing page.
- Capturing or retaining real user codes or tokens that appear during flow testing, instead of stopping and notifying.
- Claiming SSRF from a redirect alone, without evidence that a server-side fetcher actually follows it.
- Forgetting chained redirectors on trusted domains, which silently void an otherwise correct allowlist.
- Omitting the verbatim `Location` header from the evidence, making the finding impossible to reproduce or retest.
- Rating every open redirect identically, ignoring whether it sits in an OAuth flow, a login return, or a plain tracker.

## Deep dive: two URL grammars, one navigation

> [!IMPORTANT]
> A redirect bug is usually a disagreement about parsing, not a missing
> check. Record which parser validated the value and which parser
> navigated to it; a finding that cannot name both is not finished.

Browsers navigate with the WHATWG URL Standard. Many server frameworks
validate with an RFC 3986 parser, a regular expression, or a hand-rolled
prefix test. The two grammars differ in ways that are invisible in a
normal link and decisive in a crafted one:

| Input feature | WHATWG browser behaviour | Typical RFC 3986 / regex validator |
|---|---|---|
| Backslash in special-scheme URL | Treated as `/` (`https`, `http`, `ws`, `wss`, `ftp`, `file` are special schemes) | Backslash is not a valid delimiter; may be kept in path or rejected |
| Leading C0 controls / spaces | Stripped before parsing | Often retained, so a prefix test sees a different first character |
| Tab / newline inside URL | Removed during parsing | May terminate a header value or fail validation differently |
| `//host` with no scheme | Inherits scheme, navigates to `host` | A check for `http` prefix may classify it as relative |
| `///host/path` | Empty authority collapses; host can become `host` in browsers | May read empty host and treat remainder as path |
| Userinfo `https://trusted@evil.example/` | Host is `evil.example`; `trusted` is userinfo | Substring check for `trusted` passes |
| Fragment `#` | Never sent to server; reattached by browsers in some redirect chains | Server validator never sees it |
| Default port `:443` on https | Normalised away in origin comparison | String comparison may treat as different destination |
| Trailing dot `trusted.example.` | Same DNS host, different string | Allowlist string match fails closed, or suffix match fails open |
| Unicode / IDNA host | Punycode conversion before DNS | Raw string comparison against ASCII allowlist |
| Percent-encoded slash `%2f` | Stays encoded in path segment; not a delimiter | A decoder run before validation may turn it into a delimiter |
| Double encoding `%252f` | Decoded once by the layer that consumes it | Two decoding layers can disagree about the final path |

### The validator/navigator matrix

For every redirector, fill one row per probe family. Do not collapse
rows: a value rejected by the server and a value accepted but navigated
elsewhere are different defects with different fixes.

| Probe | Validator belief | Navigator belief | Verdict to record |
|---|---|---|---|
| `/dashboard` | relative path | same origin | baseline, expected |
| `//tester.example/` | relative (no scheme) | external host | protocol-relative bypass if accepted |
| `/\tester.example/` | relative path with backslash | external host in WHATWG parsing | parser differential |
| `https://trusted.example@tester.example/` | contains trusted string | host is tester host | userinfo confusion |
| `https://trusted.example%2e@tester.example/` | encoded dot in userinfo | host is tester host | encoding-assisted userinfo |
| `https://tester.example%2f@trusted.example/` | host looks trusted | userinfo contains encoded slash; host trusted | control case, should stay trusted |
| `javascript:` value in JS navigation | not an http URL | script execution in page context | scheme handling, separate severity |
| `data:text/html,...` in meta refresh | not an http URL | document navigation | scheme handling, separate severity |

> A redirect validator that checks the string the user sent, while the
> browser navigates to the URL the parser produced, has validated a
> different object from the one that matters.

### Status-code semantics that change impact

Not every 3xx is equivalent. RFC 9110 defines the redirect classes;
the method-preservation rules decide whether a redirected request can
carry a body, credentials, or a state-changing verb to the new host.

| Status | Meaning | Method on follow | Testing note |
|---|---|---|---|
| 301 Moved Permanently | Permanent move | Historically rewritten to GET for POST | Cacheable; a poisoned permanent redirect outlives the fix in browsers |
| 302 Found | Temporary move | Historically rewritten to GET for POST | The classic login-return case |
| 303 See Other | See other resource | Always GET (except HEAD) | OAuth authorization responses commonly use 302/303 |
| 307 Temporary Redirect | Temporary, preserve method | Method and body preserved | A POST body can be replayed to the external host by the browser |
| 308 Permanent Redirect | Permanent, preserve method | Method and body preserved | Cacheable and body-preserving: highest persistence concern |
| 300 Multiple Choices | Agent chooses | Varies | Rare; record `Location` handling explicitly |
| 304 Not Modified | Cache revalidation | Not a navigation redirect | Do not report as open redirect |
| Meta refresh | HTML-level navigation | GET | Delay values and quoting change exploitability |
| JS `location` assignment | Script navigation | GET | Fragment and scheme handling differ from HTTP redirects |

Record the exact status in evidence. "Redirects to external site" hides
whether a POST body, an authorization code in the query, or only a GET
reaches the destination.

### Client-side redirectors

Single-page applications move the redirector into JavaScript: a router
guard reads `next` from the query, a login page assigns
`window.location = params.get('returnUrl')`, or a deep-link handler
forwards an intent. Test these separately from server redirectors:

1. Capture the value before and after client-side decoding; routers
   often decode once, then the navigation API parses again.
2. Test fragment-carried destinations (`#/login?next=...`), which never
   reach server logs and are invisible to server-side validation.
3. Test scheme values (`javascript:`, `data:`) only in the lab build;
   in production scope, prove scheme acceptance with a benign marker
   scheme the application itself registers, never script execution
   against a real session.
4. Check `history.replaceState` flows: a value written into history
   can become the destination on the next login without a new request.
5. For mobile deep links, verify whether an external app or web page
   can supply the destination parameter to an exported activity or
   universal-link handler, using only tester devices and accounts.

### SAML RelayState and federation returns

SAML `RelayState` is an opaque value the IdP echoes to the SP; the SP
often treats it as the post-login destination. The same applies to
WS-Federation `wctx` and OIDC `state` values that encode a return URL.
Test with tester tenants only:

- RelayState set to an external tester URL: does the SP navigate there
  after a valid assertion for a test account?
- RelayState set to a protocol-relative or backslash variant: does the
  SP validator disagree with the browser?
- RelayState carrying a path on a trusted host that itself redirects:
  chain length and final host.
- Unsigned IdP-initiated flow with attacker-chosen RelayState: the
  victim authenticates legitimately, then lands externally. This is
  the federation version of the login-return bug and rates by the
  trust of the landing context, not by the redirect alone.

### Interstitials and warning pages

Some products deliberately redirect externally through a warning page
("You are leaving example.com"). Assess the interstitial as a control,
not as decoration:

| Question | Why it matters |
|---|---|
| Is the destination host shown in full, untruncated? | A truncated host hides userinfo and subdomain tricks |
| Is the shown host the parsed host or the raw string? | Raw strings display the trusted substring, not the real host |
| Does the continue link re-validate, or trust the first check? | Double-hop validation gaps reopen the bug |
| Can the warning be skipped with a parameter? | `&confirm=1` supplied by the link author defeats the control |
| Is there a delay or click requirement? | Auto-continue after N seconds is a redirect with extra steps |

### Measuring exploitability honestly

Rate the finding by what the chain delivers, using only proofs already
in evidence:

| Context | Typical rating driver |
|---|---|
| Plain tracker/marketing redirector, external GET only | Low: phishing aid, reputation lending |
| Login/logout return on the primary domain | Medium: trusted-domain phishing, session-adjacent confusion |
| OAuth/OIDC redirect URI or return that receives codes/tokens | High when a code/token for a test account reaches the tester host |
| SAML RelayState landing after real authentication | Medium-high depending on landing trust and token presence |
| Server-side fetcher follows to tester host | SSRF pivot proven to external host; internal reach only if separately scoped and proven |
| 307/308 body-preserving to external host | Raises impact: request body leaves the origin |
| Permanent 301/308 cacheable | Raises persistence: browsers keep the mapping after remediation |

Never claim token theft from a redirect alone: the proof is a code or
token for a tester-owned account arriving at the tester host, recorded
and then revoked.

## Worked walkthrough

Authorized lab only: a local application you own, a tester landing
page on `127.0.0.1`, and no third-party host. The lab app below has a
deliberately naive prefix validator so each probe family can be
observed end to end.

```python
# lab_redirect.py -- tester-owned lab, stdlib only
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

TRUSTED_PREFIX = "https://app.lab.example"

def validate(dest: str) -> bool:
    # Deliberately naive: substring/prefix logic under test.
    return dest.startswith("/") or TRUSTED_PREFIX in dest

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        dest = q.get("next", ["/home"])[0]
        if validate(dest):
            self.send_response(302)
            self.send_header("Location", dest)
            self.end_headers()
        else:
            self.send_response(400); self.end_headers()
            self.wfile.write(b"rejected")
    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", 8765), H).serve_forever()
```

Probe it without following redirects, so the `Location` header itself
is the evidence:

```bash
python3 lab_redirect.py &
for v in "/dashboard" \
         "//127.0.0.1:9999/landing" \
         "/\\127.0.0.1:9999/landing" \
         "https://app.lab.example@127.0.0.1:9999/landing" \
         "https://unrelated.example/"; do
  printf '%s -> ' "$v"
  curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' \
    --get --data-urlencode "next=$v" http://127.0.0.1:8765/go
done
kill %1
```

Expected reading: the relative baseline and the three bypass families
return 302 with the tester destination in `Location`; the unrelated
absolute URL is rejected, proving a validator exists and is being
bypassed rather than absent. Record status, raw `Location`, and the
browser-parsed host for each row, then apply the fix pattern below and
re-run the identical probe set as the retest.

```python
# Fix pattern: parse once, compare components, never substrings.
from urllib.parse import urlparse

ALLOWED_HOSTS = {"app.lab.example"}

def safe_destination(dest: str) -> str:
    p = urlparse(dest)
    if p.scheme == "" and dest.startswith("/") \
            and not dest.startswith(("//", "/\\")):
        return dest                      # same-origin path only
    if p.scheme == "https" and p.hostname in ALLOWED_HOSTS \
            and not p.username:
        return dest                      # allowlisted absolute URL
    return "/home"                       # fail closed to a fixed path
```

Retest criteria: every bypass row now lands on `/home` or the
allowlisted host, the legitimate relative and allowlisted rows still
work, and no probe produces a 307/308 body-preserving hop externally.

## Sources & references

- OWASP Cheat Sheet Series, *Unvalidated Redirects and Forwards Cheat
  Sheet* — safe vs dangerous redirect patterns, allowlist and
  interstitial guidance.
  https://cheatsheetseries.owasp.org/cheatsheets/Unvalidated_Redirects_and_Forwards_Cheat_Sheet.html
- OWASP Web Security Testing Guide, *Server-side URL Redirect*
  (WSTG-INJT-21) — identification, validation-bypass and OAuth/SSRF
  chaining tests.
  https://wstg.owasp.org/latest/11-Injection/21-Server-side_URL_Redirect/
- IETF RFC 9110, *HTTP Semantics*, Section 15.4 — 301/302/303/307/308
  semantics and method preservation.
  https://www.rfc-editor.org/rfc/rfc9110
- IETF RFC 3986, *Uniform Resource Identifier (URI): Generic Syntax* —
  the generic grammar server validators usually implement.
  https://www.rfc-editor.org/rfc/rfc3986
- WHATWG, *URL Standard* — the browser parsing algorithm, special
  schemes, backslash and control-character handling.
  https://url.spec.whatwg.org/
- IETF RFC 9700, *Best Current Practice for OAuth 2.0 Security*,
  Sections 2.1 and 4.1 — exact redirect URI matching and the ban on
  open redirectors on clients and authorization servers.
  https://www.rfc-editor.org/rfc/rfc9700
- IETF RFC 6749, *The OAuth 2.0 Authorization Framework*, Section
  3.1.2 — redirection endpoint registration rules.
  https://www.rfc-editor.org/rfc/rfc6749
- MITRE CWE-601, *URL Redirection to Untrusted Site ('Open
  Redirect')* — weakness definition and consequence model.
  https://cwe.mitre.org/data/definitions/601.html
- OASIS, *Assertions and Protocols for the OASIS Security Assertion
  Markup Language (SAML) V2.0* — RelayState handling in Web Browser
  SSO. https://docs.oasis-open.org/security/saml/v2.0/
- OpenID Foundation, *OpenID Connect Core 1.0* — authorization
  request, redirect URI and state/nonce binding.
  https://openid.net/specs/openid-connect-core-1_0.html

## Deep dive: chains, caches, and gateways

### Redirect chains as the real destination

Users and scanners judge the first hop; browsers follow all of them.
Map the full chain for every trusted redirector, because the
allowlist decision is only as strong as the weakest later hop:

```bash
# Follow a chain manually, printing each hop's status and Location.
# Tester-owned or in-scope hosts only; -I issues HEAD, use GET if the
# redirector behaves differently per method and record that difference.
curl -s -o /dev/null -D - https://app.lab.example/go?next=/start \
  | grep -iE '^HTTP/|^location:'
```

| Chain property | Record | Why |
|---|---|---|
| Hop count | Number of 3xx responses before content | Long chains hide the final host from review |
| Host sequence | Every host in order | Trust drops at the first non-allowlisted host |
| Scheme sequence | https to http downgrade anywhere | Downgrade exposes codes/cookies on later hops |
| Parameter survival | Which query params survive each hop | Codes/tokens may leak to later hosts via Referer or query |
| Fragment survival | Whether `#` content is reattached | Fragment-carried tokens can reach the final host |
| Cache headers per hop | `Cache-Control`, `Expires`, status permanence | A cached 301 survives remediation in browsers |

A chain that leaves the allowlist at hop three is an open redirect
with extra steps, and the report should name the hop where control
was lost and which team owns that redirector.

### Caching and permanence

Permanent redirects (301/308) without explicit cache headers are
cacheable by default in browsers. Consequences for testing and
remediation:

1. A browser that cached a poisoned permanent redirect keeps using
   it after the server is fixed; retest in a fresh profile and say so.
2. Shared caches and CDNs can serve one user's redirect to another if
   the response varies by parameter but the cache key does not.
   Test with two tester accounts and distinct marker destinations.
3. `Vary` headers that omit the destination parameter or cookie are
   a cache-poisoning adjacent finding; record them with the chain.
4. Remediation plans for permanent-redirect bugs must include cache
   purge steps and a statement about already-cached clients.

### Email gateways, chat unfurlers, and scanners

The first-hop trust problem is why open redirects matter beyond the
browser:

| Consumer | What it checks | What the redirect defeats |
|---|---|---|
| Email gateway URL rewriting | Reputation of the visible/first host | Landing host never scored at delivery time |
| Chat/social unfurler | Fetches and previews the URL server-side | Preview shows trusted domain; click lands elsewhere; unfurler may follow to internal-adjacent hosts |
| QR-code scanners | Display the decoded URL for approval | Displayed host is trusted; destination is not |
| Allowlist proxies | Permit trusted domains | Redirector on a permitted domain exits the allowlist |
| Mobile in-app browsers | Show domain chrome, sometimes truncated | Truncation hides the real host after redirect |

Do not send test messages through third-party gateways or chat
systems without scope covering them. Demonstrate the mechanism
against the in-scope redirector and a tester landing page, and state
the gateway consequence as inference, labelled as such.

### Test-plan matrix (one row per redirector)

| Field | Example entry |
|---|---|
| Endpoint + parameter | `/go?next=` |
| Auth required | No |
| Baseline relative | 302 to `/dashboard` |
| Baseline allowlisted | 302 to `https://app.lab.example/home` |
| Protocol-relative | 302 to tester host — bypass |
| Backslash variant | 302 to tester host — parser differential |
| Userinfo variant | 302 to tester host — substring validator |
| Unrelated absolute | 400 — validator exists |
| Status + cache headers | 302, `Cache-Control: no-store` |
| Chain hops | 1 |
| OAuth/federation context | None / login return / RelayState |
| Verdict + rating driver | Medium: login-return phishing aid |

A matrix with every cell filled is the difference between "found an
open redirect" and a finding a developer can fix and a retester can
close without re-deriving the work.

### Remediation patterns ranked

1. **No destination input at all.** Map an opaque ID server-side to a
   fixed destination table. Strongest; use for email/campaign links.
2. **Relative paths only.** Accept same-origin paths, reject `//`,
   `/\`, schemes, and control characters; fail closed to a fixed path.
3. **Exact allowlist on parsed components.** Scheme + host + port
   compared after parsing, userinfo rejected, no substring or suffix
   logic.
4. **Signed destinations.** HMAC over the destination with expiry,
   for flows that must carry a return URL through untrusted hands.
5. **Interstitial warning.** Weakest; only where external navigation
   is the product feature, with the parsed host displayed in full.

Denylists of "bad" hosts, substring checks, and regexes over the raw
string are not on this list because each bypass family above defeats
one of them by construction.

### Redirects in APIs and mobile flows

Redirect handling also lives outside the browser address bar:

| Surface | Destination carrier | Test focus |
|---|---|---|
| API `Location` on 201/303 | Server-generated, sometimes from request fields | Host header or `return_url` field reflected into `Location` |
| Webhook/callback URL registration | Stored URL fetched server-side | Redirect following at fetch time vs registration time (TOCTOU) |
| Mobile universal/app links | Path parameters handed to the app | External page supplies destination to an exported handler |
| OAuth native-app loopback | `http://127.0.0.1:<port>` redirect | Port flexibility is the RFC 8252 exception; host must stay loopback |
| QR / short-link services | Stored destination, editable after printing | Destination mutation after trust was established |
| PDF/document links | Embedded URI actions | Reader follows without the browser's URL display |

For stored destinations, test mutation rights separately from
creation rights: a destination approved once and editable later by a
lower-privileged role is a stored open redirect with an approval
veneer. Record who can create, who can edit, and whether edits
re-enter review.

### Evidence checklist per finding

- Raw request and raw response headers, unedited, with timestamps.
- Parsed destination host (browser/WHATWG view) next to the raw
  `Location` string.
- Validator behaviour on the control cases (relative, allowlisted,
  unrelated) proving a check exists and where it fails.
- Chain hops with hosts, schemes, and cache headers.
- Context: plain tracker, login return, federation, OAuth, fetcher.
- Proof artefact: tester landing log line or test-account code
  arrival, plus revocation note where tokens were involved.
- Retest values: the exact probe set to re-run after remediation.

### Frequently missed redirectors

Inventory sweeps that only grep for `next`/`return` miss the
redirectors users actually click:

| Redirector | Why it is missed | Probe |
|---|---|---|
| Language/locale switcher | Parameter looks like a locale, carries a return path | Locale value replaced with external destination |
| Error-page "continue" link | Generated from the failed URL | Crafted failing URL with external continue target |
| Logout `post_logout_redirect_uri` | OIDC parameter, often loosely matched | Unregistered URI and prefix variants with test client |
| Email verification / magic link | Token URL carries a destination | Destination swapped while token stays valid |
| Payment return/cancel URLs | Merchant-configured, sometimes per-request | Per-request override vs registered merchant values |
| Help-centre article links | CMS-managed outbound links | Stored destination edit rights and review |
| Avatar/image proxy | Fetches and sometimes redirects | Fetcher follows redirect to tester host |
| Print/share endpoints | `url` parameter for the shared page | Share target becomes navigation target |

For each, the same matrix applies: baseline, protocol-relative,
backslash, userinfo, unrelated control. A redirector found late in
the engagement gets the full matrix, not a single confirmation
probe, because its validator is usually a different code path from
the main login return.

### Severity calibration examples

- Tracker redirector, GET only, no auth context: **low**, report
  with chain and cache data.
- Login return on the primary domain, external landing proven:
  **medium**, phishing-trust argument stated without claiming
  credential capture.
- OAuth return delivering a test account's code to the tester host:
  **high**, code revoked, exact-match remediation cited to RFC 9700.
- Fetcher following to tester host with internal scope untested:
  **medium, SSRF pivot proven externally**; internal impact labelled
  unproven until separately scoped and tested.

### Retest and closure criteria

Close the finding only when the full matrix re-runs clean:
every bypass family fails closed, legitimate relative and
allowlisted destinations still work, chain hops stay on
allowlisted hosts, cache headers match the permanence of the
status code, and federation/OAuth returns reject unregistered
destinations with test clients. A fix verified on the login
return alone does not close sibling redirectors found in the
inventory; each row of the matrix gets its own retest line.

## Self-check

Before closing the assessment, confirm each item:

- [ ] Target, scope, and permission were recorded before probing.
- [ ] All 3xx endpoints and destination parameters were inventoried.
- [ ] Baselines were recorded for missing, relative, and external values.
- [ ] Plain destination control was tested on every redirector.
- [ ] Allowlist bypass families were tested one change at a time.
- [ ] Parser differential cases were recorded with both host beliefs.
- [ ] Stored and non-query destination carriers were tested.
- [ ] OAuth redirect URIs were compared exactly against registration.
- [ ] OAuth proofs used only tester-owned clients and test accounts.
- [ ] Phishing relevance was shown with an inert tester page only.
- [ ] SSRF pivot claims rest on fetcher-following evidence.
- [ ] Chained redirectors on trusted domains were checked.
- [ ] Proven impact and inferred impact are stated separately.
- [ ] Evidence follows the Evidence -> Finding -> Path format.
- [ ] Test codes and tokens were revoked and noted as revoked.
- [ ] A retest plan with the exact values is agreed.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-open-redirect - redirect chain abuse.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_open_redirect.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py open-redirect --help
```

Sinopsis: `usage: offensive_open_redirect [-h] [--url URL] [--deep] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py open-redirect --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py open-redirect --evidence ./evidence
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
| `--deep` | cek body/meta/JS juga |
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
