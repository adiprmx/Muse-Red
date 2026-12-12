---
name: offensive-oauth
description: Authorized testing of OAuth 2.0 and OpenID Connect flows for redirect URI abuse, token leakage, PKCE bypass, and account takeover in web and mobile applications.
---

# OAuth / OIDC Abuse
Systematic, proof-of-concept level testing of OAuth 2.0 and OpenID Connect implementations, centred on redirect URI abuse, token leakage, and PKCE bypass.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
OAuth 2.0 delegates authorization without sharing passwords.
OpenID Connect (OIDC) adds an identity layer on top of OAuth.
Both rely on a chain of redirects, parameters, and tokens.
A single weak link in that chain can yield full account takeover.

The core actors are worth fixing in mind before any test:
- Resource owner: the user who approves access.
- Client: the application requesting access, public or confidential.
- Authorization server: issues codes, tokens, and ID tokens.
- Resource server: the API that accepts access tokens.
- Relying party: the OIDC name for the client.

The core artefacts are equally important:
- Authorization code: short-lived, single-use in a correct server.
- Access token: bearer credential for an API, opaque or JWT.
- Refresh token: long-lived credential that mints new access tokens.
- ID token: signed JWT carrying identity claims.
- Code verifier and code challenge: the PKCE pair.
- State: client-generated value binding a request to a callback.
- Nonce: client-generated value binding an ID token to a request.

Most OAuth failures are not cryptography failures.
They are validation failures:
- A redirect URI compared loosely instead of exactly.
- A code accepted twice, or by the wrong client.
- A token placed where logs, referers, or third parties can read it.
- A state or nonce value generated but never verified.
- A scope accepted from the client without server-side policy.

> **The principle:** Every parameter is inventoried before any parameter is mutated.

This skill treats the flow as a state machine to be mapped first. Every finding is proved with the smallest exchange that shows impact. No destructive payload is needed here: token capture, code replay, and scope escalation are shown by controlled requests between tester-owned or authorised accounts.

## When to use
Use this skill when any of the following are in scope:
- A "Sign in with ..." button for a social or enterprise provider.
- An authorization endpoint, token endpoint, or userinfo endpoint.
- A mobile application using a custom scheme or claimed link.
- A single-page application using the implicit or code flow.
- An API that accepts bearer tokens issued by another service.
- A device code, client credentials, or password grant in use.
- A consent screen that lists scopes the user did not expect.
- An account-linking flow that merges a social login with a
  pre-existing local account.
- A logout, token revocation, or session termination endpoint.
- A migration from a legacy grant to authorization code with PKCE.

Do not use this skill as the primary method when:
- The target is a pure SAML federation with no OIDC layer.
- The issue is a generic open redirect with no token involved.
- The token is a self-contained session cookie with no OAuth flow.
- The engagement forbids interacting with a third-party provider.
In those cases record the boundary and hand the lead to the matching specialism. 
## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission BEFORE any active step. Authorized use only. No step in this skill is exempt.

Before sending a single mutated request, write down:
- The client name, client ID, and whether it is public or
  confidential, exactly as observed in legitimate traffic.
- The authorization server hostname and its discovery document URL.
- Every redirect URI registered or observed for that client.
- The test accounts available, their owners, and their roles.
- Which accounts belong to the tester and which are provided
  by the client organisation for the engagement.
- The third-party identity providers in scope, named explicitly.
- Whether testing against the live provider is permitted, or
  whether only the client's own integration may be exercised.
- The permitted window, rate expectations, and stop conditions.
- The data handling rule for captured codes and tokens: they are
  credentials, they are redacted in notes, and they are never
  pasted into tickets, chats, or third-party tools.
- The named authoriser and the engagement reference.

Hard boundaries that apply throughout:
- Never complete a flow as a real third-party user.
- Never harvest codes or tokens belonging to other people.
- Capture is proved with tester-controlled accounts only.
- A token captured from a tester account proves the flaw class;
  it does not license trying that token against other tenants.
- Stop and escalate if a test reaches production data belonging
  to someone outside the agreed test population.
- Respect provider terms for the identity provider itself;
  the authorisation covers the client's integration, and only
  covers the provider directly when it says so in writing.

## Workflow

```mermaid
flowchart TD
    A["1 · Discover and fingerprint"] --> B["2 · Inventory parameters"] --> C["3 · Establish a clean baseline"] --> D["4 · Redirect URI testing"] --> E["5 · Flow and grant testing"] --> F["6 · PKCE, state, and nonce testing"] --> G["7 · Token leakage and storage testing"] --> H["8 · Scope, consent, and privilege testing"] --> I["9 · Account linking and session testing"] --> J["10 · Confirm, minimise, and report"]
```
Follow the phases in order. Do not skip the mapping phases.

### Phase 1 - Discover and fingerprint
1. Open the login flow in a clean browser profile.
2. Record the full redirect chain from first click to callback.
3. Fetch the discovery document at the well-known OIDC path.
4. Record issuer, authorization, token, userinfo, JWKS, and
   revocation endpoints exactly as published.
5. Note which grants and response types the server advertises.
6. Note which scopes and claims the server advertises.
7. Compare the discovery document against observed behaviour;
   advertised support and enforced behaviour often differ.
8. Identify the client type from evidence, not from appearance.

### Phase 2 - Inventory parameters
9. Capture one complete, legitimate authorization request.
10. List every parameter: client_id, redirect_uri, response_type,
    scope, state, nonce, code_challenge, code_challenge_method,
    prompt, max_age, login_hint, and any vendor extensions.
11. Capture the matching callback and token exchange.
12. Record where each token travels: fragment, query, header,
    POST body, or local storage.
13. Record token lifetimes from expires_in and JWT exp claims.
14. Record refresh behaviour: rotation, reuse detection, binding.

### Phase 3 - Establish a clean baseline
15. Complete the flow start to finish with a tester account.
16. Save the baseline requests and responses as evidence.
17. Confirm which API calls the access token authorises.
18. Confirm what happens on logout and on revocation.
19. Confirm the negative baseline: a request with no token,
    and a request with an expired token, both fail cleanly.

### Phase 4 - Redirect URI testing
20. Test exact-match enforcement with minimal mutations.
21. Work through the redirect URI table in Techniques below.
22. For each mutation, record whether the server rejected the
    request, redirected with an error, or issued a code.
23. Where a code is issued to a tester-controlled destination,
    prove capture only; do not race a real victim flow.

### Phase 5 - Flow and grant testing
24. Test response_type downgrade and hybrid combinations.
25. Test grant types the client should not be allowed to use.
26. Test code replay, code reuse across clients, and code
    substitution between two tester accounts.
27. Test the token endpoint for client authentication gaps.

### Phase 6 - PKCE, state, and nonce testing
28. Test code exchange with no verifier, a wrong verifier,
    and a verifier belonging to a different flow.
29. Test plain versus S256 challenge methods.
30. Test missing, static, predictable, and unverified state.
31. Test missing, replayed, and mismatched nonce in ID tokens.

### Phase 7 - Token leakage and storage testing
32. Trace tokens through browser history, logs, and referers.
33. Check third-party scripts and analytics on callback pages.
34. Check mobile deep links, WebViews, and custom schemes.
35. Check error pages and debug output for token reflection.

### Phase 8 - Scope, consent, and privilege testing
36. Request scopes beyond the baseline and observe enforcement.
37. Tamper with scope at the token and refresh steps separately.
38. Test consent bypass, pre-approved consent, and prompt values.
39. Test resource indicators and audience restriction where used.

### Phase 9 - Account linking and session testing
40. Test linking a social identity to an existing local account.
41. Test login CSRF through an unprotected callback.
42. Test session fixation across the OAuth round trip.
43. Test logout: local only, provider only, or both.

### Phase 10 - Confirm, minimise, and report
44. Re-run each candidate finding from a clean profile.
45. Reduce it to the smallest request pair that proves impact.
46. Record the affected client, endpoint, and parameter exactly.
47. Write the finding using the Evidence -> Finding -> Path form.
48. Revoke and discard every token and code captured in testing.

## Techniques
Techniques are grouped by family. Within each family the table
names the variant, the condition that makes it possible, the
signal that it worked, and the edge cases that change the result.

### Redirect URI abuse
The redirect URI is the delivery address for codes and tokens.
If the server will deliver to an address the attacker controls,
the rest of the flow's protections are largely irrelevant.

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Exact match absent | Server uses prefix comparison | Code arrives at a longer URI under the registered prefix | Some servers normalise trailing slashes only |
| Subdomain takeover | Any subdomain of a registered domain accepted | Code arrives at a tester subdomain | Wildcard may apply to host but not to path |
| Path traversal in URI | Registered path compared loosely | Code arrives after dot-segment normalisation differences | Servers differ on encoded versus decoded paths |
| Trailing slash variation | Slash optional in comparison | Both forms accepted, one unregistered | Often benign alone, chains with open redirect |
| Query parameter addition | Extra query parameters ignored | Code appended to an attacker-chosen parameter set | Dangerous when the page reflects parameters |
| Fragment manipulation | Fragment accepted in registered URI | Token in fragment delivered to a changed fragment target | Browsers strip fragments server-side; check client handling |
| Open redirect chaining | Registered URI itself redirects onward | Code forwarded to a second, attacker destination | The classic chain: loose URI plus open redirect |
| Localhost port variance | Localhost registered without a port | Code delivered to any local port | Legitimate for native apps per best practice; scope decides severity |
| Custom scheme hijack | Mobile app registers a generic scheme | A second app claiming the scheme receives the code | Scheme collisions are common on mobile platforms |
| Scheme downgrade | HTTPS registered URI also accepted over HTTP | Code travels in clear text to the HTTP variant | Check both host and scheme comparison together |
| Unicode and host confusion | Host parsed differently by server and browser | Code delivered to a look-alike host | Punycoded and trailing-dot hosts are the usual forms |
| Parameter pollution | Duplicate redirect_uri parameters | Server validates the first, browser or client uses the last | Framework parameter parsing decides which wins |
| URI in a later parameter | A post-login return parameter is unvalidated | Code itself is safe, the session after login is redirected | Record as a chained finding, not a pure URI flaw |
| Wildcard registration | A literal wildcard was registered by the client | Any URI under the pattern receives codes | Sometimes an intentional test client left in production |

