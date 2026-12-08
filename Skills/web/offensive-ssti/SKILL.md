---
name: offensive-ssti
description: Identify and exploit server-side template injection in authorized tests: fingerprint the template engine, escape its sandbox, and build proof-of-concept RCE chains without destructive payloads.
---

# Server-Side Template Injection

Find where user input is compiled as a template instead of treated as data, fingerprint the engine behind it, and prove code execution with the smallest safe demonstration.

## Overview

Server-Side Template Injection (SSTI) occurs when an application embeds user input directly into a template that is then rendered by a template engine, instead of passing the input as data to a precompiled template. The distinction is fundamental:

- Safe pattern: `render("Hello {{ name }}", name=user_input)` — the input is a value; the engine escapes and prints it.
- Vulnerable pattern: `render("Hello " + user_input)` — the input becomes template source; anything the template language can express, the attacker can express.

Template languages are far more powerful than they look. Most provide expression evaluation, attribute access, filters, and some path to the host language's object model. From a single injection point, a tester can typically progress through arithmetic evaluation, object-graph traversal, sandbox escape, and finally operating-system command execution. SSTI therefore rates alongside SQL injection and deserialization in severity: confirmed SSTI with an RCE chain is usually a critical finding.

SSTI hides in places that do not look like "templates" at all: email and notification bodies the user can edit, PDF and report generators, CMS page builders, invoice and label formats, error pages that reflect input, name fields rendered into greetings, and any feature offering "personalisation" with placeholder syntax. The engine is frequently invisible from the outside, which is why this skill treats fingerprinting as a first-class phase: the correct payload for Jinja2 is inert text in Twig, and blind guessing wastes the engagement and pollutes logs.

All exploitation in this skill stops at proof-of-concept: evaluate an arithmetic marker, read a harmless identifier (an environment name, a version string, a non-sensitive config key), or run a benign command such as `id` or `whoami` where the scope permits. No destructive payloads, no persistence, no data extraction beyond the agreed proof.

## When to use

Use this skill when:

- Input is reflected inside a rendered page, email, PDF, or message and the reflection point might be a template rather than static text.
- A feature lets users write or customise templates directly: email campaigns, invoice formats, report builders, CMS themes, notification templates, or signature generators.
- Error messages from the target mention a template engine, a template file, or a rendering exception.
- A probe such as `{{7*7}}` returns `49` — or returns an error that itself reveals engine behaviour.
- Code review shows string concatenation or formatting feeding a template render call, or a `render_string` / `from_string` / `compile` API receiving request data.
- A WAF or filter blocks obvious template syntax and you are engaged to test whether the injection is still exploitable through encoding or alternative syntax.
- You are validating a claimed SSTI fix: input moved to a data parameter, a sandboxed engine enabled, or dangerous attributes blocked.

Do not use this skill to test template features on systems outside the written scope, or to run payloads that modify data, spawn shells, or persist access. Proof means proof; the chain stops at demonstration.

## Authorization & scope

Complete this gate and record it before sending the first probe. Template probes are active tests and belong in engagement notes like any other.

| Field | What to record |
|---|---|
| Target | Exact applications, endpoints, and features in scope, including email/PDF generation paths |
| Scope | Which input fields may be probed, and which environments (production vs. staging) are approved for exploitation-level proof |
| Permission | Written authorization: client, engagement reference, dates, named approver |
| Proof ceiling | The maximum demonstration allowed: arithmetic only, config read of named non-sensitive keys, or a benign OS command (`id`, `whoami`, `hostname`) — agreed in advance |
| Prohibited actions | No reverse shells, no file writes, no data modification, no reading of secret stores or credential files, no lateral movement |
| Accounts | Test accounts to use; whose mailbox or tenant receives generated emails/PDFs during testing |
| Data handling | How captured output is stored, and confirmation that no real user data will be pulled through the injection |
| Stop conditions | Application instability, unexpected access to real secrets, or any effect beyond the proof ceiling |
| Reporting channel | Recipient, format, and escalation path for critical findings |

Rules that apply throughout:

