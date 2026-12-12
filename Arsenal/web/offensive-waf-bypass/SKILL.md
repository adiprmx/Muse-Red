---
name: offensive-waf-bypass
description: Test web application firewalls with encoding, chunked transfer, and case mutation bypasses during authorized assessments to verify whether underlying vulnerabilities remain reachable and exploitable.
---

# WAF Bypass
Systematically test whether a web application firewall actually blocks exploitation, or only blocks the most obvious spelling of an attack.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** This skill covers proof-of-concept level bypass methodology for authorized assessments only. The goal is to demonstrate reachability with a benign marker, a time delay, an error, or a controlled callback - never to cause damage, exfiltrate real user data at scale, or degrade the target. A single confirmed bypass of one representative payload per vulnerability class is usually enough evidence; exhaustive evasion is not needed once the parsing gap is proven.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following in the working notes. No record means no active testing.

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

```mermaid
flowchart LR
    A["1 · Fingerprint the stack and the WAF"] --> B["2 · Establish the blocked baseline"] --> C["3 · Map normalisation behaviour"] --> D["4 · Apply transforms in a controlled ladder"] --> E["5 · Test framing and transfer variants"] --> F["6 · Confirm, minimise, and hand over"]
```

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

> [!TIP]
> Use ordinary, well-understood tooling. The value is in the comparison discipline, not in exotic automation.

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

## How modern WAFs actually inspect a request

Understanding the inspection pipeline is what turns bypass
work from guessing payloads into testing specific stages.
Every bypass in this skill maps to a disagreement between
one of these stages and the equivalent backend stage.

### The inspection pipeline, stage by stage

| Stage | What the WAF does | What can go wrong (the bypass surface) |
|---|---|---|
| 1. Connection / TLS termination | Terminates or passes through TLS, negotiates HTTP version | Version-specific parsing (HTTP/1.1 vs HTTP/2 vs HTTP/3) handled by different code paths |
| 2. Request-line and header parsing | Splits method, target, version; parses headers into a map | Duplicate headers, obs-fold, whitespace variants, and oversized headers parsed differently downstream |
| 3. Body buffering | Buffers some or all of the body before inspection | Documented body-size inspection limits; content past the limit may be forwarded uninspected |
| 4. Decoding / normalisation | Percent-decodes, decodes entities, lowercases, collapses slashes, removes nulls | Decode count, decode order, and which transforms run at all differ from the backend's |
| 5. Parsing into fields | Splits query string, form fields, JSON, XML, multipart parts into named arguments | The WAF's parser and the framework's parser disagree on duplicates, nesting, arrays, and malformed input |
| 6. Rule evaluation | Matches fields against signatures, allow-lists, scores, or learned models | Rules see the WAF's normalised form, never the raw bytes and never the backend's final form |
| 7. Verdict and action | Block, allow, log, challenge, rate-limit, or tag | Monitor mode, per-path exceptions, and sampling can pass traffic the rules would have blocked |
| 8. Forwarding | Re-serialises or passes through the request to the next layer | Re-serialisation can re-encode, reorder, or drop elements the backend would have seen differently |

Key consequences of the pipeline model:

- The WAF never inspects "the attack". It inspects its
  own parsed, normalised representation of the request.
  Any difference between that representation and the
  backend's is a candidate bypass, by construction.
- Normalisation is lossy and ordered. If the WAF decodes
  percent-encoding before collapsing path segments, an
  encoded dot-segment survives normalisation and is only
  resolved later, by the backend or the filesystem.
- Buffering limits are architectural, not bugs. Vendors
  publish body and header inspection limits because full
  buffering costs latency and memory. The tester's job
  is to find the documented limit and check what happens
  one byte past it, at modest scale, with approval.
- Fail-open vs fail-closed is a configuration fact.
  Under load, on parse errors, or on oversized input,
  some deployments pass the request rather than block
  it. Record which behaviour the target shows; do not
  assume either.

### Normalisation pipelines in detail

A typical WAF normalisation chain applies some subset of
the following transforms, in a vendor-specific order.
The OWASP ModSecurity Core Rule Set (CRS) ecosystem made
this model explicit: transformation pipelines attached to
rules (lowercase conversion, URL decoding, HTML entity
decoding, whitespace compression, comment removal, and
similar functions) run before the rule pattern is matched.

