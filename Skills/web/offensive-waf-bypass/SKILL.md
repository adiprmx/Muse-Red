---
name: offensive-waf-bypass
description: Test web application firewalls with encoding, chunked transfer, and case mutation bypasses during authorized assessments to verify whether underlying vulnerabilities remain reachable and exploitable.
---

# WAF Bypass
Systematically test whether a web application firewall actually blocks exploitation, or only blocks the most obvious spelling of an attack.

## Overview
Level: Advanced

A web application firewall (WAF) sits between the client and the
application and inspects requests for patterns associated with
attacks: SQL injection, cross-site scripting, path traversal,
command injection, and similar classes. It is a compensating
control, not a fix. When the underlying application is vulnerable
and the WAF can be bypassed, the vulnerability is still fully
exploitable - the WAF only raised the cost of the first attempt.

WAF bypass testing answers a narrow, important question: for a
known or suspected vulnerability behind the WAF, does there
exist a representation of the same malicious request that the
WAF does not recognise but the application, framework, or
database does interpret as the attack? That gap almost always
comes from a parsing difference: the WAF and the backend
disagree about encoding, normalisation, transfer framing,
case handling, whitespace, comments, or content-type semantics.

This skill covers proof-of-concept level bypass methodology
for authorized assessments only. The goal is to demonstrate
reachability with a benign marker, a time delay, an error, or
a controlled callback - never to cause damage, exfiltrate real
user data at scale, or degrade the target. A single confirmed
bypass of one representative payload per vulnerability class
is usually enough evidence; exhaustive evasion is not needed
once the parsing gap is proven.

Three ideas organise all of the work:

- Normalisation order matters. Whoever decodes last wins.
  If the WAF decodes once and the backend decodes twice,
  double encoding passes. If the WAF rejects what the
  backend tolerates, framing differences pass.
- Every layer parses differently. CDN, load balancer,
  reverse proxy, WAF, framework, ORM, and database each
  have their own rules for case, whitespace, comments,
  Unicode, and parameter parsing.
- A bypass is a pair, not a payload. Record both the
  blocked baseline and the passing variant, plus proof
  that the backend executed the intended semantics.

## When to use

Use this skill when:

- A vulnerability is suspected or confirmed in a lab or
  staging copy, but the production WAF blocks every
  straightforward proof of concept.
- A scan reports "filtered" or "possibly protected" and
  the engagement requires a definitive verdict.
- The scope explicitly includes WAF rule validation,
  tuning verification, or retest after a rule change.
- A payload works over one path (for example a mobile API)
  but not another, suggesting inconsistent WAF coverage.
- You need to distinguish "application is fixed" from
  "application is still vulnerable but currently masked".
- A vendor claims a virtual patch is in place and the
  client wants independent confirmation.
- Regression testing after a WAF migration, mode change
  (monitor to block), or engine upgrade.

Do not use this skill when:

- There is no underlying vulnerability hypothesis yet.
  Find and characterise the vulnerability first, then
  test whether the WAF stops it.
- The engagement forbids evasion attempts or limits
  testing to passive review.
- The target is a third-party shared WAF with no
  authorization covering the tenant in scope.
- The only available proof would be destructive or
  would affect other tenants on shared infrastructure.

## Authorization & scope

Before any active step, record all of the following in
the working notes. No record means no active testing.

| Item | What to record |
|---|---|
| Target | Exact hostnames, IPs, URLs, and API base paths in scope |
| WAF identity | Vendor/product if known, deployment mode, managed vs self-hosted |
| Permission | Who authorized testing, in what document, on what date |
| Scope limits | Allowed payload classes, rate limits, test windows, excluded paths |
| Accounts | Test accounts and roles supplied for authenticated testing |
| Data rules | Benign markers only, no real user data, callback domain owned by tester |
| Stop conditions | Error-rate thresholds, latency alarms, contact for immediate halt |
| Logging contact | Who can confirm whether test requests appear in WAF logs |

Additional gate rules:

- Confirm whether bypass attempts themselves are in scope.
  Some engagements authorize vulnerability testing but
  require separate approval for evasion work.
- Confirm the WAF is in blocking mode, not monitor-only.
  A "bypass" against a monitor-only WAF proves nothing.
