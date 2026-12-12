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

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts for human learners:
- Prerequisite: working HTML parsing knowledge — how the tokenizer treats tags, attributes, raw-text elements (title, textarea, script, style), foreign content (SVG, MathML), and comments. Without this, context determination in Phase 3 is guesswork.
- Prerequisite: working JavaScript knowledge — DOM APIs, event handling, template literals, JSON parsing, and how frameworks render. Most modern XSS is a source-to-sink data-flow problem in JavaScript (OWASP WSTG-CLNT-01; CWE-79, CWE-80, CWE-83, CWE-116).
- Prerequisite: HTTP fluency — headers (especially Content-Security-Policy, Content-Type, X-Content-Type-Options), cookies (HttpOnly, SameSite, Secure), and redirects, because delivery and impact both depend on them.
- Core concept — the parser is the vulnerability: XSS is never "a bad string"; it is data crossing a parser boundary (HTML, attribute, script, URL, CSS, XML) without encoding for that exact boundary (CWE-116: Improper Encoding or Escaping of Output).
- Core concept — stored, reflected, and DOM-based describe delivery and handling, not severity (OWASP taxonomy: Type 0 DOM-based, Type 1 reflected, Type 2 stored). A DOM-based stored flow exists and is common in single-page applications.
- Core concept — execution is not impact: impact is set by the victim's privileges, the origin's ambient authority, and mitigations actually delivered (CSP, Trusted Types, HttpOnly, SameSite). Prove execution; reason about impact separately.
- Core concept — sanitization is parsing: any control that inspects markup as a string and lets a browser re-parse it later (DOMPurify, sanitize-html, OWASP Java HTML Sanitizer, AntiSamy) can diverge from the browser's parse. That divergence is the mutation-XSS and clobbering surface.
- Learning path: master one context at a time in a local lab (PortSwigger Web Security Academy XSS labs are the canonical free set), then sanitizer internals, then CSP evaluation, then side channels (XS-Leaks). Do not start with payload lists; start with parser states.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not store or deliver a single test payload until this record exists.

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

```mermaid
flowchart LR
    A["1 · Map inputs, storage, and rendering views"] --> B["2 · Locate reflection and rendering points"] --> C["3 · Determine context precisely"] --> D["4 · Confirm execution at proof level"] --> E["5 · Characterize impact honestly"] --> F["6 · Explore variants and siblings"] --> G["7 · Clean up, document, and retest"]
```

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

### Worked walkthrough — stored DOM-clobbering XSS in a comment system (authorized lab pattern)

Scenario: an in-scope blog application renders comments through client-side JavaScript. Comments are passed through DOMPurify before insertion. Direct script and event-handler markup is stripped, so naive stored payloads fail. This walkthrough mirrors the documented PortSwigger Web Security Academy DOM-clobbering lab pattern; all steps use test accounts only.

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Map the flow: post a benign unique marker as a comment; view source and rendered DOM | Marker absent from raw HTML, present in post-script DOM | Flow is client-side; classify as DOM-handled stored data, not server reflection |
| 2 | Read the page's comment-loading script | Script uses a fallback pattern equivalent to reading a global config object with a logical-OR default, then writes a property of it into an HTML insertion sink | A global read with a fallback default is a classic DOM-clobbering target (see DOM clobbering section) |
| 3 | Test whether two elements sharing one id produce a collection whose named properties are controllable | Two anchor elements with the same id form an HTMLCollection; a named anchor's href surfaces as a property value | Clobbering primitive confirmed without any script element |
| 4 | Craft the marker-level clobber: anchors whose combined shape supplies the property the script expects, with the value carrying an event-handler breakout through a scheme the sanitizer permits | Sanitized stored markup recorded verbatim; live DOM after load recorded | Sanitizer allowed the elements and attributes used; no script tag was needed |
| 5 | Post a second benign comment to trigger the render path that consumes the clobbered value | Unique alert token fires in the victim-side test session on page load | Execution proven in context, in a separate session, exactly as a victim would hit it |
| 6 | Negative control: repeat with a single anchor only | No execution; the fallback default object is used | Proves the collection shape, not page behaviour, caused execution |
| 7 | Characterize: victim is any reader of the post; no interaction beyond viewing; delivered CSP recorded | CSP header, browser name and version, both markup states | Impact stated as proven execution for all readers; session actions described as inferred only |
| 8 | Clean up: delete both test comments, reload, confirm no execution and no residual markup | Payload register updated with removal verification | Engagement rule: no live test payload remains |

Lessons this walkthrough teaches:
- A sanitizer passing the payload is not the finding; the finding is the combination of a clobberable global read, a permitted element/attribute set, and an HTML sink.
- The proof required two stored objects and a second render trigger. Single-request testing would have missed it.
- Browser matters: collection-based clobbering behaviour described here is Chromium behaviour documented by PortSwigger; re-verify in the engagement's supported browsers before generalizing.

### Worked walkthrough — reflected XSS behind a strict nonce CSP (assessment pattern)

Scenario: a search page reflects the query into an HTML body context. Execution is trivial without CSP, but the page ships a nonce-based policy with strict-dynamic. The task is to assess real protective value, not to declare the encoding flaw "fixed by CSP".

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Confirm the reflection context and the exact delivered policy on the vulnerable response | Raw response, policy header verbatim | Policy is per-response; do not assess from documentation |
| 2 | Execute the marker with no nonce | Browser console shows a CSP violation; no execution | Inline path blocked as designed |
| 3 | Request the page twice and compare nonces | Nonce values differ per response | Static-nonce reuse class ruled out for this page |
| 4 | Inventory allowlisted and strict-dynamic trust: which first-party scripts load, and whether any reads attacker-influenced data (fragment, query, storage) into a sink | Script inventory with source-to-sink notes | Under strict-dynamic, a gadget inside a trusted script is the realistic bypass class |
| 5 | Check for JSONP or callback endpoints on the origin and on any host the policy still trusts | Endpoint list with callback reflection behaviour | A reflected callback on a trusted host is a demonstrated gadget only if it executes under the policy — test it, do not assert it |
| 6 | Check base-uri and object-src presence | Directive inventory | Missing base-uri with an HTML injection point is a separate, reportable weakness |
| 7 | Conclude honestly | Finding written as: encoding flaw confirmed, execution blocked by delivered CSP except for any gadget actually demonstrated | CSP recorded as impact modifier in both directions, per the CSP rules already in this skill |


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

### Complete source catalogue (client-side)

| Source | How the attacker controls it | Server visibility | Notes |
|---|---|---|---|
| location.href / location.search | Crafted link | Query is sent to the server; the payload may still only be consumed client-side | Distinguish server reflection from client consumption by comparing raw response and DOM |
| location.hash (fragment) | Crafted link | Never sent to the server | Invisible in server logs; WAFs never see it (WSTG-CLNT-01 test design must be browser-side) |
| location.pathname | Crafted link with encoded path segments | Sent, often logged decoded differently | Routers that decode segments before rendering are a recurring sink path |
| document.URL / document.documentURI | Same as location | Same as location | Aliases of the same data; grep for all of them in code review |
| document.referrer | Attacker page linking or redirecting to the target | Sent as a header on navigation | Referrer-Policy can truncate it; record the delivered policy before relying on delivery |
| window.name | Attacker page sets it before navigation; it persists across same-tab navigations | Never sent | Survives cross-origin navigation in the same tab; a forgotten source in many codebases |
| postMessage event.data | Any window that can reach the target window (opener, parent, iframe) | Never sent | Governed by origin checks, not by the server; see the postMessage section |
| localStorage / sessionStorage | Any earlier XSS, import feature, or shared-subdomain page that writes keys | Never sent | A write primitive on any sibling subdomain becomes a read sink here; scope subdomains explicitly |
| IndexedDB / Cache Storage | Offline sync, import, or service-worker flows | Never sent | Service workers add a persistence dimension; a stored payload can survive the fix on the server until caches clear |
| Cookie values read by script | Settable via sibling subdomains or injection into a cookie-setting endpoint | Sent, but consumption is client-side | HttpOnly blocks this read path for session cookies, not for application cookies generally |
| WebSocket message data | Server pushes attacker-influenced content (chat, notifications, live feeds) | Server-mediated | The socket is a delivery channel; the sink is still a DOM API — see the WebSocket section |
| URLSearchParams / router params (framework state) | Crafted link or in-app navigation | Varies | React Router, Vue Router, and Angular route params are sources when components render them unsafely |
| document.baseURI-influenced resolution | Injected base element or clobbered values | Varies | Changes where relative resources load from; interacts with CSP when base-uri is unset |

### Complete sink catalogue (client-side)