| Transform | Purpose | Backend mismatch to test |
|---|---|---|
| Percent-decode (once) | Reveal encoded characters | Backend or framework decodes a second time |
| Percent-decode (repeated / full) | Reveal multiply-encoded input | Backend stops after one decode, so over-encoded input is inert — a negative result worth recording |
| Lowercase conversion | Make keyword matching case-insensitive | Locale-sensitive case folding (the classic Turkish dotted/dotless I problem) differs between engines |
| HTML entity decode | Reveal entity-encoded markup | Only some downstream contexts entity-decode; a match here can cause false positives, not bypasses |
| Unicode / UTF-8 normalisation | Fold compatibility characters to ASCII forms | Backend uses a different Unicode version or no normalisation at all |
| Path canonicalisation | Collapse `//`, resolve `.` and `..`, decode separators | Web server, framework router, and filesystem each canonicalise again, in a different order |
| Whitespace compression | Collapse runs of whitespace to one space | SQL and JS engines accept whitespace forms (form feed, vertical tab, non-breaking characters in some engines) the compressor may not treat as whitespace |
| Comment removal | Strip SQL/HTML comments before matching | The database may strip a different comment syntax, or treat a versioned comment as executable code |
| Null-byte removal | Neutralise string-termination tricks | A layer that does not remove nulls may truncate; a layer that does may join text the backend keeps apart |
| Backslash handling | Normalise Windows-style separators | Unix backends treat backslash as a literal character; Windows backends treat it as a separator |

Testing method for normalisation: change exactly one
input property, observe both the WAF verdict and the
value the application actually received (via a benign
echo, a stored value, an error message, or a log the
client shares). A transform is only mapped when both
sides of the comparison are known.

### Rule engines and security models

| Model | How it decides | Strength | Structural weakness a tester probes |
|---|---|---|---|
| Negative security (blocklist / signatures) | Block when input matches known-bad patterns | Fast to deploy, good against commodity attacks | Anything the pattern author did not anticipate: new spellings, parser quirks, novel syntax |
| Positive security (allowlist) | Allow only input matching a learned or declared model of valid traffic (field lengths, types, character sets, structure) | Far harder to evade with spelling tricks | Model gaps: unmodelled parameters, new endpoints, optional fields, and content types the model was never built for |
| Virtual patching | A narrow rule written for one specific known vulnerability | Quick mitigation without a code change | Usually keyed to one parameter, one spelling family, or one exploit shape; adjacent variants and alternate encodings are the test surface |
| Anomaly scoring (CRS-style) | Each rule match adds to a score; block when the cumulative score crosses a threshold | Tolerates weak individual matches, reduces single-rule false positives | A payload engineered to trigger only low-scoring matches can stay under the threshold; conversely many benign oddities can accumulate |
| Paranoia / strictness levels | CRS deployments choose a paranoia level (PL1–PL4 in CRS terminology); higher levels add stricter, more false-positive-prone rules | Lets operators trade coverage against breakage | Real deployments often run lower levels in production than in the vendor demo; test what is actually configured, not what the ruleset can do |
| Reputation / behavioural layers | Score the client by IP history, request rate, header order, TLS and HTTP fingerprints, bot signals | Catches scanners and bulk abuse signatures miss | Low-and-slow, browser-realistic, single-request proof traffic looks like ordinary users — which is why PoC bypass testing stays low-rate by design |
| Machine-learned / managed cloud rules | Vendor-trained models over large traffic corpora, shipped as opaque managed rulesets | Broad coverage, vendor-maintained | Opaque to the operator too: exclusions are coarse, and novel parser differentials are outside the training distribution |
| Rate limiting and challenges | Throttle, CAPTCHA, or JS challenge instead of a hard block | Stops volume abuse | Not an inspection control at all; a single well-formed request is unaffected — do not report a challenge pass as an inspection bypass |

Positive-model WAFs deserve a different test plan than
signature WAFs. Against a positive model, spelling
mutations mostly fail, because the input is rejected for
not matching the valid shape at all. The productive
surface is coverage: parameters the model does not know,
endpoints added after the model was built, content types
the model does not parse, and methods or representations
the application accepts but the model never learned.

Anomaly-scoring deployments deserve a scoring test plan:
establish which individual rule families fire (from logs
or reference IDs the client provides), then check whether
the representative payload can be reduced to a form that
fires only low-severity rules. Never claim this from the
outside alone; without log access, a pass may simply mean
a different rule set than expected.

## Detecting WAF presence and fingerprinting the product

You cannot plan transforms until you know something is
inspecting traffic, roughly what it is, and where it sits.
Fingerprinting is inference from behaviour, not certainty
from one header.

### Passive signals (no attack traffic needed)

| Signal | Where it appears | What it suggests | Reliability |
|---|---|---|---|
| Vendor cookies | `Set-Cookie` on ordinary responses | Several WAF/CDN products set distinctive session or tracking cookies | Moderate; cookies can be renamed or stripped |
| Response headers | CDN identifiers, request-ID formats, security-product headers | Identifies the edge platform family | Moderate; headers are configurable |
| Error and block page templates | Default block pages carry vendor wording, layout, and reference-ID formats | Strong product hint when a default template is in use | High when uncustomised, useless when customised |
| DNS and IP ownership | CNAME chains, anycast ranges, certificate transparency records | Whether traffic terminates at a CDN/WAF edge or a plain origin | High for architecture, low for product detail |
| TLS / HTTP behaviour | ALPN offers, HTTP/2 settings, header ordering on responses | Edge platform class | Low to moderate; corroborate only |
| Robots, well-known paths, docs artefacts | Vendor-specific verification or health paths | Occasional product hints | Low; never rely on one artefact |