- Use only tester-owned callback infrastructure for any
  out-of-band proof. Never point callbacks at third parties.
- Keep request volume low and paced. High-rate fuzzing
  against a production WAF can trigger autoscaling costs,
  IP bans that affect the client, or denial of service.
- If a bypass exposes a critical vulnerability, stop
  expanding it, preserve evidence, and notify per the
  engagement escalation path.

## Workflow

### Phase 1 - Fingerprint the stack and the WAF

1. Send ordinary benign requests and record baseline
   status codes, headers, cookie names, and error pages.
2. Note headers that disclose layers: server banners,
   CDN identifiers, request IDs, and WAF-specific cookies.
3. Send a deliberately obvious but harmless probe, such
   as a classic injection marker in a single parameter,
   and record the block response precisely.
4. Characterise the block: status code (often 403, 406,
   429, or a custom code), body text, whether the
   connection is dropped, and whether a reference ID is
   returned for log correlation.
5. Repeat the probe over HTTP/1.1, HTTP/2 if offered,
   different paths, and different content types to see
   whether the block is uniform.
6. Record which layer appears to block. A CDN edge block,
   an origin WAF block, and an application error can look
   similar but imply very different bypass routes.

### Phase 2 - Establish the blocked baseline

1. Choose one vulnerability class and one endpoint.
2. Build the simplest payload that demonstrates the class
   in an unprotected environment (lab or documentation).
3. Send it unchanged. Save the full request and response.
   This is the blocked baseline; every bypass claim is
   measured against it.
4. Confirm the payload is blocked for the right reason by
   sending a benign control with the same length and
   structure. If the control also fails, the problem may
   be size, method, or routing - not the WAF rule.
5. Vary one trivial thing (for example keyword case) to
   learn whether the rule is a literal string match, a
   regular expression, or a scoring model.

### Phase 3 - Map normalisation behaviour

1. Probe how the target handles encoding: send benign
   values percent-encoded, double-encoded, and with
   mixed encoding, and observe what the application
   echoes or stores.
2. Probe case handling in paths, parameter names, header
   names, and JSON keys.
3. Probe whitespace and comment tolerance using benign
   values first, so WAF reactions can be separated from
   backend parsing reactions.
4. Probe duplicate parameters, missing values, array
   syntax, and alternate content types with benign data.
5. Build a small normalisation matrix: for each transform,
   note WAF verdict (pass/block) and backend interpretation
   (literal/decoded/executed).

### Phase 4 - Apply transforms in a controlled ladder

1. Start with single transforms: one encoding change,
   one case change, one whitespace change at a time.
2. Move to paired transforms only when singles fail:
   encoding plus case, comment insertion plus encoding.
3. Change one variable per request. Keep a log linking
   each request to its transform and outcome.
4. For each passing variant, immediately verify backend
   semantics with the benign proof (marker, error, timing,
   or callback). Passing the WAF without backend effect
   is not a bypass.
5. Stop at the first reliable bypass per class and record
   it fully before exploring alternatives.

### Phase 5 - Test framing and transfer variants

1. If the request body is inspected, test chunked
   transfer encoding, content-length variations, and
   multipart boundaries at proof-of-concept scale.
2. Test method and header variants that are semantically
   equivalent for the backend: alternate verbs, header
   case, header ordering, and added harmless headers.
3. Test path representations: trailing slash, dot segments,
   semicolon parameters, encoded slashes, and case changes
   in the path.
4. Compare HTTP/1.1 and HTTP/2 behaviour where both are
   available, including header casing conventions.
5. Treat any framing discrepancy that desynchronises
   layers as a separate, higher-severity issue and stop
   for coordination before going further.

### Phase 6 - Confirm, minimise, and hand over

1. Re-run the confirmed bypass three times to check it
   is stable and not a caching or race artefact.
2. Minimise the payload to the smallest form that still
   proves the backend effect.
3. Re-run the blocked baseline alongside it so the report
   shows the pair side by side.
4. Check the same bypass does not affect out-of-scope
   paths or tenants; if it might, note it and stop.
5. Package evidence, suggest the application-level fix
   first and the WAF rule fix second, and arrange a
   retest window after remediation.

## Techniques

### Encoding transforms

The largest family. The principle is always the same:
encode so the WAF sees a harmless string while some
downstream decoder restores the attack string.

