---
name: offensive-xss
description: Cross-site scripting testing for authorized assessments: detect, confirm, and characterize stored, reflected, DOM-based, and mutation XSS across rendering contexts when validating output encoding and browser trust boundaries.
---

# Cross-Site Scripting

> Systematic, authorized proof-of-concept testing for stored, reflected, DOM-based, and mutation XSS across every rendering context a browser can reach.

## Overview

Cross-site scripting (XSS) occurs when attacker-controlled data is rendered in a browser without context-appropriate encoding, so the data is interpreted as markup, script, style, or a URL instead of as text. The victim's browser then executes attacker-chosen behavior inside the security context of a trusted origin, inheriting its session, its DOM access, and its ability to call authenticated APIs.
This skill covers authorized testing only, at proof-of-concept level. A valid proof shows script execution, or an equivalent parser-level breakout, using a harmless marker such as a unique alert token, a DOM write, or a callback to tester-controlled infrastructure that carries no victim data. It does not cover session theft, credential capture, keylogging, forced actions on real accounts, or worm-like propagation.
XSS is not one bug but a family defined by two axes: where the payload is stored or delivered, and in which parsing context it lands. Both axes must be identified for every finding, because remediation differs completely between them.
Key concepts the tester must hold throughout:
- Source: the input or stored value the attacker controls, such as a parameter, profile field, filename, header, or client-side value like a fragment or postMessage payload.
- Sink: the location or function where the data is inserted, such as an HTML body, an attribute, a script block, a style context, a URL, or a DOM API that parses HTML.
- Context: the exact parser state at the sink, including quoting, tag type, and whether the browser, a sanitizer, or a framework re-parses the value afterwards.
- Victim path: who renders the payload, in which application view, with which privileges, and whether interaction is required.
- Execution proof: an observable, unique, and reproducible effect caused by the payload and by nothing else, ideally confirmed with a negative control.
A reflected error message, an echoed payload in page source, or a scanner alert is a lead, not a finding. The finding exists only when execution in context is demonstrated or when a parser breakout is shown so concretely that execution follows from it without further assumptions.

## When to use

Use this skill when any of the following applies during an authorized assessment:
- Any user input is reflected in a response, rendered from storage, or inserted into a page by client-side code.
- An application has rich user content: comments, profiles, messages, reviews, listings, support tickets, filenames, or imported files.
- Search results, error pages, login redirects, or language and theme selectors echo request values.
- A single-page application reads fragments, query parameters, local storage, or postMessage data and writes it into the DOM.
- A sanitizer, rich-text editor, Markdown renderer, or HTML email preview is in scope.
- Framework templates mix escaped and raw output, or legacy pages sit beside modern components.
- A content security policy exists and its real protective value needs validation rather than assumption.
- Retesting a previously reported XSS after a fix, to confirm all contexts and sibling views were addressed and not only the reported payload.
Do not use this skill as the primary method when:
- The flaw is HTML injection with no script execution and no meaningful parser breakout; report it at its true, lower impact instead of inflating it.
- The issue is a server-side template injection that executes on the server; that needs its own methodology, though the delivery surface may overlap.
- Permission does not cover the accounts, tenants, or victim views needed to demonstrate the rendering path.

## Authorization & scope

Gate: before any active step, record the target, the scope, and the permission. Do not store or deliver a single test payload until this record exists.

| Field | What to record |
|---|---|
| Target | Hostnames, applications, and user-facing views in scope |
| Scope | Included paths, features, accounts, tenants, and victim roles |
| Exclusions | Features, user groups, third parties, and actions explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Attacker-side and victim-side test accounts with their roles |
| Data limits | Prohibited data, prohibited actions, and cleanup obligations |
| Victim model | Which test role renders the payload and whether self-XSS counts in this engagement |
| Stop conditions | Any effect on real users, unexpected data exposure, or instability |
| Contacts | Technical and escalation contacts for suspected impact |