Testing notes for this family:
- Change one element at a time: scheme, host, port, path, query.
- Record the server's error: an error rendered at the provider
  means rejection; an error rendered at the callback means delivery.
- A code delivered to a tester-controlled page is the proof.
  A screenshot of an error message is not.
- Check whether the leaked artefact is a code, an access token,
  or an ID token; the impact and the remediation differ.
- For implicit and hybrid flows the token itself is delivered,
  which removes the token endpoint as a compensating control.
- For code flow, delivery alone is not always takeover: note
  whether PKCE or client authentication still blocks exchange,
  and report that residual control honestly.

### Token leakage
Tokens leak through placement, logging, and sharing, not only
through redirect validation.

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Token in query string | Implicit flow or careless callback handling | Token appears in server logs and browser history | Query tokens also leak via Referer to third parties |
| Referer leakage | Callback page loads external resources | Full callback URL sent in a Referer header | Referrer-Policy on the callback page decides exposure |
| Browser history exposure | Token in URL on a shared device | Token recoverable from history after the session | Fragment tokens persist in history too |
| Third-party script access | Analytics or chat widgets on the callback page | Script can read the fragment or query token | Single-page apps often route the callback through trackers |
| Log and telemetry leakage | URLs logged with full query strings | Token present in application or proxy logs | Ask where logs go; retention multiplies exposure |
| Local storage persistence | SPA stores tokens in web storage | Any script on the origin can read the token | Storage choice is a risk decision, not an automatic flaw |
| WebView leakage | Mobile WebView shares state broadly | Token visible to injected or neighbouring content | Check custom headers and JavaScript bridges |
| Deep link forwarding | Link handler passes the full URL onward | Token forwarded to analytics or crash reporting | Crash reporters frequently capture URLs by default |
| Error page reflection | Errors echo the request URL or parameters | Token reflected in a shareable error page | Reflection plus caching raises severity |
| Post-message leakage | SPA uses postMessage without origin checks | Token or code sent to an unexpected origin | Wildcard target origins are the recurring pattern |
| Clipboard and share flows | App offers share or copy on a result URL | Token included in a shared link | Rare, but decisive when present |
| Screenshot and screen sharing | Token visible in an address bar | Token disclosed in support screenshots | A usability consequence of URL-carried tokens |

Testing notes for this family:
- Follow the token, not the code. List every place it lands.
- Distinguish first-party logging from third-party disclosure.
- A token in a fragment is not sent to the server, but is fully
  available to every script running on the callback page.
- Short token lifetimes reduce, but do not erase, leakage impact.
- Note whether the leaked token is usable from another network
  location; sender-constraining changes the impact statement.

### PKCE bypass and downgrade
PKCE binds an authorization request to the client instance that
started it. It protects public clients where no secret can be kept.

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| PKCE not required | Server issues codes without a challenge | Code exchanges with no verifier at all | Confidential clients may rely on a secret instead; record client type |
| Challenge ignored | Server accepts any verifier | Exchange succeeds with a random verifier | Test with a verifier from a different flow as well |
| Plain method accepted | Server allows the plain challenge method | Challenge equals verifier, interception defeats the control | Discovery may advertise S256 while plain still works |
| Downgrade by omission | Removing challenge parameters still issues a code | Flow completes with no PKCE binding | The most common real-world PKCE failure |
| Challenge not bound to code | Verifier from flow A redeems a code from flow B | Cross-flow exchange succeeds | Requires two tester flows running in parallel |
| Challenge reuse | Same challenge accepted across many codes | One interception compromises later flows | Check per-code binding, not just presence |
| Verifier length ignored | Trivially short verifiers accepted | Short verifier exchange succeeds | Weak verifiers shrink the guessing space |
| Web fallback without PKCE | Mobile flow has a web fallback lacking PKCE | Fallback path exchanges intercepted codes | Fallback and embedded-browser paths are often weaker |
| Confidential client confusion | Server treats a public client as confidential | No secret and no PKCE both accepted | Client registration drift is the usual root cause |

Testing notes for this family:
- Always run the negative test first: no challenge, then attempt
  exchange with no verifier. Record both halves.
- A bypass is proved at the token endpoint, not at the
  authorization endpoint. Issuance alone is a lead.
- State the attack precondition plainly: PKCE failures matter
  when a code can be intercepted, so name the interception
  channel the engagement has already established.
- Do not claim PKCE absence as critical for a confidential
  client that correctly authenticates with a strong secret.

### State, nonce, and login CSRF
State defends the client against login CSRF.
Nonce defends the relying party against ID token replay.

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| State missing | Client sends no state | Callback accepted without any binding value | Some frameworks add state invisibly; verify in traffic |
| State not verified | Client accepts any state on callback | A flow started in one browser completes in another | Verification may exist but ignore mismatches |
| State static | Same state across users and sessions | One captured state serves every victim flow | Static values often come from hard-coded examples |
| State predictable | State derived from a counter or timestamp | Next state can be computed in advance | Check entropy across several flows |
| State leaked | State appears in a referer or log | State usable to complete a forced flow | Leakage chains with an unprotected callback |
| Login CSRF | Callback creates a session without checks | Tester session becomes the other tester account | Prove with two tester accounts only |
| Nonce missing | ID token accepted with no nonce check | A token from an earlier flow is replayed | Implicit and hybrid flows expose this most |
| Nonce not bound | Any nonce in the token is accepted | Token minted for one request validates for another | Requires minting two tokens to compare |
| Nonce reuse accepted | Same nonce validates repeatedly | Replay of one ID token succeeds | Pair with token lifetime when judging impact |

### Grant, response type, and flow confusion

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Implicit flow enabled | Legacy response type still allowed | Token returned directly in the fragment | May be intentionally kept for a legacy client; check which client |
| Hybrid flow confusion | Hybrid response types accepted unexpectedly | Code and token both delivered, checks split between them | Each artefact may be validated by different code paths |
| Password grant enabled | Resource owner password grant still live | Credentials exchange directly for tokens | Bypasses MFA and consent by design |
| Client credentials misuse | User context accepted on a machine grant | User data returned with no user in the flow | Check audience and tenant on the resulting token |
| Device code abuse | Device flow enabled without need | A code displayed anywhere can be approved by a tester account | Social engineering preconditions must be stated |
| Code replay | Code accepted more than once | Second exchange returns fresh tokens | Some servers revoke on reuse instead of rejecting; record which |
| Code substitution | Code from account A used in account B session | Session becomes account A | The classic mix-up; prove with two tester accounts |
| Cross-client code use | Code issued to client A redeemed by client B | Tokens issued to the wrong client | Client authentication at exchange decides this |
| Refresh token reuse | Old refresh token still works after rotation | Two valid refresh chains exist in parallel | Reuse detection may revoke the family; record behaviour |
| Refresh token not bound | Refresh token works for a different client | Tokens minted under the wrong registration | Check binding to client, user, and scope together |
| Token endpoint auth gap | Confidential client exchanges with no secret | Exchange succeeds with only the code | Basic, body, and assertion auth methods differ; test each |
| JWT bearer assertion abuse | Loosely verified client assertions accepted | Self-signed assertion exchanges for tokens | Key source and audience checks decide exploitability |

### Scope, consent, and audience

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Scope escalation at authorize | Client requests extra scopes silently | Token carries scopes never consented to | Server policy may cap by client; test per client |
| Scope escalation at token | Extra scope added during code exchange | Returned token exceeds the authorized grant | Compare granted scope in both responses |
| Scope escalation at refresh | Refresh request widens the original grant | Refreshed token gains new privileges | A correct server can only narrow on refresh |
| Consent bypass via prompt | prompt=none or a skipped prompt auto-approves | No consent screen, grant still issued | Silent approval may be intended for trusted clients |
| Pre-ticked consent | Consent screen defaults to full approval | One click grants the maximum scope set | A design risk; report with the exact screen as evidence |
| Offline access surprise | Refresh tokens issued without clear consent | Persistent access survives password change | Check revocation behaviour before rating severity |
| Audience confusion | Token for one API accepted by another | Same token opens two unrelated resources | Resource indicators and aud claims are the controls |
| Tenant confusion | Token from one tenant accepted in another | Cross-tenant data access with a tester token | Multi-tenant SaaS is the highest-impact setting |
| Claim over-trust | Client trusts an unverified claim | Email or group claim alone grants privilege | Unverified email claims are the recurring example |
| Email change takeover | Provider email changed, local account follows silently | Local account now controlled via the new email | Account linking rules decide the outcome |

### ID token validation

| Check | Failure mode | Signal | Edge cases |
|---|---|---|---|
| Signature | Not verified, or wrong key accepted | A modified tester ID token validates | Test only with tokens issued to tester accounts |
| Algorithm | None or unexpected algorithm accepted | Token with a weakened algorithm validates | Key type confusion belongs to JWT testing depth |
| Issuer | Iss claim not compared to discovery | Token from a look-alike issuer accepted | Multi-issuer tenants need an explicit allow list |
| Audience | Aud does not contain the client ID | Token issued to another client accepted | Azp handling matters in multi-audience tokens |
| Expiry | Expired token accepted | Old tester token still creates a session | Clock skew allowances are small by design |
| Authorized party | Azp ignored where required | Token presented by the wrong party accepted | Relevant in hybrid and aggregated claims setups |
| Auth time | Max_age ignored | A stale authentication satisfies a fresh-auth demand | Step-up flows depend on this check |
| ACR and AMR | Assurance claims trusted without policy | Weak authentication satisfies a strong requirement | Report the policy mismatch, not just the claim |