- Authorized use only. SSTI exploitation on systems you are not contracted to test is computer misuse in most jurisdictions.
- Prefer the lowest proof that establishes the class: arithmetic evaluation proves injection; object traversal proves engine access; one benign command proves RCE. Do not climb higher than the agreed ceiling.
- If a payload unexpectedly returns real secrets (full config dumps, credential files), stop, record only that the exposure occurred and its category, and notify the client through the agreed channel. Do not copy the secrets into your notes.
- Generated content (emails, PDFs, pages) created during testing goes only to test accounts and test recipients.
- One variable at a time during fingerprinting: ambiguous results usually mean two things changed at once.

## Workflow

### Phase 1 — Find candidate injection points

1. Inventory every place user input is rendered back: profile names in greetings, search-result headings, error pages, email subject and body editors, invoice and label templates, report titles, PDF generators, CMS content, webhook payload templates, and chat or notification personalisation.
2. Note which inputs are rendered immediately, which are stored and rendered later (second-order SSTI), and which are rendered in a different medium (email, PDF) where you must check a mailbox or a downloaded file to see the result.
3. Record for each candidate: endpoint, parameter, rendering context (HTML page, plain-text email, PDF, JSON field), and how you observe the output.

### Phase 2 — Detect injection with polyglot and arithmetic probes

1. Send a neutral marker string first and confirm where and how the input is reflected (escaped, truncated, or verbatim).
2. Send a template polyglot that exercises several engines at once, for example a string combining `{{...}}`, `${...}`, `#{...}`, and `<%= ... %>` arithmetic forms, and observe which parts evaluate, which print literally, and which error.
3. Follow with single-engine arithmetic probes: `{{7*7}}`, `${7*7}`, `#{7*7}`, `<%= 7*7 %>`, `{{7*'7'}}`. A result of `49` (or `7777777` for the string-multiplication form) confirms expression evaluation.
4. Distinguish SSTI from client-side template rendering (frameworks that evaluate in the browser) by checking whether the evaluation appears in the server's raw response before any JavaScript runs.
5. If probes print literally, do not conclude safety yet: the input may be rendered in a context that needs a different delimiter, or evaluation may happen in a second rendering pass. Move to Phase 3's error-based checks before ruling the point out.

### Phase 3 — Provoke and read errors

1. Send malformed template syntax (unclosed delimiters, invalid expressions, unknown filters) and capture full error output. Engines often identify themselves in exceptions: class names, package paths, template line numbers, and "syntax error in template" phrasing are fingerprints.
2. Trigger type errors deliberately (for example, arithmetic on an undefined variable) and compare messages across candidate inputs.
3. Check whether error verbosity differs between environments and note any stack trace that names the engine, its version, or the host framework.
4. Record every distinct error verbatim in your notes; fingerprinting in Phase 4 depends on exact wording.

### Phase 4 — Fingerprint the engine

1. Apply the decision probes in the fingerprinting tables: delimiter style, string multiplication behaviour, comment syntax, and filter syntax each split the engine space.
2. Confirm with an engine-specific feature probe (a filter, function, or attribute that exists in only one candidate engine).
3. Identify the host language and framework as well as the engine; the RCE chain depends on the language's object model, not just the template syntax.
4. Note sandbox status: some engines (or configurations) restrict attribute access. Behaviour such as blocked dunder access or missing builtins tells you a sandbox is present and shapes Phase 6.

### Phase 5 — Explore the object graph safely

1. From the injection point, evaluate harmless introspection: the type of the rendering context, a non-sensitive configuration value, the engine version, or the application's name.
2. Map which attribute-access styles work: dot access, bracket access, `attr()`-style filters, and getter methods. Filters often block one spelling while allowing another.
3. Identify reachable dangerous primitives conceptually — classes, functions, or helpers that could lead to command execution — but execute only up to the agreed proof ceiling.
4. If output is not returned (blind SSTI), establish an oracle: conditional output differences, error/no-error, or response timing driven by a template-side sleep or heavy computation, kept small enough to avoid degrading the target.

### Phase 6 — Build the proof-of-concept chain

1. Assemble the shortest chain from injection to the agreed proof: typically expression -> object traversal -> dangerous class or function -> benign command or identifier read.
2. Where a sandbox blocks the direct route, apply the escape families in Techniques: alternative attribute spellings, filter-based access, string concatenation to rebuild blocked names, and engine-specific helper functions.
3. Test the chain in the least privileged context first if several exist; a chain that works in an admin-only template editor and one that works in a public name field are different severities.
4. Keep the final payload deterministic and side-effect free: fixed marker output, no writes, no network calls, no sleeps beyond a minimal oracle delay.