| Variant | How it works | Best condition | Signal of success | Edge case |
|---|---|---|---|---|
| Single percent-encoding | Encode one or more key characters as %XX | WAF matches raw text only | Payload passes and backend decodes it | Many WAFs decode once, so this alone rarely works now |
| Double percent-encoding | Encode the percent sign itself (%25XX) | Backend or framework decodes twice | Stored/echoed value shows single-decoded then executed form | Double decoding may happen in only one framework layer |
| Mixed encoding | Encode some characters, leave others plain | Rule needs a full keyword to match | Keyword never appears literally in the request | Over-encoding can break backend parsing too |
| Unicode encoding | Use full-width or compatibility characters | Backend normalises Unicode, WAF does not | Backend folds characters to ASCII equivalents | Normalisation depends on locale and library version |
| UTF-8 overlong forms | Non-shortest encoding of a character | Legacy decoders accept overlong forms | Character interpreted despite invalid encoding | Modern stacks usually reject overlong forms; note as negative result |
| Hex / escape encoding in JSON | Use unicode escapes inside JSON strings | JSON parser decodes escapes after WAF inspection | Backend string equals the attack string | Only applies where the value is parsed as JSON |
| HTML entity encoding | Encode characters as entities | Value passes through an HTML-decoding layer | Decoded value reaches a script or query context | Helps only when a downstream entity decode exists |
| Base64 in parameter values | Hide payload inside an encoded blob the app decodes | App explicitly decodes the parameter | Decoded payload executes server-side | This is an application feature, not a generic bypass |
| Charset switching | Declare an alternate charset for the body | WAF and app disagree on charset decoding | App reads payload in the alternate charset | Requires the app to honour the declared charset |
| Null and control characters | Insert %00 or low control characters | A C-based layer truncates or ignores them | Layers disagree on where the string ends | Can cause errors unrelated to the rule; interpret carefully |

Notes on encoding work:

- Always determine how many decode passes each layer
  performs. Guessing the count wastes requests.
- An echoed reflection is the safest oracle: if the app
  echoes the decoded form, the decode chain is proven
  without executing anything dangerous.
- Record negative results. "Double encoding blocked and
  logged" is a useful tuning fact for the client.

### Case mutation

Many signatures were historically written for one case.
Modern engines are usually case-insensitive for keywords,
but case still matters in paths, file extensions, header
names, JSON keys, and some rule sets.

| Target of mutation | Example pattern (conceptual) | When it helps | Signal | Edge case |
|---|---|---|---|---|
| SQL / query keywords | Alternate upper/lower case inside a keyword | Rule is a case-sensitive literal match | Blocked baseline passes with same backend effect | Case-insensitive engines make this a quick negative test |
| HTML tags and attributes | Mixed case in tag or event attribute names | XSS rule matches lowercase tag names only | Browser parses the tag normally | Browsers are case-insensitive for HTML, so backend proof is in rendering |
| Path case | Change case of a directory or file name | WAF path rules are case-sensitive, backend filesystem is not (or vice versa) | Same resource served under altered case | On case-sensitive filesystems the variant may 404 - that is not a bypass |
| File extension case | Uppercase an extension in an upload or include | Extension allow/block list is case-sensitive | File accepted and processed as the risky type | Processing depends on server MIME handling, verify execution context |
| Header name case | Change capitalisation of a custom header | HTTP/2 vs HTTP/1.1 translation differs | Backend reads header, WAF rule missed it | Header names are defined case-insensitive; a miss indicates a brittle rule |
| Method case / verb form | Use an equivalent verb form the framework routes | WAF inspects only selected methods | Same handler reached via uninspected method | Some proxies normalise or reject unusual methods |
| JSON key case | Duplicate a key with different capitalisation | Two parsers pick different duplicates | Backend uses the attacker-chosen value | Depends entirely on duplicate-key semantics of each parser |
| Content-Type case / parameters | Alter case or add charset parameters | Rule keys on exact content-type string | Body parsed by app, skipped by WAF | Frameworks usually parse content type loosely |

### Chunked transfer and body framing

Body framing attacks exploit disagreement about where the
body starts, how long it is, and how it is segmented. Keep
all framing tests at minimal size and coordinate before
testing anything that could desynchronise a shared proxy.