### Account linking and session lifecycle

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Pre-account takeover | Attacker registers locally with a victim email, victim later links social login | Linked account retains the earlier credential | Prove the pattern with tester addresses only |
| Link without re-authentication | Linking requires no fresh proof | A hijacked session gains a permanent second login | Fresh-auth requirements vary; record the actual gate |
| Unlink lockout or takeover | Unlinking removes the only safe credential | Account recovery path changes unexpectedly | Availability and takeover both matter here |
| Duplicate identity merge | Two providers assert the same email | Accounts merge without explicit user intent | Email verification status at each provider decides risk |
| Session not rotated | Session ID survives the OAuth round trip | A fixated session becomes authenticated | Pair with a fixation test on the pre-login session |
| Logout incomplete | Provider logout leaves the local session alive | Local session still valid after global logout | Front-channel and back-channel logout differ |
| Revocation ignored | Revoked token still accepted by the API | Token works after the revocation call | Propagation delay must be measured, not assumed |
| Password change persistence | Refresh tokens survive a password change | Old refresh chain still mints tokens | Some providers intentionally keep grants; record policy |

## Tooling
> [!TIP]
> Use ordinary tooling, driven carefully. No exotic kit is required.

### Terminal
- curl for discovery documents, token endpoint probes, and
  userinfo calls, with full request and response saved.
- A JWT decoder for reading header and claims offline; decoding
  is inspection, never a substitute for validation testing.
- openssl for inspecting certificates and JWKS material where
  a signature question needs grounding.
- Scripting in the shell or Python for repeating a token exchange
  with one parameter changed at a time.
- jq or an equivalent JSON filter for comparing token responses
  across baseline and mutated runs.
- Keep every script small, readable, and saved with the evidence.

### Browser
- A clean browser profile per tester account, so cookies and
  storage never bleed between identities.
- Developer tools network view for the full redirect chain,
  including fragments that server logs never see.
- Storage inspection for tokens placed in web storage or cookies.
- A second browser or container profile to prove login CSRF
  and code substitution between two distinct sessions.
- Disable extensions during evidence capture; note the browser
  and version used for every browser-based proof.

### Burp Suite via Burp MCP
- Use Burp Suite through Burp MCP to intercept, inspect, and
  replay the authorization and token exchanges.
- Proxy history is the primary record: filter it to the provider
  and client hosts and export the baseline flow first.
- Repeater is the workhorse for one-parameter mutations of the
  token request: verifier, scope, client authentication, grant.
- Comparer is well suited to baseline versus mutated token
  responses, especially granted scope and claim differences.
- Decoder helps inspect encoded parameters and JWT segments
  without leaving the proxy workflow.
- Sequencer can support an entropy opinion on state and nonce
  values collected across many legitimate flows.
- Site map and target scope keep provider, client, and API hosts
  separated so evidence never mixes tenants or environments.
- Collaborator-style out-of-band interaction is rarely needed
  here; where a redirect target must be observed, a simple
  tester-controlled page that logs arrivals is sufficient.
- Never point automated scanning at a live identity provider.
  Mutations in this skill are manual, single-request, and paced.

## Deep dive: redirect_uri validation failure taxonomy
RFC 6749 §3.1.2 already required the authorization server to
compare a presented redirect_uri against the registered value,
and RFC 9700 §2.1 hardened that into a simple rule: exact string
comparison, no exceptions for "close enough". Every failure
below is a way an implementation drifts from exact comparison.
Classify the failure precisely, because the fix the client must
apply — and the residual risk after a partial fix — differs
per class.

### Class 1: comparison-operator failures
The server compares, but with the wrong operator.
- Prefix match: the presented URI must merely start with the
  registered string. Registered `https://client.lab.local/cb`
  also matches `https://client.lab.local/cb.evil.lab.local/`
  when the comparison ignores the host/path boundary, and
  matches `https://client.lab.local/cb/../../attacker` before
  normalisation.
- Suffix or domain-suffix match: any host ending in the
  registered domain passes, so `evilclient.lab.local` or
  `client.lab.local.evil.example` may pass depending on which
  side of the string the check anchors to.
- Substring/contains match: the registered string appearing
  anywhere in the presented URI passes, including inside a
  query parameter of an attacker host:
  `https://evil.example/?next=https://client.lab.local/cb`.
- Regular-expression registrations: a stored pattern with an
  unescaped dot (`client.lab.local`) matches `clientXlab.local`,
  and an unanchored pattern matches anywhere in the string.
Test method: mutate one component at a time and record which
mutations pass. The pattern of passes reveals the operator:
prefix failures pass longer paths, suffix failures pass longer
hosts, contains failures pass the registered string in a query.

### Class 2: normalisation mismatches
The server and the browser parse the same URI differently, and
the attacker lives in the gap.
- Dot segments: `/cb/../attacker` is collapsed by the browser
  but compared literally by the server, or the reverse.
- Percent-encoding: `%2e%2e%2f`, double-encoded `%252e`, and
  encoded host characters are decoded by one side only.
- Case: scheme and host are case-insensitive, paths usually are
  not; a server that lowercases the whole URI for comparison
  can be steered to a case-sensitive path it never registered.
- Trailing dot and default port: `client.lab.local.` and
  `client.lab.local:443` denote the same origin to the browser
  but differ as strings.
- Backslash and userinfo: browsers accept
  `https://client.lab.local\@evil.example/` and
  `https://client.lab.local@evil.example/` forms that naive
  string checks misread; the real host is after the `@`.
- Unicode/IDNA: a homograph or a punycode form the server
  compares in a different normal form than the browser renders.
For each candidate, the proof is identical: the browser, given
the server's redirect, lands on the tester-controlled page and
the page logs the arriving code or token.

### Class 3: structural registration abuse
The comparison is exact, but what was registered is too broad.
- Wildcard host or path registered for convenience during
  development and left in production.
- A whole tenant domain registered, where any customer of that
  platform (blog hosts, gist-style services, user pages) can
  host a capture page under the registered suffix.
- A registered URI pointing at a page with its own open
  redirect: the code arrives at the registered address, which
  forwards it — with the full query string — to a `next`,
  `return`, or `url` parameter the attacker supplies. This is
  the open-redirect chain of RFC 9700 §4.11, and it converts a
  correct exact-match implementation into a capture channel.
- A registered URI on a subdomain that can be claimed after a
  dangling DNS record (subdomain takeover): the registration
  never changed, the owner of the address did.
- Localhost registrations without a port, per RFC 8252 loopback
  practice for native apps: legitimate for a desktop client,
  a finding when the same client ID is used by a web client.

### Class 4: parameter-level delivery tricks
- Duplicate redirect_uri parameters: the server validates the
  first occurrence, the framework or browser acts on the last
  (or the reverse). Send both, observe which receives the code.
- redirect_uri supplied at authorize time but a different one
  supplied at token-exchange time: RFC 6749 §4.1.3 requires the
  token endpoint to verify the exchange redirect_uri is
  identical to the authorize one when it was present. Test by
  exchanging with the redirect_uri omitted, then altered.
- response_mode manipulation: `form_post` versus query/fragment
  delivery changes where artefacts land and what logs them;
  a client that accepts both may accept the weaker one.
- Error-path delivery: even when the server refuses to issue a
  code to a bad URI, some servers still redirect there with an
  `error` parameter — and occasionally with state or other
  values reflected. An error redirect to an attacker URI is
  itself an open redirector on the authorization server
  (RFC 9700 §4.11.2) and must be reported as such.

### Assessment notes for this family
- Record the server's behaviour matrix, not a single success:
  rows are mutations, columns are reject / error-at-registered /
  error-at-presented / code-delivered.
- A code delivered to an attacker URI is not automatically a
  takeover: PKCE and confidential-client authentication may
  still block exchange. State which compensating control was
  tested and what it did. RFC 9700 §4.1.3's countermeasures
  assume defence in depth, and the report should mirror that.
- For implicit/hybrid delivery the artefact is the token
  itself, so the same URI flaw is one severity step higher:
  there is no token endpoint left to save the flow.

## Deep dive: state, nonce, and login CSRF mechanics
RFC 6749 §10.12 makes state the CSRF defence for the redirect
endpoint; the OpenID Connect Core specification makes nonce
the binding between an authentication request and the ID token
returned for it. Both fail in the same three ways: absent,
present but unverified, or verified against the wrong thing.

### How login CSRF actually completes
1. The attacker starts a flow in their own browser, signs in
   at the provider as themselves, and stops at the callback
   URL — code and state in hand, callback not yet visited.
2. The attacker plants that callback URL where a victim's
   browser will visit it while holding a session at the
   client (an image tag, a link, a redirect chain).
3. The victim's browser calls the callback. If the client
   does not verify that the state matches a value stored in
   the victim's own session, it exchanges the attacker's code
   and creates a session — as the attacker.
4. Everything the victim now does (uploads, payment details,
   messages) lands in the attacker's account, retrievable
   later by signing in normally.
The mirror image is session swapping in the other direction:
a victim's code delivered into an attacker-held session is
code injection (next section). The distinguishing test is
always the same: start the flow in profile A, complete the
callback in profile B, and observe whose account B becomes.

### State failure sub-classes worth separating
- Absent from the request and not missed at the callback.
- Present in the request, stored nowhere, compared to nothing.
- Compared, but the comparison accepts an empty or missing
  callback state when the stored value exists (fail-open on
  absent parameter is the recurring implementation bug).
- Bound to nothing: verified against a cookie the attacker can
  also set on the client domain (a sibling subdomain that sets
  cookies for the parent can fixate both state and session).