### Active signals (benign-to-mild probes only)

| Probe | Observation that indicates a WAF | What it distinguishes |
|---|---|---|
| One classic, harmless injection marker in one parameter | Generic 403/406 instead of an application response | Inspection exists somewhere on the path |
| Same marker in a header or cookie instead of a parameter | Block follows the marker | Which request components are inspected at all |
| Marker on different hostnames for the same app | Block on one host, application error on another | Per-host policy differences |
| Marker over HTTP/1.1 vs HTTP/2 | Different verdicts | Version-specific inspection paths |
| Slightly malformed request (bad header syntax, invalid method token) | Edge rejects before the application would | Which layer parses first |
| Benign oversized parameter or body, modestly over common limits | Pass where a marker at the same size blocks, or vice versa | Approximate inspection-size boundary |
| A path that certainly does not exist, with and without a marker | Different errors for routing vs inspection | Whether inspection runs before or after routing |

Fingerprinting discipline:

- Treat automated WAF-identification tools (the best
  known open-source example is wafw00f) as hypothesis
  generators. They match known cookies, headers, and
  block-page behaviours; confirm any identification with
  at least one independent signal before planning around
  a specific product.
- Record confidence honestly: "a WAF is present" can be
  certain while "it is product X" is only probable.
  Custom block pages and stripped headers are common in
  mature deployments precisely to defeat fingerprinting.
- Absence of signals is not absence of a WAF. A silent,
  log-only, or tightly customised deployment may show
  nothing until a rule fires — and monitor mode shows
  nothing at all.
- Fingerprint the position, not just the product: edge
  (CDN-integrated), reverse-proxy in front of origin,
  embedded module in the web server, library/SDK inside
  the application, or cloud-native service in front of a
  load balancer. Position predicts which framing and
  routing differentials are plausible.

### Where the WAF sits changes what "bypass" means

| Position | Typical examples of the class | Bypass implication |
|---|---|---|
| CDN edge | WAF rules evaluated at points of presence, before caching/routing completes | Cache interactions, origin-routing headers, and per-PoP rule propagation delays all matter |
| Cloud load-balancer attached | Rules evaluated at a managed load balancer / application gateway tier | Direct origin or alternate listener access may skip the tier entirely — an architecture finding |
| Reverse proxy / appliance at origin | Dedicated proxy in the client's own network | Full body inspection is more common; framing gaps between proxy and app server are the classic surface |
| In-server module | Module inside Apache/nginx/IIS-class servers (ModSecurity is the canonical open example) | Shares the web server's parser for some stages, the app framework's for none; phase timing (header phase vs body phase) matters |
| In-application (RASP-style / library) | Agent inside the runtime sees post-framework parsed data | Encoding tricks mostly fail because inspection happens after decoding; the surface shifts to semantic and business-logic gaps |

## Bypass classes per layer, in depth

The Techniques section catalogues transforms. This
section organises the same ground by the layer whose
parser is being exploited, because that is how a
systematic search is actually run: one layer at a time.

### Layer 1 — Character encoding and charset tricks

| Trick class | Mechanism | Classic backend condition |
|---|---|---|
| Double / triple percent-encoding | Each decode pass reveals one more layer | Framework plus template/proxy chain decodes more than once in total |
| Mixed-case hex digits in escapes | `%2f` vs `%2F` style variation | A matcher written case-sensitively against escape sequences (rare in modern engines; a quick negative test) |
| Invalid / partial escapes | `%2`, `%uXXXX`-style legacy forms, trailing `%` | Legacy Microsoft-era parsers accepted `%u` encoding; modern stacks reject it — record as historical unless proven |
| UTF-8 overlong sequences | Non-shortest multi-byte forms of ASCII characters | Old decoders accepted them; maintained decoders reject invalid UTF-8 — test, expect a negative |
| Charset confusion via declared charset | Body labelled with a legacy multibyte charset (for example Shift_JIS, GBK, Big5, EUC-JP) or UTF-7 in very old contexts | Application honours the declared charset while the WAF decoded as UTF-8/Latin-1, so byte sequences mean different characters to each |
| Multibyte escape-eating | In some multibyte encodings, a trailing byte of a two-byte character can be the backslash byte (0x5C), so an escaping backslash is "absorbed" into a multibyte character | The historically documented GBK/Big5-class SQL injection condition: an escaped quote becomes unescaped after charset conversion in affected database configurations |
| BOM and zero-width characters | Byte-order marks or zero-width Unicode inside values | One parser strips them, another preserves them, changing token boundaries |
| Charset mismatch in JSON | JSON must be Unicode, but a lenient parser honours an odd declared charset | WAF JSON parser and application JSON parser derive different strings from the same bytes |

Rule for this layer: never stack charset tricks blind.
First establish, with benign input, which charset each
side actually used to decode a stored or echoed value.

### Layer 2 — Transfer and framing tricks

Covered mechanically in the framing table above; the
layer view adds the search order:

1. Confirm the WAF buffers the whole body at normal size
   (baseline marker in the last field still blocks).
2. Move the marker progressively later in a larger body
   to find the inspection boundary, in modest increments.
3. Test chunked delivery of the same body; note whether
   the boundary moves.
4. Test content-type and method combinations that might
   route the body around the body-inspection path.
5. Stop before any test whose purpose would be to make
   two layers disagree about total request length in a
   way that affects other users' requests on a shared
   proxy. That is request-smuggling territory: separate
   finding, separate authorisation, separate handling.

### Layer 3 — Content-type confusion

| Declared type | Actual content | Parser disagreement exploited |
|---|---|---|
| `text/plain` or no content type | Form-style `a=b` body | WAF skips body rules for unlisted types; framework binds parameters regardless of the declared type (some frameworks parse the body by route or by sniffing) |
| `application/x-www-form-urlencoded` | JSON body | WAF parses fields that do not exist; the application's JSON parser reads the real structure |
| `application/json` | Form-style body | Inverse of the above; also changes which error path runs |
| `multipart/form-data` with odd boundaries | Ordinary fields | WAF multipart parser drops a part (bad boundary, missing headers in the part) that the framework's more lenient parser accepts |
| `application/xml` | Entity-bearing XML | Whether external entities / DTD constructs are resolved differs between the WAF's XML parser, the framework's, and any downstream XML consumer (XXE surface) |
| JSON with duplicate keys | Two values for one key | First-wins vs last-wins disagreement (see parameter section) |
| JSON with deep nesting or duplicate-case keys | Structure near parser limits | Depth/size limits truncate inspection while the application still binds the value |
| Charset parameter appended to a familiar type | Same body, `; charset=...` parameter added | Exact-string content-type matching in rules vs the framework's parameter-aware parsing |

### Layer 4 — Parameter pollution interplay

Parameter pollution is only a WAF bypass when the two
parsers resolve the duplicates differently. Establish
each side's rule independently before combining:

| Question | How to establish it with benign values |
|---|---|
| Which duplicate does the application use? | Send `x=AAA&x=BBB` to an echo/search/store flow and observe which value takes effect |
| Which duplicate does the WAF inspect? | Put a blocked marker in the first position only, then in the second position only, and compare verdicts |
| Does either side join duplicates? | Some stacks join with commas, some build arrays, some error; a joined value can reconstruct a keyword split across two parameters |
| Do separators inside one value split it? | Comma- or semicolon-joined values are split by some binders (notably some Java/.NET-style binding) and kept whole by others |
| Does array syntax rename the parameter? | `x[]`, `x[0]`, `x.y` forms may bypass a rule keyed to the exact name `x` while the binder still populates `x` |
| Do name mutations normalise back? | Dots, spaces, and underscores in parameter names are normalised by some runtimes (historical PHP behaviour is the textbook case) |

Worked logic: if the application uses the last value and
the WAF inspects only the first, the bypass is
`x=benign&x=<payload>`. If the WAF inspects all values,
that form fails and the productive direction is joining
or separator behaviour instead. Test in that order.

### Layer 5 — Case, whitespace, and comment mutation per parser

Mutation only works when you know which grammar will
consume the value. The same trick is real in one grammar
and nonsense in another.

SQL grammars (the most mutation-tolerant):

| Mutation | MySQL-family behaviour | Other engines / notes |
|---|---|---|
| Inline comment as whitespace (`/**/` between tokens) | Accepted wherever whitespace is allowed | Broadly accepted across major SQL engines |
| Versioned comments (`/*! ... */`, with optional version number) | Content is executed by MySQL-family engines when the version condition is met, and treated as a plain comment elsewhere | The textbook WAF-vs-database differential: a signature engine sees a comment, MySQL executes the contents |
| `#` line comments | Comment to end of line in MySQL-family | Not a comment character in standard SQL generally |
| `--` comments | Require following whitespace/control in MySQL-family | Other engines vary; a mutation that works in a lab of one engine proves nothing about another |
| Alternate whitespace (tab, newline, form feed, vertical tab) | Accepted as token separators | Test which byte values the WAF's whitespace compression treats as whitespace vs which the database accepts |
| Parenthesised expressions instead of spaces | Grammar positions that accept `(` need no preceding space | Applies to function calls and subquery starts |
| Keyword case mixing | SQL keywords are case-insensitive in the engines themselves | Only defeats case-sensitive matchers; expect modern engines to be immune — quick negative test |
| Equivalent operators / functions | Different spellings of the same comparison or string function | Defeats keyword-anchored rules while preserving semantics; enumerate equivalents for the specific engine in the lab |

HTML / browser grammars (for XSS-class proof):