| Sink | Category | Execution condition | Code-review search terms |
|---|---|---|---|
| innerHTML | HTML parsing | Value parsed as markup on assignment | innerHTML |
| outerHTML | HTML parsing | Same, replacing the element itself | outerHTML |
| insertAdjacentHTML | HTML parsing | Position argument decides insertion point, not safety | insertAdjacentHTML |
| document.write / writeln | HTML parsing | Parses in the live document stream; post-load calls implicitly open the document | document.write |
| DOMParser.parseFromString with text/html | HTML parsing | Creates an inert document that becomes active when nodes are adopted into the live DOM | DOMParser |
| Range.createContextualFragment | HTML parsing | Fragment parsed in the context of the range's node | createContextualFragment |
| srcdoc attribute assignment | HTML parsing (nested document) | Value becomes a full document inside the iframe | srcdoc |
| jQuery .html(), $(), .append(), .prepend(), .after(), .before() with strings | HTML parsing plus script execution | jQuery executes script elements inside inserted markup, unlike raw innerHTML | .html(, parseHTML |
| eval | Code evaluation | Direct | eval( |
| Function constructor | Code evaluation | Direct | new Function |
| setTimeout / setInterval with a string argument | Code evaluation | String compiled when the timer fires | setTimeout(" , setInterval(" |
| script element text assignment / src assignment | Code evaluation | Setting text executes inline; setting src loads the URL | createElement('script') |
| location assignment (href, assign, replace) | URL navigation | Script schemes execute in some assignment patterns and click contexts | location = , location.href = |
| anchor href / form action assignment from data | URL | javascript: scheme executes on activation; some patterns execute on assignment | .href = , setAttribute('href' |
| setAttribute with event-handler names | Handler registration | setAttribute('onclick', value) registers executable code | setAttribute('on |
| element property assignment to on* handlers with strings in legacy patterns | Handler registration | Browser-dependent; verify, do not assume | .onclick = |
| CSS expression sinks (legacy IE only) | Style | Historical; flag as outdated for modern browsers | expression( |
| style assignment with URL values | Style / URL | Modern risk is resource loading and UI redress, not direct script | .style , cssText |
| Angular bypassSecurityTrust* results bound into templates | Framework trust | Sanitization explicitly disabled for that value | bypassSecurityTrust |
| React dangerouslySetInnerHTML | Framework trust | Value inserted as raw HTML | dangerouslySetInnerHTML |
| Vue v-html | Framework trust | Value inserted as raw HTML | v-html |
| Svelte {@html} | Framework trust | Value inserted as raw HTML | {@html |
| Template compilation from strings (Vue compile, Angular JIT, Handlebars compile of user text) | Framework trust | User text becomes executable template code, not just markup | compile(, Handlebars.compile |

Sink discipline rules:
- A source reaching a text-only sink (textContent, innerText, createTextNode) is not a finding. Prove the sink parses or evaluates.
- The same value can cross several sinks; report the first sink that executes and list the rest as siblings.
- Third-party tag managers (Google Tag Manager custom HTML tags are the documented example) are sinks with first-party privilege by design; a data-layer value reaching a custom HTML tag is a DOM XSS path whose precondition is control of the data-layer value.

### DOM clobbering — deep treatment

DOM clobbering is the use of HTML elements with id or name attributes to create or overwrite properties on window, document, or HTML collections, so that later script logic reads attacker-shaped values where it expected application objects (PortSwigger Web Security Academy, DOM clobbering; CWE-79 adjacent, catalogued as a distinct client-side technique in PortSwigger research).

| Clobbering target | Element pattern class | What the script must do to be vulnerable | Effect when exploited |
|---|---|---|---|
| window.<name> global | Element with matching id | Read an undeclared global or a window property with a fallback (logical OR, typeof check) | Attacker value replaces the expected config or default object |
| Two-level window.<name>.<prop> | Two elements sharing one id, forming an HTMLCollection; a named child supplies the property | Read a property off the clobbered global | Attacker controls a nested property such as a URL or avatar path that is later written to a sink |
| document.<name> | Elements with name attributes from the set that registers on document (form, embed, iframe, img, object forms) | Call or read a document property or method that the element shadows | Native methods such as getElementById or querySelector can be shadowed in sanitizer output, breaking host-page logic (PortSwigger research, "HyperText Mischief Language", 2026, documented this against multiple sanitizers) |
| Form element properties | Named inputs inside a form clobber form properties, including attributes-like names and submit-related properties | Script reads form fields or form properties generically | Filter logic that enumerates an attributes collection can be neutralized when that collection name itself is clobbered (documented Academy lab pattern) |
| Anchor href as string value | Anchor whose href carries the payload text | Script stringifies the clobbered value or reads .href | The href string becomes data flowing to a sink; schemes a sanitizer permits (the Academy lab used a cid: value that does not encode quotes) decide the breakout |
| Built-in shadowing for logic bypass | Element named like a variable the script tests for truthiness | Script gates a security decision on the clobbered value | Sanitizer invocation, allow checks, or feature flags can be skipped without any direct sink control |

Testing notes:
- Clobbering needs no script element and survives sanitizers that strip script and event handlers but allow id and name on benign elements. Sanitizer review must therefore include id/name policy, not only tag and event policy.
- Single-element clobbering overwrites a global; two-element (collection) clobbering is what fakes an object shape. Test both shapes.
- let and const declarations at top level do not create window properties and cannot be clobbered the same way; var declarations and implicit window reads can. Record which pattern the target script uses — it decides feasibility.
- Browser behaviour differs: the collection semantics in the documented labs are Chromium behaviour. State the browser in every clobbering finding.
- Defence: declare configuration with const/let in module scope, never read security-relevant values from window by bare name, strip or namespace id/name in sanitized content (DOMPurify exposes configuration for this), and treat any global-fallback read as a code-review finding.

### Foreign content: SVG, MathML, and XML vectors

Browsers parse SVG and MathML as foreign content inside HTML, with different rules for integration points where HTML parsing resumes. Sanitizers that model only HTML diverge here — this is the main engine of mutation XSS and a direct vector class in its own right (OWASP XSS Filter Evasion and DOMPurify security notes; PortSwigger sanitizer research).

| Vector surface | Mechanism | Where it is tested | Notes |
|---|---|---|---|
| SVG script element | Script inside SVG executes when the SVG is parsed as a document or inlined in HTML | Inline SVG rendering, SVG file upload served as image/svg+xml | An uploaded SVG served with an XML content type is a stored-XSS document, not an image |
| SVG event attributes and animation elements | SVG elements carry event handlers; animation elements can set attribute values over time | Sanitized inline SVG | Attribute allow-lists written for HTML elements miss SVG-only attributes and elements |
| SVG use and foreignObject | foreignObject re-enters HTML parsing inside SVG | Rich renderers that allow SVG illustrations | The integration point is exactly where sanitizer and browser parses diverge |
| MathML annotation-xml | annotation-xml with an integration point re-enters HTML parsing | Math rendering in documentation and education platforms | Historically productive mXSS territory; verify against current browser versions |
| MathML mi/mglyph/style interplay | Token elements change parsing expectations | Same as above | Parser-state bugs cluster here; record browser versions precisely |
| XML served as XHTML | The XML parser handles entities, CDATA, and namespaces differently from the HTML parser | Uploaded documents, feeds rendered as pages | Content-Type decides the parser; a correct-HTML payload can still execute under the XML parser |
| XSLT stylesheets referenced from XML | Processing instructions can pull a stylesheet that generates HTML | XML import and rendering pipelines | Rare, high surprise; test only where XML rendering is in scope |
| SVG as CSS or image context | SVG loaded via img cannot run script in modern browsers, but the same file inlined or opened directly can | Upload pipelines | Context decides impact: img embedding is inert, direct navigation and inline embedding are not — state which was proven |

### PDF, document, and print rendering contexts

| Surface | XSS-relevant behaviour | Testing note |
|---|---|---|
| HTML-to-PDF generators (headless Chromium print-to-PDF, wkhtmltopdf-class tools) | Stored fields are rendered by a real browser engine, sometimes with local file access or internal network reach depending on flags | Treat as a separate rendering context with its own session and network position; overlaps with SSRF testing — coordinate scope |
| PDF files with embedded JavaScript opened in browser PDF viewers | PDF JavaScript APIs execute in the viewer's context; viewer origin handling decides impact | Viewer-specific; name the viewer and version, and do not generalize to the web origin without proof |
| Print stylesheets and print preview views | Print rendering re-runs layout and sometimes re-renders templates | A sibling view under Phase 6; check it, do not assume parity with screen rendering |
| Email-to-web and ticket-to-PDF exports | Export pipelines often use weaker templating than the main UI | Export views are a stored-XSS sibling class already flagged in the stored table; test the generated document in a browser |

### postMessage — deep treatment

postMessage is a deliberate same-origin-policy exception: any window that can obtain a reference can send, and the receiver decides trust by checking event.origin (OWASP HTML5 Security Cheat Sheet; PortSwigger Web Security Academy, DOM-based vulnerabilities).

| Failure pattern | Why it fails | Proof approach (marker level) |
|---|---|---|
| No origin check at all | Any site that frames or opens the target can send | Attacker test page frames the target and posts a marker payload to the sink |
| Substring check (indexOf on origin) | An attacker origin containing the trusted string passes | Register the precondition honestly: proof needs a domain containing the trusted substring; in a lab, a controlled subdomain demonstrates the class |
| Prefix check (startsWith) | trusted.attacker-style origins pass | Same lab treatment as substring |
| Suffix check without a dot boundary (endsWith on a bare domain) | evil-trusted-style domains pass | Same lab treatment |
| Regex with unescaped dots | The dot matches any character, widening the trusted set | Demonstrate with a look-alike origin in the lab |
| Check performed but data used before the check, or check on the wrong property (event.data fields instead of event.origin) | Ordering and property confusion defeat an apparently present check | Trace the handler top to bottom; the finding is the data flow, not the presence of the word origin |
| Wildcard targetOrigin on the sending side with sensitive payloads | The message is delivered to whichever origin currently occupies the frame | Sending-side flaw: tokens or codes can leak to a navigated frame; classify as data exposure, with XSS only if a sink is also proven |
| Handler passes message data to eval, Function, innerHTML, or a framework trust API | Missing or weak check becomes direct XSS | This is the high-severity combination; prove with a marker only |
| Handler treats message data as an OAuth code, state, or navigation target | Token theft or forced navigation chains | Describe as a chain; the postMessage flaw is the entry, the impact belongs to the flow it feeds |

Rules:
- Enumerate listeners in the live page (developer tools getEventListeners in Chromium) and in shipped bundles; a listener with no reachable sink is a hardening note, not a finding.
- A correct strict-equality check against an allowlist of full origins, performed before any use of event.data, closes the class. Say so when it holds.
- postMessage flaws are frequently the delivery for a sink that is otherwise self-only; chaining a self-XSS sink with a postMessage delivery can change the victim model — reassess severity on the chain, with both preconditions stated.

### WebSocket-delivered XSS and cross-site WebSocket hijacking distinction

| Topic | Substance | Testing note |
|---|---|---|
| WebSocket as source | Chat, notification, and live-update messages rendered through HTML sinks execute exactly like any DOM source | Identify the render sink in the message handler; the socket itself is transport |
| No origin validation on the socket handshake (CSWSH) | A cross-site page can open an authenticated socket to the target and read/write as the victim — this is a CSRF-class flaw on the handshake, not XSS | Report CSWSH as its own class; it becomes an XSS chain only if socket data reaches a sink in a victim page |
| Socket data stored then rendered elsewhere | Combines stored delivery with DOM sinks | Register for cleanup like any stored payload |
| Socket URL built from page data | Fragment or query values flowing into socket parameters can carry payloads to server-side handlers that broadcast them | Trace both directions: page-to-server and server-to-other-clients |

### Blind XSS

Blind XSS is stored XSS whose rendering view the tester cannot see directly — support consoles, log viewers, CRM and moderation tools, and back-office dashboards (the class is a staple of practitioner methodology in PayloadsAllTheThings and HackTricks).

| Property | Consequence for testing |
|---|---|
| No visible reflection | Confirmation depends on an out-of-band callback carrying only a unique test token and the minimum context needed to locate the view (for example, the page title of the test environment), never victim data |
| Delayed and batched rendering | Callbacks can arrive hours later or on a schedule; the payload register must stay open for the engagement window and tokens must be unique per input |
| Unknown victim environment | The rendering browser, CSP, and network position are unknown; keep payloads minimal, robust across contexts, and harmless |
| High typical privilege | The viewers are usually staff tools; severity reasoning follows the victim class, but proof discipline is stricter, not looser — marker and token only |
| False attribution risk | A callback proves execution somewhere; correlate token, timestamp, and input before claiming which view rendered it |

### Dangling markup injection (when script is blocked)

Where HTML injection exists but CSP or sanitization blocks all script execution, unclosed tags can still exfiltrate page content into an attacker URL (the classic dangling-markup class documented by PortSwigger research).

| Technique class | Mechanism | Preconditions | Classification honesty |
|---|---|---|---|
| Unclosed img or link-style URL capture | An unterminated attribute value swallows following page text into the request URL until the next matching quote | Injectable tag/attribute context, page content after the injection point worth capturing, no intervening quote | This is HTML injection with data exposure, reported at its real impact — not script execution |
| Unclosed form or base manipulation | Injected structure changes where forms submit or relative URLs resolve | Missing base-uri and form-action CSP coverage narrows or widens it | Report the demonstrated capture only; do not inflate to XSS |

### Trusted Types and DOM sink enforcement

Trusted Types (W3C specification, supported in Chromium) forces values reaching HTML/code sinks to be TrustedHTML/TrustedScript objects created by a named policy, turning sink misuse into a type error.

| Assessment point | What to check | Effect on findings |
|---|---|---|
| Enforcement header present (require-trusted-types-for 'script') | Whether the vulnerable page actually enforces, versus report-only | Enforcement that holds converts many DOM sinks to non-exploitable; verify in the browser, not from the header alone |
| Default policy present | A permissive default policy that passes values through unchanged nullifies enforcement | A pass-through default policy is a finding about the control, stated plainly |
| Policy creation from user data | Policies that wrap unsanitized input recreate the sink behind a trusted name | The sink moved; the flaw did not close |
| Framework and library compatibility shims | Shims sometimes introduce a silent pass-through | Inventory policies in the live page during testing |


### XS-Leaks — cross-site side channels adjacent to XSS

XS-Leaks (cross-site leaks) are not XSS: no script executes in the target origin. An attacker page infers victim state on a target origin from observable browser behaviour — load/error events, frame counts, timing, cache state, and navigation behaviour (xsleaks.dev is the canonical public wiki; MDN documents the class and states there is no single defence). Include them in an XSS engagement only when the scope covers client-side privacy testing, and always report them as their own class.

| Leak oracle | Observable signal | What it can infer | Primary defences |
|---|---|---|---|
| Error-event oracle | onload vs onerror when embedding a URL as script, image, or style | Whether an endpoint returns success or failure for this victim (login state, resource existence, search hit/miss) | Fetch Metadata resource isolation, SameSite cookies, CORP |
| Frame counting | window.length of a framed or opened target page | Whether state-dependent subframes exist (search results present, admin UI loaded) | X-Frame-Options / CSP frame-ancestors, COOP for window references |
| Timing oracle | Cross-origin request duration, including connection-pool contention effects | Response size/complexity classes; XS-Search character-by-character inference against query-based search | Fetch Metadata, SameSite, response uniformity; timing noise makes proofs statistical — report sample sizes |
| Cache probing | Timing or error differences for a resource that would be cached only after a victim visit | Whether the victim previously loaded a specific resource | Cache partitioning (modern browsers partition by top-level site, which closed the classic shared-cache form — flag older claims as outdated), Fetch Metadata |
| Navigation and redirect detection | Frame onload counts, history length changes, attacker-side CSP violation reports | Whether a state-dependent redirect occurred (logged-in vs logged-out flows) | Avoid state-dependent redirects on sensitive endpoints; COOP; SameSite |
| XS-Search (composite) | Any oracle above applied iteratively to a search endpoint | Character-by-character recovery of victim-private searchable data | All of the above plus search-result uniformity; this is the high-impact composition and needs many samples — feasibility claims require measured data |

Contradiction resolved: older write-ups present cache probing as universally reliable. Modern Chromium, Firefox, and Safari partition the HTTP cache by top-level site, so the classic cross-site cache probe is largely closed in current browsers; timing and error oracles remain the live classes. This file follows the current state per xsleaks.dev and MDN.

### CSP bypass classes — deep treatment

A CSP bypass is a demonstrated execution under the delivered policy. The classes below are the documented ones (Google CSP Evaluator research by Lukas Weichselbaum and co-authors; PortSwigger research on CSP and script gadgets by Gareth Heyes and others). Each requires its own proof.

| Bypass class | Policy precondition | Mechanism | Proof requirement |
|---|---|---|---|
| unsafe-inline present | script-src allows inline | Direct inline execution | Trivially demonstrated; the policy is decorative for this class |
| unsafe-eval present | eval-class APIs allowed | String-to-code sinks and template engines evaluate attacker strings | Demonstrate through an actual sink on the page |
| Nonce reuse or predictability | Same nonce across responses, users, or cacheable content | Attacker copies the nonce into injected markup | Compare nonces across two sessions; a static nonce is itself the evidence |
| Nonce leakage via dangling markup or injection into a nonced block | Attacker HTML can capture or enter content that carries the nonce | The nonce is exfiltrated or the attacker string lands inside an already-nonced script | Demonstrated capture or execution; do not claim from policy reading |
| Nonce not required due to missing script-src-elem coverage in legacy handling | Directive gaps in older browser handling | Event handlers or elements escape the intended rule | Browser-version specific; flag as historical unless reproduced on a current browser |
| Hash-based policy with attacker data inside a hashed block | A hashed inline script reads attacker-influenced data (location, storage) into a sink | The trusted block becomes the gadget | The block's data flow is the evidence |
| unsafe-hashes with hashable event handlers | Inline event handlers allowed by hash | An injected handler whose exact text matches a listed hash executes | Requires the handler text to be hash-listed; narrow, verify precisely |
| strict-dynamic with a trusted-script gadget | A nonced script loads further scripts or reads attacker data into sinks | Trust propagates from the trusted loader to attacker-influenced execution | Identify the gadget script and demonstrate the flow; host allowlists are ignored under strict-dynamic, which cuts both ways |
| Allowlisted host with a JSONP endpoint | Trusted host reflects a callback parameter as script | Injected script element loads the JSONP URL; the response is attacker-shaped code from a trusted origin | Demonstrate execution; a JSONP endpoint that properly validates callbacks may not qualify |
| Allowlisted CDN hosting script gadgets | Trusted CDN serves libraries with template or evaluation behaviour (the canonical documented case is AngularJS loaded from a public CDN combined with a client-side template injection) | The gadget library executes attacker expressions in the page | Both halves required: gadget present and an injection point that reaches it |
| Allowlisted host with an open redirect | Redirect from a trusted host to attacker content for script loading | Historically used against host allowlists; modern browsers and strict-dynamic change applicability | Verify on the target browser; several historical forms are now blocked — flag outdated variants as outdated |
| 'self' with attacker-controlled uploads | The origin serves user-uploaded JavaScript or JSONP-like content | Uploaded content is loaded as script from 'self' | Demonstrate that uploaded content is served with a script-usable content type from the same origin |
| Missing object-src | Plugin content not restricted (historically Flash-based execution) | Largely historical after Flash end-of-life | Flag as outdated for modern estates; note the directive as hardening only |
| Missing base-uri | Injected base element re-targets relative script URLs | Requires an HTML injection point and a relative script load to hijack | Demonstrate the hijacked load; absence alone is a hardening note |
| Policy delivered only on some responses, or report-only on the vulnerable page | Enforcement gap | Execution proceeds as if no policy | Per-response recording decides; this is an assessment error class as much as a bypass |
| Meta-delivered policy limitations | Policies in meta elements cannot use some directives and apply only after parsing order points | Content before the meta tag is ungoverned | Narrow; verify the exact placement before claiming |

Script gadgets deserve a precise definition: a script gadget is existing trusted code — in the page, a framework, or a library — that can be steered by attacker-controlled HTML or attributes into evaluating attacker expressions, without any new script being loaded. Framework template expressions reachable from injected markup are the canonical gadget family (documented extensively in PortSwigger and Google research on AngularJS and other client-side templating). Gadget claims fail without a demonstrated data flow from injection point to gadget.

### Framework-specific sinks — deep treatment

| Framework | Safe default | Escape hatches and sinks to hunt | Distinctive failure modes |
|---|---|---|---|
| React | JSX interpolations are escaped as text | dangerouslySetInnerHTML; href/src/action props bound to user URLs (React warns on javascript: URLs since 16.9 but does not block them); direct DOM access through refs; third-party components that render raw HTML | URL-scheme XSS on click is the most-missed React class because teams audit only HTML rendering; SSR (Next.js) moves the same hatch server-side, where the payload ships in initial HTML |
| React Server Components / Next.js | Server rendering escapes by default | dangerouslySetInnerHTML in server components; serialized props that client components later place into sinks; redirect and rewrite configuration fed by user data | The source can be server-fetched data while the sink is client-side; trace across the boundary |
| Angular (2+) | Contextual sanitization by security context (HTML, style, URL, resource URL) | DomSanitizer.bypassSecurityTrustHtml / Style / Script / Url / ResourceUrl; binding trusted values into templates; template type-checking gaps in dynamic components | A bypass call is an explicit trust assertion: the finding is any user data reaching one. Angular's sanitizer is strong, so findings cluster almost entirely on bypass calls and on non-Angular code in the same page |
| AngularJS (1.x, end-of-life) | Interpolation with a sandbox in early versions | Template injection into expressions; documented sandbox escapes across 1.x versions (PortSwigger's AngularJS sandbox escape research series); $sce.trustAs* calls; orderBy and filter expressions built from user data | Flag as legacy: AngularJS reached end of long-term support in 2021. Where it persists, template injection is usually code execution because the sandbox escapes are public and version-indexed — record the exact version |
| Vue 2 / Vue 3 | Mustache interpolation is escaped | v-html; dynamic component and template compilation from strings (runtime compiler builds); v-bind URL bindings; render functions that build HTML strings | Compiling user text as a template is worse than v-html: expressions evaluate, not just markup. Check whether the runtime-compiler build is shipped |
| Svelte | Interpolations escaped | {@html} tag; direct DOM manipulation in actions and lifecycle code | Compile-time framework: shipped bundles hide sinks in generated code; source maps decide reviewability |
| Ember | Interpolations escaped | triple-stache unescaped interpolation; htmlSafe strings | Smaller estate; the pattern is identical: find the trust assertion |
| jQuery (legacy but pervasive) | None — jQuery is a sink library, not an escaping framework | $() and parseHTML execute script elements in fragments; .html() family; htmlPrefilter historical rewriting quirks (CVE-2020-11022 and CVE-2020-11023 were jQuery XSS issues in htmlPrefilter handling, fixed in jQuery 3.5.0) | Version matters: pre-3.5.0 jQuery in scope is a finding input; record the version from the shipped bundle |
| Lit / web components | Template literals escaped by default in lit-html | unsafeHTML directive; innerHTML in shadow roots; attribute-to-property flows | Shadow DOM is not a security boundary for XSS; content inside a shadow root executes with page privileges |
| Server templates: Jinja2/Django (autoescape), Twig, ERB, Razor, Thymeleaf, Handlebars/Mustache, EJS, Pug | Autoescaping on by default in the mainstream engines | Raw filters and triple-brace forms (Handlebars/Mustache triple-stache, Jinja2 safe filter, EJS unescaped output tag, Pug unescaped interpolation); autoescape disabled per-template; values placed into script blocks where HTML escaping is the wrong encoding | The recurring real-world flaw is correct HTML escaping applied inside a script or URL context — encoding present, context wrong (CWE-116) |

### Filter and WAF evasion classes (assessment, not payload catalogue)

| Class | What it tests | Honest reporting rule |
|---|---|---|
| Character-set and encoding layers (double encoding, overlong forms in legacy stacks, charset confusion where a page lacks a declared charset — the historical UTF-7 class is outdated and must be flagged as such) | Whether decode order differs between filter and browser | Name the two layers and the decode order; a variant that only works because the tester misread the charset is not a bypass |
| Parser-state confusion (foreign content, raw-text elements, comment and CDATA boundaries) | Whether the filter's parser model matches the browser's | This is the sanitizer-bypass class proper; show both parse trees or both DOM states |
| Event-handler and element diversity | Whether a blocklist enumerates tags/handlers or the control is contextual encoding | A blocklist miss proves blocklist design, once; do not enumerate dozens of variants against a live target |
| Whitespace, case, and control-character tolerance in markup | Whether matching is literal-string based | One representative variant per class is sufficient evidence |
| Split and reassembled markup across fields or requests | Whether validation sees fragments that the renderer joins | Requires proof of the joined render; fragments alone are not a finding |
| Content-Type and sniffing confusion (uploaded content served with a sniffable type, missing X-Content-Type-Options: nosniff) | Whether the browser reclassifies content as HTML | The flaw is the serving configuration; name it as such |
| Length and truncation differentials | Whether a filter inspects a truncated copy while the renderer uses the full value (or the reverse) | Demonstrate both lengths and the cut point |

### Detection engineering for XSS

| Detection surface | Signal | Reliability note |
|---|---|---|
| CSP violation reports (report-uri / report-to with Reporting API) | Blocked inline execution and blocked loads from real pages | The highest-signal production detection for stored/reflected attempts; absence of reports proves nothing about DOM flows that never violate policy |
| Trusted Types violation reports | Sink assignments rejected in report-only mode | Direct visibility into DOM sink misuse during rollout |
| WAF request inspection | Payload-shaped requests | Blind to fragment-delivered DOM XSS and to stored payloads entering through non-HTTP channels (imports, APIs) |
| Server and framework logging of rendered markers | Canary tokens planted in test content appearing in staff tools | Canary/canary-token technique detects blind XSS rendering environments |
| Client-side instrumentation (sanitizer telemetry, sink wrappers in development builds) | Which sinks receive untrusted-shaped data | Engineering telemetry, not a production control; useful in pre-production review |
| Static analysis (SAST rules for sink APIs and bypass calls) | Escape hatches in code review | High precision for framework bypass APIs; low coverage for data-flow safety — a flagged hatch with a sanitizer may be safe |
| Dynamic scanning (DAST, headless crawlers) | Reflected and some stored execution | Systematically misses authenticated staff views, multi-step stored flows, and clobbering/mutation classes; scanner output is leads, per this skill's standard |

### Chaining — deep treatment

| Chain | Documented basis | Preconditions | Proof boundary in an engagement |
|---|---|---|---|
| XSS to account takeover via same-origin API calls | Session riding: script in the origin can call authenticated APIs and read responses (no HttpOnly barrier applies to API responses the page itself can read) | Victim authenticated; API reachable from page context; CSRF tokens readable from the page are not a barrier to same-origin script | Marker only; describe the API reach as inferred unless the engagement explicitly authorizes a read-only test call with a test account |
| XSS to password-change / email-change actions | Same-origin script can satisfy CSRF defences by reading tokens from the DOM | The sensitive action must be performable from page context | Never perform on any account; state as inferred with the token-readability evidence |
| XSS to stored worm propagation | The Samy worm (MySpace, 2005) is the canonical public post-mortem: a stored payload that re-stored itself via the victim's own profile actions, reaching over a million profiles in under a day | A write action reachable from the rendering page that stores the same value class | Never demonstrate propagation; cite the pattern as inferred impact with the historical precedent named |
| XSS in Electron to remote code execution | When nodeIntegration is enabled or IPC bridges are exposed, renderer script reaches Node APIs (child_process) or privileged IPC; CVE-2020-15174 is a documented Electron XSS-to-RCE case in the Notable application, and Discord's CVE-2020-15174-adjacent IPC research is publicly documented by the researchers involved | Desktop application in scope; nodeIntegration or contextIsolation misconfiguration verified | Desktop scope only; proof is a harmless process launch (calculator-class) on the tester's own machine |
| XSS to service-worker persistence | Script that can register or influence a service worker gains a persistent foothold serving attacker content for the origin | Registration reachable from the compromised context; scope allows persistence testing | Register only a marker worker on test infrastructure; persistence claims need the registration evidence |
| XSS plus dangling markup / clobbering as second stages | First-stage HTML injection supplies the clobber or the capture that a second stage consumes | Both stages demonstrated in the lab | Report stages separately with the dependency stated |
| XSS to internal network requests from the victim browser | Victim browser can reach intranet applications the attacker cannot; script issues requests from that position | Victim on a network with internal applications; results generally not readable cross-origin, so effects are request-only unless the internal app is same-origin or CORS-permissive | Request-only effects described precisely; do not claim internal data read without a read channel |

### Adversary grounding

How real actors have used this technique class, from public sources only:

| Actor / campaign | Documented XSS use | Anchor |
|---|---|---|
| Samy Kamkar — MySpace Samy worm (2005) | Self-propagating stored XSS that added the author as a friend and re-stored itself in each victim's profile; over one million profiles affected in roughly 20 hours; the case remains the canonical proof that stored XSS in a social context is worm-capable | Public post-mortem by the author; extensively cited in OWASP materials |
| Magecart skimming groups (multiple, 2018 onward) | Web-skimmer injection into e-commerce pages — frequently via vulnerable or compromised third-party scripts and stored/reflected XSS in storefront components — to skim payment data in the victim's browser | MITRE ATT&CK Software S1159 (Magecart) and Group G0139 (Magecart Group 7 is tracked within the Magecart cluster in public TI); vendor reporting by RiskIQ/Yandex and Group-IB on skimmer injection chains |
| FIN6 (G0113) and FIN7 (G0046) adjacent e-commerce skimming reporting | Public vendor reporting has linked FIN6 to Magecart-style skimming operations against online merchants, where in-browser script injection is the collection mechanism | MITRE ATT&CK Groups G0113 (FIN6), G0046 (FIN7); vendor TI reporting — note the attribution of specific skimmer incidents varies between vendors and is stated here as reporting, not consensus |
| APT28 / Forest Blizzard (G0007) — credential-phishing infrastructure | Public reporting (including the 2023-2024 router and credential-harvesting campaigns) documents XSS-adjacent browser exploitation and malicious script delivery against webmail; the group's webmail targeting (Roundcube and Zimbra XSS CVEs, for example CVE-2023-43770 in Roundcube and the Zimbra CVE-2022-27926 chain reported by Volexity) used stored/reflected XSS in webmail to steal session content and credentials at scale | MITRE ATT&CK G0007; Volexity and ESET public reporting on Zimbra and Roundcube exploitation (Operation MailMess / Winter Vivern-adjacent reporting); CISA advisories |
| Winter Vivern (TA473-adjacent reporting) | ESET documented exploitation of a stored XSS in Roundcube webmail (CVE-2023-5631) against European government and think-tank mail servers in 2023, executing JavaScript in administrators' and users' browsers to exfiltrate email | ESET public research (2023); CVE-2023-5631 |
| Lazarus Group (G0032) — watering-hole and web exploitation | Public reporting documents the group compromising legitimate websites and injecting malicious script to profile and exploit visitors, the delivery pattern that reflected/stored injection into trusted sites enables | MITRE ATT&CK G0032; vendor reporting on watering-hole campaigns |
| Generic initial-access pattern in ATT&CK | XSS exploitation maps to T1190 (Exploit Public-Facing Application) for server-delivered cases and T1204.001/T1203 patterns for client execution; session theft outcomes map to T1185 (Browser Session Hijacking) and T1550.001-adjacent token reuse in CTID KEV-to-ATT&CK mappings for XSS CVEs | MITRE ATT&CK T1190, T1185; MITRE CTID KEV mappings for XSS capabilities |

Grounding rules:
- The dominant real-world pattern is not the alert box: it is session and data theft in high-value webmail and admin contexts, payment skimming in commerce contexts, and worm-scale propagation in social contexts. Severity reasoning in findings should follow the victim context, as this skill already requires.
- Vendor attribution for skimming clusters is contested between research teams; where this file names a group, it names the public reporting, not a settled fact.
- Lab-only classes in this file (several CSP edge cases, historical charset tricks) have no comparable in-the-wild record and are labelled as such where they appear.


### Sanitizer library profiles (review targets)

DOMPurify (cure53):
- Parser-based, browser-native parsing model; the reference client-side sanitizer.
- Review points:
  - Version in use; mXSS fixes land in specific releases, so an old pinned version is a finding input.
  - Configuration: allowed tags and attributes widened by the application.
  - Whether the application post-processes sanitized output (string concatenation after sanitize reopens every context).
  - Whether output is assigned through innerHTML in a foreign-content context the configuration did not anticipate.
  - id and name handling for clobbering exposure.
  - Whether DOMPurify runs in the browser or in a server-side DOM emulation (jsdom-class); emulation parsing can diverge from real browsers.

sanitize-html (Node):
- Parser-based on htmlparser2; widely used server-side.
- Review points:
  - allowedTags and allowedAttributes extensions.
  - allowedSchemes configuration for URL attributes.
  - Whether exclusive or non-text tag handling matches the application's content model.
  - Server-side parse versus browser re-parse divergence (the mXSS precondition).

OWASP Java HTML Sanitizer:
- Policy-file based.
- Review points:
  - Which policy is composed; permissive example policies copied into production are a recurring real-world pattern.
  - Entity handling configuration (a documented entity-overflow class affected this library family in PortSwigger's 2026 sanitizer research).

AntiSamy (Java/.NET):
- Policy-driven.
- Review points:
  - Serialization choices for raw-text elements (the documented dangling-textarea serialization issue turned an empty element into a context escape in sanitizer output).
  - Policy permissiveness for style and URL attributes.

Symfony HTML Sanitizer, Loofah (Ruby), HtmlSanitizer (.NET):
- All were targets in PortSwigger's 2026 multi-sanitizer research.
- Documented classes from that research to test against any sanitizer in scope:
  - DOM clobbering through allowed name attributes on img and form elements.
  - HTML entity numeric overflow producing unexpected characters after sanitization.
  - Comment and raw-text escapes.
  - Label/for attribute interactions.
  - Paste-based exfiltration shapes.
  - A mutation XSS using a then-new HTML feature — the lesson is that sanitizer review is continuous, not a one-time approval.

Bleach (Python):
- Mozilla's Bleach was deprecated and archived; its presence in a current stack is a maintenance finding input.
- Successor guidance in the Python ecosystem points to maintained alternatives; record the library state honestly.

General sanitizer rules:
- A sanitizer is a control with a version, a configuration, and a parse model.
- All three belong in the finding evidence.
- "We use DOMPurify" without version and configuration is not a defence claim.
- Retest after every sanitizer upgrade and after every configuration widening.

### Delivery and carrier matrix (how payloads reach victims)

| Carrier | Delivery mechanics | Interaction needed | Notes |
|---|---|---|---|
| Crafted link (reflected, DOM) | Victim opens the URL | One click | Link shorteners and open redirectors can launder the URL's appearance; record the real delivery chain |
| Stored content view | Victim browses to the content | None beyond normal use | Highest reliability; victim model drives severity |
| Stored content in notifications and email digests | Victim opens a notification that renders the value | View | Notification renderers are separate sinks with separate encoding |
| Search engine indexing of reflected pages | Rare and unreliable | Victim finds the indexed page | Do not base severity on speculative indexing |
| Malicious advertisement or third-party widget content | Content syndication carries the payload into many origins | View | Supply-chain delivery; the origin's third-party inventory is the precondition |
| Imported documents (CSV, ICS, SVG, Markdown files) | Victim or staff import a file whose fields render unsafely | Import plus view | Import paths skip form validation by design in many products |
| QR codes and deep links into mobile web views | Scan opens a URL in an app web view | Scan | Web-view bridges decide whether impact exceeds the browser case; verify the bridge |
| Calendar invites, contact cards, and filenames synced across devices | Values entered on one device render on another | Sync plus view | Cross-device stored delivery; cleanup must cover synced copies |
| Error and log pipelines | Attacker-influenced strings are logged, then rendered in observability UIs | Staff view | Reflected data becomes stored data at the log boundary |

### Header, cookie, and metadata inputs as sources

| Input | How it becomes a source | Rendering view to check |
|---|---|---|
| Referer header | Analytics and "back to results" features render it | Admin analytics, moderation tools |
| User-Agent header | Device and browser fields rendered in session and log views | Account session lists, admin panels |
| X-Forwarded-For and forwarded headers | IP fields rendered in audit views | Audit logs, abuse dashboards |
| Filename in Content-Disposition and multipart uploads | Rendered in media libraries and download pages | Media and document management views |
| EXIF and document metadata (title, author, comment fields) | Rendered in preview and property panes | DAM systems, document portals |
| SVG metadata and title elements inside uploaded files | Rendered when the file is inlined or previewed | Preview renderers |
| Cookie values settable from sibling subdomains | Read by script or rendered in personalization | Any page echoing preference cookies |
| Accept-Language and locale values | Reflected in language banners and error pages | Error pages, locale switchers |

### Context decision procedure (per sink, in order)

1. Is the value server-rendered, client-rendered, or both?
   - Both means two contexts and potentially two findings.
2. What is the exact parser state at insertion?
   - Element body.
   - Attribute (record quoting and attribute name).
   - Script (record string, template literal, or raw code position).
   - Style.
   - URL (record the attribute and whether navigation is required).
   - Comment or raw-text element.
   - Foreign content (record the namespace and integration point).
3. Which characters survive, per character class?
   - Angle brackets.
   - The active quote character.
   - Backtick.
   - Slash.
   - Ampersand and entity introducers.
   - Whitespace and control characters.
   - Comment and CDATA closers relevant to the state.
4. Is there a second parse?
   - Sanitizer then browser.
   - innerHTML serialization round-trip.
   - Template inert tree then activation.
   - Server render then client hydration that re-writes the node.
5. What executes with zero interaction, and what needs a click, hover, focus, or scroll?
   - Record the interaction precisely; it is a severity input.
6. What does the delivered CSP do to this exact execution?
   - Tested, not inferred.
7. Who is the victim and what can this origin do with their session?
   - Role, authentication state, API reach.

### Browser and parser notes that change test outcomes

- Scripts inserted through innerHTML do not execute, but event handlers, animation elements, and other active content in the same fragment do.
  - A proof that relies on an inserted script element failing is a methodology error, not a negative result.
- jQuery's HTML insertion executes script elements in fragments (through its global evaluation path).
  - The same payload is therefore live through jQuery sinks and inert through raw innerHTML; name the library in the evidence.
- Form and table content is foster-parented by the HTML parser: misplaced elements are relocated before or after the table or form.
  - Sanitized fragments inspected out of context can mutate on insertion into a table or form context.
- Template element contents live in a separate inert document fragment.
  - Inspection sees inert markup; cloning or importing the content activates it.
- The noscript element parses differently with scripting enabled versus disabled.
  - Server-side or tool-side inspection with scripting off can certify markup the live browser parses actively.
- Foreign-content integration points (annotation-xml, foreignObject, and HTML integration points in SVG) switch the parser between namespaces.
  - Every namespace switch is a place where a sanitizer's model and the browser's model can disagree.
- Serialization normalizes markup: attribute quoting, entity choices, and tag casing in outerHTML output are the browser's, not the author's.
  - Round-trip flows (load, sanitize, save, reload) must be tested across the full round trip, not at one stage.

### Second-order and cross-context flows

| Flow | First stage | Second stage | Why it is missed |
|---|---|---|---|
| API stores JSON, SPA renders it | Safe JSON transport | Client sink renders a field as HTML | Server-side testing sees only clean JSON |
| Value stored encoded, decoded at render | Correct-looking storage | A decode step before an HTML sink undoes the encoding | Each stage looks correct in isolation |
| Markdown stored, rendered by two renderers | Editor preview is safe | Email or export renderer allows raw HTML | Renderer inventory is incomplete |
| Support macros and templates insert customer data | Agent applies a macro | Customer-controlled fields land inside the macro's HTML | The template is trusted; the data is not |
| Hydration mismatch in SSR frameworks | Server renders escaped HTML | Client hydration re-renders from state with a raw sink | Two renderers, one value, different discipline |
| Translation and localization pipelines | Strings pass through translation memory | Translated strings are treated as trusted templates | User data that entered translation memory returns as "system" text |

### Severity calibration notes

- Stored XSS reaching unauthenticated public readers and staff tooling is not one severity; write two findings or one finding with per-victim severities stated.
- Interaction requirements matter: a payload needing a victim to hover a specific element is materially weaker than a zero-interaction render.
- A payload that executes only in the attacker's own session is self-XSS (informational by default) unless a delivery chain (postMessage, clobbering of a shared view, social delivery the engagement recognizes) changes the victim.
- CSP that demonstrably blocks execution lowers practical impact; it does not erase the encoding flaw, and the report should keep both statements.
- HttpOnly does not prevent session riding; do not let a report claim "session cannot be abused because HttpOnly" — the correct statement is that direct cookie exfiltration is blocked while in-page actions remain possible.
- SameSite=Lax by default in modern browsers limits some cross-site delivery of authenticated reflected XSS (top-level GET navigations still carry Lax cookies — reflected GET XSS remains deliverable; state the nuance rather than claiming SameSite closes reflected XSS).


### Per-phase tester checklists (field expansion)

Phase 1 expansion — inventory completeness checks:
- [ ] Every form field, including hidden and disabled ones, has a marker assigned.
- [ ] Every API field that appears in any UI is mapped, including fields the UI the tester used does not display.
- [ ] Filename, file-content, and file-metadata inputs are inventoried separately.
- [ ] Client-side-only inputs (fragment, storage keys, message channels) are inventoried from code, not from traffic.
- [ ] Import, sync, and integration inputs (feeds, webhooks that store content, SSO profile claims) are inventoried.
- [ ] The victim-role list includes staff, moderators, support, and automated renderers (email, PDF, push).

Phase 2 expansion — reflection hunting checks:
- [ ] Raw response, rendered DOM, and exported artifacts were all searched for each marker.
- [ ] Alternate encodings of the marker (entity-encoded, URL-encoded, Unicode-escaped) were searched, not only the literal string.
- [ ] Views checked include list, detail, search, print, email, export, notification, and admin variants where they exist.
- [ ] Mobile and embedded web-view renderings were checked where the product ships them.

Phase 3 expansion — context checks:
- [ ] The parser state is recorded in the notes in one sentence a second tester could verify.
- [ ] Character survival was tested per class, not with a single combined probe.
- [ ] Second-parse behaviour was explicitly considered and either tested or ruled out with a reason.
- [ ] The CSP of the exact rendering response was saved to the evidence pack.

Phase 4 expansion — proof checks:
- [ ] The proof is the smallest payload for the context.
- [ ] The proof was reproduced twice in the victim-side test session.
- [ ] The negative control differs from the proof only in the breakout characters.
- [ ] Browser name and version are recorded.
- [ ] No proof beacon carried anything except the unique test token.

Phase 6 expansion — sibling checks:
- [ ] Every template or component rendering the same field was enumerated from code or from the UI, not guessed.
- [ ] Sibling inputs sharing the component were tested with the same context procedure.
- [ ] Sanitizer version and configuration were recorded where a sanitizer is in the path.
- [ ] WAF behaviour was characterized separately from application encoding.

### Payload-class taxonomy (classes, not a payload list)

This taxonomy names real, documented classes so findings can be written precisely. It deliberately does not print a payload catalogue; testers construct the minimal member of a class for the confirmed context.

| Class | Defining property | Contexts where it applies |
|---|---|---|
| Tag-injection class | New element creation with an auto-firing behaviour | HTML body, foreign content |
| Event-handler class | Handler attribute on an allowed or injected element | Body, attribute breakouts, SVG |
| Attribute-breakout class | Quote or space termination, then attribute addition | Quoted and unquoted attributes |
| Script-string breakout class | String closure, then code, or script-element closure from inside a string | Script blocks, JSON-in-script |
| Template-expression class | Expression evaluation by a client-side template engine or gadget | AngularJS/Angular/Vue template contexts, script gadgets |
| URL-scheme class | Script-bearing scheme in a navigable attribute | href, src, action, formaction |
| Style-breakout class | Element closure from a style context, then markup | Style elements and attributes (modern browsers restrict style-only execution; the breakout is the class) |
| Comment-escape class | Comment termination, then markup | HTML comments, conditional legacy constructs |
| Raw-text escape class | Closing the raw-text element, then markup | title, textarea, and similar elements |
| Foreign-content class | Active content valid in SVG/MathML but foreign to an HTML-only filter model | Sanitized rich content, inline SVG/MathML |
| Mutation class | Markup that is inert as inspected and active after browser re-parse | Sanitizer outputs, round-trip flows |
| Clobbering class | No active markup at all; id/name shapes steer later script logic into a sink | Pages with global-fallback reads and HTML sinks |
| Polyglot class | One string crafted to execute in several contexts at once | Useful for blind and unknown-context stored testing; a polyglot firing proves at least one context — the tester must still identify which one before reporting |
| Charset and encoding class | Execution depends on a decode or charset layer between filter and browser | Legacy and multi-layer stacks; several historical members are outdated and flagged as such in this file |

### Retest matrix (fix validation)

| Original class | Retest must include | Pass condition |
|---|---|---|
| Reflected, body context | Original proof, quote/bracket variants, sibling parameters on the same template | No execution in any variant; encoding visible in raw response |
| Stored, any context | Original proof in every rendering view, including email/export/admin | No execution in any view; stored value renders as text everywhere |
| DOM-based | Original source-to-sink flow from a clean load; sibling sources reaching the same sink | Sink receives text treatment or the sink is removed; Trusted Types violations appear if enforcement is on |
| Mutation | Both markup states re-captured on current browser versions; sanitizer upgraded version recorded | Sanitized output and live DOM agree; no active mutation |
| Clobbering | Original element shapes; sanitizer id/name policy checked | Clobbered reads no longer influence the sink; globals are module-scoped or namespaced |
| CSP-dependent impact claim | Original proof under the newly delivered policy | Policy recorded per response; execution blocked for the stated reason, not by accident of caching |

### Report language — precise phrasing patterns

- Write "executes JavaScript in the origin of the application, in the session of any user who views the ticket queue" — victim, origin, and trigger in one sentence.
- Avoid "could allow an attacker to steal cookies" as a default sentence.
  - State what was proven, then name the specific in-page capabilities that follow, then label the rest as inferred.
- Name the context in the title: class, context, location, victim.
  - Weak: "XSS in comments".
  - Precise: "Stored XSS (HTML body context) in comment rendering, executing for support agents in the moderation queue".
- Record the sanitizer or framework as part of root cause when it is in the path: "DOMPurify 2.x with application-added allowed attributes" is actionable; "insufficient filtering" is not.
- Where a bypass was needed, name the control bypassed and the class of bypass, and keep the encoding flaw as the finding's root cause.

### Historical notes and outdated techniques (flagged)

| Technique | Status | Note |
|---|---|---|
| UTF-7 charset XSS | Outdated | Depended on browsers auto-detecting UTF-7; modern browsers removed UTF-7 decoding. Do not test for it on current estates except as a historical note |
| CSS expression() execution | Outdated | Internet Explorer legacy only |
| VBScript URL and event contexts | Outdated | Internet Explorer legacy only |
| Flash-based XSS and object-src plugin paths | Outdated for modern estates | Flash reached end of life in 2020; object-src remains a hardening directive |
| AngularJS sandbox escapes | Legacy, still live where AngularJS persists | AngularJS long-term support ended in 2021; version-indexed public escapes exist, so persisting estates are genuinely exposed — classify as legacy-live, not outdated |
| mXSS via attribute backtick mutation in old IE parsing modes | Outdated | Modern relevance of mXSS is namespace and round-trip classes, which are live |
| Shared-cache XS-Leaks probing | Largely outdated | HTTP cache partitioning by top-level site in current browsers closed the classic form |


### Code-review grep patterns for client-side review

Use these as review leads; every hit needs a data-flow verdict before it is a finding.

HTML-parsing sinks:
- innerHTML
- outerHTML
- insertAdjacentHTML
- document.write
- document.writeln
- DOMParser
- createContextualFragment
- srcdoc

Code-evaluation sinks:
- eval(
- new Function
- setTimeout( with a string first argument
- setInterval( with a string first argument
- script element text assignment

URL sinks:
- location assignment from variables
- location.href assignment from variables
- anchor href assignment from variables
- form action assignment from variables
- window.open with variable URLs

Framework trust assertions:
- dangerouslySetInnerHTML (React)
- bypassSecurityTrust (Angular, all five variants)
- v-html (Vue)
- {@html (Svelte)
- triple-stache unescaped interpolation (Handlebars, Mustache, Ember)
- safe filter / mark_safe equivalents (Jinja2, Django)
- unescaped output tags (EJS, Pug, ERB)

Sources to pair with the sinks above:
- location.search
- location.hash
- location.pathname
- document.referrer
- window.name
- event.data in message handlers
- localStorage.getItem
- sessionStorage.getItem
- IndexedDB reads
- URLSearchParams reads
- route parameter reads in the framework router

Review procedure:
1. List every sink hit.
2. For each hit, walk the assigned value backwards to its origin.
3. Mark the flow: trusted constant, sanitized value, framework-escaped value, or untrusted source.
4. Only the last category, plus sanitized values whose sanitizer is misconfigured for the context, proceed to dynamic proof.
5. Record safe flows too; a review that only lists dangers cannot be retested.

### CSP evaluation procedure (stepwise)

1. Fetch the vulnerable page's response and save the exact policy header.
2. Note whether the header is Content-Security-Policy or the report-only variant.
3. List every directive present.
4. List the directives absent that matter here:
   - script-src (or its fallback through default-src).
   - script-src-elem and script-src-attr coverage.
   - object-src.
   - base-uri.
   - form-action.
5. Classify the script strategy:
   - Host allowlist.
   - Nonce-based.
   - Hash-based.
   - strict-dynamic present or absent.
   - unsafe-inline present or absent.
   - unsafe-eval present or absent.
6. If nonces are used, fetch twice in separate sessions and compare values.
7. If hashes are used, identify the hashed blocks and read what data they consume.
8. Inventory every host the policy trusts for scripts.
9. For each trusted host, check for:
   - JSONP or callback endpoints.
   - User-content hosting.
   - Open redirects usable for script loading (verify current-browser applicability).
   - Gadget libraries (client-side template engines and similar).
10. Inventory first-party scripts for gadgets:
    - Scripts reading location, storage, or message data into sinks.
    - Template compilation of page-influenced strings.
11. Run the original XSS proof under the policy and record the browser's violation report verbatim.
12. Attempt only the bypass classes whose preconditions were actually observed.
13. Write the assessment as two separate statements:
    - The encoding flaw and its proof.
    - The policy's measured effect on that proof.
14. Never merge the two statements into "not exploitable because CSP" or "critical despite CSP" without the measurements behind them.

### DOM XSS taint-tracking methodology (manual)

1. Choose one source.
2. Open the page with the source set to a unique marker in a clean profile.
3. In developer tools, set breakpoints or logpoints on the sink functions of interest where the tooling allows.
4. Alternatively, use runtime instrumentation in the tester's own browser copy of the page scripts to log stack traces when the marker reaches a sink.
   - Instrumentation happens only in the tester's browser; the target is never modified.
5. Record the full call path from source to sink, including framework internals.
6. Repeat for each source; the same sink usually has several sources with different victim models.
7. Classify each confirmed flow by delivery:
   - Link-deliverable.
   - Requires a prior write (storage flows).
   - Requires a framing or opener relationship (message flows).
8. Prove execution once per distinct sink-and-delivery combination, not once per source.

### Incident-response and remediation verification notes

For defenders consuming a finding from this skill:
- A stored XSS incident is a content incident, not only a code incident.
  - Malicious stored values must be found and removed from the data store, not merely encoded at render, because sibling renderers may still be unsafe.
- Session response after a confirmed stored XSS in an authenticated application:
  - Consider forced session rotation for affected roles, proportionate to what the payload class could reach.
  - Review CSP and application logs for the payload's render footprint where logging exists.
- Fix verification must include:
  - The original payload.
  - The encoding and parser variants in the retest matrix.
  - Every sibling view enumerated in the finding.
  - A fresh stored value created after the fix, not only the pre-fix value re-rendered.
- Regression tests belong in the rendering layer:
  - One test per context per template, replaying the reported payload class.
  - Sanitizer configuration changes should fail tests loudly, not silently widen the allowed set.

### Glossary (working definitions used in this file)

- Context: the parser state at the exact point where data is inserted.
- Sink: a function or location that parses, evaluates, or navigates to a value.
- Source: a value an attacker can influence.
- Gadget: existing trusted code that attacker-controlled data can steer into evaluation.
- Clobbering: overwriting script-visible properties with HTML-created named properties.
- Mutation: a change in markup structure caused by the browser's own parsing or serialization, between inspection and execution.
- Dangling markup: an unterminated construct that captures following page content into an attacker-visible request.
- Blind XSS: stored XSS whose rendering view is not visible to the tester and is confirmed out of band.
- XS-Leak: a cross-site side channel that infers state without executing in, or reading, the target origin.
- Self-XSS: execution only in the attacker's own session, with no victim delivery path.
- Proof level: the minimum harmless, unique, reproducible execution marker this skill accepts as a finding.


### Finding write-up skeleton (field template)

Title:
- Class, context, location, victim — one line.

Summary:
- One sentence naming the source, the sink, and the execution result.
- One sentence naming the victim and the interaction required.

Evidence checklist for this finding:
- [ ] Placing request or storage action, verbatim.
- [ ] Raw response at the sink, where a server response exists.
- [ ] Rendered DOM capture from the victim-side test session.
- [ ] Payload recorded verbatim with its context annotated.
- [ ] Negative control result.
- [ ] Delivered CSP header for the rendering response.
- [ ] Browser name and version.
- [ ] Sanitizer name, version, and configuration, where applicable.
- [ ] Both markup states, for mutation findings.
- [ ] Payload register entry and cleanup status.

Root cause statement:
- Name the missing or wrong-context encoding, the unsafe sink, or the sanitizer gap.
- Name the component or template that owns the pattern.
- State how many sibling components share the pattern, from enumeration, not estimation.

Impact statement:
- Proven: the execution itself, its trigger, and its victim.
- Inferred: the in-origin capabilities that follow, each labelled inferred.
- Modifiers: delivered CSP effect, HttpOnly effect stated correctly, SameSite effect stated with the top-level-navigation nuance.

Remediation statement:
- The contextual encoding or sink change required.
- The sanitizer or framework change required, where applicable.
- The regression test that will hold the fix.
- The data cleanup required for already-stored values, where applicable.

Retest statement:
- Date and tester.
- Original proof replayed: result.
- Variants replayed: result.
- Sibling views replayed: result.
- Cleanup re-verified: result.

### Environment and lab safety notes for XSS testing

- Use a dedicated test browser profile for victim-side proofs.
  - Extensions and cached content have produced both false positives and false negatives.
- Disable password managers and autofill in test profiles.
  - Autofill can inject values into fields and imitate application behaviour.
- Keep attacker and victim sessions in separate profiles or containers, never in two tabs of one profile.
  - Shared storage silently converts stored-XSS proofs into self-XSS artefacts.
- Callbacks for blind testing go only to tester-controlled infrastructure named in the scope record.
  - The beacon carries the unique token and nothing else.
- Screenshots for evidence are taken in the victim-side test session with unrelated content cropped or redacted.
- Stored payloads are registered before the browser session that created them is closed.
  - Losing a session must never mean losing track of a live payload.

### What counts as a new finding versus a variant

- A new sink is a new finding.
- A new victim role rendering the same sink unsafely extends the existing finding's blast radius and is recorded inside it.
- A new context for the same input (the value lands in a body context on one page and a script context on another) is a separate finding, because remediation differs.
- A bypass variant of a proven payload is evidence inside the existing finding, not a new finding.
- A sanitizer bypass and the sink it feeds are one finding with two root-cause elements, unless the sanitizer is shared across products in scope, in which case the sanitizer gap is also written as its own finding with its consumers listed.
- Self-XSS with a newly discovered delivery chain is reclassified as a full finding for the chain, with the original self-XSS recorded as its first stage.


## Tooling

> [!TIP]
> Use tooling to find reflections and to control the browser precisely; execution claims must be observed in a real browser, not inferred from tool output.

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

Every named technique in this file is real and sourceable; nothing is invented for length.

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

## Sources & references

Authoritative references the expanded content is anchored to:

- OWASP Web Security Testing Guide (WSTG): WSTG-INPV-01 (reflected XSS), WSTG-INPV-02 (stored XSS), WSTG-CLNT-01 (DOM-based XSS).
- OWASP Cheat Sheet Series: XSS Prevention Cheat Sheet; DOM based XSS Prevention Cheat Sheet; HTML5 Security Cheat Sheet (postMessage and WebSocket guidance).
- CWE-79 (Improper Neutralization of Input During Web Page Generation), CWE-80, CWE-83, CWE-116 (Improper Encoding or Escaping of Output).
- PortSwigger Web Security Academy: Cross-site scripting; DOM-based vulnerabilities; DOM clobbering (including the clobbering-to-XSS and clobbering-attributes labs); CSP sections.
- PortSwigger Research: Gareth Heyes, "HyperText Mischief Language" (HTML sanitizer attacks, 2026); AngularJS sandbox escape research series; dangling markup research.
- xsleaks.dev (XS-Leaks Wiki) and MDN Web Docs, Cross-site leaks — oracle classes, cache partitioning state, and defence coverage.
- W3C Trusted Types specification; MDN Trusted Types documentation.
- Google CSP Evaluator and associated research on nonce, strict-dynamic, and allowlist bypass classes (Weichselbaum et al.).
- MITRE ATT&CK: T1190 (Exploit Public-Facing Application), T1185 (Browser Session Hijacking); Groups G0007 (APT28), G0032 (Lazarus Group), G0046 (FIN7), G0113 (FIN6); Software S1159 (Magecart); MITRE CTID KEV-to-ATT&CK mappings for XSS CVEs.
- Public post-mortems and vendor research: Samy Kamkar's MySpace worm write-up (2005); ESET on Winter Vivern exploitation of CVE-2023-5631 (Roundcube stored XSS, 2023); Volexity/ESET reporting on Zimbra and Roundcube XSS exploitation; RiskIQ and Group-IB Magecart skimming reporting.
- CVE records: CVE-2020-11022 and CVE-2020-11023 (jQuery htmlPrefilter XSS, fixed in 3.5.0); CVE-2020-15174 (Electron/Notable XSS-to-RCE class); CVE-2022-27926 (Zimbra); CVE-2023-43770 (Roundcube); CVE-2023-5631 (Roundcube).
- DOMPurify and framework documentation: React, Angular (DomSanitizer security contexts), Vue, and Svelte documentation on raw-HTML escape hatches.

- Verified entry points: OWASP Cross Site Scripting Prevention Cheat Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html ·
  OWASP DOM based XSS Prevention Cheat Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html · OWASP
  HTML5 Security Cheat Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/HTML5_Security_Cheat_Sheet.html · CWE-79: Improper
  Neutralization of Input During Web Page Generation https://cwe.mitre.org/data/definitions/79.html
  · PortSwigger Web Security Academy, Cross-site scripting
  https://portswigger.net/web-security/cross-site-scripting · MDN, Content Security Policy (CSP)
  https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP · MDN, Content-Security-Policy:
  require-trusted-types-for directive
  https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/require-trusted-types-for
  · W3C, Trusted Types https://www.w3.org/TR/trusted-types/ · DOMPurify (cure53)
  https://github.com/cure53/DOMPurify · MITRE ATT&CK T1185, Browser Session Hijacking
  https://attack.mitre.org/techniques/T1185/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-xss - context-aware payload factory and prober.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_xss.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py xss --help
```

Sinopsis: `usage: offensive_xss [-h] [--url URL] [--dom] [--encode] [--seed SEED] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py xss --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py xss --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | https://t/?q=FUZZ atau ?q=1 |
| `--dom` | scan DOM sink di bundle JS |
| `--encode` | — |
| `--seed SEED` | — |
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
