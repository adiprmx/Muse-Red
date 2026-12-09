---
name: browser-extension-security
description: Assess Chrome and Firefox extensions for permission abuse, message-passing flaws, and supply-chain risk during authorized security testing engagements.
---
# Browser Extension Security

Audit extension architecture, privileges, and trust boundaries to find flaws that turn a browser add-on into a data theft or session hijack vector.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

A browser extension is privileged code running inside the browser
far above ordinary web content. Depending on its permissions, it can
read and modify visited pages, observe traffic, access cookies and
history, inject scripts into arbitrary origins, and persist across
restarts. A flaw in one extension can expose every account held in
that browser, which makes extensions a high-value target.

The extension platform is split into distinct execution contexts,
each with different capabilities and a different attack surface:

- Background context: a persistent page in Manifest V2, or an
  ephemeral service worker in Manifest V3. It holds the broadest API
  access, manages state, and coordinates the other contexts.
- Content scripts: code injected into web pages. They share the DOM
  with the page but run in an isolated JavaScript world, with a
  narrow bridge to the extension's APIs.
- Popup, options, DevTools, and side-panel pages: extension-owned
  HTML surfaces that run with extension privileges, some gaining
  extra inspection APIs when the user opens them.
- Web-accessible resources: manifest-declared files reachable from
  web pages, a fingerprinting and exploitation surface if careless.

Trust boundaries sit between every pair of these contexts and
between the extension and three other parties: arbitrary web pages,
other installed extensions, and native applications on the machine.
Most serious flaws are boundary failures: a handler that trusts any
sender, a content script relaying page data into a privileged API,
an over-wide permission set, or a subvertible update channel.

Manifest V3 changed the shape of the platform without removing the
risk. Remotely hosted code is banned, blocking request modification
moved from webRequest to declarativeNetRequest, and the background
page became an ephemeral service worker. New lifecycle and rule
risks appeared, while the core problems stayed: over-broad host
permissions, unsafe message handling, and weak storage practices.

This skill works at proof-of-concept level, using a test profile,
test accounts, and tester-controlled pages.

> **The principle:** A finding is proven when a controlled page, extension, or local process achieves an effect the design should have prevented, captured in logs or traffic.

## When to use

Use this skill when any of the following are in scope:

- A Chrome, Edge, Brave, or Firefox extension the client owns,
  ships, or is evaluating for enterprise deployment.
- A pre-publication review before submission to an extension store.
- An enterprise allow-listing decision for a third-party extension
  already deployed to managed browsers.
- An extension that handles credentials, payments, health or
  financial data, single sign-on tokens, or enterprise SaaS access.
- An extension requesting broad permissions: all-URLs host access,
  cookies, history, tabs, clipboard, downloads, or native messaging.
- Incident work where a malicious, compromised, or acquired-and-
  turned extension is suspected in a data exposure.
- A web application assessment where the client's companion
  extension is part of the product's security boundary.

Do not use this skill when:

- The target is an extension the client does not own and has not
  authorized for testing; store-published third-party extensions
  are assessed by static review of their public package only, and
  only when the engagement explicitly covers that.
- The browser itself is the target; browser engine flaws are a
  separate discipline from extension flaws.
- No isolated test profile is available; never test against a
  profile holding real credentials or live session tokens.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following:

- Target: the extension name, its store ID or package hash, the
  exact version under test, and the browsers and versions in scope.
- Scope: which contexts and features may be tested (background,
  content scripts, popup, options, native messaging), which test
  origins and test accounts may be used, and whether store
  submission or update-channel testing is included.
- Permission: the written authorization, its owner, its expiry,
  and the permitted testing window. Authorized use only.
- Source basis: whether testing uses the shipped package, the
  source repository, or both; record the package hash so results
  are bound to the exact build tested.
- Test environment: a dedicated browser profile on a test machine
  or VM, test accounts for every service the extension touches,
  and no real user data, cookies, or saved passwords in the profile.