Authorization rules:
- Authorized use only. Test only systems, accounts, and views named in scope, using test accounts on both the attacker and victim side.
- Never target real users. Stored payloads must be placed only where test victim accounts will render them, and must be removed or handed over for removal at the end of testing.
- Proofs must be harmless markers: a unique token, an alert on the tester's own browser, or a callback carrying only the test token. Never capture cookies, tokens, credentials, or page content from any session.
- Never use a proof to perform actions as a victim: no forced requests, no settings changes, no messages sent, and no data exfiltration, even to demonstrate impact. Describe that impact as inferred where it was not directly and safely proven.
- Self-XSS, where only the attacker can execute their own payload in their own session, is normally reported as informational with its social-engineering precondition stated, not as a full finding, unless the engagement rules say otherwise.
- If a stored payload is discovered rendering for real users or in an out-of-scope admin view, stop, do not interact further, preserve evidence, and notify the authorizer immediately.
- Clean up: keep a register of every stored payload, its location, and its removal status. An engagement is not finished while live test payloads remain.

## Workflow

### Phase 1 - Map inputs, storage, and rendering views

1. Enumerate every input: parameters, form fields, profile attributes, filenames, headers that get displayed, imported content, and client-side values such as fragments and storage.
2. For each input, trace where it appears: immediately in the response, later in another view, in an admin or moderation queue, in an email or export, or in a mobile or API consumer.
3. List the victim roles for each rendering view and the privileges those roles hold, since impact follows the victim, not the input.
4. Capture baseline requests and rendered outputs with benign unique markers, one marker per input, so reflection points can be found by searching responses and DOMs.
5. Inventory the defenses claimed: framework auto-escaping, sanitizers, validation, and the content security policy as actually delivered.
6. Prioritize: stored inputs rendered to higher-privilege roles first, then unauthenticated reflected points, then authenticated self-only views.

### Phase 2 - Locate reflection and rendering points

1. Submit a unique alphanumeric marker through each input and search raw responses, rendered DOMs, and downloaded exports for it.
2. Distinguish server-rendered reflection from client-side insertion by comparing the raw response with the post-script DOM.
3. Record the exact context of each occurrence: element body, attribute name and quoting, script or style block, URL position, comment, or template literal.
4. Note occurrences that appear encoded in one view and raw in another; the raw view is the candidate sink and the encoded view proves the data flows widely.
5. Check alternate renderings of the same data: list versus detail, desktop versus mobile layout, print view, and notification previews.
6. Keep a marker register mapping each input to each observed sink, so no candidate is lost between phases.

### Phase 3 - Determine context precisely

1. For each candidate sink, establish the parser context with harmless structural probes: quotes, angle brackets, and comment closers, observing which characters survive unencoded.
2. Identify which characters the application encodes, strips, or rejects in this context, and whether behavior differs per character.
3. Determine whether a sanitizer processes the value, and if so, whether the browser re-parses the sanitized result in a different namespace or context afterwards.
4. In client-side code paths, identify the sink function: HTML-parsing sinks, attribute setters, URL assignments, and direct script evaluation each need different proofs.
5. Record the content security policy delivered on the rendering page, including its report-only or enforcing status, as context for later impact analysis.
6. Decide the minimum execution proof appropriate to the context before crafting any payload.

### Phase 4 - Confirm execution at proof level

1. Craft the smallest payload that executes in the confirmed context and produces a unique observable marker.
2. Confirm execution in a real browser rendering path, not only by inspecting source; source inspection cannot see DOM-based or mutation effects.
3. Run a negative control: the same input with the breakout characters removed must not execute.
4. For stored cases, confirm with a separate victim-side test account and session, exactly as a real victim would encounter it.
5. For DOM-based cases, confirm from a clean page load with the controlling value set, and record whether any server request is involved at all.
6. Reproduce each confirmation at least twice, then stop. One stable proof per sink is sufficient; do not build capability beyond the marker.

### Phase 5 - Characterize impact honestly