- Low entropy: collected across 20 flows, values that are
  sequential, timestamp-derived, or shorter than 128 bits of
  entropy are guessable; Burp Sequencer gives an opinion, but
  reading the generation code path in traffic (incrementing
  counters are obvious) is usually decisive.
- Reusable: the same state accepted for a second callback
  after a completed flow, so one leaked state has a long life.

### Nonce failure sub-classes
- ID token accepted when the request carried no nonce and the
  token carries none — replay of any captured ID token works.
- Nonce in the token not compared to the request value:
  mint tokens in two tester flows and present flow A's token
  to flow B's callback.
- Nonce checked only in implicit/hybrid delivery and skipped
  on the code-flow back channel, or the reverse.
- Nonce stored in a cookie rather than the server session, so
  the fixation route available against state applies here too.
Impact framing: a nonce failure is an ID-token replay finding,
and its severity is set by how a tester obtained a token —
fragment leakage, logs, or a sibling client of the same IdP
are the realistic sources; say which one was demonstrated.

## Deep dive: code interception, injection, and replay
The authorization code is a single-use, short-lived bearer
artefact whose entire security rests on four bindings: to the
client, to the redirect URI, to the PKCE challenge (when used),
and to one redemption. Test each binding independently.

### Code replay
Redeem a code, then redeem the identical code a second time
in a separate request. RFC 9700 §2.1.1 expects the server to
deny the second use and, ideally, to revoke the tokens minted
by the first when reuse is detected — reuse is evidence the
code leaked. Record which of three behaviours the server
shows: silent second issuance (worst), rejection only, or
rejection plus revocation of the first token set (best).
Also vary the timing: replay inside the code's stated lifetime
and after it; a server that enforces single-use but not expiry
still hands a long window to anyone who logs callback URLs.

### Code injection into a victim session
RFC 9700 §4.5 describes the attack: the attacker obtains a
code for their own account, then causes a victim's browser to
present that code at the client's callback. Without state
verification — or with PKCE absent so nothing else binds the
code to the browser that started the flow — the victim is
signed in as the attacker. The tester proof uses two tester
accounts and two browser profiles; the write-up must name
which binding failed, because the fixes differ (state for
CSRF, PKCE or nonce per §4.5.3 for injection).

### Cross-client and cross-tenant redemption
- Redeem client A's code at the token endpoint presenting
  client B's identity. A correct server binds the code to the
  issuing client and rejects this even when B authenticates
  properly — B is simply the wrong client.
- Where one authorization server hosts several tenants or
  environments, redeem a code across that boundary too;
  registration drift between staging and production clients
  is a recurring real-world cause.
- Swap only the redirect_uri at exchange (see the redirect
  taxonomy): the §4.1.3 identity check is a separate control
  from the authorize-time comparison and fails separately.

### Interception channels that make code theft realistic
Name the demonstrated channel in every code finding; a code
is only dangerous once it leaves the intended browser.
- A redirect URI flaw (previous section) delivering the code
  to an attacker page directly.
- A mobile custom scheme claimed by two apps, so the OS
  delivers the callback to the wrong one (RFC 8252 exists
  precisely because loopback and claimed HTTPS links are the
  safer native patterns).
- Callback URLs written to server, proxy, or analytics logs
  that a lower-privileged audience can read.
- Referer leakage from the callback page to third-party
  resources while the code is still in the query string —
  RFC 9700 §4.2; the code is usually still live when the
  Referer fires, which is what makes this channel practical.
- An embedded WebView whose navigation events are visible to
  the hosting app or to injected JavaScript bridges.

## Deep dive: implicit flow legacy issues
RFC 9700 §2.1.2 is blunt: clients MUST NOT use the implicit
grant or any response type that returns tokens from the
authorization endpoint. Where it survives, assess it as a
cluster of exposures rather than a single finding.
- Token in the fragment: never sent to the server, but visible
  to every script on the callback page, retained in browser
  history, and carried by any in-page navigation that copies
  the URL. One XSS anywhere on the callback origin — however
  minor elsewhere — becomes token theft here.
- No token-endpoint step means no client authentication and
  no PKCE: possession of the token is the whole proof, and
  access token injection (RFC 9700 §4.6) — planting a token
  obtained for one client into another client's session —
  has no back-channel check to stop it.
- Referrer leakage is at its worst here: the fragment is not
  sent in Referer, but SPA routers commonly rewrite fragment
  tokens into query strings or paths during routing, after
  which normal Referer and logging exposure applies. Trace
  the token through the router, not just to the landing URL.
- Hybrid variants (`code id_token`, `code token`) split
  validation: the front-channel ID token is checked in the
  browser, the code at the server. Test whether the client
  verifies that both artefacts belong to the same user and
  the same flow (the `c_hash`/`at_hash` claims exist for
  exactly this binding and are frequently unverified).
Assessment output for a legacy implicit client: the migration
recommendation (code flow with PKCE) plus each demonstrated
exposure listed separately, since a client that cannot migrate
immediately can still fix Referrer-Policy, history handling,
and hash-claim verification one by one.

## Deep dive: PKCE downgrade mechanics
RFC 7636 defines the mechanism; RFC 9700 §4.8 names the
attack. The downgrade works because the authorization server,
not the client, decides whether a challenge is required —
and an attacker who can strip parameters from a flow they
intercept (a malicious app handling the redirect, a network
position on a non-TLS leg, a compromised deep link) removes
`code_challenge` and `code_challenge_method` from the
authorization request. If the server issues a code anyway,
the later exchange needs no verifier, and the interception
the PKCE was deployed to defeat succeeds silently.
Test sequence, in order:
1. Baseline: full flow with S256; confirm exchange requires
   the correct verifier.
2. Omit both challenge parameters at authorize. If a code is
   issued, attempt exchange with no verifier, then with a
   random verifier. Either success is the finding.
3. Send `code_challenge_method=plain` with the challenge equal
   to a known verifier value. Acceptance means interception
   defeats PKCE completely, since the "challenge" travelling
   with the request is itself the secret.
4. Keep S256 but attempt exchange with the verifier of a
   parallel flow: tests per-code binding rather than presence.
5. Check the discovery document: `code_challenge_methods_supported`
   advertising only S256 while plain still works at runtime is
   a common split between published and enforced behaviour.
Severity calibration: the finding is strongest for public
clients (mobile, SPA) where interception channels are real.
For a confidential client with strong authentication, report
the downgrade as a defence-in-depth failure, not a takeover.