- Data limits: proofs use tester-controlled pages, accounts, and
  canary values only. If testing unexpectedly reaches real user
  data held by the extension, stop and report immediately.
- Stop conditions: browser instability affecting the test machine,
  any effect on a live store listing, any contact with real users
  of the extension, or any update-channel effect beyond the local
  test profile.

> [!WARNING]
> Rules that apply throughout: no proof runs in a profile used for
> real work or holding real sessions; update and supply-chain tests
> use a local or staging endpoint, never the live store listing;
> native messaging tests use a tester-built host stub, never a
> modified production native application; cross-extension proofs use
> tester-controlled extensions only; and the tested package, its
> hash, and all captures stay together so findings can be re-run
> against the identical build.

## Workflow

1. Phase 1 - Acquire and inventory the package.
   - Obtain the package from the store, the client, or the build
     pipeline; record its hash and version before unpacking.
   - Unpack the archive and list every file: scripts, pages,
     declarative rule sets, native host manifests, and assets.
   - Flag bundled third-party libraries, minified bundles with no
     source map, and any remotely fetched code references.

2. Phase 2 - Read the manifest as the security contract.
   - Record permissions, host permissions, optional permissions,
     content script matches, web-accessible resources, and the
     content security policy declared in the manifest.
   - Map each permission to the feature that justifies it; every
     permission with no clear feature is a finding candidate.
   - Note the update URL, the minimum browser version, and any
     externally connectable declarations.

3. Phase 3 - Map contexts and message flows.
   - Identify the background service worker entry point and every
     listener it registers.
   - Trace content scripts: match patterns, injection timing, run
     world (isolated or main), and the bridge they use to reach
     privileged APIs.
   - Draw the message graph: which contexts send, which receive,
     and what payloads cross each edge.

4. Phase 4 - Establish a clean baseline.
   - Install the extension in the isolated test profile and record
     its idle behaviour: network calls, storage writes, alarms,
     and service worker wake events.
   - Exercise each feature once with test data and capture the
     normal message flows and API calls as the comparison set.

5. Phase 5 - Test the permission surface.
   - Verify each declared permission is actually exercised; test
     what the extension can reach on a canary page under its host
     permissions.
   - Test optional permission prompts: when they appear, what
     feature triggers them, and whether denial degrades safely.
   - Check behaviour on origins the extension should not touch:
     internal pages, browser-internal schemes, and banking-style
     canary origins defined in scope.

6. Phase 6 - Test message passing and content-script isolation.
   - From a tester-controlled page, attempt to reach the
     extension's external messaging surface and any DOM-based
     bridges the content script creates.
   - From a tester-controlled second extension, probe cross-
     extension messaging and shared storage assumptions.
   - Apply the payload and sender-confusion variants in the
     Techniques section to every listener found in Phase 3.

7. Phase 7 - Test storage, credentials, and data handling.
   - Inspect every storage area the extension writes: local,
     sync, session, IndexedDB, and page storage it influences.
   - Plant canary credentials and tokens through normal features
     and record where they land, in what form, and who can read
     them.
   - Test what survives uninstall, what syncs to other devices,
     and what is exposed to content scripts or web pages.

8. Phase 8 - Test update and supply-chain behaviour.
   - Verify how updates are fetched and validated in the test
     environment; test version pinning and rollback behaviour.
   - Review dependency provenance: bundled libraries and their
     versions, build steps, and signing or publishing accounts.
   - Check the declarative rule sets and any remotely configured
     values for tamper resistance and fail-safe behaviour.

9. Phase 9 - Characterize, report, and retest.
   - Classify each result by boundary crossed: page to extension,
     extension to extension, web to native host, or update channel
     to installed base.
   - Write findings in Evidence -> Finding -> Path format.
   - After a fix, retest the same boundary with the same proof;
     the correct behaviour is rejection or safe degradation, with
     no loss of the legitimate feature.