1. State the victim: role, authentication state, and whether interaction such as a click, hover, or scroll is required.
2. State what execution in this origin could do in principle: read page data visible to the victim, call same-origin APIs with the victim's session, and alter displayed content.
3. Separate what was proven (execution with a marker) from what is inferred (session riding, data access), and label each clearly.
4. Assess the delivered content security policy: whether it would actually block inline execution, which sources it trusts, and whether a bypass within scope changes the assessment.
5. Check whether HttpOnly, SameSite, and token-based API authentication reduce the classic session impact, and describe the residual impact accurately rather than repeating boilerplate.
6. For self-only execution, record it as self-XSS with its preconditions, at the severity the engagement rules assign.

### Phase 6 - Explore variants and siblings

1. Retest the confirmed sink with encoding, case, whitespace, and comment variants to learn whether a filter or true contextual encoding is doing the work.
2. Test sibling views rendering the same stored value: emails, exports, admin queues, and API-driven front ends often encode differently.
3. Test sibling inputs that share the same template or component, since fixes and flaws both cluster by component.
4. Where a sanitizer is present, probe its known weak classes: namespace confusion, malformed markup re-parsing, and allowed-element attribute abuse, at marker level only.
5. If a WAF blocks the proof, distinguish WAF blocking from application encoding; a blocked payload over a still-vulnerable sink is a defense-in-depth observation, not a closed issue.

### Phase 7 - Clean up, document, and retest

1. Remove every stored test payload using the register from Phase 1, and verify removal by revisiting each rendering view.
2. Assemble the evidence pack per the Evidence & reporting section.
3. Write the finding around victim, context, and trust boundary, not around payload cleverness.
4. After a fix, retest the original proof, its encoding variants, and sibling views, and record the retest outcome with dates.
5. Confirm cleanup again after retesting, since retests may re-store payloads.

## Techniques

### Rendering contexts and what execution requires

| Context | Where data lands | Breakout requirement | Typical proof marker |
|---|---|---|---|
| HTML element body | Between tags in the body | Close or open tags, or inject a new element | New element with an event handler firing the marker |
| HTML comment | Inside a comment node | Close the comment, then inject markup | Markup after the comment terminator executes |
| Double-quoted attribute | Inside an attribute value with quotes | Close the quote, then add an event attribute | Event attribute on the same element fires |
| Single-quoted attribute | Inside a singly quoted value | Close the single quote, then add attributes | Same as double-quoted, quote char differs |
| Unquoted attribute | Attribute value without quotes | Space or slash ends the value, then attributes | Space-delimited event attribute fires |
| Event-handler attribute | Inside an existing handler value | Break the string or expression context only | Handler itself runs attacker expression |
| Script block string | Inside a quoted string in script | Close the string, then the statement | Expression after string closure runs |
| Script block raw | Directly inside script code | Inject valid code at that position | Injected statement runs on parse |
| Template literal | Inside backtick interpolation | Close interpolation or the literal | Expression inside interpolation evaluates |
| Style context | Inside style element or attribute | Break out of the rule or the element | Element closure followed by markup, where parser allows |
| URL in href or src | Link or resource address | Control scheme or whole URL | Script-scheme URL executes on interaction |
| JSON embedded in page | Inside a script-typed JSON block | Close the script element from inside a string | Script terminator inside data breaks the block |
| XML or SVG document | Inside a markup document | Valid markup in that vocabulary with script | Script element in SVG executes when loaded as document |
| Plain-text element content | Title, textarea, or similar raw-text elements | Close that element first | Content after the closing tag is parsed as markup |

### Detection probes by character handling

| Probe class | Purpose | Positive signal | False-positive trap |
|---|---|---|---|
| Unique alphanumeric marker | Find reflections without parser effects | Marker found in response or DOM | Marker in logs or comments never rendered |
| Quote pair test | Learn whether quotes are encoded | One quote encoded, the other raw, or both raw | Encoding applied in a different view than the sink |
| Angle bracket test | Learn whether tag creation is possible | Brackets survive unencoded at the sink | Brackets survive inside a comment or raw-text element only |
| Comment closer test | Escape comment context | Content after closer is parsed | Closer encoded while brackets are not |
| Ampersand and entity test | Detect double encoding or entity decoding | Entities decode at render time | Server encodes correctly but a later client step decodes |
| Backtick and slash test | Probe template and unquoted contexts | Characters survive for literal or attribute breakout | Framework normalizes them in unrelated ways |
| Newline test | Probe attribute and header-adjacent contexts | Line breaks preserved into the sink | Pretty-printing adds breaks that are not attacker data |

