---
name: session-cookie-security
description: Test session management and cookie security for fixation, weak flags, unsafe token storage, and broken lifecycle controls on authorized web applications.
---
# Session & Cookie Security

Hunt the session flaws that turn a valid login into someone else's session: fixation, leaky cookies, tokens stored where scripts can steal them, and sessions that never really die.

## Overview
Level: Foundations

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

The testing stance throughout is proof-of-concept with accounts and
browsers you control. A finding is proven when your own test session
is fixed, replayed, retained, or exposed in a way the design says it
should not be - never by taking over a real user's live session.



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

Before any active step, record all of the following:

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

Use ordinary, realistic tooling; no specialized local setup is
assumed.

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

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