## Techniques

### Manifest and permission surface review

| Permission or key | What it grants | Review question |
|---|---|---|
| `<all_urls>` host access | Read and modify every page | Does any feature truly need every origin? |
| `cookies` | Read and write cookies for granted hosts | Are session cookies readable by design? |
| `webRequest` (MV2) | Observe and block traffic | Can it see headers, bodies, auth material? |
| `declarativeNetRequest` | Rule-based block and redirect | Who controls the rules; can they be fed remotely? |
| `tabs` | Tab URLs, titles, and favicons | Is browsing activity itself the exposure? |
| `history` | Full browsing history | Is history read, stored, or transmitted? |
| `clipboardRead` | Clipboard contents | Is the clipboard polled or read on demand? |
| `downloads` | Start and inspect downloads | Can a page trigger downloads via the extension? |
| `nativeMessaging` | Talk to local native applications | Which hosts, and is the host name pinned? |
| `debugger` | DevTools protocol on tabs | Present at all in a production build? |
| `scripting` | Inject scripts into granted hosts | Can injection targets be influenced by input? |
| `storage` + sync area | Data synced across devices | Do secrets ride the sync channel? |
| Optional permissions | Granted at runtime on request | Is the prompt timed to look routine? |

Notes: judge permissions against features, not stated intent; an
unused broad permission is still attack surface for any code flaw
or future compromise. Install-time host grants are stronger than
optional per-use grants; record which model each capability uses.
In Manifest V3, worker registration and declarative rule files are
part of the contract; review them with the manifest.

### Content-script isolation failures

Content scripts are designed to be safe neighbours to hostile page
code. These variants test whether that separation holds.

| Variant | Mechanism | Signal of a flaw |
|---|---|---|
| DOM bridge abuse | Content script listens for page `postMessage` or custom DOM events | Page triggers a privileged action |
| Shared DOM injection | Extension writes results into page DOM with unsafe HTML insertion | Page script or injected markup executes in extension context |
| Selector or XPath confusion | Page mutates DOM so extension acts on the wrong element | Data read from, or written to, an attacker node |
| Main-world leakage | Script runs in MAIN world or injects a page-world script | Page overrides functions the extension trusts |
| Match-pattern overreach | Content script matches far more origins than the feature needs | Extension logic present and reachable on a canary origin |
| Run-at timing race | Page code runs before the content script and pre-poisons globals | Extension consumes attacker-shaped data as its own |
| Mutation observer loops | Page floods DOM changes the script observes | Service worker or page hangs; data sampled wrongly |

Isolation discipline: test from a page you control with the
extension installed normally; never modify the extension to make
the proof easier. A flaw is proven when page-controlled input
causes a privileged effect: an API call, a storage write, a
request with extension-held credentials, or code execution in an
extension page. Cosmetic DOM interaction alone is not a flaw.

### Message passing flaws

Message handlers are the extension's API server. Treat every
listener as an endpoint and test its sender checks.

| Flaw pattern | Where it appears | Bounded proof |
|---|---|---|
| No sender validation | `runtime.onMessage` handler | Send the same message from a second test extension or page |
| URL check by substring | `onMessageExternal` or sender URL test | Host the proof page on a look-alike test origin in scope |
| Origin check on wrong field | Tab URL checked instead of sender origin | Reach the handler from an iframe or redirected context |
| Action dispatch by name | Handler switches on a message `type` string | Invoke privileged actions never exposed to your context |
| Payload trusted as code | Message content reaches `eval`-like sinks or script injection | Canary marker executes or is requested as a script URL |
| Payload trusted as markup | Message content inserted into popup or options HTML | Canary markup renders in the privileged page |
| Async response confusion | `sendResponse` held open across senders | Interleave two senders and observe crossed responses |
| Port without disconnect handling | Long-lived `runtime.Port` | Keep a port open past navigation and replay stale commands |
| Broadcast assumptions | `tabs.sendMessage` to all matching tabs | A canary tab receives and acts on another tab's command |