### Phase 7 — Confirm, bound, and document

1. Re-run the final proof payload three times to confirm reliability and capture raw request/response pairs.
2. Record the exact engine, version if known, sandbox status, and every step of the chain with the payload used at each step.
3. State the impact honestly: what was demonstrated, and what a full attacker chain could reach, clearly labelled as potential.
4. Note which inputs, endpoints, and rendering contexts share the vulnerable pattern so the client can fix the class, not just the instance.

### Phase 8 — Retest after remediation

1. Re-run the detection probes and the full proof chain against the fixed build.
2. Test the neighbouring bypasses (alternative delimiters, encodings, attribute spellings) to confirm the fix addresses the class.
3. Confirm legitimate template functionality still works for real users, so the fix did not simply break the feature.

## Techniques

### Detection probes

| Probe | What it tests | Positive signal | Notes |
|---|---|---|---|
| `{{7*7}}` | Jinja2, Twig, Nunjucks, Liquid-style engines | `49` in output | Literal output means this delimiter family is not evaluating here |
| `${7*7}` | Freemarker, Thymeleaf, EL, Velocity-adjacent syntax | `49` in output | Also used by client-side frameworks; verify server-side evaluation |
| `#{7*7}` | Ruby ERB-adjacent interpolation, Pug/Jade, some Java engines | `49` in output | In some engines `#{}` is string interpolation only, not full expressions |
| `<%= 7*7 %>` | ERB, EJS, JSP expression tags | `49` in output | Scriptlet-style tags indicate a powerful engine with direct language access |
| `{{7*'7'}}` | String repetition semantics | `7777777` (Python-backed) vs `49` (PHP-backed Twig) | Classic Jinja2-vs-Twig discriminator |
| `{7*7}` or `%{7*7}` | Smarty and miscellaneous engines | `49` in output | Smarty uses single braces; collisions with CSS/JSON in the page are common |
| `{{config}}` style context probe | Access to the rendering context object | Application configuration or object representation printed | Attempt only after injection is confirmed; treat returned data under the scope's data rules |
| Unclosed delimiter `{{` | Error-based fingerprinting | Engine-specific syntax error | Error text often names the engine outright |
| Unknown filter `{{x\|no_such_filter}}` | Filter namespace existence | "Unknown filter" error naming the engine's filter set | Error wording differs sharply between engines |
| Comment probe `{# comment #}` vs `{{/* */}}` styles | Comment syntax | Comment removed from output vs printed literally | A cheap discriminator early in fingerprinting |

### Engine fingerprinting matrix

| Engine | Language | Delimiters | String multiply `7*'7'` | Distinguishing features | Sandbox notes |
|---|---|---|---|---|---|
| Jinja2 | Python | `{{ }}`, `{% %}`, `{# #}` | `7777777` | Filters with `\|`, `attr()` filter, rich builtin set | SandboxedEnvironment blocks unsafe attributes; plain Environment does not |
| Twig | PHP | `{{ }}`, `{% %}`, `{# #}` | `49` | `_self` context, `{{ dump() }}` in debug, filters like `join`, `replace` | Sandbox extension exists but is opt-in and policy-driven |
| Nunjucks | JavaScript (Node) | `{{ }}`, `{% %}` | Errors or coerces per JS semantics | Jinja-like syntax on a JS object model; `range`, `cycler` globals | No real sandbox by default; JS object graph reachable |
| Liquid | Ruby / many ports | `{{ }}`, `{% %}` | Not applicable (no such operator) | Deliberately limited: no arbitrary attribute traversal | Designed to be safe for user templates; true SSTI impact is limited unless drops expose dangerous objects |
| Freemarker | Java | `${ }`, `<# >` | Type error | `?builtin` syntax (`?upper_case`, `?api`), `.data_model`, strong typing errors | `?api` and class exposure depend on configuration; SAFER_RESOLVER settings matter |
| Velocity | Java | `$var`, `#directive` | Type error | `#set`, `#foreach` directives, `$class` introspection paths | Class-field access restrictions are configuration-dependent |
| Thymeleaf | Java | `${ }`, `#{ }`, `th:` attributes | Type error | SpringEL expressions; `__${...}__` preprocessing syntax | Expression restrictions tightened across versions; version matters |
| ERB | Ruby | `<%= %>`, `<% %>` | String repetition works Ruby-style | Full Ruby in scriptlets; `<% %>` executes without output | No sandbox; injection is effectively direct code execution |
| EJS | JavaScript (Node) | `<%= %>`, `<% %>` | JS semantics | Full JavaScript in scriptlets | No sandbox; treat as direct code execution |
| Pebble | Java | `{{ }}`, `{% %}` | Type error | Jinja-like syntax, Java object model, strict variable mode option | Method access restricted by default more than Jinja2 |
| Smarty | PHP | `{ }`, `{* *}` comments | PHP semantics | `{php}` tags on old versions, modifiers with `\|` | Security mode exists; version and configuration decide exposure |
| Handlebars | JavaScript / many | `{{ }}` | Not applicable | Helpers, `{{#each}}`; prototype-access restrictions in modern versions | Designed for logic-less templates; escapes usually involve helper or prototype abuse rather than classic SSTI |
| Mako | Python | `${ }`, `<% %>` | Python semantics | Full Python in control lines | No sandbox; direct code access |
| Django Templates | Python | `{{ }}`, `{% %}` | Not applicable | Deliberately restricted: no arbitrary attribute calls, filters only | Classic RCE chains generally fail by design; impact usually limited to information disclosure via context objects |