| Mutation | Browser behaviour | WAF-side gap it probes |
|---|---|---|
| Mixed-case tags and attribute names | HTML parsing is ASCII case-insensitive for tag/attribute names | Rules anchored to lowercase spellings |
| Whitespace and `/` inside tags | Browsers accept tabs, newlines, form feeds, and stray slashes in tag syntax | Rules expecting a single space before an attribute name |
| Unquoted / differently quoted attribute values | Browsers accept unquoted, single-quoted, and backtick-adjacent legacy forms inconsistently | Rules that pattern-match one quoting style |
| Entity and character-reference forms in attributes | Browsers decode references in attribute values in defined contexts | WAF that inspects the raw attribute text only |
| Nulls and control characters in markup | Parser error-recovery discards or ignores some of them | Error-recovery differences are the browser equivalent of a normalisation gap |
| Alternate executable contexts | Same data reflected into HTML, attribute, script-string, URL, and JSON-in-HTML contexts needs different proof payloads per context | A rule tuned for one context's spelling misses another context entirely |

JSON / XML / framework parsers:

| Mutation | Parser behaviour | Note |
|---|---|---|
| Duplicate keys with different case | Some parsers fold key case, most do not; frameworks binding case-insensitively may merge them | Combines the case and pollution differentials in one test |
| Unicode escapes inside strings | JSON parsers must decode `\uXXXX` escapes | A WAF matching raw JSON text sees the escape, the application receives the decoded character |
| Trailing commas, comments in JSON | Strict parsers reject; lenient parsers (and some config-style parsers) accept | Acceptance difference can move a value between "unparseable, skipped" and "parsed, bound" |
| XML comments and CDATA around values | XML consumers extract text content through comments/CDATA boundaries differently | Signature text split by a comment/CDATA boundary may be reassembled by the consumer |
| Number formats (`1e0`, `+1`, hex in lenient parsers) | Binders coerce numeric spellings to the same value | Relevant when a rule inspects the lexical form of an ID or amount |

## Per-vendor behaviour differences, at class level

Vendors differ less in which attacks they know about
than in deployment shape, default posture, tuning model,
and documented limits. Plan tests from those class-level
facts, and verify every specific against the target's
own documentation and observed behaviour — versions and
defaults change, and marketing pages are not evidence.

| Product class | Deployment shape | Rule / tuning model | Class-level traits a tester plans around |
|---|---|---|---|
| ModSecurity + OWASP CRS (open source) | Module in Apache/nginx-class servers, or in reverse proxies and ingress controllers built on it | Open ruleset, anomaly scoring, paranoia levels, per-rule/per-argument exclusions in local config | The most transparent target class: rules and transformations are public, so lab replication is exact; production differences come from paranoia level, exclusions, and local edits |
| AWS WAF (managed cloud) | Attached to CloudFront, an application load balancer, API Gateway, and similar AWS entry points | Managed rule groups plus operator-written rules; rule-group capacity and per-rule actions (allow/block/count) | Managed groups are opaque and versioned by the vendor; body/header inspection size limits are documented and have changed over time — check the current documented limit for the attached resource type; "count" mode rules are a common source of accidental non-blocking |
| Cloudflare WAF (managed cloud/CDN) | Evaluated at the CDN edge as part of the request pipeline | Vendor managed rulesets (including a CRS-derived set), plus operator firewall rules in an expression language | Edge evaluation means cache, page rules / configuration rules, and per-zone settings interact; rule actions include managed challenges as well as block, so a "pass" may be a challenge decision, not an inspection miss |
| Azure WAF (managed cloud) | On Application Gateway or Front Door | CRS-based managed rulesets (and a Microsoft bot/threat-intelligence set on some tiers), per-policy exclusions | Two hosting shapes (gateway vs global edge) behave differently in logging, limits, and defaults; policy can be per-listener/per-site on gateways, so coverage can vary by hostname on the same backend |
| F5 BIG-IP ASM / Advanced WAF and NGINX App Protect (appliance / software) | Dedicated appliance or software module, often in positive-security deployments | Learned or declared application security policies, signatures plus parameter/value models, file-type and URL models | Positive-model behaviour dominates: spelling mutations underperform, unmodelled parameters/flows overperform; policy learning mode and "staging" states for new signatures are recurring sources of gaps |
| Imperva (managed cloud / appliance) | Cloud reverse proxy or on-premises gateway | Vendor signatures plus site-specific policy, strong default block pages historically | Long-standing product with distinctive default artefacts that fingerprinting tools know well; customised deployments remove most of them |
| Akamai (managed CDN security, Kona/App & API Protector class) | Evaluated at the CDN edge under a versioned security configuration | Vendor rule groups with activation staged through configuration versions | Versioned activation means different edges can briefly run different rule versions; match groups and API-focused protections are configured per property, so per-host variance is expected |
| Google Cloud Armor (managed cloud) | Attached to global load balancers | Preconfigured (CRS-derived) rules, custom expressions, adaptive protection / rate limiting tiers | Rule sensitivity levels on preconfigured rules mirror the paranoia-level trade-off; preview mode is the monitor-mode equivalent to rule out |
| Fastly / other edge-compute WAFs | Rules or custom logic executed in edge compute (VCL/Wasm-style) in front of origin | Vendor managed rules plus customer edge code | Customer-written edge logic is itself part of the inspection surface: ordering between edge code, caching, and WAF rules is deployment-specific |
| Generic ingress / service-mesh WAFs | Sidecar or gateway filter in Kubernetes-class environments (often ModSecurity-derived or expression-based) | Helm/config-map driven rules and exclusions | Configuration drift between replicas and environments is the dominant gap class; staging and production policies frequently diverge |