| Variant | Mechanism | Condition | Signal | Risk / edge case |
|---|---|---|---|---|
| Standard chunked body | Split body into several small chunks | WAF buffers only the first chunk or has a size cap | Later chunks reach app uninspected | Large-body inspection limits are common; test just over the limit |
| Chunk extensions | Add legal extensions to chunk-size lines | WAF parser rejects or skips extended lines, backend accepts | Body reassembled by backend only | Some servers reject extensions outright |
| Chunked plus Content-Length | Send both framing headers | Layers prioritise different headers | One layer sees a short body, the other a long one | This borders on request smuggling; stop and coordinate |
| Slow / split delivery | Send body in delayed pieces | WAF inspection timeout releases the request | Full body eventually processed | Can hold connections; use only with explicit approval and low counts |
| Multipart boundary tricks | Vary boundary quoting, casing, or extra parts | WAF multipart parser differs from framework parser | A part the WAF ignored is bound by the app | Frameworks differ widely; benign file part is the proof |
| Content-Type mismatch | Label body as a type the WAF skips but app parses | WAF inspects only listed types | App parses JSON/form body despite the label | App must actually parse by sniffing or by route, not by header |
| GET with body / alternate method body | Place payload in a body the WAF does not inspect for that method | Inspection is method-dependent | Handler reads the body anyway | Many frameworks ignore GET bodies; verify with benign marker first |
| Header folding / whitespace | Add spaces or tabs around header values | Parsers trim differently | WAF and app derive different values | Modern servers often reject folding; record as negative if so |
| Oversized headers or body | Exceed the WAF inspection buffer | Inspection is capped by size | Tail of request uninspected but processed | Keep sizes modest; this can affect performance for others |

### Whitespace, comments, and keyword splitting

Backends, especially SQL engines and browsers, tolerate
far more syntactic noise than signature writers expect.

| Variant | Where it applies | Condition | Signal | Edge case |
|---|---|---|---|---|
| Alternate whitespace | SQL, HTML, JS contexts | Backend treats tabs/newlines/form feeds as spaces, rule expects a plain space | Payload parses identically in backend | Some contexts treat only a subset as whitespace |
| Inline comments as separators | SQL keywords split or joined by comments | Database strips comments during parsing | Query executes with the intended structure | Comment handling differs between database engines |
| Comment inside keyword | Split a keyword with a comment the engine removes | Engine concatenates surrounding text | Reassembled keyword executes | Not all engines reassemble; test in lab first |
| Parentheses instead of spaces | Function-call syntax needing no separator | Grammar allows punctuation as delimiter | Statement parses without any whitespace | Only works where grammar genuinely allows it |
| Newline / CRLF splitting | Header values, log lines, request lines | A layer splits or folds on CRLF differently | Backend sees structure the WAF did not | CRLF issues may be a separate injection finding |
| Semicolon and path parameters | URL path segments | Servlet-style containers strip path parameters | Route matches while rule pattern does not | Behaviour is container-specific |
| Slash and backslash swaps | Paths and traversal sequences | Backend normalises both separators, rule checks one | Same file or route reached | OS-dependent; Windows-style stacks differ from Linux |
| Trailing characters | Add trailing slash, dot, space, or fragment | Rule anchors at end of string, router does not | Same handler, no rule match | Anchoring differences also affect benign routing |

### Parameter and parser differentials

| Variant | Mechanism | Condition | Signal | Edge case |
|---|---|---|---|---|
| Duplicate parameters | Send the same name twice with different values | WAF checks first, app uses last (or the reverse) | App acts on the uninspected value | Frameworks differ: first, last, array, or error |
| Parameter pollution with separators | Join values with commas or semicolons | One layer splits, the other does not | Combined value interpreted as attack | Also a business-logic risk; cross-reference findings |
| Array / bracket syntax | Use name[] or indexed forms | WAF sees a different parameter name than the binder | Value bound to the target field | Common in PHP-style and Rails-style binding |
| Dot / underscore mutation | Swap dots, spaces, underscores in names | Runtime normalises names (classic in some PHP configs) | Same variable populated under a mutated name | Runtime-specific and often version-specific |
| Missing or empty values | Omit a value the rule expects to inspect | Rule skips empty parameters, app defaults dangerously | Default behaviour triggered | Distinguish WAF gap from insecure default |
| JSON duplicate keys | Repeat a key in one object | Parsers disagree on first vs last | Security-relevant field takes attacker value | Same differential as case-mutated duplicates |
| Nested encoding in JSON / XML | Encode inside a nested field | WAF inspects top level only | Deep field decoded by app logic | Depth limits can also cause silent truncation |
| Content negotiation switch | Request an alternate representation (XML vs JSON) | Only one representation is inspected | Same operation executed via the other format | The alternate format must reach the same handler |