### Reflected XSS

Reflected XSS delivers the payload in a request and executes it in the response to that request, typically requiring the victim to follow a crafted link.

| Variant | Delivery | Victim interaction | Notes |
|---|---|---|---|
| Reflected in body | Parameter echoed into HTML | Visit the link | Most direct context; confirm encoding per character |
| Reflected in attribute | Parameter echoed into a tag attribute | Visit the link, sometimes hover or click | Quote handling decides feasibility |
| Reflected in script | Parameter echoed into script data | Visit the link | String and block closures are the usual breakouts |
| Reflected in error page | Invalid value echoed by error handling | Visit a link that triggers the error | Error pages often bypass the encoding used elsewhere |
| Reflected in search view | Query echoed in results heading | Visit the link | Search pages are the classic high-traffic case |
| Reflected via header | Referer or similar header displayed | Attacker-influenced page visit first | Harder to deliver; record delivery preconditions honestly |
| Reflected in file download name | Filename echoed in an HTML response elsewhere | Victim views the listing | Content-Disposition handling decides the real context |
| Reflected in JSONP-style response | Callback or value echoed into script response | Victim page includes or visits it | Content type and sniffing behavior decide impact |

Working notes:
- A reflected proof must use the tester's own browser or victim test account; never send proof links to real users.
- Record whether the payload survives in the address bar, is shortened by a redirect, or must be delivered through a form post, since deliverability shapes real-world severity.
- POST-based reflected XSS needs a delivery page to auto-submit; note that requirement in the finding instead of treating the bug as link-deliverable.

### Stored XSS

Stored XSS persists the payload on the server and executes it for every victim who renders the affected view, making victim selection and cleanup the central disciplines.

| Storage point | Rendering view | Typical victim | Testing note |
|---|---|---|---|
| Profile name or bio | Public profile and member lists | Other users, moderators | Test every list that truncates or reformats the value |
| Comment or review | Article or product page | All readers | Check pagination and moderation-preview views separately |
| Support ticket | Agent console | Staff with elevated privileges | Highest-value victim class; use staff test accounts only |
| Private message | Recipient inbox view | The recipient | Confirm in the recipient session, not the sender session |
| Filename or file metadata | Media library, admin review | Staff and other users | Metadata fields are frequently rendered raw |
| Address or order fields | Fulfilment and invoice views | Back-office staff | Often overlooked because checkout itself encodes well |
| Imported CSV or feed rows | Dashboard tables | Analysts and admins | Import paths routinely skip the validation forms enforce |
| Chat or forum post | Thread view and notifications | All participants | Notification previews are a separate sink from the thread |
| Product or listing description | Storefront and search snippets | Buyers | Rich-text allowance widens the sanitizer attack surface |
| Log or error viewer entries | Internal observability UI | Engineers and support | Reflected data becomes stored when it is logged and viewed |

Working notes:
- The same stored value frequently renders in several views with different encoding quality; the finding should name the weakest confirmed view and list siblings checked.
- Truncation can cut a payload in one view and leave it whole in another; test with the field's real length limits in mind.
- Stored payloads in scope for cleanup must be logged in the payload register from the moment they are created.

### DOM-based XSS

DOM-based XSS lives entirely in client-side code: a source the attacker controls flows into a sink that parses or executes it, without the server response containing the payload at all.

| Source | Example origin | Control difficulty | Notes |
|---|---|---|---|
| Location fragment | Data after the hash in the URL | Trivial, link-delivered | Never reaches the server; server logs show nothing |
| Location query read by script | Parameter parsed by client code | Trivial, link-delivered | Distinct from server reflection; prove from client behavior |
| document.referrer | Referring URL string | Indirect | Delivery depends on the referring page the attacker controls |
| window.name | Name set by a linking page | Cross-page persistence | Survives navigation from the attacker page |
| postMessage payload | Message from another window or frame | Requires a framing or opener path | Missing origin checks are the enabling flaw |
| Local or session storage | Value stored by an earlier flow | Requires a prior write primitive | Chains a weak write into a strong read sink |
| IndexedDB content | Stored application data | Requires a prior write primitive | Common in offline-first applications |
| Client-side template data | Route parameters and state objects | Link or state delivered | Framework routing code is the usual carrier |