### Reading the fingerprint results

| Observation | Likely conclusion | Next probe |
|---|---|---|
| `{{7*7}}` -> `49`, `{{7*'7'}}` -> `7777777` | Jinja2 or another Python engine | Engine-specific filter probe; check for sandbox behaviour |
| `{{7*7}}` -> `49`, `{{7*'7'}}` -> `49` | Twig | Twig-only function probe; check debug/dump availability |
| `${7*7}` -> `49`, errors mention `.ftl` or FreeMarker classes | Freemarker | Builtin syntax probe such as `?upper_case` on a string |
| `<%= 7*7 %>` evaluates | ERB, EJS, or JSP family | Language-specific literal or function to split Ruby vs JavaScript vs Java |
| All probes literal, errors reveal nothing | Input may be data-bound (safe), rendered client-side, or rendered in a second pass | Stored/second-order check: save the input and view every place it is later rendered |
| Probes evaluate but attribute access is blocked | Sandboxed engine configuration | Sandbox-escape families below; impact may cap at information disclosure |
| Evaluation only inside an admin template editor | Intentional template feature | Assess as a privilege issue: can lower-privileged users reach it, and is the sandbox adequate? |

### Jinja2 exploitation path (proof level)

| Step | Technique | Purpose | Proof-level stopping point |
|---|---|---|---|
| 1 | Arithmetic and string probes | Confirm evaluation and Python semantics | `49` / `7777777` observed |
| 2 | Context introspection | Print a harmless context value (application name, a non-secret config key) | One benign value returned |
| 3 | Attribute traversal | Walk from a string or object literal through class and subclass relationships toward a useful class | Reach a known class name and print its name only |
| 4 | Function access | Locate a function with an execution or file capability via the traversed classes | Identify the callable; do not yet invoke beyond step 5 |
| 5 | Benign execution | Invoke with a harmless argument: `id`, `whoami`, or reading a non-sensitive version file | Command output marker captured |
| 6 | Sandbox check | If SandboxedEnvironment is active, note which attributes are refused | Record the refusal messages as evidence the sandbox works or leaks |

Attribute-access variants to try when the direct spelling is filtered: dot access, bracket access with a string key, bracket access with a concatenated string, the `attr()` filter, `request`-object mediated access in Flask contexts, and getter-style method names. Change one spelling at a time and log which the filter stops.

### Twig exploitation path (proof level)

| Step | Technique | Purpose | Proof-level stopping point |
|---|---|---|---|
| 1 | Arithmetic probes with Twig semantics | Confirm engine family | `{{7*'7'}}` returns `49` |
| 2 | Context enumeration | Use `_self` and environment references to identify the Twig environment object | Environment class name printed |
| 3 | Filter/function abuse | Abuse a filter that accepts callbacks or a function that loads templates from strings | Load a marker template that prints a fixed string |
| 4 | Registration primitives | Where reachable, engine methods that register custom filters or functions backed by PHP callables | Register a harmless marker only |
| 5 | Benign execution | If a PHP callable chain is established, invoke a benign function such as one returning the PHP version | Version string captured |
| 6 | Sandbox policy review | If the sandbox extension is enabled, test whether its whitelist permits the chain anyway | Record which policy entries allowed or blocked each step |