## Deep dive: device-code flow abuse
RFC 8628 moves authorization to a second device: the client
obtains a device_code (kept secret) and a short user_code,
the user enters the user_code at a verification URI, and the
client polls the token endpoint until approval. The abuse
surface follows directly from that shape.
- Phishing with user codes: the code is short, human-typed,
  and entered on the genuine provider page, so a lure ("enter
  this code to verify your account") produces a real consent
  on the real site for the attacker's waiting client. The
  tester demonstration is self-contained: start a device flow
  for a client the tester controls, approve it with a second
  tester account, and show tokens arriving at the first —
  the social-engineering precondition is stated, not acted
  out against anyone.
- Consent context: check what the verification page shows.
  A page that names the client clearly, lists scopes, and
  warns about codes received from third parties resists the
  lure; a bare code box does not. Record the exact screen.
- Polling window and code lifetime: a long device_code
  lifetime with a generous polling interval gives a phished
  approval a long collection window. Note `expires_in` and
  `interval` from the device authorization response and test
  that polling faster than the interval yields `slow_down`,
  and that polling after expiry yields `expired_token`.
- Error-oracle behaviour: `authorization_pending`, `slow_down`,
  `access_denied`, and `expired_token` are the RFC 8628 §3.5
  answers; a server that distinguishes "code never existed"
  from "code exists, pending" leaks which user codes are live,
  shrinking a brute-force search over the code space. Check
  the user_code entropy implied by its character set and
  length, and whether the verification endpoint rate-limits
  guesses per code and per account.
- Client binding: device flows are for public clients, so the
  device_code is a bearer secret. Test whether a device_code
  obtained by one client instance can be redeemed presenting
  a different client_id, and whether approval by any signed-in
  user completes the flow with no binding to an intended
  account — that absence is what makes the phishing variant
  work, and it belongs in the finding text.

## Deep dive: client authentication, secrets, and assertions
How a confidential client proves itself at the token endpoint
decides whether stolen codes and refresh tokens are usable by
anyone else. RFC 9700 §2.5 expects strong client
authentication wherever the client type allows it.
- client_secret provenance questions that drive the tests:
  Is one secret shared across every installation of a mobile
  or desktop app (extractable from one copy, valid for all)?
  Is the secret committed in a public repository, shipped in
  a JavaScript bundle, or printed in support documentation?
  Is rotation possible without downtime, and has it ever
  happened? A secret that cannot be rotated is a permanent
  credential and should be reported as such.
- Authentication method confusion: test each of
  `client_secret_basic`, `client_secret_post`, and no
  authentication against the same code. Servers that accept a
  weaker method than the client's registered
  `token_endpoint_auth_method` — including accepting the
  secret in the body when only Basic is registered — widen
  where the secret is logged and cached.
- JWT client assertions (`private_key_jwt`): the client signs
  a short-lived assertion instead of sending a shared secret.
  Assessment targets the verification, not the cryptography:
  does the server check `aud` equals the token endpoint, `exp`
  is near-term, `jti` is not replayed within its validity,
  `iss` and `sub` both equal a registered client_id, and the
  verification key comes only from that client's registered
  JWKS/JWKS URI? A self-signed assertion built by the tester
  with an unregistered key must fail; if the server fetches
  keys from an assertion-supplied `jku`/`x5u` header, that is
  a key-substitution finding on its own.
- Symmetric assertion methods (`client_secret_jwt`) inherit
  the shared-secret problems above; note which is in use.
- Public client misregistered as confidential (or the reverse)
  shows up as a token endpoint that accepts no authentication
  from a client that also holds a secret — test both shapes.

## Deep dive: token leakage channels in depth
Beyond the leakage table, three channels deserve procedure.
### Browser-side channels
- History: any artefact in a URL (query code, fragment token)
  persists in history on shared or managed devices. Prove by
  completing a flow, closing the tab, and recovering the full
  callback URL from history in the same profile.
- Referer: load the callback page and watch outbound requests
  in the proxy. With no Referrer-Policy, browsers send the
  full URL — query included — to third-party origins the page
  loads. `Referrer-Policy: no-referrer` or `same-origin` on
  the callback response is the control; its absence on an
  authorization server's own pages is covered by RFC 9700
  §4.2.2 as well as on the client's.
- Logs and telemetry: full-URL logging at the client, its CDN,
  its error tracker, and its analytics pipeline each create a
  copy of the artefact with a different audience and retention.
  Ask for, or test with a canary code value, each destination.
### postMessage and in-browser flows
RFC 9700 §4.17 covers communication between windows and frames,
the pattern behind popup and embedded OAuth widgets.
- A widget that sends the result with
  `postMessage(result, '*')` delivers tokens to whatever
  origin currently hosts the frame; a page that embeds the
  widget after an attacker-influenced navigation receives it.
- A receiver that checks `event.origin` against a list but
  compares by substring accepts `https://client.lab.local.evil.example`.
- A receiver that performs no origin check accepts a token or
  code message injected by any other frame or window on the
  page — the injection variant of §4.17.1.3.
Tester harness: a page under tester control that embeds the
target widget, listens for every message, and logs origin and
payload. The listener itself is three lines of ordinary page
script, run in the tester's own browser:
```javascript
window.addEventListener('message', (event) => {
  console.log('origin:', event.origin, 'data:', event.data);
});
```
A token arriving at this harness from an origin the widget
should not have trusted — or a token the harness can inject
into the widget and have accepted — is the proof artefact.

## Deep dive: account takeover via OAuth identity trust
The most damaging OAuth failures are often not in the
protocol mechanics but in what the client believes about the
claims the provider returns.
- Email-claim trust: a client that finds-or-creates a local
  account by the `email` claim alone inherits the provider's
  email-verification discipline — or its absence. If the IdP
  lets a user set an unverified email, or returns
  `email_verified: false` that the client ignores, registering
  at the IdP with a victim's email yields the victim's local
  account. Test by creating a tester IdP identity whose email
  is a second tester address, with verification deliberately
  left incomplete, and observing whether the local account is
  matched, created, or refused.
- Pre-account takeover: the attacker first creates a local
  password account using the victim's email, then the victim
  arrives and signs in with a social provider using the same
  email. If the client silently links the social identity to
  the pre-existing account and leaves the attacker's password
  credential active, the attacker keeps access to what is now
  the victim's account. The secure behaviours are: refuse the
  link, force a merge with proof of both credentials, or
  invalidate the pre-existing credential on link. Record
  which one the client does — with tester addresses only.
- IdP linking from an authenticated session: adding a new
  provider identity to a signed-in account must require fresh
  authentication; without it, any session theft (or a shared
  computer with a live session) becomes permanent by linking
  an attacker-controlled IdP identity. Also test the reverse:
  unlinking the last safe credential, and whether linking a
  second identity that asserts an email belonging to another
  local account merges two accounts or is refused.
- Identifier choice: matching on `sub` (stable, pairwise or
  public per client) is sound; matching on `preferred_username`
  or `name` — both mutable at many providers — is not. Check
  what the client actually keys on by changing a mutable claim
  on a tester IdP profile and signing in again.
- Mix-up between providers: a client accepting ID tokens from
  several issuers must distinguish them by `iss` and use
  per-issuer keys and redirect URIs; RFC 9700 §4.4's mix-up
  attack is the multi-IdP form of code/token injection, and
  the test is presenting provider A's artefacts at provider
  B's callback within the same client.

## Deep dive: scope escalation and audience confusion
RFC 9700 §2.3 expects access tokens to be privilege-restricted:
the client gets the scopes it was registered and approved for,
bound to the audience it will use them at.
- Escalation points are the three requests that carry scope:
  authorize, token exchange, and refresh. A correct server can
  grant at most what was consented at authorize, and at most
  what was originally granted at refresh (RFC 6749 §6 permits
  only narrowing or restating the original scope). Mutate one
  request at a time and diff the `scope` value returned; the
  granted scope in the token response — or the claims inside a
  JWT access token — is the ground truth, not the request.
- Consent-screen drift: the screen lists scopes in friendly
  language while the request carries machine scope names.
  Request a scope the screen never mentioned and see whether
  consent is re-sought; silent widening for an already-approved
  client (`prompt` suppressed by prior consent) is the usual
  mechanism.
- Audience confusion: present one API's token to a second API
  that shares the same authorization server. Where tokens are
  opaque, the second API's introspection call may return
  `active: true` without any audience check; where tokens are
  JWTs, the `aud` claim may list a broad API identifier both
  services accept. Resource indicators (RFC 8707) are the
  control: test whether requesting a token for resource A
  yields a token resource B rejects.
- Downstream propagation: an API that forwards the caller's
  token to internal services extends the audience silently;
  note it when architecture evidence shows it, and scope the
  finding to the demonstrated token, not the presumed chain.

## Deep dive: PAR, JAR, and RAR assessment
Newer deployments add request-object mechanisms; each moves
trust rather than removing the need to test.
- Pushed Authorization Requests (RFC 9126): the client POSTs
  the authorization parameters to the PAR endpoint and gets a
  short-lived `request_uri`, so parameters no longer travel
  through the browser. Assessment points: is PAR required or
  merely offered (a client that accepts both can be driven
  through the weaker front channel)? Is the PAR endpoint
  authenticated for confidential clients? Is the `request_uri`
  single-use and short-lived — replay it and reuse it across
  two flows. Does the server still accept a plain
  `request_uri` or unsigned `request` parameter from
  non-PAR sources?
- JWT-secured Authorization Requests (JAR, RFC 9101): the
  request is a signed JWT. Check signature enforcement (an
  unsigned `request` object, or `alg=none`, must fail), key
  provenance (registered keys only, never `jku` supplied by
  the request), and parameter precedence: when a parameter
  appears both inside the object and in the query string,
  which wins — a redirect_uri outside the signed object that
  overrides the signed one voids the mechanism.
- Rich Authorization Requests (RFC 9396): `authorization_details`
  carries fine-grained, structured permissions (a payment
  amount, a specific account, a named resource) instead of
  coarse scopes. Assessment shifts from "which scopes" to
  "which objects": tamper with the structured fields between
  consent and issuance — raise an amount, swap an account
  identifier, widen a date range — and compare what the user
  consented to with what the token authorizes. Also test
  whether the resource server enforces the detail or only
  the coarse scope the detail was attached to.

## Deep dive: sender-constraining — DPoP and mTLS
Bearer tokens pay out to whoever presents them; sender-
constrained tokens pay out only to the holder of a key or a
certificate. RFC 9700 §2.2 and §4.10.1 recommend them where
token theft is a realistic channel. Assessment asks whether
the constraint is real, complete, and bound correctly.
- DPoP (RFC 9449): the client proves possession of a key pair
  with a signed proof JWT on each request, and the token
  carries the key's thumbprint in its `cnf.jkt` claim.
  Tests: present the token with no proof (must fail); with a
  proof signed by a different key (must fail — this is the
  core theft simulation, using a tester key); with a replayed
  proof outside its freshness window or reusing its `jti`;
  with a proof whose `htm`/`htu` do not match the actual
  method and URI; and at a second resource server, to see
  whether the constraint survives audience changes. Check
  whether the server accepts both DPoP-bound and plain bearer
  presentation of the same token — a fallback voids the bind.
- Certificate-bound tokens (RFC 8705, mTLS): the token's
  `cnf.x5t#S256` claim must match the certificate presented on
  the TLS connection. Tests: token with a different client
  certificate (must fail), token over a plain connection where
  a proxy terminated TLS (the RFC 9700 §4.13 trap: if the
  resource server trusts a forwarded-certificate header, test
  who can set that header), and whether the binding is checked
  at introspection as well as at presentation.
- Reporting: where sender-constraining is absent, that alone
  is not a finding — it raises the impact of every leakage
  finding in the report. Cross-reference explicitly: "this
  token, leaked via [channel], is usable from any network
  location because no sender constraint is enforced."

## Deep dive: refresh token rotation failures
RFC 9700 §2.2.2 gives the server two acceptable designs for
public clients: sender-constrain refresh tokens, or rotate
them and detect reuse. Failures hide in the rotation details.
- No rotation: the same refresh token value works for months;
  one leak is permanent until revocation. Confirm by using
  the baseline token twice, days of test-window apart if the
  engagement allows, or by inspecting whether the refresh
  response returns a new value at all.
- Rotation without reuse detection: each refresh returns a new
  token, but the previous one still works. Two parallel chains
  now exist — the legitimate client's and anyone who captured
  an older value — and nothing alarms. Test by refreshing,
  then refreshing again with the pre-rotation token.
- Reuse detection without family revocation: the reused token
  is rejected, but the chain minted from it (and the current
  legitimate chain) both stay alive. RFC 9700 §4.14.2 expects
  the whole grant family to be revoked on detected reuse.
- Scope and client drift on refresh: refresh with a wider
  scope, a different client authentication, or from a client
  presenting another registration's credentials (see the scope
  section); the refreshed token must never exceed or move
  beyond the original grant.
- Lifetime and revocation reality: refresh after password
  change, after consent withdrawal at the provider, and after
  an explicit revocation call, recording which events actually
  end the chain. Providers differ by policy; the finding is
  the gap between the client's documented policy and behaviour.