| Sink class | Behavior | Risk note |
|---|---|---|
| HTML insertion sinks | Parse the value as HTML and insert it | Direct markup injection; the classic DOM sink |
| Document write sinks | Write parsed markup into the document | Legacy but still present in tag managers and ads code |
| Attribute and property setters | Assign values that the browser later treats as URLs or handlers | Scheme control is the usual proof |
| URL assignment sinks | Navigate or load from the assigned value | Script schemes execute on assignment in some patterns |
| Code evaluation sinks | Evaluate the value as script directly | Any source reaching them is immediately critical |
| jQuery-style HTML sinks | Library helpers that parse HTML when given markup-like strings | Selector-versus-HTML ambiguity is a recurring trap |
| Framework bypass sinks | APIs explicitly marked as trusting or bypassing sanitization | Their presence in code review is a strong lead |
| Event and timer string sinks | String arguments compiled as code | Often hidden in analytics and personalization code |

Working notes:
- Prove DOM XSS from a clean browser profile with the controlling value set, and capture the execution in developer tools, because view-source will not show a server-side trace.
- Frameworks reduce but do not eliminate DOM XSS: the sink is usually an explicit escape hatch, a legacy library, or third-party script code sharing the origin.
- Third-party scripts execute with first-party privileges; a sink inside a tag manager or widget in scope should be reported with that privilege context stated.

### Mutation XSS (mXSS)

Mutation XSS arises when a sanitizer or the browser itself re-parses markup and the DOM mutates into a form different from what was inspected, so content judged safe becomes active after insertion, assignment round-trips, or namespace changes.

| Mechanism | How mutation happens | Where it appears | Testing note |
|---|---|---|---|
| Namespace confusion | Markup moves between HTML, SVG, and MathML integration points | Sanitized rich text with foreign content | Test allowed foreign elements and their children carefully |
| InnerHTML round-trip | Serializing and re-parsing a DOM changes its structure | Editors that save and reload sanitized HTML | Compare the sanitized string with the live DOM after insertion |
| Noscript parsing differences | Content parsed differently depending on scripting state | Templates inspected with scripting off, run with it on | Server-side inspection and browser parsing diverge |
| Comment and CDATA shifts | Comment or CDATA boundaries move on re-parse | Legacy markup and XML-flavored templates | Malformed nesting is the trigger class |
| Form and table foster parenting | The parser relocates misplaced elements | Sanitized tables and forms | Relocated content can escape its sanitized parent |
| Attribute backtick and quote mutation | Serialization normalizes quoting in attacker-favorable ways | Older parsing modes and edge serializations | Mostly historical; verify against current browsers before claiming |
| Template element handling | Template contents parse in a separate inert tree, then activate on cloning | Component frameworks and import tools | Inert-at-inspection, active-at-use is the pattern to prove |

Working notes:
- mXSS proofs are browser-version sensitive. Record the exact browser and version used, and re-verify before reporting, since parser fixes land frequently.
- The evidence for mXSS must show both states: the sanitized markup as stored or delivered, and the mutated live DOM in which the marker executes.
- A sanitizer bypass that only works in a browser outside the engagement's supported set should be reported with that limitation stated plainly.

### Sanitizer, filter, and encoding bypass considerations

Bypass testing measures whether the real control is contextual encoding or merely pattern removal. Keep every variant at marker level.