How to use this table without abusing it:

- Use it to choose which test families to run first
  (positive model → coverage tests; CRS → lab-exact
  replication; edge → per-host and cache tests). Never
  use it as the finding: the finding is what the target
  actually did, evidenced by requests and responses.
- Do not quote specific rule IDs, default thresholds, or
  size limits for a vendor unless you verified them in
  the vendor's current documentation during the
  engagement or observed them on the target. Defaults
  change between versions and tiers.
- Expect hybrid stacks: a CDN WAF in front of an origin
  ModSecurity instance in front of an application-level
  filter is common. A bypass of the outer layer that the
  inner layer catches is a partial result; report the
  layers separately.
- Managed-rule updates roll out on the vendor's schedule.
  A bypass confirmed last quarter may be closed by a
  ruleset update with no client action — one more reason
  retests must re-establish the baseline from scratch.

## False-positive-driven tuning abuse

The most durable real-world bypasses are rarely exotic
encodings. They are the exclusions and relaxations an
operator added to stop false positives from breaking the
business. Testing this surface means testing the tuning
history, not the engine.

### How tuning debt is created

| Operational pressure | Typical tuning response | Residual gap it creates |
|---|---|---|
| A rich-text editor, CMS, or support tool legitimately submits markup/code-like text | Exclude XSS/SQLi rules for that parameter, path, or the whole endpoint | The excluded parameter is now an uninspected channel into the same backend code — test whether user-controlled data beyond the editor's field reaches it |
| A file-upload flow trips body-size or content rules | Raise limits or exempt the upload path | Oversized-body and multipart differentials concentrate exactly on the exempted path |
| A third-party integration sends unusual headers/encodings | Allow-list the partner's path, source, or user agent | Spoofable discriminators (user agent, a static header) extend the exemption to anyone |
| An API client breaks under a positive-model policy | Put new endpoints/parameters into learning or log-only mode | Permanently unmodelled surface if nobody promotes the policy back to blocking |
| Seasonal traffic / a launch breaks under anomaly thresholds | Raise the anomaly threshold or lower the paranoia level globally | Every payload's budget grows; previously blocked mid-severity chains now pass |
| A scanner-heavy week floods the team with alerts | Switch noisy rules to count/log, intending to revisit | "Temporarily" non-blocking rules are a standing bypass for the classes they covered |
| A managed-rule update breaks a flow | Pin the old ruleset version or disable the new rule group | The deployment freezes at a known, publicly documented rule state |

### How to test tuning gaps (with authorisation)

1. Ask first. Exclusion lists, policy change history,
   and WAF logs (client-provided) reveal most tuning
   gaps faster and more safely than blind probing.
   Document review is a legitimate bypass-discovery
   method; record it as such.
2. Map exempted surface from behaviour: endpoints where
   the blocked baseline unexpectedly passes are
   candidates. Confirm with a benign control on the same
   endpoint before treating a pass as an exemption.
3. Test whether an exemption is scoped the way the
   operator believes: parameter-level vs endpoint-level
   vs content-type-level. An exclusion written for one
   field frequently applies to the whole request in
   engines whose exclusion granularity is coarse.
4. Test discriminator spoofing only where the
   discriminator is client-controlled (user agent, a
   custom header, a cookie). Source-IP allow-lists are
   not spoofable in the same way; do not claim they are.
5. Report tuning findings as configuration findings with
   the business reason attached: "this exclusion exists
   because the editor needs markup; the fix is a scoped
   exclusion plus server-side sanitisation, not removing
   the exclusion and breaking the editor."

### The defensive mirror

- Every exclusion should name an owner, a reason, and a
  review date. Indefinite, unowned exclusions are the
  finding, even before any payload is sent.
- Prefer the narrowest exclusion the engine supports
  (rule + argument + path), and re-test the excluded
  flow at application level after tuning.
- Alert on traffic through exclusions, rather than
  treating excluded traffic as invisible.

## Systematic bypass search: methodology

Ad-hoc payload lists fail because the search space is a
product of layers × transforms × positions. The method
below keeps the search small by eliminating whole
families with single experiments.

### Step 1 — Fix the oracle before mutating anything