## Deep dive: real provider patterns
Provider behaviour is documented; test the client's use of it,
and expect these provider-specific shapes.
- Google: authorization codes are exchanged at a single token
  endpoint for web and installed-app clients, and Google
  enforces exact redirect URI matching for web clients while
  allowing loopback redirects with any port for installed apps
  (the RFC 8252 pattern). `access_type=offline` is what makes
  a refresh token appear at all, and it is issued on first
  consent unless `prompt=consent` forces re-issuance — a
  client that loses refresh tokens usually has a consent-flow
  bug, not a provider bug. ID tokens are verified against
  Google's published JWKS with `iss` of
  `https://accounts.google.com` (the bare `accounts.google.com`
  form also appears); a client accepting other issuers, or not
  checking `email_verified` before trusting `email`, is the
  recurring Google-integration failure.
- Microsoft (Entra ID): one platform serves personal accounts
  and work/school accounts, and the tenant in the authority
  URL decides which: `common` accepts both, `consumers` only
  personal, a tenant GUID only that organisation. A client
  registered for one audience that validates tokens from
  `common` without checking `tid` and issuer per tenant is
  exposed to cross-tenant token acceptance. The v1 and v2
  endpoints issue tokens with different issuer and audience
  shapes for the same app registration, so validation written
  against one endpoint's tokens silently misfits the other.
  Reply URLs in the app registration are matched exactly for
  web flows, but multiple registrations (web, SPA, mobile)
  under one app create several redirect surfaces to inventory.
- GitHub: OAuth Apps use a web flow with no PKCE and no
  `code_challenge` support, and the registered callback URL is
  matched by prefix on the host and path in GitHub's documented
  behaviour — sub-paths of the registered callback are accepted,
  which makes any open redirect or user-content page under the
  registered callback path a capture channel. GitHub Apps use a
  separate flow with installation-scoped tokens; confusing the
  two models in one integration is common. Tokens are classic
  or fine-grained PATs and OAuth tokens with scope headers
  (`X-OAuth-Scopes`) that the client should check rather than
  assume. Because there is no OIDC layer, identity rests on the
  `/user` and `/user/emails` API responses; trusting an
  unverified address from the emails list is the GitHub form of
  the email-claim failure above.
- Cross-provider constant: every provider publishes a discovery
  or JWKS document and rotates signing keys. A client with a
  hard-coded key, a pinned issuer string copied from a tutorial,
  or a cached JWKS with no refresh path fails open or closed in
  ways that only appear at rotation — ask when keys last
  rotated and what the client did.

## Worked lab flow: manual OAuth with curl, end to end
The sequence below runs against a lab authorization server at
`https://auth.lab.local` with a registered confidential client
`lab-web-client` whose registered redirect URI is
`https://client.lab.local/callback`. It is the manual,
debugger-style version of the flow: every step is inspectable,
and every later mutation in this skill is a one-line change to
one of these commands. Lab user: `labuser` (a tester account).

Step 1 — discovery, and what the server claims to enforce:
```bash
curl -s https://auth.lab.local/.well-known/openid-configuration | jq '{issuer, authorization_endpoint, token_endpoint, jwks_uri, code_challenge_methods_supported, grant_types_supported}'
```

Step 2 — build the PKCE pair exactly as RFC 7636 defines it:
```bash
VERIFIER=$(openssl rand -base64 32 | tr '+/' '-_' | tr -d '=' | cut -c1-43)
CHALLENGE=$(printf '%s' "$VERIFIER" | openssl dgst -sha256 -binary | base64 | tr '+/' '-_' | tr -d '=')
STATE=$(openssl rand -hex 16)
printf 'verifier=%s\nchallenge=%s\nstate=%s\n' "$VERIFIER" "$CHALLENGE" "$STATE"
```

Step 3 — sign in as the lab user and keep the session cookies:
```bash
curl -s -c lab-cookies.txt -X POST https://auth.lab.local/login \
  --data-urlencode 'username=labuser' \
  --data-urlencode 'password=LabPass!2026' -o /dev/null
```

Step 4 — request authorization; the server replies 302 with a
code in the Location header (consent assumed already granted
for this lab client; add `-d` consent handling if the lab
server presents a consent form instead):
```bash
curl -s -b lab-cookies.txt -o /dev/null -D - \
  'https://auth.lab.local/authorize?response_type=code&client_id=lab-web-client&redirect_uri=https%3A%2F%2Fclient.lab.local%2Fcallback&scope=openid%20profile&state='"$STATE"'&code_challenge='"$CHALLENGE"'&code_challenge_method=S256' \
  | grep -i '^location:'
```
Extract the code from that Location header into `CODE` before
continuing (it is single-use; if a step fails, restart at
Step 4 for a fresh code):
```bash
CODE='paste-the-code-value-from-the-location-header'
```

Step 5 — exchange the code at the token endpoint:
```bash
curl -s -X POST https://auth.lab.local/token \
  -u 'lab-web-client:lab-client-secret-2026' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=authorization_code' \
  --data-urlencode "code=$CODE" \
  --data-urlencode 'redirect_uri=https://client.lab.local/callback' \
  --data-urlencode "code_verifier=$VERIFIER" | tee token-response.json | jq '{token_type, expires_in, scope}'
```

Step 6 — replay the same code; a correct server answers
`invalid_grant` and, ideally, the Step 5 tokens stop working:
```bash
curl -s -X POST https://auth.lab.local/token \
  -u 'lab-web-client:lab-client-secret-2026' \
  --data-urlencode 'grant_type=authorization_code' \
  --data-urlencode "code=$CODE" \
  --data-urlencode 'redirect_uri=https://client.lab.local/callback' \
  --data-urlencode "code_verifier=$VERIFIER"
```

Step 7 — use the access token, then refresh with rotation:
```bash
ACCESS=$(jq -r .access_token token-response.json)
REFRESH=$(jq -r .refresh_token token-response.json)
curl -s https://api.lab.local/me -H "Authorization: Bearer $ACCESS" | jq
curl -s -X POST https://auth.lab.local/token \
  -u 'lab-web-client:lab-client-secret-2026' \
  --data-urlencode 'grant_type=refresh_token' \
  --data-urlencode "refresh_token=$REFRESH" | tee refresh-response.json | jq '{expires_in, scope}'
```
Re-running the refresh with the same `$REFRESH` value after a
successful rotation is the reuse test from the refresh-token
section: success on the second use is the finding.

Step 8 — device flow against the same server, for a public
device client `lab-device-client`:
```bash
curl -s -X POST https://auth.lab.local/device/code \
  --data-urlencode 'client_id=lab-device-client' \
  --data-urlencode 'scope=openid profile' | tee device.json | jq
DEVICE_CODE=$(jq -r .device_code device.json)
curl -s -X POST https://auth.lab.local/token \
  --data-urlencode 'grant_type=urn:ietf:params:oauth:grant-type:device_code' \
  --data-urlencode "device_code=$DEVICE_CODE" \
  --data-urlencode 'client_id=lab-device-client'
```
Before the user code is approved at
`https://auth.lab.local/device` this returns
`authorization_pending`; after approval by the lab user it
returns tokens. Poll no faster than the `interval` value in
`device.json` or the server answers `slow_down`.

Step 9 — PAR: push the request, then authorize by reference:
```bash
curl -s -X POST https://auth.lab.local/par \
  -u 'lab-web-client:lab-client-secret-2026' \
  --data-urlencode 'response_type=code' \
  --data-urlencode 'client_id=lab-web-client' \
  --data-urlencode 'redirect_uri=https://client.lab.local/callback' \
  --data-urlencode 'scope=openid profile' \
  --data-urlencode "state=$STATE" \
  --data-urlencode "code_challenge=$CHALLENGE" \
  --data-urlencode 'code_challenge_method=S256' | jq
```
Take the returned `request_uri`, then call the authorize
endpoint with only `client_id` and `request_uri` in the
browser session from Step 3, and continue from Step 5.

## JWT inspection with real commands
Decoding is inspection only — but it must be exact, because
claim values are evidence. A small shell helper that handles
base64url padding correctly:
```bash
b64url_decode() {
  local s="$1"
  s=$(printf '%s' "$s" | tr '_-' '/+')
  while [ $(( ${#s} % 4 )) -ne 0 ]; do s="${s}="; done
  printf '%s' "$s" | base64 -d
}
ID_TOKEN=$(jq -r .id_token token-response.json)
b64url_decode "$(printf '%s' "$ID_TOKEN" | cut -d. -f1)" | jq
b64url_decode "$(printf '%s' "$ID_TOKEN" | cut -d. -f2)" | jq '{iss, aud, exp, iat, nonce, sub}'
```
Read `alg` and `kid` from the header, then fetch the server's
keys and select the matching one:
```bash
curl -s https://auth.lab.local/jwks.json | jq '.keys[] | {kid, kty, alg, use}'
```
Where the JWKS entry carries an `x5c` certificate chain,
verify the signature by hand to ground a validation finding:
```bash
KID=$(b64url_decode "$(printf '%s' "$ID_TOKEN" | cut -d. -f1)" | jq -r .kid)
curl -s https://auth.lab.local/jwks.json | jq -r --arg kid "$KID" \
  '.keys[] | select(.kid == $kid) | .x5c[0]' > cert-body.txt
{ echo '-----BEGIN CERTIFICATE-----'; cat cert-body.txt; echo '-----END CERTIFICATE-----'; } > signing-cert.pem
openssl x509 -in signing-cert.pem -pubkey -noout > signing-pubkey.pem
printf '%s' "$ID_TOKEN" | awk -F. '{print $1"."$2}' > signing-input.txt
b64url_decode "$(printf '%s' "$ID_TOKEN" | cut -d. -f3)" > signature.bin
openssl dgst -sha256 -verify signing-pubkey.pem -signature signature.bin signing-input.txt
```
`Verified OK` means the token genuinely came from the holder
of that key; a client that accepts the same token after a
claim is edited and the payload re-encoded (signature now
invalid) has the signature-verification failure from the ID
token table — prove it by editing one claim, re-encoding
segment 2 with the same helper in reverse
(`base64 | tr '/+' '_-' | tr -d '='`), and presenting the
result to the client's callback or token consumer.