| Bypass class | Idea | What it proves | Caution |
|---|---|---|---|
| Case and whitespace variation | Alternate casing, spaces, or control characters inside markup | Filter matches literal strings only | Browsers tolerate wide variation; apps may normalize first |
| Nested or split tags | Overlapping markup the parser reassembles | Removal-based filter with a single pass | Modern sanitizers parse properly; note library and version |
| Entity and encoding layers | Entities decoded after the filter stage | Decode order mismatch between layers | Only meaningful when two decode stages exist |
| Allowed-element abuse | Event or URL attributes on elements the sanitizer allows | Allow-list is element-based but attribute-naive | Strong finding class; attribute policy is the fix |
| Allowed-scheme confusion | Whitespace or entities inside a URL scheme | URL validation is textual, not parsed | Proof requires interaction in most link cases; say so |
| Markdown renderer escapes | Raw HTML allowed beside Markdown, or link syntax abuse | Renderer configuration, not Markdown itself, is the flaw | Distinguish stored renderer output from editor preview |
| Rich-text paste paths | Pasted markup sanitized differently from typed markup | Paste pipeline is a separate, weaker sink | Test with test content only; editors vary widely |
| Unicode normalization | Characters normalized after validation | Validation sees a different string than the renderer | Can affect legitimate content; markers only |

Rules:
- One stable bypass plus the original proof is enough. Do not build a bypass catalogue against a live target.
- A bypass does not raise severity by itself; severity still follows victim, privilege, and interaction.
- If encoding is correct and only a WAF blocks, report the application as not exploitable in that context and note WAF behavior separately.
### Framework and component notes

| Stack pattern | Where XSS survives | Test focus |
|---|---|---|
| Server templates with auto-escaping | Explicit raw or safe filters, unquoted attributes, URL fields | Every raw-output marker in templates and every attribute context |
| React-style rendering | Explicit HTML injection props, URL props, third-party components | Components that opt out of escaping and link handling |
| Angular-style rendering | Sanitization bypass APIs, trusted value types | Any bypass call and the data allowed to reach it |
| Vue-style rendering | Raw HTML directives, dynamic component and URL bindings | Templates rendering stored rich content |
| Legacy jQuery code | HTML-parsing helpers fed with server or location data | Search all HTML sink calls with user-influenced arguments |
| Markdown and rich text | Renderer HTML passthrough, editor preview, paste pipeline | Stored rendering, not only the editing view |
| Email HTML previews | Message bodies rendered in a webmail-like view | Separate origin and sandboxing claims need verification |
| PDF and export generators | HTML-to-document pipelines rendering stored fields | Often script-capable; treat as their own rendering context |
| Mobile web views | Web content rendered inside an app shell with native bridges | Bridge exposure raises impact; state it only when verified |

### Content security policy assessment

CSP is a mitigation layer, not the fix for an encoding flaw. Assess it as delivered on the vulnerable page, not as documented.

| Policy trait | Effect on a confirmed XSS | Assessment note |
|---|---|---|
| No policy, or report-only policy | No execution blocking | Finding stands at full assessed impact |
| Unsafe inline allowed for scripts | Inline proofs execute freely | Policy adds little against this class |
| Nonce-based policy | Inline execution blocked without the nonce | Check nonce reuse, leakage into cacheable content, and strict-dynamic behavior |
| Hash-based policy | Only listed inline blocks run | Check whether attacker data can enter a hashed block |
| Host allow-list with broad CDNs | JSONP or script gadgets on trusted hosts may still execute | Gadget claims need their own proof; do not assert without one |
| Unsafe eval allowed | String-to-code sinks gain reach | Relevant mainly with DOM sinks present |
| Object and base restrictions present | Plugin and base-hijack paths narrowed | Note as genuine defense in depth |
| Policy differs per page | The vulnerable page may be the weakest one | Always record the policy of the exact rendering response |

Rules:
- Report the encoding flaw as the finding and the policy as an impact modifier, in both directions: a strong policy lowers practical impact, a weak one does not raise the flaw's inherent severity.
- Never claim a CSP bypass from a policy reading alone. A bypass is a demonstrated execution under the delivered policy.

### Chaining and impact reasoning

| Chain | Precondition | Realistic effect | Proof boundary |
|---|---|---|---|
| XSS to session riding | Victim session with ambient authority | API calls made as the victim from script | Marker only; describe, do not perform |
| XSS to content spoofing | Any confirmed execution | Trusted-looking phishing or false content in origin | Harmless marker text only |
| XSS to stored spread | Victim view includes a further write action | Payload re-stored for more victims | Never demonstrate propagation; report as inferred |
| XSS to admin action | Staff victim with management UI | Privileged actions callable from the page context | Staff test accounts and marker proofs only |
| XSS to DOM clobbering interplay | Named elements influence later script logic | Second-stage logic manipulation | Requires its own evidence; do not bundle speculatively |
| XSS in a privileged web view | App shell exposes native bridges | Device or app functions reachable from script | Verify bridge presence before stating this impact |