### Java engine paths (Freemarker, Velocity, Thymeleaf)

| Engine | Known primitive families | Proof-level demonstration | Key configuration questions |
|---|---|---|---|
| Freemarker | `?api` on objects, utility classes reachable from the data model, template-loading APIs that accept strings | Print a class name or evaluate a benign utility function | Is `api` builtin enabled? Which class resolver is configured? Are utility objects in the model? |
| Velocity | Class introspection through `$class`-style references, field access on reachable objects | Print a reachable object's class name | Are ClassField-style restrictions enabled? Is a secure uberspector in use? |
| Thymeleaf | SpringEL evaluation, preprocessing expressions `__${...}__`, fragment and utility objects | Evaluate a benign SpringEL expression returning a constant or version value | Which Thymeleaf/Spring versions? Are expression restrictions from later versions in force? |
| Pebble | Method invocation on model objects, engine extension points | Invoke a harmless getter on a model object | Is strict-variables mode on? Which methods does the default policy allow? |

### JavaScript engine paths (Nunjucks, EJS, Handlebars)

| Engine | Primitive families | Proof-level demonstration | Notes |
|---|---|---|---|
| Nunjucks | JS object traversal: `constructor` chains from literals toward function constructors | Reach and print a constructor's name; evaluate a constant expression through it | Mirrors prototype-based chains; keep the final step at a constant or `process.version`-style identifier only if scope permits |
| EJS | Direct JavaScript in scriptlets | A benign expression printing a fixed marker or the runtime version | No sandbox exists; the finding is RCE by design once injection is proven |
| Handlebars | Helper abuse, prototype-access edge cases in older versions | Evaluate a helper-based marker | Modern versions block prototype access by default; version identification is essential |

### Sandbox escape families

| Family | Idea | Works against | Signal |
|---|---|---|---|
| Alternative attribute spelling | Same attribute reached via brackets, `attr()` filters, or getters instead of dots | Filters that pattern-match dot-dunder strings | Attribute resolves under one spelling only |
| String reconstruction | Build blocked names by concatenation, character codes, or format operations | Keyword blocklists for names like `__class__` or `subclasses` | Reconstructed name evaluates where the literal was refused |
| Filter-mediated access | Use engine filters that internally perform attribute or item access | Sandboxes that block syntax but not filter internals | A filter returns the attribute the syntax could not |
| Context-object leverage | Reach powerful objects already in the rendering context (request objects, application objects, environment objects) | Sandboxes that restrict literals but expose a rich context | A context object's class name prints successfully |
| Error-page second pass | Inject into a value that an error handler renders again with a different, weaker engine configuration | Split configurations between main and error rendering | Payload inert on the main page evaluates on the error page |
| Encoding and case tricks | Mixed encodings, whitespace variants, comment insertion inside expressions | WAF and naive input filters in front of the engine | Probe passes the filter and still parses in the engine |
| Polyglot payload shapes | Payloads valid in two engines, used where the rendering engine differs by code path | Multi-engine applications (web view vs. email view) | Same stored input evaluates differently across channels |

### Blind SSTI oracles

| Oracle | Construction | Reading |
|---|---|---|
| Boolean output | Conditional expression prints marker A when true, marker B when false | Compare rendered output per condition |
| Error oracle | Expression engineered to error only when a condition holds | Error presence answers one yes/no question per request |
| Timing oracle | Conditional heavy computation or short sleep (kept minimal) | Response-time difference answers the condition; calibrate against baseline jitter |
| Out-of-band oracle | Only where the engine can trigger a network call and scope permits it | A callback confirms evaluation; use marker tokens only, never extracted data |
| Length oracle | Conditional changes output length by a known amount | Byte-count comparison answers the condition |

Blind work is slow and noisy: agree the question budget with the proof ceiling, extract identifiers (engine name, version) rather than bulk data, and stop once the class is proven.

### Distinguishing SSTI from neighbouring classes