Sender identity facts: `sender.id` identifies the sending
extension; `sender.url` and `sender.origin` describe the sending
page or frame. A handler checking none of them trusts the whole
browser. Externally connectable declarations define which sites
may message the extension; a wildcard widens every handler flaw
to the entire web. Pages cannot message content scripts directly,
but any DOM bridge the script builds re-opens that channel.

### Cross-extension attacks

Extensions share a browser, not a trust domain. Test what one
extension can do to another when both are installed.

| Attack | Precondition | What to record |
|---|---|---|
| Extension ID enumeration | Target declares web-accessible resources | Which resources answer, confirming presence and version hints |
| Resource probing | Guessable resource paths | Whether timing or errors distinguish installed from absent |
| External message abuse | Target accepts messages from other extensions | Which actions a foreign extension can invoke |
| Storage contention | Both extensions use predictable page storage keys | Whether one can poison data the other consumes on a shared origin |
| Update interference | Shared download or update helpers | Out of scope unless the engagement names it; record design only |
| Permission piggybacking | Target injects into pages another extension manages | Conflicting injections and which one wins |

Keep proofs between the target and a minimal tester extension
written for the engagement; never use a real third-party
extension as the attacker.

### Storage and credential handling

| Storage location | Who can read it | Typical misuse |
|---|---|---|
| `storage.local` | The extension only, but persists indefinitely | Tokens stored in plaintext with no expiry |
| `storage.sync` | The extension, synced via the browser account | Secrets replicated to every signed-in device |
| `storage.session` | The extension, cleared on browser close | Long-lived secrets placed here by mistake in reverse |
| IndexedDB (extension origin) | The extension's pages and worker | Bulk user data with no access logging |
| Page `localStorage` via content script | Any script on that origin | Extension secrets written into the page's store |
| Cookies via `cookies` API | Extension, plus the origin itself | Session cookies copied to extension storage or sent onward |
| In-memory worker state | Lost on worker termination | Auth state assumed persistent; restart forces unsafe fallback |

Credential review questions: are tokens encrypted at rest, and
where does the key live (a key beside the ciphertext is obfuscation,
not protection)? Are credentials passed to content scripts or pages
where page code can observe them? Does logout clear every copy,
including sync and IndexedDB? Are credentials logged, included in
error reports, or sent to analytics endpoints?

### Update and supply-chain risks

| Risk | How it materializes | Review evidence |
|---|---|---|
| Store account compromise | Attacker publishes a malicious update | Publishing account recovery and review process |
| Ownership transfer | Extension sold; new owner ships new behaviour | Version history, publisher changes, permission deltas |
| Dependency compromise | Bundled library version carries a flaw | Library inventory against known-vulnerable versions |
| Remote configuration | Feature flags or rules fetched at runtime | What the config can change; signature or pinning present? |
| Declarative rule updates | Dynamic rules added at runtime | Rule provenance and the ceiling on what rules can do |
| Self-update outside the store | Enterprise or developer-mode update URL | Transport security and signature checks on the endpoint |
| Build pipeline drift | Shipped package differs from reviewed source | Reproducible build or package-to-source hash comparison |
| Permission creep | Update quietly adds hosts or APIs | Permission diff between the tested and previous version |

Store review is not a security control: it samples behaviour at
submission time and cannot see delayed or server-gated changes.

### Manifest V3 service worker specifics

| Behaviour | Security consequence | Test |
|---|---|---|
| Worker terminates when idle | In-memory allow-lists and counters reset | Repeat a rate-limited action across a forced restart |
| Worker restarts on events | Listeners must re-register deterministically | Check for features that silently fail open after restart |
| No persistent background page | Long-lived ports and sockets drop | Observe reconnect logic for replay or downgrade |
| Alarms replace timers | Minimum intervals delay security actions | Measure how stale a revocation or blocklist can get |
| No remote code | All code ships in the package | Grep the package for fetched-and-executed code patterns |
| Fetch from worker | Requests carry extension origin and privileges | Confirm credentials are not attached to arbitrary fetches |