| Oracle type | Use when | Strength | Weakness |
|---|---|---|---|
| Reflected marker | The app echoes input | Proves the exact decoded value the app received | Only exists on some flows |
| Stored value review | Input is saved and viewable (profile fields, comments, admin views) | Proves decode + storage semantics | Slower; needs a second request/account |
| Error differential | Payload forms trigger distinct backend errors | Proves the backend parsed the construct | Error pages may be generic behind the same stack |
| Timing (short, bounded delay) | Blind contexts | Works without any output | Noisy; use small delays, repeat, and compare against a control median |
| Single controlled callback | Blind execution/SSRF-adjacent proof | Unambiguous when it fires | Needs tester-owned infrastructure; one callback suffices |
| WAF log / reference ID (client-shared) | Always, when available | Identifies the exact rule and transform state | Depends on client cooperation and log retention |

No oracle, no bypass claim. If none of the above can be
established for an endpoint, the correct deliverable is
"inspection behaviour characterised, backend effect
undeterminable on this surface" — not a guessed bypass.

### Step 2 — Build the elimination matrix

Run one benign experiment per family first. Each result
deletes a branch of the search tree:

| # | Experiment (benign) | If observed | Eliminates / directs |
|---|---|---|---|
| 1 | Echo a percent-encoded benign value | App shows decoded form | Confirms one decode; test double encoding next |
| 2 | Echo a double-encoded benign value | App shows single-encoded form | A second decode exists somewhere; encoding family is live |
| 3 | Echo a double-encoded benign value | App shows the double-encoded form literally | No second decode; encoding family is dead for this flow — stop spending requests there |
| 4 | Send duplicate benign parameters | App uses last value | Pollution tests target the first position for WAF-only inspection |
| 5 | Send the same body under two content types | App binds fields under both | Content-type family is live |
| 6 | Send the marker in the last field of a growing body | Block disappears past a size point | Buffer-limit family is live; find the boundary precisely |
| 7 | Send path variants (`//`, dot segments, encoded slash) to a known route | Route resolves under variants | Path-normalisation family is live |
| 8 | Send keyword-case and comment variants in a lab replica of the backend | Backend grammar accepts the variant | Mutation family is grammatically valid; only then test it against the WAF |

### Step 3 — Mutate on a ladder, one axis at a time

Axes, in the order that is cheapest to test and most
often decisive:

1. Position (parameter → header → cookie → path → body
   field → later duplicate).
2. Encoding depth (raw → single → double).
3. Content type / representation (form → JSON → XML →
   multipart).
4. Lexical mutation (case → whitespace → comments →
   equivalent operators, per the target grammar).
5. Framing (chunking, size, method, HTTP version).
6. Combinations of the single-axis winners only.

After every request, record four fields: request ID in
your log, axis changed, WAF verdict, backend verdict
(from the oracle). A variant with WAF-pass and no backend
effect is discarded immediately — it is a spelling the
backend also ignores.

### Step 4 — Minimise and stabilise

- Remove transforms from the winning variant one at a
  time; the bypass is the smallest set that still works.
- Re-run the minimised variant three times, and the
  baseline once more in the same session, to exclude
  caching, node drift, and rule-update races.
- If results differ between runs, investigate before
  reporting: multiple edge nodes on different rule
  versions, a cache serving the benign control, or
  rate-based behaviour are the usual explanations.

### Worked example 1 — SQL injection class, double decode + versioned comment

Scenario (lab-verified semantics, then production test):
a search parameter reaches a MySQL-family database; the
application framework decodes percent-encoding twice in
its request handling (confirmed by oracle experiment 2).

| Step | Request variant (conceptual) | WAF verdict | Backend verdict | Conclusion |
|---|---|---|---|---|
| Baseline | Plain keyword payload with spaces | Blocked (403 + reference ID) | Not reached | Baseline established |
| Control | Benign text, same length/structure | Passes | Normal results | Block is content-based, not size/route |
| A | Single percent-encoding of spaces | Blocked | Not reached | WAF decodes once before matching |
| B | Double percent-encoding of the whole payload | Passes | App receives single-encoded text; query unaffected | Decode counts differ but the database never sees decoded SQL — not yet a bypass |
| C | Double encoding + payload arranged so the framework's second decode produces valid SQL using a versioned comment as a separator | Passes | Controlled error / bounded timing proof from the database | Bypass pair proven: WAF saw inert text, framework + database executed the construct |
| Minimised | Only the characters the second decode must produce are double-encoded; the rest plain | Passes | Same proof | Final evidence form |

Lesson: step B is the classic false success. The bypass
existed only when the decode chain was traced all the
way to the database grammar, not just past the WAF.

### Worked example 2 — XSS class, content-type confusion

Scenario: a profile field is reflected in HTML; JSON API
and form posts reach the same update handler.