| Observation | SSTI | Client-side template injection | Expression-language injection | Plain XSS reflection |
|---|---|---|---|---|
| Where evaluation happens | Server, before the response is sent | Browser, after page load | Server, inside an EL evaluator rather than a full template engine | Nowhere — input is printed, not evaluated |
| Raw response contains | The evaluated result (`49`) | The unevaluated expression | The evaluated result | The literal input |
| Arithmetic probe result | Evaluates | Evaluates only after JavaScript runs | Evaluates | Prints literally |
| Typical next step | Engine fingerprinting and object traversal | DOM-based analysis | EL-specific escape toward the same object model | Context/escaping analysis |
| Decisive test | Disable JavaScript or read the raw response body with `curl` | Same test separates it from SSTI | Error text names an EL implementation rather than a template engine | Probe with a non-template marker and confirm byte-identical reflection |

Misclassification matters: reporting browser-side evaluation as SSTI inflates severity, and reporting EL injection as generic SSTI sends the client to fix the wrong layer.

### Encoding and filter-evasion variants

When a WAF or input filter sits in front of a confirmed or suspected injection point, vary the encoding of the same probe before concluding the point is dead. Change one layer at a time.

| Variant | What changes | What it defeats | Risk / note |
|---|---|---|---|
| URL-encoding of delimiters | `{{` sent as percent-encoded bytes | Filters matching the raw request string while the framework decodes before rendering | Double-encoding usually fails; test single encoding first |
| Unicode homoglyphs in identifiers | Look-alike characters inside attribute or filter names | Keyword blocklists on exact ASCII names | Most engines reject non-ASCII identifiers; a success indicates unusual normalisation |
| Whitespace substitution | Tabs, newlines, or engine comment forms inside expressions | Signature rules expecting exact spacing | Engines differ in which whitespace they accept inside delimiters |
| Comment insertion | Engine comment syntax splitting a blocked keyword | Naive substring filters | Only works where the engine strips comments before parsing expressions |
| Concatenated names | Blocked attribute or filter name built from string pieces | Name-based blocklists | Requires string operations to survive the sandbox |
| Alternative delimiter configuration | Engines with configurable delimiters (some deployments change them) | Testers who only try the default syntax | Look for the custom delimiter in error messages or shipped templates |
| Case variation | Mixed-case filter, function, or tag names | Case-sensitive matchers in front of case-insensitive engines | Most engines are case-sensitive themselves; log which side normalised |
| Nested / double rendering | Payload placed where output is rendered a second time | First-pass data binding that looks safe | The second context (email, export, error page) is the real injection point |

### Engine version identification

Version changes which chains exist. Gather version evidence passively before attempting version-specific primitives.

| Source | What it reveals |
|---|---|
| Error pages and stack traces | Engine and framework versions, file paths, and package names in one shot |
| Static asset fingerprints | Framework version hints from shipped CSS/JS build artefacts |
| Behavioural differences | Features or restrictions introduced in a known release (expression restrictions, prototype protections, sandbox defaults) |
| Response headers and generator meta tags | Framework and sometimes engine version claims — treat as hints, not proof |
| Locally reproduced behaviour | Matching a target's exact error wording against local installs of candidate versions |

Record the version as "confirmed", "indicated", or "unknown" in the finding; chains proven against an indicated version should be described with that uncertainty.

### Impact calibration

| Demonstrated result | Honest severity framing |
|---|---|
| Arithmetic evaluation only, sandbox blocks all traversal | Injection confirmed; impact currently limited — report as high-risk design flaw with capped demonstrated impact |
| Non-sensitive context/config values readable | Information disclosure through SSTI; severity scales with what the context exposes |
| Traversal reaches dangerous classes but execution blocked by sandbox policy | Escape partially proven; report the exact step that failed and the policy that stopped it |
| Benign OS command executed | Full RCE demonstrated at proof level; typically critical |
| Injection only inside a privileged template-authoring feature with a working sandbox | Privilege/sandbox-policy issue; severity depends on who can reach the feature and what the policy permits |
| Blind evaluation with a reliable oracle | Class proven; data access is a matter of effort — rate on the sensitivity of what the oracle can reach, not on extraction speed |

### Where SSTI hides: feature checklist