### Fingerprinting and privacy surface

| Surface | Exposure | Note |
|---|---|---|
| Web-accessible resources | Any site can test for presence | Keep the list minimal; unguessable paths where feasible |
| DOM artefacts | Injected nodes, classes, or globals reveal the extension | Pages can query markers the content script leaves |
| Behavioural changes | Redirects, blocked elements, or added UI are observable | Modified pages behave detectably differently |
| Network artefacts | Headers, endpoints, and timing reveal product and version | Extension requests carry identifiable patterns |

Report privacy findings with the same rigour as code flaws: name
the test page, the artefact it used, and what a site can infer.

## Tooling

> [!TIP]
> Use ordinary, realistic tooling; no specialized local setup is
> assumed beyond a test browser and a shell.

- Terminal and shell: unpack packages, hash builds, diff versions,
  and search bundles for API calls, message action names, storage
  keys, endpoints, and unsafe sinks with standard text tooling.
- Browser: a dedicated test profile with developer mode enabled;
  the extensions management page for load and error inspection;
  DevTools attached to the service worker, popup, and options
  pages for breakpoints, storage inspection, and network capture.
- Burp Suite via Burp MCP: proxy the browser's traffic to observe
  and replay the extension's API calls, token handling, update
  checks, and any remote configuration fetches, with Repeater for
  controlled variants.
- REA: static triage of bundled JavaScript where obfuscation or
  size makes manual reading impractical, to recover message
  handlers, permission checks, and data flows before dynamic work.
- Tester artefacts you build: a canary web page that attempts the
  page-side proofs, a minimal attacker extension for cross-
  extension proofs, and a native host stub if native messaging is
  in scope. Keep all three in the test environment only.
- Notes and capture files: a permission-to-feature map, a message
  graph, and a storage inventory, updated as testing proceeds.

Tooling rules: never attach debugging tools to a profile holding
real sessions; keep the attacker extension and canary page minimal
so results stay attributable; record browser and extension versions
with every capture, as worker lifecycle varies between releases.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format.

Evidence (raw, attributable):

- The manifest excerpt and package hash for the build tested,
  with the permission or declaration the finding rests on.
- The message graph edge exercised: sending context, receiving
  handler, and the exact payload that crossed the boundary.
- DevTools or proxy captures showing the privileged effect: the
  API call made, storage written, request sent, or markup rendered
  in an extension page.
- The canary values used and where each one landed.
- Baseline captures of the same feature used legitimately, so the
  proof is distinguishable from normal behaviour.

Finding (interpretation):

- The boundary crossed: page to extension, extension to
  extension, extension to native host, or update channel to user.
- The privilege gained relative to what the sending context
  should hold: data read, action invoked, code executed, or
  persistence achieved.
- Whether the flaw needs a malicious page, a malicious extension,
  a network position, or only an over-broad permission with no
  code flaw at all.
- The data classes reachable: credentials, session tokens,
  browsing activity, page content, or local files via a native
  host.

Path (how the result was reached and what follows):

- The sequence from package review to the working proof, step by
  step, naming the handler or declaration responsible.
- Impact stated at the level proven: one canary origin reaching
  one privileged action proves the class; fleet-wide impact is
  reasoned from install base and permission reach, not asserted.
- The remediation pointer (see Defence notes) and the retest:
  the same sender, payload, and page must fail after the fix
  while the legitimate feature still works.

Severity guidance:

- Page-to-extension code execution or session token theft is
  typically critical.
- Cross-extension invocation of privileged actions, or native
  messaging reachable from web content, is typically high.
- Over-broad host permissions with a demonstrated data reach are
  typically high; the same permission unused and unreachable is
  medium and stated as exposure, not exploitation.
