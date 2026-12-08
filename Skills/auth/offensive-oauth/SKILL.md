---
name: offensive-oauth
description: Authorized testing of OAuth 2.0 and OpenID Connect flows for redirect URI abuse, token leakage, PKCE bypass, and account takeover in web and mobile applications.
---

# OAuth / OIDC Abuse
Systematic, proof-of-concept level testing of OAuth 2.0 and OpenID Connect implementations, centred on redirect URI abuse, token leakage, and PKCE bypass.

## Overview
Level: Operator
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

This skill treats the flow as a state machine to be mapped first.
Every parameter is inventoried before any parameter is mutated.
Every finding is proved with the smallest exchange that shows impact.
No destructive payload is needed here: token capture, code replay, and scope escalation are shown by controlled requests between tester-owned or authorised accounts.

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
Record the target, scope, and permission BEFORE any active step.
Authorized use only. No step in this skill is exempt.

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
Use ordinary tooling, driven carefully. No exotic kit is required.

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

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