| Feature | Typical input | Rendering context to check |
|---|---|---|
| Display name / greeting | Profile name fields | Logged-in pages, emails, admin views of the user |
| Email template editor | Subject and body fields | The delivered email in a test mailbox |
| Invoice / receipt generator | Business name, line-item labels, notes | The generated PDF |
| Report builder | Report title, section headings | Exported HTML/PDF reports |
| CMS page or block editor | Page content with placeholder syntax | Published page and preview mode (preview often uses a weaker configuration) |
| Notification templates | Admin-defined message formats | Push, SMS, and in-app copies of the same message |
| Error and 404 pages | Reflected path or query parameter | The raw error response, including stack-trace modes |
| Search results page | The query itself in "results for X" | First response HTML before JavaScript runs |
| Webhook payload templates | Admin-defined body formats | The receiving test endpoint's captured body |
| Print / label formats | Shipping labels, badges, tickets | The print preview and the final rendered artefact |

## Tooling

| Tool | Use in this skill |
|---|---|
| Terminal (bash/zsh) with `curl` | Sending probes with exact control of encoding, capturing raw responses, diffing outputs between probe variants |
| Browser (manual) | Walking stored and second-order flows, checking rendered pages, previews, and downloaded PDFs/emails as a real user would see them |
| Burp Suite via Burp MCP | Replaying candidate requests, mutating one probe element at a time, comparing response lengths and timings for oracle work, and keeping raw request/response evidence |
| Burp Intruder-style automation (via the MCP bridge where available) | Small, controlled probe sets for fingerprinting across parameters; throttle and keep sets small — fingerprinting needs tens of requests, not thousands |
| Local template-engine sandboxes (your own lab installs of Jinja2, Twig, Freemarker, etc.) | Developing and validating a proof chain offline before sending it to the target, so target traffic stays minimal and deterministic |
| `python3` / language REPLs | Testing expression semantics and string behaviours locally to predict target responses |
| Test mailbox and PDF viewer | Observing email- and PDF-context rendering for second-order and off-page injection points |
| Diff tooling (`diff`, `grep`, response-length comparisons) | Separating real evaluation signals from page noise such as timestamps, CSRF tokens, and rotating content |

Tooling notes:

- Build payloads locally first. A chain verified against a local install of the fingerprinted engine arrives at the target nearly finished, which reduces noise and the chance of accidental side effects.
- Keep a probe log: payload, endpoint, response summary, conclusion. Fingerprinting without a log degenerates into guessing.
- Beware response noise: strip dynamic elements (tokens, timestamps, ads) before diffing, or arithmetic markers will drown in false differences.
- Never run public automated SSTI scanners at full aggression against a production target without explicit scope approval; their payload sets include destructive and exfiltrative entries. Curate the subset you send.

## Evidence & reporting

Report each confirmed issue in Evidence -> Finding -> Path format.

### Evidence

- The raw request carrying the detection probe and the response showing evaluation (`49`, `7777777`, or the engine error), with dynamic page noise noted.
- The fingerprinting trail: each discriminating probe and its result, leading to the named engine and version.
- The final proof payload and its output: the benign command result or identifier read, captured verbatim.
- For blind findings, the oracle calibration data: baseline samples, conditional samples, and the decision threshold used.
- The sandbox/filter behaviour log: which spellings and bypasses were blocked and which succeeded.
- Timestamps, test account, and the rendering context (page, email, PDF) for each artefact.

### Finding

State, in plain language:

- The affected feature, endpoint, and parameter, and how user input becomes template source rather than template data.
- The identified engine, version if known, host language, and sandbox status.
- What was demonstrated: evaluation, object traversal, information disclosure, or benign command execution — each labelled demonstrated or potential.
- Severity rationale: SSTI with a working RCE chain is typically critical; sandboxed or information-only results are rated on what was actually reachable.
- The blast radius: every other input or rendering context found to share the pattern.

### Path

The attack path as an ordered chain, for example:

1. Attacker sets a profile display name containing a template expression.
2. The application concatenates the name into a greeting template and renders it with the production engine.
3. The expression evaluates server-side, proving injection.
4. Object traversal from a string literal reaches a class with an execution primitive.
5. A benign command (`id`) executes, proving RCE at proof-of-concept level.
6. (Potential, not performed) The same primitive would allow file access and full application-server compromise at the service account's privilege.

Include remediation direction: pass user input as template data, never as template source; compile templates from trusted sources only; enable the engine's sandbox for any user-influenced template feature and audit its policy; remove dangerous objects from rendering contexts; and treat template-authoring features as code-authoring features, restricted to privileged users.

## Defence notes