- Plaintext long-lived credential storage is typically medium to
  high depending on what the credential unlocks.
- Fingerprinting artefacts alone are typically low, raised when
  the extension serves a sensitive population for whom presence
  itself is sensitive.

Never include real user data or real session tokens in a report;
canary values prove every point this skill needs.

## Defence notes

For the report's remediation section and for retest criteria:

- Grant the least privilege that ships the feature: narrow host
  patterns, optional permissions requested at the moment of use,
  and activeTab in place of standing all-URLs access where the
  interaction model allows it.
- Validate every message: check sender ID for internal traffic,
  check sender origin against an exact allow-list for external
  traffic, and treat the payload as untrusted data with a schema,
  never as instructions or code.
- Keep privileged logic in the background worker; content scripts
  should collect and relay the minimum data, hold no secrets, and
  never build DOM bridges that expose privileged actions to page
  events without strict origin and intent checks.
- Never insert message- or page-derived content into extension
  pages as markup; use text-safe DOM APIs, and keep a strict
  extension-page content security policy with no unsafe-eval.
- Store the minimum credential for the minimum time: prefer
  session storage for tokens, clear every store on logout, and
  never sync secrets through browser-account sync by default.
- Declare the smallest possible web-accessible resource set, use
  unguessable paths where presence is sensitive, and keep
  externally connectable origins exact, never wildcarded.
- Protect the supply chain: strong authentication and review on
  the publishing account, dependency pinning and inventory,
  permission-diff review on every release, and signed or pinned
  remote configuration with a fail-closed default.
- Retest must re-run the original proof senders and payloads plus
  a regression pass over the legitimate feature; a fix that only
  renames an action or hides a bridge is not a fix.

## Common mistakes

- Testing in a daily-use browser profile and exposing real
  sessions to a deliberately hostile proof page.
- Reading the manifest and stopping, without testing whether the
  declared permissions and handlers behave as written.
- Treating content scripts as trusted because they run in an
  isolated world, and missing the DOM bridges they build.
- Checking sender URL with a substring or suffix test in the
  review and calling it validation.
- Missing the popup and options pages, which hold extension
  privileges and often the weakest markup handling.
- Confusing Manifest V3 migration with safety; the lifecycle
  changed, the message trust problems did not.
- Testing only page-to-extension attacks and skipping the
  cross-extension and native messaging boundaries.
- Reporting an over-broad permission as critical without showing
  any reachable effect, or dismissing it entirely when a handler
  flaw makes it reachable.
- Ignoring storage sync, so a token theft proof misses that the
  token also replicated to the victim's other devices.
- Leaving tester artefacts installed after the engagement, or
  submitting or updating anything on a live store listing.

## Self-check

- [ ] Target, version, package hash, scope, permission, test
      environment, data limits, and stop conditions were recorded
      before any active step.
- [ ] The manifest was mapped permission-by-permission to the
      features that justify each grant.
- [ ] Every context was inventoried: worker, content scripts,
      popup, options, panels, and web-accessible resources.
- [ ] A message graph was drawn and every listener was tested
      for sender validation.
- [ ] Content-script isolation was tested from a tester page,
      including DOM bridges and match-pattern reach.
- [ ] Cross-extension messaging was tested with a tester-built
      extension, or recorded as out of scope.
- [ ] Storage was inventoried across local, sync, session, and
      IndexedDB, with canary credentials traced end to end.
- [ ] Update, dependency, and remote-configuration risks were
      reviewed against the shipped package, not the description.
- [ ] Service worker lifecycle effects were tested across a
      forced restart.
- [ ] Findings are written as Evidence -> Finding -> Path, with
      baselines and canary values attached.
- [ ] Impact claims match what was proven; exposure-only results
      are labelled as exposure.
- [ ] All tester artefacts were removed from the test profile
      and the environment left clean at close.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