Expiry and clock checks from the same claims:
```bash
date -u -d "@$(b64url_decode "$(printf '%s' "$ID_TOKEN" | cut -d. -f2)" | jq -r .exp)" '+%Y-%m-%dT%H:%M:%SZ'
```

## Detection and defence mapping (per RFC 9700)
For each attack class in this skill, the control the BCP
requires and the evidence that the control is actually live.
A control that exists in configuration but was not observed
under test is recorded as unverified, not as a defence.

| Attack class | RFC 9700 anchor | Required control | Live evidence to collect |
|---|---|---|---|
| Redirect URI manipulation | §2.1, §4.1 | Exact string comparison against registered URIs | Mutation matrix: every variant rejected or error at registered URI only |
| Referer credential leakage | §4.2 | Referrer-Policy suppressing full URLs on AS and client pages | Proxy capture of outbound requests from the callback page |
| Browser history exposure | §4.3 | No tokens in URLs; codes short-lived and single-use | History recovery attempt in the test profile |
| Mix-up across issuers | §4.4 | Issuer identification in responses; per-issuer redirect URIs | Provider A's artefacts refused at provider B's callback |
| Code injection | §4.5 | PKCE, nonce, or equivalent binding of code to the initiating browser | Cross-profile callback completion refused |
| Access token injection | §4.6 | Audience/issuer validation before a token creates a session | Foreign token presented to the client is refused |
| Login CSRF | §4.7 | state bound to the session, verified, single-use | Attacker-started callback fails in a victim profile |
| PKCE downgrade | §4.8 | Server refuses authorization requests without a challenge for PKCE-registered clients | Challenge-stripped request rejected at authorize |
| Token leakage at resource server | §4.9 | Tokens never logged or forwarded by the API | Canary token absent from API logs and downstream calls |
| Stolen token misuse | §4.10 | Sender-constraining (DPoP/mTLS) or audience restriction | Stolen-token replay from a second key/certificate fails |
| Open redirection chains | §4.11 | No unvalidated redirect parameters on registered URIs or error paths | Chained redirect refused; error redirects stay on registered URIs |
| 307 redirect credential forwarding | §4.12 | 307 avoided where credentials are POSTed through the flow | Redirect chain inspected for method/body preservation |
| TLS proxy header spoofing | §4.13 | Forwarded-certificate headers trusted only from the known proxy | Header set from an untrusted position is ignored |
| Refresh token theft | §4.14, §2.2.2 | Rotation with reuse detection and family revocation, or sender-constraining | Reused old refresh token rejected and the family revoked |
| Client impersonating user | §4.15 | ROPC disabled; user-context grants require the user | Password grant refused for the client |
| Clickjacked consent | §4.16 | Frame denial on authorization and consent pages | Consent page refuses framing in a tester page |
| In-browser flow injection | §4.17 | Strict origin validation on both postMessage ends | Harness page can neither receive nor inject flow messages |

Blue-side detection signals worth handing to the client with
the report: authorization requests rejected for redirect_uri
mismatch in bursts (probing), token-endpoint `invalid_grant`
spikes for one client (replay attempts), refresh-token reuse
events (treat as compromise until disproved), consent grants
for scopes a client never previously requested, device-flow
approvals geographically distant from the polling client, and
PAR or request-object validation failures. Each maps to a
test in this skill, so detection coverage can be checked
against the same list.

## Evidence & reporting
Report in the form: Evidence -> Finding -> Path.

Evidence:
- The baseline legitimate flow, saved in full.
- The mutated request and its complete response.
- The exact parameter changed, and nothing else changed.
- For capture findings, the log line from the tester-controlled
  destination showing the code or token arriving.
- For exchange findings, the token response showing issuance,
  with token values redacted beyond a short prefix.
- Timestamps, account identifiers for tester accounts, and the
  client ID in every evidence bundle.

Finding:
- One sentence naming the failed validation.
- The flow, grant, and client type it applies to.
- The preconditions stated plainly: what an attacker must first
  obtain, intercept, or control for the flaw to matter.
- The demonstrated impact, limited to what was actually shown
  with tester accounts: capture, replay, escalation, or takeover.
- Severity justified by the demonstrated impact, not by the
  worst imaginable chain that was not demonstrated.

Path:
- The step-by-step route from starting the flow to the impact,
  short enough for an independent tester to reproduce it.
- Each step references its evidence item by number.
- The residual controls that still block full exploitation,
  named explicitly when they exist.
- A retest instruction: the same steps, and the expected secure
  result after a fix.

Handling rules:
- Redact real token values in the report body; keep one sealed
  evidence copy under the engagement's data handling rule.
- Never include a third party's code, token, or personal data.
- If a finding depends on a chain, report each link separately
  and then the chain, so a partial fix still closes a link.

## Defence notes
For the remediation conversation, the durable fixes are:
- Compare redirect URIs by exact string match against a small
  registered allow list; no wildcards, no prefix matching.
- Require PKCE with S256 for every client, and reject flows
  that arrive without a challenge.
- Use authorization code flow only; disable implicit, password,
  and any grant the client does not strictly need.
- Generate state and nonce with a strong random source, bind
  them to the session, verify them, and use them once.
- Keep codes single-use, short-lived, and bound to the client,
  the redirect URI, and the PKCE challenge.
- Deliver tokens in POST bodies or fragments as appropriate,
  never in query strings, and set a strict Referrer-Policy on
  every callback page.
- Store tokens in memory or in hardened, scoped cookies in
  browser clients; treat web storage as a conscious risk choice.
- Rotate refresh tokens, detect reuse, and revoke the token
  family when reuse is detected.
- Validate ID tokens fully: signature, issuer, audience,
  expiry, nonce, and authorized party, using a maintained library.
- Enforce scope by server-side policy per client; a client may
  only ever receive scopes it was registered for.
- Require fresh authentication for account linking, unlinking,
  and email changes, and never merge accounts on email alone.
- Make logout and revocation real: revoked and logged-out
  tokens must stop working at the resource server promptly.
- Log authorization decisions with parameter summaries, and
  alert on validation failures, without logging token values.

## Common mistakes
- Testing the provider's own login page instead of the client's
  integration, and reporting the wrong owner for the flaw.
- Mutating several parameters at once, then being unable to say
  which change caused the result.
- Claiming redirect URI abuse from an error message without
  ever showing a code arriving at a controlled destination.
- Calling PKCE missing a critical flaw for a confidential client
  that correctly uses a strong secret, without that analysis.
- Treating a token in local storage as an automatic finding
  instead of a storage risk that needs a script-access path.
- Confusing a code delivery flaw with full account takeover
  when client authentication still blocks the exchange.
- Forgetting the fragment: searching server logs for tokens
  that only ever existed on the client side.
- Replaying a code hours later and blaming the server, without
  recording the code's stated lifetime and the test timing.
- Using real users' accounts or links to prove login CSRF
  instead of two tester accounts.
- Reporting scope escalation from the authorize step alone,
  without checking what the token endpoint actually granted.
- Ignoring refresh behaviour, where many otherwise sound
  implementations quietly keep old chains alive.
- Leaving captured tokens in notes, screenshots, or tickets.
- Assuming the discovery document describes enforced behaviour
  without testing a single advertised claim.

## Worked walkthrough

Goal: run a complete authorization-code-with-PKCE flow against a
tester-owned lab authorization server, then probe the three classic
failure modes — redirect-URI mutation, code replay, and PKCE verifier
mismatch — and confirm each is rejected. The lab server is small
enough to read in one sitting, which is the point: every check the
walkthrough exercises is visible in the code.

### Step 1: the lab authorization server