- The primary fix is architectural: user input must be data passed to a precompiled template, never concatenated into template source. Audit for `render_string`, `from_string`, `compile`, and string-format-into-template patterns across the codebase, including email and PDF paths.
- Where users legitimately author templates (email campaigns, report builders), use a deliberately restricted engine or configuration: Liquid-style logic-less languages, or the main engine's sandbox with a tight, reviewed policy.
- Enable sandbox modes correctly and test them: Jinja2's SandboxedEnvironment, Twig's sandbox extension with an explicit whitelist of tags, filters, and methods, Freemarker's safer class resolver, Thymeleaf's current expression restrictions. A sandbox that is installed but not enabled, or enabled with a permissive policy, is not a control.
- Minimise the rendering context: pass only the values the template needs. Request objects, application objects, configuration, and ORM entities in the context are the raw material of escape chains.
- Disable dangerous engine features that the feature does not need: template loading from strings, arbitrary filter/function registration, debug dump functions, and `?api`-style introspection in Freemarker.
- Apply output-context defences as a second layer: validate and length-limit fields that are rendered into templates, and monitor for template syntax characters in fields that should never contain them — as detection, not as the primary fix.
- Keep engines and frameworks patched; several SSTI-relevant hardening changes (Thymeleaf expression restrictions, Handlebars prototype protections) arrived as version updates.
- Log rendering exceptions with the template source hash and the acting user; a spike in template syntax errors is a reliable exploitation signal.
- For WAF rules, treat them as a compensating layer only: encoding and spelling variants routinely bypass signature-based blocking of template syntax.

## Common mistakes

- Testing only `{{7*7}}` and declaring the target safe when the engine uses `${}`, `#{}`, or `<%= %>` delimiters.
- Confusing client-side template evaluation (browser frameworks) with SSTI; always verify the evaluation exists in the server's raw response.
- Fingerprinting by payload success alone without the discriminators — Jinja2 and Twig share syntax, and a Jinja2 chain sent to Twig wastes the engagement and mislabels the finding.
- Assuming literal reflection means safety, when the input is stored and rendered later in an email, PDF, or admin view with a different engine.
- Jumping straight to public RCE payloads before fingerprinting: they fail silently on the wrong engine, may contain destructive elements, and breach the proof ceiling.
- Copying a full config dump or credential file into the report when the scope's proof ceiling only required a benign identifier; record the category of exposure instead.
- Ignoring the sandbox question: reporting "RCE" for an engine whose sandbox actually capped the chain at harmless introspection, or the reverse — reporting "sandboxed, low risk" without testing escape spellings.
- Treating an intentional admin template editor as a vulnerability without checking who can reach it and what its sandbox policy allows; the finding may be privilege or sandbox-policy weakness, not injection.
- Forgetting second rendering passes: values rendered once as data can be re-rendered as templates by export, email, or error-handling paths.
- Losing determinism: chains that depend on subclass indexes shift between versions and deployments; record the exact environment where the chain was proven and note fragility honestly.
- Over-extracting through a blind oracle — pulling bulk data character by character when identifying the engine and one identifier would prove the class.

## Self-check

- [ ] Authorization & scope gate completed, including an agreed proof ceiling, before the first probe.
- [ ] Candidate injection points inventoried across immediate, stored, email, PDF, and error-page rendering contexts.
- [ ] Detection used a polyglot plus per-family arithmetic probes, not a single delimiter guess.
- [ ] Server-side evaluation verified in the raw response, excluding client-side rendering as the source.
- [ ] Engine fingerprinted with at least two independent discriminators (for example, string-multiplication semantics plus an engine-specific feature or error).
- [ ] Host language, framework, and sandbox status identified or explicitly recorded as unknown.
- [ ] Proof chain kept at or below the agreed ceiling: benign identifier or `id`/`whoami`-class command only; no shells, writes, or persistence.
- [ ] Any unexpected secret exposure stopped at category-level recording and reported through the agreed channel.
- [ ] Blind results, where used, backed by calibrated oracle data with baselines and thresholds.
- [ ] Bypass and sandbox-escape attempts logged, including the ones that failed.
- [ ] Findings written in Evidence -> Finding -> Path format, with demonstrated impact separated from potential impact.
- [ ] Sibling inputs and rendering contexts checked for the same pattern, and retest steps defined for the fix.