State inferred impact as inferred. Separating proven execution from plausible consequence is what makes an XSS report credible.

## Tooling

Use tooling to find reflections and to control the browser precisely; execution claims must be observed in a real browser, not inferred from tool output.

| Tool | Use in this skill | Discipline |
|---|---|---|
| Browser with developer tools | Observe rendered DOM, console, network, and execution markers | Primary confirmation instrument for all XSS classes |
| Terminal (curl or equivalent) | Fetch raw responses and compare server output with rendered DOM | Distinguishes reflected and stored from DOM-based |
| Burp Suite via Burp MCP | Intercept and repeat requests, plant stored markers, compare views across sessions | Drive requests through the MCP bridge; keep attacker and victim sessions clearly separated |
| Burp history and comparer | Track which stored value appears in which view | Search history for the unique marker before manual browsing |
| Browser automation in the test environment | Repeat DOM and mutation proofs across reloads and browsers | Script only the tester's own navigation and marker checks |
| XSS scanner features in Burp or similar | Generate candidate reflections and contexts | Every candidate requires manual browser confirmation |
| Sanitizer test harness (local, tester-side) | Replay stored markup through the same sanitizer version offline | Use only with library versions identified from the target; results are leads |
| Callback listener (tester-controlled) | Receive execution beacons carrying only the test token | Unique token per case; no victim data in the beacon, ever |
| Screenshot and screen recording | Capture the rendered proof for the report | Capture the test victim view; redact unrelated content |

Tooling notes:
- Through Burp MCP, use distinct browser or session contexts for attacker and victim roles so a stored proof is never just the attacker's own session rendering their own input unknowingly.
- Disable caching when retesting rendering views, or prove that the response observed is fresh; cached pages have produced both false positives and false negatives.
- Record browser name and version for every execution proof, and the full version for any mutation XSS claim.
- Keep a payload register as a working file during the engagement: input, location, marker, views checked, and removal status.

## Evidence & reporting

Use the Evidence -> Finding -> Path format for every result.
Evidence: the raw, reproducible artifacts.
- The input request or storage action that placed the marker, with account and timestamp.
- The raw server response showing the value at the sink, where a server response is involved.
- A rendered-DOM capture or screenshot showing the marker executing in the victim-side test session.
- The exact payload used, recorded verbatim, with its context annotated.
- The negative control: the same input without breakout characters, showing no execution.
- The delivered content security policy header of the rendering response.
- For DOM-based cases, the source value, the sink observed in developer tools, and a clean-load reproduction note.
- For mutation cases, both the pre-insertion markup and the post-mutation live DOM.
- The payload register extract showing placement and cleanup status.
Finding: the interpreted result, written once per sink and victim path.
- Title naming class, location, and victim, for example: Stored XSS in ticket subject rendered to support agents.
- Source and sink: the input, the storage if any, the exact rendering context, and the victim role.
- Execution proof summary and the interaction, if any, that execution requires.
- Root cause: the missing or wrong-context encoding, the sanitizer gap, or the unsafe sink, stated without speculation beyond the evidence.
- Impact: proven execution first, then clearly labeled inferred consequences, adjusted for the delivered policy and session protections.
- Severity rationale tied to victim privilege, reach, and interaction requirements.
- Remediation summary pointing to the Defence notes.
Path: the attack path and the remediation path.
- Delivery: how a victim reaches the payload, including any link, view, or workflow step required.
- Prerequisites: accounts, roles, prior storage, or social steps, stated honestly so severity is not overstated.
- Blast radius: every view and role confirmed to render the same value unsafely, plus siblings checked and found safe.
- Fix path: the encoding or sink change required, the components sharing the pattern, and the retest steps that will prove the fix.
- Cleanup record: where each test payload was stored and when its removal was verified.
- Retest record: date, tester, original proof replayed, variants tried, and pass or fail outcome.
Redaction rules: remove session tokens and unrelated user data from captures; test-account data may be shown where it is the proof itself.