```python
#!/usr/bin/env python3
"""Lab OAuth 2.0 authorization server: code flow + PKCE (S256).

Deliberately minimal, standard library only. Implements exact
redirect-URI matching, single-use codes, and verifier checking so
the client probes below have something real to test against.
"""
import base64
import hashlib
import json
import secrets
import threading
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

CLIENTS = {
    "lab-client": {
        "redirect_uris": ["https://client.lab.example/callback"],
    }
}
CODES = {}  # code -> {client_id, redirect_uri, challenge, used}


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _json(self, code: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/authorize":
            return self._json(404, {"error": "not_found"})
        q = dict(urllib.parse.parse_qsl(parsed.query))
        client = CLIENTS.get(q.get("client_id", ""))
        if client is None:
            return self._json(400, {"error": "unknown_client"})
        # Exact string match: no prefix, suffix, or wildcard logic.
        if q.get("redirect_uri") not in client["redirect_uris"]:
            return self._json(400, {"error": "redirect_uri_mismatch"})
        if q.get("response_type") != "code" or not q.get("code_challenge"):
            return self._json(400, {"error": "invalid_request"})
        code = secrets.token_urlsafe(24)
        CODES[code] = {
            "client_id": q["client_id"],
            "redirect_uri": q["redirect_uri"],
            "challenge": q["code_challenge"],
            "used": False,
        }
        location = q["redirect_uri"] + "?" + urllib.parse.urlencode(
            {"code": code, "state": q.get("state", "")}
        )
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/token":
            return self._json(404, {"error": "not_found"})
        length = int(self.headers.get("Content-Length", 0))
        form = dict(urllib.parse.parse_qsl(self.rfile.read(length).decode()))
        record = CODES.get(form.get("code", ""))
        if record is None or record["used"]:
            return self._json(400, {"error": "invalid_grant"})
        record["used"] = True  # single-use, burned even on later failure
        if form.get("client_id") != record["client_id"]:
            return self._json(400, {"error": "invalid_grant"})
        if form.get("redirect_uri") != record["redirect_uri"]:
            return self._json(400, {"error": "invalid_grant"})
        verifier = form.get("code_verifier", "")
        digest = b64url(hashlib.sha256(verifier.encode()).digest())
        if not secrets.compare_digest(digest, record["challenge"]):
            return self._json(400, {"error": "invalid_grant"})
        return self._json(200, {
            "access_token": secrets.token_urlsafe(24),
            "token_type": "Bearer",
            "expires_in": 300,
        })


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def authorize(base: str, redirect_uri: str, challenge: str) -> tuple:
    params = urllib.parse.urlencode({
        "client_id": "lab-client",
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": "lab-state-123",
    })
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(f"{base}/authorize?{params}", timeout=5) as resp:
            return resp.status, resp.headers.get("Location", "")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Location", "") or exc.read().decode()


def exchange(base: str, code: str, verifier: str,
             redirect_uri: str = "https://client.lab.example/callback") -> int:
    form = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "code": code,
        "client_id": "lab-client",
        "redirect_uri": redirect_uri,
        "code_verifier": verifier,
    }).encode()
    req = urllib.request.Request(f"{base}/token", data=form)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def fresh_code(base: str, verifier: str) -> str:
    challenge = b64url(hashlib.sha256(verifier.encode()).digest())
    status, location = authorize(
        base, "https://client.lab.example/callback", challenge)
    assert status == 302, (status, location)
    return dict(urllib.parse.parse_qsl(
        urllib.parse.urlparse(location).query))["code"]


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    verifier = secrets.token_urlsafe(48)
    challenge = b64url(hashlib.sha256(verifier.encode()).digest())

    # Happy path: code issued, exchanged once, token returned.
    code = fresh_code(base, verifier)
    print("happy-path exchange:", exchange(base, code, verifier), "(expect 200)")

    # Probe 1: redirect-URI mutation must not yield a code.
    for mutated in [
        "https://client.lab.example/callback.evil.example/",
        "https://client.lab.example/callback@evil.example/",
        "https://client.lab.example.evil.example/callback",
        "https://client.lab.example/callback/extra",
    ]:
        status, _ = authorize(base, mutated, challenge)
        print(f"mutated redirect {mutated}: {status} (expect 400)")

    # Probe 2: replaying a burned code must fail.
    code = fresh_code(base, verifier)
    print("first exchange:", exchange(base, code, verifier), "(expect 200)")
    print("replay exchange:", exchange(base, code, verifier), "(expect 400)")

    # Probe 3: wrong PKCE verifier must fail.
    code = fresh_code(base, verifier)
    print("wrong verifier:", exchange(base, code, "wrong-verifier-value"),
          "(expect 400)")
    server.shutdown()


if __name__ == "__main__":
    main()
```

### Step 2: run and read the verdicts

Run `python3 oauth_lab.py`. Expected output: the happy path returns
200, every mutated redirect URI returns 400 with no code issued, the
replay returns 400, and the wrong verifier returns 400. Each probe
maps to a named requirement — exact redirect matching and PKCE from
RFC 9700's best-current-practice profile, single-use codes from
RFC 6749 — so the lab doubles as a checklist for the real target:
run the same four probes against the in-scope authorization server
with a tester-owned client registration, and any deviation is a
finding with the request/response pair already in evidence shape.

| Probe | Secure result | Finding if not |
|---|---|---|
| Mutated redirect URI | 400, no code | Open redirector / code leakage to attacker URI |
| Code replay | `invalid_grant` | Replay window; check code lifetime too |
| Wrong PKCE verifier | `invalid_grant` | PKCE not enforced; intercepted codes are usable |
| State mismatch at client | Client aborts | Login CSRF surface (client-side check) |

> [!IMPORTANT]
> Register the lab client with the exact redirect URI you will probe
> around. Most redirect findings hide in the gap between the
> registered value and what the server's matching logic tolerates —
> suffixes, userinfo, path additions, and scheme downgrades are the
> four mutations that find it.

## Sources & references
Primary specifications and guidance this skill is built on:
- RFC 6749 — The OAuth 2.0 Authorization Framework. The base
  protocol: roles, grants, redirect URI registration and
  comparison (§3.1.2), code exchange identity checks (§4.1.3),
  refresh scope rules (§6), and the state/CSRF requirement
  (§10.12).
- RFC 7636 — Proof Key for Code Exchange by OAuth Public
  Clients (PKCE). The code verifier/challenge mechanism, the
  S256 and plain methods, and the interception model it
  defends against.
- RFC 9700 — Best Current Practice for OAuth 2.0 Security
  (January 2025). The current security baseline; obsoletes
  the RFC 6819 threat-model guidance. Source of the attack
  catalogue mapped in the detection and defence table:
  redirect validation (§4.1), Referer and history leakage
  (§4.2–4.3), mix-up (§4.4), code injection (§4.5), PKCE
  downgrade (§4.8), refresh token protection (§4.14), and
  in-browser communication flows (§4.17).
- RFC 8628 — OAuth 2.0 Device Authorization Grant. The
  device_code/user_code split, polling behaviour, and the
  §3.5 error set (authorization_pending, slow_down,
  access_denied, expired_token).
- RFC 9126 — OAuth 2.0 Pushed Authorization Requests (PAR).
  The request_uri pattern assessed in the PAR section.
- RFC 9396 — OAuth 2.0 Rich Authorization Requests (RAR).
  The authorization_details structure assessed in the RAR
  section.
- RFC 9449 — OAuth 2.0 Demonstrating Proof of Possession
  (DPoP). The proof JWT, cnf.jkt binding, and replay
  protections assessed in the sender-constraining section.
- OWASP Cheat Sheet Series — OAuth2 Cheat Sheet. Practical
  implementation guidance for client and server developers,
  used here as the remediation cross-check for the defence
  notes.
Supporting specifications cited in the deep dives:
- RFC 8252 — OAuth 2.0 for Native Apps (loopback redirects,
  custom-scheme risks).
- RFC 8705 — OAuth 2.0 Mutual-TLS Client Authentication and
  Certificate-Bound Access Tokens (cnf.x5t#S256).
- RFC 8707 — Resource Indicators for OAuth 2.0 (audience
  restriction requests).
- RFC 9101 — The OAuth 2.0 Authorization Framework:
  JWT-Secured Authorization Request (JAR).
- OpenID Connect Core 1.0 — ID token claims and validation
  rules, nonce, and the c_hash/at_hash binding claims for
  hybrid flows.
- Verified entry point: IETF RFC 9700, "Best Current Practice for
  OAuth 2.0 Security" (BCP 240, January 2025)
  https://www.rfc-editor.org/info/rfc9700/

## Self-check
Before closing any OAuth or OIDC engagement, confirm each item:
- [ ] Target, scope, permission, and test accounts were recorded
      before the first active request was sent.
- [ ] The discovery document was fetched and compared with
      observed behaviour, and differences were written down.
- [ ] A clean baseline flow was saved in full as evidence.
- [ ] Every authorization parameter was inventoried.
- [ ] Redirect URI mutations changed one element at a time.
- [ ] Capture claims are backed by a controlled destination log.
- [ ] PKCE was tested by omission, downgrade, and wrong verifier.
- [ ] State and nonce were tested for presence, entropy, binding,
      verification, and replay.
- [ ] Code replay, substitution, and cross-client use were tested
      with tester accounts only.
- [ ] Token placement, storage, referer, and logging were traced.
- [ ] Scope was tested at authorize, token, and refresh steps.
- [ ] ID token validation checks were each tested or explicitly
      marked out of scope with a reason.
- [ ] Account linking, logout, and revocation were exercised.
- [ ] Every finding follows Evidence -> Finding -> Path.
- [ ] Preconditions and residual controls are stated honestly.
- [ ] All captured codes and tokens were redacted and revoked.
- [ ] No real user's account, code, or token was used or retained.

Verified entry points:

- [RFC 6749: The OAuth 2.0 Authorization Framework](https://datatracker.ietf.org/doc/html/rfc6749)
- [RFC 7636: Proof Key for Code Exchange by OAuth Public Clients](https://datatracker.ietf.org/doc/html/rfc7636)
- [RFC 8628: OAuth 2.0 Device Authorization Grant](https://datatracker.ietf.org/doc/html/rfc8628)
- [RFC 9126: OAuth 2.0 Pushed Authorization Requests](https://datatracker.ietf.org/doc/html/rfc9126)
- [RFC 9396: OAuth 2.0 Rich Authorization Requests](https://datatracker.ietf.org/doc/html/rfc9396)
- [RFC 9449: OAuth 2.0 Demonstrating Proof of Possession (DPoP)](https://datatracker.ietf.org/doc/html/rfc9449)
- [RFC 8252: OAuth 2.0 for Native Apps](https://datatracker.ietf.org/doc/html/rfc8252)
- [RFC 8705: OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens](https://datatracker.ietf.org/doc/html/rfc8705)
- [OAuth2 Cheat Sheet (OWASP Cheat Sheet Series)](https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html)
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-oauth - OAuth 2.0 / OIDC flow testing.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_oauth.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py oauth --help
```

Sinopsis: `usage: offensive_oauth [-h] [--issuer ISSUER] [--authorize AUTHORIZE] [--token TOKEN] [--client CLIENT] [--scope SCOPE] [--probe] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py oauth --issuer 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py oauth --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--issuer ISSUER` | https://login.microsoftonline.com/<tenant>/v2.0 |
| `--authorize AUTHORIZE` | authorization_endpoint |
| `--token TOKEN` | token_endpoint |
| `--client CLIENT` | — |
| `--scope SCOPE` | — |
| `--probe` | — |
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