### Protocol and routing differentials

| Variant | Mechanism | Condition | Signal | Edge case |
|---|---|---|---|---|
| Direct-to-origin access | Reach the origin bypassing the CDN/WAF path | Origin IP is discoverable and accepts traffic | Same app with no WAF block page | This is an architecture finding, not a payload bypass; handle per scope |
| Alternate hostname / tenant path | Use a staging, API, or regional hostname | WAF policy applied unevenly | Same backend, weaker or no rules | Confirm the alternate host is in scope before testing |
| HTTP version difference | HTTP/1.1 vs HTTP/2 vs HTTP/3 behaviour | Rule engine handles versions differently | Block on one version, pass on another | Downgrade behaviour depends on the edge configuration |
| Path normalisation gap | Encoded slash, dot segments, double slash | Edge normalises after inspection, or not at all | Route resolves to protected resource | Normalisation order is the whole finding; document it |
| Method override headers | Framework honours a method-override header | WAF inspects the real method only | Handler for the overridden method executes | Common in older frameworks; verify it is enabled |
| Trusted-header spoofing | Add internal-only headers from outside | Edge fails to strip them | App treats request as internal or pre-authenticated | This is also an authorization finding; report both angles |

### Combining transforms safely

- Combine at most two transforms at a time while
  diagnosing. A payload that needs four stacked tricks
  is fragile evidence and hard to retest.
- Prefer the combination the defence can actually fix:
  a clear normalisation gap leads to a clear rule or
  code change; an exotic stack often leads nowhere.
- Keep a transform log: baseline, each variant, WAF
  verdict, backend verdict, and the minimal winner.
- If a combination works only intermittently, suspect
  caching, multiple WAF nodes with different rule
  versions, or rate-based behaviour - and say so in
  the report instead of claiming a stable bypass.

## Tooling

Use ordinary, well-understood tooling. The value is in
the comparison discipline, not in exotic automation.

| Tool / surface | Use in this skill | Notes |
|---|---|---|
| Terminal HTTP client (curl or similar) | Precise control of encoding, headers, methods, HTTP version, and raw framing | Best for framing and encoding tests where a proxy would normalise the request |
| Browser with developer tools | Confirm XSS-class bypasses actually execute in a real browser context | A payload that passes the WAF but does not run in the browser is not a bypass |
| Burp Suite via Burp MCP | Intercept, modify, replay, and compare requests; maintain a request log for evidence | Use Repeater-style iteration for the transform ladder; keep the baseline and winner paired |
| Burp extensions / wordlists built into the engagement | Targeted transform lists for encoding and case variants | Prefer small curated lists over bulk fuzzing in production |
| Local lab replica | Pre-test payload semantics against the same framework/database without the WAF | Separates "payload is wrong" from "WAF blocked it" |
| Timing / callback listener on tester infrastructure | Blind proof via delay or a single controlled callback | Tester-owned domains only; one callback is enough |
| WAF console / logs (client-provided access) | Correlate reference IDs, confirm which rule fired, verify monitor vs block mode | Read-only use; never change rules unless the scope says so |
| Diff / note-taking in the engagement workspace | Side-by-side baseline vs bypass comparison | The paired comparison is the core evidence artefact |

Tooling rules:

- Do not let an intercepting proxy silently normalise
  the very transform under test (for example re-encoding
  a double-encoded value). Verify what was actually sent,
  ideally with a raw capture or a trusted echo endpoint.
- Automate only after a manual bypass pattern is known.
  Blind bulk fuzzing against production WAFs creates
  noise, bans, and weak evidence.
- Keep tool versions and wordlist sources in the notes
  so results are reproducible on retest.

## Evidence & reporting

Report every bypass in Evidence -> Finding -> Path format.