| Step | Variant | WAF verdict | Backend verdict | Conclusion |
|---|---|---|---|---|
| Baseline | Markup payload via form post | Blocked | Not reached | Form path is inspected |
| Control | Benign markup-like text (legitimate angle brackets in a name field) | Blocked | Not reached | Rule is broad on this path; note false-positive pressure as context |
| A | Same payload, mixed-case tags, form post | Blocked | Not reached | Engine is case-insensitive here; case family dead |
| B | Same update as a JSON body to the API route | Passes | Value stored literally, renders inert (output-encoded in the API's own views) | Pass without effect on this view — not a bypass |
| C | Same JSON update, value then viewed in the legacy HTML profile page that reflects without encoding | Passes | Payload executes in the test browser | Bypass is a pair: uninspected representation in, unsafe rendering context out; report both halves |

Lesson: the vulnerability was the rendering context;
the WAF gap was representation coverage. Fixing only the
rule leaves the next representation open.

### Worked example 3 — Path traversal class, path normalisation order

Scenario: a download endpoint takes a file name; the
edge inspects the raw path, the origin resolves dot
segments after decoding.

| Step | Variant | WAF verdict | Backend verdict | Conclusion |
|---|---|---|---|---|
| Baseline | Plain `../` sequence in the parameter | Blocked | Not reached | Signature present |
| A | Single-encoded slashes | Blocked | Not reached | WAF decodes before matching |
| B | Encoded dot characters with plain slashes | Passes | Application rejects: its router already normalised and the value fails validation | Pass, no effect — discard |
| C | Double slash + encoded dot-segment combination that the edge collapses differently from the origin | Passes | Benign marker file (tester's own file placed for the test, outside the download root) is returned | Normalisation-order gap proven with a harmless target file |
| Retest | Same variant after the client aligns edge normalisation with the origin | Blocked | Not reached | Fix verified; close with the pair recorded |

> [!WARNING]
> Lesson: only a tester-planted marker file is an ethical proof target for traversal. Never prove traversal by reading real system files or other users' data.

### Recording template for a bypass search

| Field | Content |
|---|---|
| Endpoint / parameter | Exact path, method, parameter, account role |
| Vulnerability class + lab proof | Where the semantics were verified without the WAF |
| Oracle | Which oracle, and the control result |
| Baseline | Request/response IDs, WAF verdict, reference ID |
| Experiments run | Elimination-matrix rows attempted, with outcomes (including negatives) |
| Winning variant | Minimal transform set, in order |
| Backend proof | Marker / error / timing / callback evidence with timestamps |
| Stability | Repetitions, nodes/hosts observed, cache state |
| Layer diagnosis | Which pipeline stage disagrees with which backend stage |
| Fix suggestion | Application fix first, normalisation/rule fix second |
| Retest result | Date, baseline re-established, variant verdict |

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


## Sources & references

Authoritative references for the inspection-pipeline, rule-engine,
and normalisation material in this skill. Vendor and project
documentation is the authority for product behaviour; the OWASP
material is the authority for the defensive model.

- OWASP — ModSecurity Core Rule Set (CRS) project. Anomaly scoring,
  paranoia levels, and the rule categories (protocol, SQL injection,
  XSS, file inclusion) behind the rule-engine discussion.
  https://owasp.org/www-project-modsecurity-core-rule-set/
- OWASP — Web Security Testing Guide. Testing methodology authority,
  including configuration and input-validation testing that frames
  WAF evaluation as a compensating control, not a fix.
  https://owasp.org/www-project-web-security-testing-guide/
- OWASP Cheat Sheet Series — SQL Injection Prevention Cheat Sheet.
  Parameterization as the application fix the WAF can only shield
  temporarily. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
- OWASP Cheat Sheet Series — Cross-Site Scripting Prevention Cheat
  Sheet. Output encoding and context handling behind the XSS class
  examples. https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html
- RFC 9110 — HTTP Semantics. Field syntax, content negotiation, and
  message framing rules that parser-differential tests probe.
  https://www.rfc-editor.org/rfc/rfc9110
- RFC 9112 — HTTP/1.1. Message parsing, chunked transfer coding, and
  request-smuggling-relevant framing requirements.
  https://www.rfc-editor.org/rfc/rfc9112
- WHATWG — URL Standard. The parsing and percent-encoding rules that
  decide what a decoded path or query actually means downstream.
  https://url.spec.whatwg.org/
- CWE-444 — Inconsistent Interpretation of HTTP Requests (HTTP
  Request/Response Smuggling). MITRE. The weakness definition for
  framing differentials between front-end and back-end parsers.
  https://cwe.mitre.org/data/definitions/444.html
- CWE-436 — Interpretation Conflict. MITRE. The general weakness
  class for components disagreeing on the meaning of the same input,
  which is the layer diagnosis every bypass finding must name.
  https://cwe.mitre.org/data/definitions/436.html
- PortSwigger Web Security Academy — SQL injection and cross-site
  scripting. Lab-backed treatment of the underlying vulnerability
  classes whose reachability through a WAF this skill tests.
  https://portswigger.net/web-security/sql-injection

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-waf-bypass - payload mutation engine.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_waf_bypass.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py waf-bypass --help
```

Sinopsis: `usage: offensive_waf_bypass [-h] [--payload PAYLOAD] [--url URL] [--only [ONLY ...]] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py waf-bypass --payload 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py waf-bypass --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--payload PAYLOAD` | — |
| `--url URL` | URL dengan FUZZ |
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
