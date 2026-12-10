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