Evidence (collect for each confirmed bypass):

- The blocked baseline request and response, full headers.
- The bypassing request and response, full headers.
- Proof of backend semantics: echoed marker, controlled
  error, measured timing difference, or single callback,
  with timestamps.
- WAF reference ID or log line, if the client can supply it.
- Environment facts: hostname, path, HTTP version, account
  used, WAF mode if known, and date/time with timezone.
- Repeatability: number of successful repetitions.

Finding (write it plainly):

- Name the parsing gap, not just the payload: for example,
  "the WAF decodes percent-encoding once; the framework
  decodes twice, so a double-encoded value reaches the
  query in attack form".
- State the underlying vulnerability separately. The WAF
  bypass is the exposure path; the injection, XSS, or
  traversal is the root vulnerability.
- Rate severity on the underlying vulnerability as if
  the WAF were absent, then note the WAF gap as the
  reason it is currently reachable.
- Note affected endpoints and whether the gap appears
  class-wide or endpoint-specific, based only on what
  was actually tested.

Path (how an attacker gets there, at PoC level):

- Entry point, transform applied, backend interpretation,
  and the minimal proof obtained - in that order.
- Keep the path reproducible by a retester with the same
  access, and no more powerful than the proof requires.

Reporting cautions:

- Never claim a bypass from a WAF pass alone. Without
  backend effect, report it as "passed inspection,
  backend effect not demonstrated".
- Never inflate a monitor-mode pass into a bypass.
- Include negative results for major transform families
  so tuning work is not repeated blindly.

## Defence notes

For the client and for retest planning:

- Fix the underlying vulnerability first. Parameterised
  queries, output encoding, allow-list validation, and
  safe file handling remove the need for the WAF rule.
- Normalise once, centrally, before inspection: decode
  fully, canonicalise case and path, then inspect the
  exact form the application will receive.
- Inspect after routing and content-type parsing, with
  the same parser semantics as the framework where
  possible, including duplicate-parameter handling.
- Set inspection size limits consciously and alert when
  requests exceed them instead of silently passing tails.
- Strip internal trust headers at the edge and apply the
  same WAF policy to every hostname and API path that
  reaches the same backend, including staging if it
  shares data.
- Keep the origin unreachable except through the WAF/CDN
  path if that architecture is the control being relied on.
- Log block and pass decisions with reference IDs so
  tester evidence can be correlated during tuning.
- Retest after every major rule, parser, or framework
  change; normalisation gaps reappear at upgrades.

## Common mistakes

- Testing payloads without a blocked baseline, so there
  is nothing to compare the "bypass" against.
- Confusing a WAF pass with exploitation; the backend
  never interpreted the payload as an attack.
- Letting the testing proxy normalise encoding, then
  reporting the proxy's behaviour as the WAF's.
- Fuzzing at high rate and triggering bans or autoscaling,
  then reporting the ban as a security control success.
- Stacking many transforms at once and being unable to
  say which one mattered or to reproduce the result.
- Ignoring monitor vs block mode and overstating results.
- Testing only one hostname while the same app is exposed
  on another with a different policy - or the reverse,
  testing an out-of-scope host because it was reachable.
- Using destructive or data-bearing payloads when a
  marker, error, or timing proof would have sufficed.
- Reporting the WAF as "the vulnerability" and leaving
  the underlying flaw unfixed and unemphasised.
- Forgetting caching: a cached benign response can look
  like a bypass, and a cached block can hide a real one.

## Self-check

- [ ] Target, scope, permission, and WAF mode recorded before any active step
- [ ] Blocked baseline and benign control captured for each class tested
- [ ] Normalisation behaviour mapped with benign probes before attack variants
- [ ] One transform changed at a time, with a request-by-request log
- [ ] Every claimed bypass paired with proof of backend interpretation
- [ ] Framing tests kept minimal and coordinated where desync was possible
- [ ] No destructive payloads, no real user data, callbacks only to tester infrastructure
- [ ] Minimal stable bypass re-run and recorded alongside its baseline
- [ ] Finding names the parsing gap and states the underlying vulnerability separately
- [ ] Evidence packaged in Evidence -> Finding -> Path format
- [ ] Negative results for major transform families included
- [ ] Defence notes prioritise the application fix over the WAF rule fix

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