## Defence notes

For developers and for validating fixes:
- Encode on output, per context: HTML body, attribute, JavaScript, URL, and CSS contexts each need their own encoding, applied at the sink.
- Prefer frameworks with automatic contextual escaping, and treat every raw-output or sanitization-bypass API as a code-review gate.
- Never insert untrusted data into script blocks, event handlers, or style contexts; pass data through safe channels such as data attributes with encoded values or dedicated JSON serialization that cannot close the script element.
- Sanitize genuinely rich HTML with a maintained, parser-based sanitizer, with an element and attribute allow-list, and re-test it after every library upgrade.
- Validate URLs and schemes for link and resource fields; allow only expected schemes and relative URLs where possible.
- Avoid dangerous DOM sinks entirely; use text-assignment APIs for untrusted strings, and reserve HTML insertion for sanitized content only.
- Check postMessage handlers for strict origin validation before any use of message data, and never pass message data to an HTML or code sink.
- Deploy a restrictive content security policy as defense in depth: nonces or hashes for scripts, no unsafe inline or eval, and object and base restrictions, monitored through reports.
- Keep cookies HttpOnly and appropriately SameSite-scoped to reduce session impact, while remembering these do not prevent in-page actions.
- Add regression tests that replay the reported payloads against every rendering view, including admin, email, export, and notification templates.
- Audit third-party scripts and tag managers sharing the origin; their sinks carry first-party privileges.
- Fix the pattern, not the payload: blocklist filtering of specific strings will fail against the next encoding or parser variant.

## Common mistakes

- Reporting reflected markup in page source as XSS without demonstrating execution in context.
- Testing only the attacker's own session and reporting self-XSS as a full stored finding.
- Ignoring context and firing body-context payloads at attribute, script, and URL sinks, then declaring the target safe.
- Checking only the obvious view and missing admin queues, emails, exports, and notification previews rendering the same value.
- Leaving stored test payloads in place after the engagement, or losing track of where they were planted.
- Capturing cookies or session data in a proof beacon when a bare token would have proved execution.
- Claiming a CSP bypass from reading the policy instead of executing under it.
- Treating a WAF block as a fix and closing a sink that remains exploitable without the WAF.
- Asserting mutation XSS without recording the browser version or showing the mutated DOM.
- Bundling several distinct sinks into one vague finding, so developers fix one and the rest survive.
- Overstating impact with generic session-theft language when HttpOnly, SameSite, or token-based APIs change the real consequence.
- Forgetting the negative control, so a pre-existing page behavior is mistaken for payload execution.
- Retesting only the reported view after a fix while sibling templates keep the flaw.

## Self-check

Before closing any cross-site scripting work, confirm every item:
- [ ] Target, scope, permission, test accounts, and victim model were recorded before the first payload.
- [ ] Every stored payload is in the register with its location and removal status.
- [ ] Each finding names its class: stored, reflected, DOM-based, or mutation.
- [ ] Each finding names its exact context and sink, not just the vulnerable page.
- [ ] Execution was observed in a real browser in a victim-side test session.
- [ ] A negative control was run for every claimed execution.
- [ ] Self-XSS is labeled as such, with its preconditions, wherever it applies.
- [ ] No proof captured cookies, tokens, credentials, or real user data.
- [ ] The delivered content security policy was recorded and assessed as an impact modifier.
- [ ] Sanitizer and mutation claims include library or browser versions and both markup states.
- [ ] Sibling views and sibling inputs sharing the pattern were checked.
- [ ] Evidence follows Evidence -> Finding -> Path with payloads recorded verbatim.
- [ ] Impact separates proven execution from labeled inference.
- [ ] Remediation names contextual encoding and sink discipline, not payload blocklists.
- [ ] All test payloads were removed and removal was verified in each rendering view.
- [ ] Retest steps are defined for the original proof, its variants, and sibling views.
