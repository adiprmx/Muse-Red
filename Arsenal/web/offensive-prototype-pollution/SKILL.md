---
name: offensive-prototype-pollution
description: Prototype pollution testing for authorized JavaScript assessments: detect canary pollution, trace merge and clone sinks, hunt client-side DOM XSS gadgets, and prove server-side bypass and RCE impact. Use when auditing Node.js or browser JavaScript that parses untrusted objects, merges configuration, or applies defaults.
---

# Prototype Pollution

> Systematic, authorized testing for prototype pollution in JavaScript — from the first canary property on `Object.prototype` to a proven gadget, a bypassed check, or a controlled child process.

Prototype pollution is a JavaScript-specific flaw. It happens when attacker-controlled keys are written into an object in a way that reaches the prototype chain itself, rather than staying on the instance the application intended to modify. When `__proto__`, `constructor.prototype`, or an equivalent path is merged, cloned, or assigned without validation, the attacker does not just change one object. They change the defaults every other object in the process inherits.

That property is what makes the class deceptive. The polluted value rarely crashes the request that delivered it. It surfaces later, somewhere else: a missing property suddenly has a value, an options object gains a flag the developer never set, an authorization check reads a default the attacker chose, a template engine renders with an option that was never in the configuration file, or a child process spawns with an environment the code never declared. The vulnerability lives in the merge; the impact lives in the gadget that reads the polluted property afterwards.

This skill covers both sides of that split. Client-side pollution lives in the browser, where query-string parsers and deep-merge helpers write into objects that libraries later read as configuration, and the usual end point is DOM-based cross-site scripting through a gadget. Server-side pollution lives in Node.js and compatible runtimes, where a single polluted default can affect every subsequent request handled by the same process, and the end points range from authentication and authorization bypass to denial of service and, in the right gadget, remote code execution. The two sides share the same root cause and the same detection discipline, but they diverge sharply in impact, persistence, and cleanup, and this skill keeps them separate throughout.

The research lineage matters here because the class was misunderstood for years as a curiosity. Olivier Arteau's 2018 paper, presented at NORTHSEC and HooliCon, gave the first systematic treatment of server-side prototype pollution in Node.js, including the merge-based sink pattern and the `child_process` implications that still structure testing today. PortSwigger's Web Security Academy and its later research programme then systematised the client-side gadget hunt and the modern server-side detection problem — how to prove pollution when you cannot read `Object.prototype` directly — and that detection problem is the centre of the workflow in this skill. The tester who understands why detection is hard will waste less time on payloads that prove nothing.

This skill is for authorized assessments only, at proof level. Polluting a shared prototype in a live process is a state-changing act: it persists for the life of the process and can affect other users of the same instance. Every technique here is therefore written around canary properties, reversible proofs, and explicit cleanup or restart steps. Prove the write, prove one gadget reading it, record both, and stop.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Name | Prototype Pollution |
| Slug | offensive-prototype-pollution |
| Level | Advanced |
| Weakness | CWE-1321 — Improperly Controlled Modification of Object Prototype Attributes |
| Primary stacks | Node.js (Express, Fastify, Koa, NestJS and custom servers), browser JavaScript, Electron, Deno and Bun where they expose compatible object semantics |
| Primary sources | Query strings parsed with bracket notation, JSON request bodies, form data, WebSocket and message payloads, deep-merge and configuration inputs |
| Primary sinks | Recursive merge, deep clone, defaults assignment, options normalisation |
| Client-side impact | DOM XSS via library gadgets, logic bypass, stored-state corruption in the page |
| Server-side impact | Authentication / authorization bypass, option and environment pollution, template-engine option injection, query construction changes, denial of service, RCE via `child_process` gadgets |
| Persistence | Client-side: until page reload or explicit cleanup. Server-side: until process restart or explicit deletion of the polluted property |
| Detection core | Canary property injection plus observation of that property where it should not exist |
| Closest neighbours | HTTP parameter pollution (different class — duplicate parameter handling), generic JavaScript analysis (different skill — reverse engineering), insecure deserialization (different mechanism — type reconstruction) |

> **The principle:** Prototype pollution needs three ingredients, and a finding is not complete until all three are named. Remove any one of them and there is no vulnerability, however suspicious the code looks.

First, a **source**: a path by which attacker-controlled keys survive into an object as structure, not just as string values. A JSON body parsed by `JSON.parse` preserves `__proto__` as an own key in the resulting object. A query string such as `?a[__proto__][x]=1` parsed by a bracket-notation parser such as `qs` builds a nested object whose path contains `__proto__` as a segment. Form data, multipart field names, and framework-specific body parsers can all produce the same shape. A source that flattens keys to strings, or a parser configured to reject prototype keys, breaks the chain at step one.

Second, a **sink**: an operation that walks that object recursively and writes each nested key onto a target. Recursive merge is the classic sink, but deep clone, defaults assignment, and options normalisation all qualify when they traverse attacker-controlled depth without blocking prototype paths. A shallow `Object.assign` with a flat object is usually not a sink for nested pollution, while the same function fed a pre-nested object can still assign `__proto__` at the top level in some patterns — the traversal behaviour, not the function name, decides.

Third, a **gadget**: any later read of a property that the code expects to be absent, `undefined`, or set only by trusted configuration, where the polluted default changes behaviour. Without a gadget, pollution is a confirmed write with no demonstrated impact — still worth reporting, because gadgets are discovered over time as code and dependencies change, but it must be reported honestly as a write primitive, not dressed up as a bypass that was never shown.

Key distinctions to hold throughout testing:

- **Polluted property**: the key written onto `Object.prototype`, for example `polluted` or a real option name such as `isAdmin` in a proof. Canary names must be unique, unlikely to collide with real code, and recorded exactly.
- **Pollution path**: the key sequence that reaches the prototype, most commonly `__proto__`, or `constructor` followed by `prototype`, or `prototype` on a function obtained through a chain. The path that works depends on the sink's guards.
- **Source-to-sink distance**: in client-side work especially, the source (often the URL) and the sink (a library merge) may be in different scripts. Mapping that distance is most of the client-side job.
- **Gadget property**: the property whose polluted value the vulnerable behaviour actually reads. It is rarely the canary; the canary only proves the write channel exists.

JavaScript's prototype model is covered in full in the first deep dive. The short version the tester needs before sending anything: every ordinary object delegates property lookup to its prototype; `Object.prototype` sits at the top of almost every chain; assigning through `obj.__proto__` mutates that shared object rather than creating a normal own property in most merge implementations; and a property added there becomes visible as if present on every object that does not shadow it. That single fact explains every impact in this skill.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- A Node.js application accepts JSON bodies, nested form data, or bracket-notation query strings and merges, clones, or applies them to configuration, options, or model objects.
- Code review shows a recursive merge, a deep-extend call such as jQuery `$.extend(true, ...)`, a lodash `merge` / `defaultsDeep` / `set` call on untrusted input, or a hand-rolled merge utility without a key blocklist.
- A library or framework in scope is known to route user input through object-merge helpers — settings endpoints, profile updates, theme or preference objects, bulk import, or any "patch"-style API that applies partial objects.
- A web page loads libraries that read configuration from objects merged with URL-derived data, and DOM XSS is suspected but no direct source-to-sink flow explains it; a pollution gadget is a plausible missing link.
- A server behaves as if a default changed: a feature flag, role check, or option appears set without any configuration change, especially after a request carrying nested objects.
- Retesting a previously reported pollution finding, to confirm the fix blocks all path variants (`__proto__`, `constructor.prototype`, array-index routes) and not only the reported payload.
- Reviewing a dependency bump or a new merge utility before release, where the question is whether untrusted keys can reach a prototype through it.

Do not use this skill as the primary method when:

- The issue is HTTP parameter pollution — duplicate parameters, conflicting values between intermediaries, or parser disagreement over repeated keys. That is a different class with its own skill; route there. The names sound alike and the mechanisms share nothing: parameter pollution is about which value a parser picks, prototype pollution is about mutating the object model itself.
- The task is generic JavaScript analysis — deobfuscation, bundle reversing, protocol reconstruction, or understanding a minified application without a pollution hypothesis. Route to the JavaScript reverse-engineering skill and return here only when a merge sink or a gadget candidate has been identified.
- The target has no JavaScript object handling in scope at all (a pure static site with no scripts, a non-JavaScript backend with no JS tier). Confirm the stack before assuming; a JSON API is not automatically Node.js.
- The suspected flaw is insecure deserialization, NoSQL injection, or a template injection with no object-merge step. Those classes can chain with pollution, but each needs its own detection discipline first.
- Permission does not cover state-changing tests against a shared process. Server-side pollution proofs alter process-wide state; if the engagement only authorises read-only checks, limit work to code review and client-side proofs and record the constraint.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single pollution payload until this record exists. Server-side pollution is not a passive probe: a successful payload modifies shared runtime state, so the gate is stricter here than for read-only classes.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Hostnames, base URLs, applications, API versions, and — for client-side work — the exact pages and script versions in scope |
| Scope | Included endpoints, parameters, pages, accounts, tenants, and environments |
| Exclusions | Endpoints, tenants, third parties, and actions explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Test accounts, roles, and tenant IDs supplied for the assessment |
| Process model | Whether the target is a single long-lived process, a worker pool, serverless functions, or a cluster — this decides pollution persistence and blast radius |
| Restart / cleanup | Who can restart the target process, how a polluted prototype is cleaned, and the agreed recovery step if a proof persists |
| Rate limits | Request-rate ceiling, concurrency ceiling, and quiet hours if any |
| Stop conditions | Errors, latency, behaviour changes affecting other users, or any sign a proof payload has escaped the test tenant |
| Contacts | Technical and escalation contacts for suspected impact |

Authorization rules:

- Authorized use only. Test only systems, accounts, and data named in scope.
- Prefer staging, a dedicated test tenant, or an isolated instance that mirrors production code. Server-side proofs belong there first; move to production only when the engagement explicitly requires it and a restart path is agreed in advance.
- Use a unique canary property name per engagement and per endpoint. Never pollute a real option, role, or security property as the first proof — the canary proves the write; gadget proofs with real property names come second, separately authorised, and are cleaned immediately.
- Plan cleanup before the first payload: the exact request or restart that removes the canary, and how you will verify removal. If no cleanup path exists, do not run server-side proofs against that target.
- Never leave a polluted prototype behind. Verify cleanup after every server-side test block, and again at the end of the session.
- Respect availability. Some pollution payloads are themselves denial-of-service primitives (for example polluting a widely-read property with a type-confused value). Stop at the canary; do not demonstrate availability impact against a shared target unless the engagement explicitly authorises it.
- Treat multi-tenant and clustered targets with extra care: note which instance handled each request (headers, cookies, or timing), because a negative result may only mean the follow-up request landed on a different, unpolluted instance.
- If pollution is confirmed on an out-of-scope property or instance, stop, preserve the evidence, clean up if possible, and notify the authorizer before any follow-up.

## Workflow

```mermaid
flowchart LR
    A["1 · Map the JavaScript surface"] --> B["2 · Prove the write with a canary (client-side)"] --> C["3 · Prove the write with a canary (server-side)"] --> D["4 · Characterise the sink and the parser"] --> E["5 · Hunt the gadget"] --> F["6 · Validate defences and variants"] --> G["7 · Document, report, clean up, and retest"]
```

### Phase 1 — Map the JavaScript surface

1. Identify the JavaScript tiers in scope: server runtime and framework, client libraries and versions, build tooling that reveals dependency names, and any Electron or edge-worker tier.
2. Enumerate endpoints and pages that accept structured input: JSON bodies, bracket-notation query strings, nested forms, settings and profile updates, import and bulk operations, and WebSocket message handlers.
3. For each candidate, record how input is parsed. Note the body parser, query parser, and their options when discoverable from headers, errors, documentation, or code review. Parser identity decides which payload shapes are worth trying.
4. Inventory merge-like operations. In code review, search for merge, extend, defaults, clone, and assign patterns; in black-box work, infer them from endpoints that accept partial nested objects and reflect merged state.
5. Capture clean baselines: for each candidate endpoint, a benign request and response, including status, length, timing, and the response fields that echo defaults or options.
6. Decide client-side, server-side, or both, and write down the observation channel for each — where a polluted canary would become visible if the write succeeds. No channel, no test: solve observation before sending payloads.

### Phase 2 — Prove the write with a canary (client-side)

1. Open the target page in the browser with developer tools attached. Record the baseline: evaluate a fresh object lookup for the chosen canary name and confirm it is `undefined`.
2. Deliver the canary through the most likely source first — usually the URL query string or fragment as the deployed libraries parse it — using a unique canary such as `museCanary` plus the engagement identifier.
3. Re-check the prototype state in the console and look for the canary value on a fresh object. Distinguish a true prototype write from the value merely existing on the input object itself.
4. If the direct `__proto__` path fails, work through the path variants in the bypass section, changing one segment at a time.
5. Record the exact URL, the library versions on the page, and the console evidence. Reload the page to confirm the pollution clears, proving the effect was page-lifetime state and not a stored change.

### Phase 3 — Prove the write with a canary (server-side)

1. Choose the observation method before the payload. In order of preference: a response field that echoes a default the canary can occupy; a behavioural differential (status, error, or length) when a polluted default is consumed; or, in a lab or white-box setting, direct inspection of `Object.prototype` in the process.
2. Send a benign nested object through the candidate endpoint to confirm nested keys are accepted and merged rather than rejected or flattened.
3. Send the canary payload: the same shape, with the prototype path inserted and the canary property set to a unique marker value.
4. Send a clean follow-up request — no payload — that exercises the suspected observation channel. The canary appearing here, in a request that never carried it, is the server-side proof pattern: pollution persists across requests because the process is shared.
5. Run the negative control: repeat the sequence with a harmless sibling key in place of the prototype path. The canary must not appear.
6. Clean up immediately using the agreed method, then repeat the follow-up request to verify the canary is gone. Record both the polluted and the cleaned observations.

### Phase 4 — Characterise the sink and the parser

1. Determine which parser produced the source object and which operation consumed it. Vary the payload shape (JSON body vs bracket query vs form) to see which combinations reach the sink.
2. Test the path family systematically: `__proto__` direct, `constructor` then `prototype`, and the array-index and key-spelling variants. Record which paths the sink blocks and which it passes — that matrix is the core of the finding and of the retest.
3. Establish depth and shape limits: maximum nesting the parser accepts, whether arrays merge by index, and whether the sink copies references or values.
4. Note any sanitiser in the path and characterise it honestly: a blocklist on one spelling is a bypass note, not a fix.

### Phase 5 — Hunt the gadget

1. List the properties the application and its libraries read as defaults: options objects, feature flags, role and permission defaults, template settings, HTTP client options, ORM query options, and child-process options.
2. For client-side work, work the library gadget catalogue: for each library on the page, identify the properties it reads from merged configuration that can lead to HTML insertion, script URL selection, or attribute injection. Trace source to sink before attempting a proof payload.
3. For server-side work, prioritise by impact: authorization defaults first, then execution-adjacent options (`child_process`, template engines), then availability.
4. Prove one gadget at proof depth: pollute the gadget property with the minimum value that flips the observable behaviour, using test accounts and test data only.
5. Separate the claims in your notes: "write primitive confirmed" and "gadget X confirmed" are two statements with two evidence sets. Never merge them into one unqualified claim.

### Phase 6 — Validate defences and variants

1. Retest the confirmed source with every path variant after any fix or filter is described to you. Fixes commonly block `__proto__` and miss `constructor.prototype`.
2. Test sibling endpoints that share the merge utility. The utility, not the endpoint, is usually the vulnerable unit.
3. Test alternate content types the API accepts; parsers differ, and a fix in one parser path may not cover another.
4. Check whether the runtime or framework freezes prototypes or parses with safe defaults in the deployed configuration — verify the deployed behaviour, not the documentation default.

### Phase 7 — Document, report, clean up, and retest

1. Assemble the evidence pack per the Evidence & reporting section, including the cleanup verification.
2. Write the finding with the three ingredients named: source, sink, gadget (or an explicit statement that no gadget was confirmed).
3. Propose remediation from the Defence notes, aimed at the sink and the parser, not only at the reported endpoint.
4. Confirm the target is left clean. After a fix, retest the original proof, its path variants, and sibling endpoints, and record the retest with dates.

## Techniques

### Detection at a glance

| Signal | Client-side meaning | Server-side meaning | Reliability |
|---|---|---|---|
| Canary appears on a fresh object | Prototype was written in the page | Prototype was written in the process | High when a negative control is clean |
| Response gains a field never sent | Not applicable | A default was polluted and then serialised | Medium — rule out caching first |
| Status flips after a nested payload | Rare in the browser | A polluted default feeds a branch | Medium — needs repeatability |
| Error text changes after payload | A library read a polluted option | An option or validator read a polluted value | Medium — record exact text |
| Response length shifts stably | A gadget rendered differently | A list, filter, or template changed | Low alone, useful as a trigger |
| Timing shifts stably | Rare | A polluted timeout, limit, or retry value | Low alone, needs calibration |
| No visible change at all | Gadget absent or path blocked | Gadget absent, wrong instance, or path blocked | Proves nothing by itself |

Rules for every detection claim:

- One payload, one observation is a lead, not a finding.
- Reproduce the signal at least twice.
- Run a negative control with a sibling key.
- Run a clean follow-up with no payload at all.
- Record the exact canary name and value.
- Record cleanup verification in the same evidence set.

### Pollution paths — the core set

| Path shape | JSON form | Query-string form | Notes |
|---|---|---|---|
| Direct prototype | `{"__proto__": {"x": "1"}}` | `?__proto__[x]=1` | The first path to try; the first most filters block |
| Nested prototype | `{"a": {"__proto__": {"x": "1"}}}` | `?a[__proto__][x]=1` | Matches settings and patch endpoints that nest one level |
| Constructor route | `{"constructor": {"prototype": {"x": "1"}}}` | `?constructor[prototype][x]=1` | Bypasses filters that only match the literal `__proto__` |
| Nested constructor route | `{"a": {"constructor": {"prototype": {"x": "1"}}}}` | `?a[constructor][prototype][x]=1` | Common working route against naive server filters |
| Function prototype route | Via an existing function key, then `prototype` | Depends on the object shape | Needs a function reachable in the merged graph |
| Array-merged route | `{"__proto__": [{"x": "1"}]}` variants | `?__proto__[][x]=1` variants | Depends on how the sink merges arrays; test separately |

How to read the table:

- The JSON form and the query form are the same logical path.
- The parser decides whether the shape survives to the sink.
- The sink decides whether the shape is traversed or assigned literally.
- A path that fails in JSON may succeed in bracket notation, and vice versa.
- Always log which content type carried the working path.

### Canary design

A good canary has all of these properties:

- Unique to the engagement, so a hit cannot be a leftover.
- Unlikely to collide with real application properties.
- Short enough to type exactly, long enough to search for.
- Paired with a unique value, so value and key both confirm.
- Never a real security property on first use.
- Documented before the test, not reconstructed after.

Example canary discipline:

| Element | Example pattern | Why |
|---|---|---|
| Key | `museCanary` plus a short engagement suffix | Searchable, collision-free |
| Value | A random-looking marker string recorded in notes | Distinguishes your write from app data |
| First target | `Object.prototype` via the canary key only | Proves the write without changing behaviour |
| Second target | A named gadget property, tested separately | Proves impact without conflating the claims |

Anti-patterns:

- Polluting `isAdmin`, `role`, or `authenticated` as the first test.
- Reusing the same canary across engagements.
- Using a common word such as `test` or `polluted` without a suffix on a shared target.
- Forgetting to record the canary, then being unable to verify cleanup.

### Sources in detail

| Source | How structure survives | Typical stack | Tester note |
|---|---|---|---|
| JSON request body | `JSON.parse` keeps `__proto__` as an own key | Express, Fastify, raw Node | The cleanest server-side source; test first |
| Bracket query string | Parser builds nested objects from `a[b][c]` | `qs`, framework defaults built on it | Depth limits and parameter limits shape the payload |
| URL-encoded form | Same bracket parsing as query strings | Express with extended parsing | Often shares the query parser; test both |
| Multipart field names | Field-name parsing can nest | Upload and profile endpoints | Less common; check when forms accept nested names |
| Cookie or header JSON | Parsed then merged in some stacks | Custom middleware | Low frequency, high surprise when present |
| WebSocket messages | JSON messages merged into state | Real-time Node apps | Observe state sync as the channel |
| URL fragment / query (client) | Client parser builds an object from location | Browser libraries | The classic client-side source |
| Import files (JSON/YAML-converted) | File content parsed to objects, then merged | Admin import, config import | High privilege context; extra care |

Parser facts that change payload design:

- `qs` parses bracket notation into nested objects by default.
- `qs` has options that affect prototype handling; deployed options matter more than defaults.
- Node's built-in `querystring` module does not build nested objects from brackets; it keeps flat keys.
- `JSON.parse` itself does not pollute; it only preserves the key. Pollution needs the sink after it.
- Some frameworks strip or reject prototype keys at the parser layer; others pass them through untouched.
- Array parsing in `qs` (`a[]=1`, `a[0]=x`) creates arrays that some sinks merge index by index.

### Sinks in detail

| Sink family | Representative behaviour | Pollution condition | Notes |
|---|---|---|---|
| Recursive merge | Walks source keys, recurses into nested objects | No prototype-path check during recursion | The classic sink; lodash `merge` pattern |
| Deep defaults | Fills missing properties recursively from a source | Source controls the missing keys | lodash `defaultsDeep` pattern |
| Deep clone then assign | Clones attacker object, assigns onto target | Clone preserves the path, assign follows it | Two-step sinks hide in utility wrappers |
| Options normalisation | Merges user options over defaults | Options object is user-controlled | Extremely common in libraries |
| Path setter | Sets a value at a dotted or array path | Path segments are user-controlled | lodash `set` pattern; path is the payload |
| jQuery deep extend | `$.extend(true, target, source)` recurses | Source is URL- or input-derived | The classic client-side sink |
| Hand-rolled merge | Custom recursive copy in app code | Author forgot the prototype case | Very common in audits; read it line by line |

Sink-reading checklist for code review:

- Does the function recurse on plain objects?
- Does it check the key against any blocklist before recursing?
- Does it use `Object.prototype.hasOwnProperty` guards, and can they be shadowed?
- Does it create targets with `Object.create(null)` anywhere in the chain?
- Does it copy with assignment (`target[key] = value`) inside the recursion?
- Does it handle arrays by index-merge or by replacement?
- Is the blocklist applied at every depth or only at the top level?
- Is the function reachable with fully attacker-controlled input?

### Observation channels (server-side)

Server-side detection is the hard half of this class.
You usually cannot read `Object.prototype` on the target.
You must infer the write from behaviour.
PortSwigger's server-side research is largely about this inference problem.

| Channel | How it works | When to prefer it |
|---|---|---|
| Echoed default | An endpoint returns an object that includes inherited properties or defaults | First choice when any endpoint serialises a merged object |
| Status differential | A polluted default flips a branch, changing 200 / 403 / 500 behaviour | When a known check reads an optional property |
| Error differential | A polluted value changes validation or error handling | When options feed a parser or validator |
| Length differential | A polluted limit or filter changes result size | When options feed listing or search |
| Blind property probe | Pollute, then query a feature whose existence depends on the property | When no direct echo exists |
| Lab inspection | Read the prototype directly in a local replica | White-box and pre-production testing |

Differential discipline:

- Take at least three baseline samples before any payload.
- Change one variable per request.
- Alternate payload and control requests to rule out drift.
- Account for load balancing: pin to one instance where the app allows it (sticky cookie), or repeat enough to see the pattern.
- Treat a single 500 as noise until it repeats on payload and never on control.

### Observation channels (client-side)

Client-side detection is direct by comparison.
The console is the ground truth.

| Check | Console pattern | What it proves |
|---|---|---|
| Fresh-object lookup | Read the canary key on a newly created object | The prototype carries the canary |
| Baseline comparison | Same lookup before the payload returns `undefined` | The payload caused the change |
| Reload test | Lookup after a full reload returns `undefined` again | Page-lifetime pollution, not stored data |
| Gadget watch | Observe DOM changes after pollution with a gadget value | A library consumed the polluted property |

Console hygiene:

- Run checks in the page context, not in an extension context.
- Note the exact origin and frame; iframes have separate prototypes per realm.
- Each JavaScript realm (window, iframe, worker) has its own `Object.prototype`.
- Pollution in one realm does not prove pollution in another.

## Deep dive: The JavaScript prototype model

### How lookup actually works

Every ordinary object in JavaScript has an internal prototype link.
When code reads `obj.someProperty`, the engine checks in order:

1. The object's own properties.
2. Its prototype's own properties.
3. That prototype's prototype, and so on.
4. `null` at the end of the chain, at which point the read yields `undefined`.

For a plain object literal, the chain is short:

- The object itself.
- `Object.prototype`.
- `null`.

`Object.prototype` is therefore shared by almost every object in the realm.
A property added to it becomes readable on all of those objects,
unless an object shadows it with an own property of the same name.
That is the entire mechanism. Everything else is plumbing.

### The three spellings that matter

| Spelling | What it is | Tester relevance |
|---|---|---|
| `__proto__` | An accessor on `Object.prototype` that gets or sets an object's prototype | Assigning through it in a merge mutates the target's prototype target |
| `constructor` | A property on instances pointing at the function that created them | `obj.constructor` reaches the constructor function for plain objects: `Object` |
| `prototype` | A property on functions holding the object used as the prototype for new instances | `Object.prototype` reached via `constructor.prototype` is the same shared object |

The two canonical routes to the shared prototype are therefore:

- Through `__proto__` directly.
- Through `constructor`, then `prototype`.

A sink that blocks the first string and ignores the second is not fixed.
A sink that checks only top-level keys and recurses freely is not fixed.
Both statements belong in findings verbatim when the evidence supports them.

### Why assignment in a merge pollutes

A recursive merge typically does the equivalent of:

- For each key in the source, if both sides hold plain objects, recurse.
- Otherwise, assign the source value onto the target.

When the key is `__proto__` and the source value is an object,
one of two things happens depending on the implementation:

- The merge recurses into `target.__proto__`, which is `Object.prototype` itself,
  and the nested assignments land on the shared prototype.
- Or the merge assigns `target.__proto__ = sourceValue`,
  which invokes the setter and replaces the target's prototype —
  a different bug shape, dangerous for that object but not automatically global.

The global pollution case is the recursive one.
That is why deep merge is the dangerous sink and shallow copy usually is not.
When auditing a custom merge, the first question is always:
does it recurse into the value behind `__proto__`, or assign over it?

### Own keys from JSON

`JSON.parse` creates objects whose keys are all own properties,
including a key literally named `__proto__`.
Reading that key back with `Object.keys` or `hasOwnProperty` shows it present.
The danger begins only when a later operation interprets that key
as a path into the prototype instead of as data.
This is why "we use `JSON.parse`, we are safe" and
"we use `JSON.parse`, we are vulnerable" are both incomplete statements.
The parser is the source. The merge is the sink. Name both.

### Arrays in the chain

Arrays inherit from `Array.prototype`, which itself inherits from `Object.prototype`.
Consequences for testing:

- Polluting `Object.prototype` affects arrays too.
- Some sinks merge arrays by index, opening index-based paths.
- A numeric segment in a path can step into an array and out again.
- Polluting a numeric index property can change iteration behaviour in fragile code.
- Defences that only consider object keys and forget arrays are incomplete.

### Realms and processes

- A browser page, each iframe origin context, and each worker is a separate realm with its own prototypes.
- A Node.js process has one set of prototypes for the main realm; worker threads have their own.
- Server-side pollution persists across requests in the same process until restart or cleanup.
- Serverless functions may reuse warm processes, so pollution can persist across invocations unpredictably — record the platform behaviour rather than assuming.
- Clustering means only the instances that handled the payload are polluted. Always consider instance affinity in negative results.

## Deep dive: Sources, parsers, and payload shapes

### Bracket notation and `qs`

The `qs` library parses a query string such as the one below
into a nested object. This is a feature — frameworks depend on it —
and it is also the most reliable client- and server-side source
when the resulting object is later merged.

```text
?name[first]=test&options[__proto__][museCanary]=marker
```

Parsed shape, conceptually:

```js
// Result of parsing the query string above with a bracket-notation parser:
// {
//   name: { first: "test" },
//   options: { "__proto__": { museCanary: "marker" } }
// }
```

Tester notes on `qs`-family parsers:

- Depth options cap how many bracket levels are honoured; payloads deeper than the cap may be flattened or rejected.
- Parameter limits cap total pairs; keep proofs small.
- Some configurations explicitly deny prototype keys; verify deployed behaviour, do not assume.
- Express historically used `qs` as the extended query parser; framework version and app settings decide what is actually live.
- The same parser often handles both the query string and URL-encoded bodies, so one working shape may work in two positions.

### JSON bodies

JSON is the highest-value server-side source because nesting is native:

- No bracket syntax is needed; the object structure is the payload.
- Content-Type must match what the body parser expects, or the body may be ignored entirely — a silent false negative.
- Some stacks parse JSON twice (gateway, then app) with different strictness; note where the shape changes.
- Duplicate keys in raw JSON are resolved by `JSON.parse` as last-value-wins; do not build proofs that depend on duplicate-key disagreement unless that disagreement is itself the test.

### Form data and other sources

- URL-encoded forms with extended parsing behave like bracket query strings.
- Multipart forms rarely nest by name, but frameworks that map field names to paths deserve one test each.
- YAML and TOML config imports that convert to JavaScript objects inherit the same sink risk once merged.
- Message-queue and WebSocket JSON payloads merged into shared state are sources with a harder observation problem: prove state change through the app's own sync or read path.

### Minimal payload discipline

Build every proof in three steps, in order:

1. Benign nested object — proves nesting is accepted.
2. Canary with the prototype path — proves the write channel.
3. Gadget property — proves impact, as a separate test.

Skipping step 1 makes failures uninterpretable.
Skipping step 2 and jumping to a gadget conflates two claims.
Keep the three request/response pairs together in the evidence.

## Deep dive: Sinks — merge, clone, and defaults

### Reading a merge function

The vulnerable pattern, reduced to its essentials, looks like this
in hand-rolled code. The following is a deliberately vulnerable
teaching example for lab use and code-review comparison — it shows
exactly the recursion a reviewer must flag:

```js
// VULNERABLE teaching example — do not use in production code.
function merge(target, source) {
  for (const key in source) {
    const value = source[key];
    if (value !== null && typeof value === "object") {
      if (target[key] === null || typeof target[key] !== "object") {
        target[key] = Array.isArray(value) ? [] : {};
      }
      merge(target[key], value);
    } else {
      target[key] = value;
    }
  }
  return target;
}
```

Why it pollutes, step by step:

- Called with a source containing `__proto__`, the loop reaches that key.
- `source["__proto__"]` is an object, so the function recurses.
- `target["__proto__"]` resolves through the accessor to `Object.prototype`.
- The recursive call assigns the attacker's nested keys onto that object.
- Every object in the process now inherits the attacker's keys.

The safe version of the same shape must refuse prototype paths
at every recursion level. See the Defence notes for the pattern.

### lodash behaviour — what to claim and what not to

Lodash is the library most often named in pollution reports,
and precision matters:

- `_.merge` and `_.defaultsDeep` recursively merge source objects and historically allowed prototype paths from parsed JSON to reach `Object.prototype` when fed unsanitised input.
- The lodash prototype-pollution fixes are associated with CVE-2019-8203 (the `defaultsDeep` path) and the earlier CVE-2018-16487 class affecting merge-family functions; always check the deployed lodash version against the advisory rather than assuming any lodash use is vulnerable or safe.
- `_.set` with an attacker-controlled path string is a direct path-setting sink; the path itself is the payload.
- Patched lodash versions guard known paths, but a patched library under a hand-rolled wrapper that pre-processes keys can reintroduce the flaw. Test the deployed stack, not the changelog.
- The same caution applies to every merge library: name the library, the version, the function, and the observed behaviour in the finding.

### jQuery deep extend (client-side)

`$.extend(true, target, source)` performs a deep copy.
When `source` derives from a parsed URL or other attacker input,
it is the classic client-side sink in older but still-deployed code.

Review points:

- The first argument `true` is what makes it deep; shallow extend is a different risk profile.
- The target is often a defaults or settings object shared across the page.
- jQuery versions differ in their guards; record the exact version from the page.
- Modern code more often uses a utility-library merge or a hand-rolled equivalent — the sink family matters, not the brand.

### Clone and defaults sinks

- A deep clone that builds its result by merging into `{}` can pollute during cloning, before any explicit merge step. Look for clone utilities on the input path.
- Defaults assignment pollutes when the "defaults" being filled come from the attacker and the object being filled is resolved through the prototype chain.
- Options normalisation in libraries — HTTP clients, template engines, database drivers — frequently merges user options over library defaults. When application code passes request data into such a library, the library's merge becomes the sink. Trace the data, not just the app's own functions.

### Verifying a sink in a local replica

When a lab or local copy is available, verify the sink directly
before testing the live target. This Node.js check is safe to run
locally and demonstrates the canary pattern used throughout this skill:

```js
// Local sink check — run only against your own lab code.
// Replace require("./merge") with the utility under review.
const merge = require("./merge");

const payload = JSON.parse('{"__proto__": {"museCanaryCheck": "present"}}');
merge({}, payload);

const fresh = {};
console.log("polluted:", fresh.museCanaryCheck === "present");

// Cleanup for the local process:
delete Object.prototype.museCanaryCheck;
console.log("cleaned:", {}.museCanaryCheck === undefined);
```

Reading the result:

- `polluted: true` confirms the utility is a working sink for parsed JSON.
- `polluted: false` means this path is blocked or the utility assigns safely — try the `constructor.prototype` shape before concluding.
- Always run the cleanup lines in the same script; a polluted lab process will contaminate every later check in that process.

## Deep dive: Client-side pollution and DOM XSS gadgets

### The client-side model

Client-side pollution needs the same three ingredients in the page:

- A source the attacker controls — most often the URL the victim visits.
- A sink in a script on the page — a merge of URL-derived data into a settings or state object.
- A gadget in a library on the page — code that reads a property from a merged object and uses it in a DOM sink.

The attacker typically cannot read the victim's prototype.
They do not need to. They need a gadget whose effect is visible
or executable when the victim opens the crafted link.
Testing therefore splits into two jobs done in your own browser:
prove the write with a canary, then prove a gadget fires.

### Gadget hunting method

1. Inventory the page's libraries and exact versions from script tags, bundle names, and version strings.
2. For each library, list the configuration properties it reads from objects an attacker might pollute — especially properties with sensible defaults that are usually absent.
3. Mark the properties that flow into DOM sinks: HTML insertion, attribute values that become URLs, script source selection, or style and template rendering.
4. Cross the two lists. A property that is both pollution-reachable and sink-adjacent is a gadget candidate.
5. Prove the candidate in your own browser first with a harmless marker (for example, a visible text change or a controlled attribute), never with a full exploit against a third party.
6. Record the chain explicitly: source, sink function, gadget property, DOM sink, and the observed effect.

Properties that historically matter in gadget research include
library options controlling callback URLs, template sources,
transport or request URLs, and HTML-rendering switches.
Treat any specific property name from research as version-specific:
confirm it in the deployed version's code before claiming it.

### What PortSwigger's gadget research teaches

PortSwigger's client-side prototype pollution research systematised
a point testers still get wrong: the vulnerable merge and the
exploitable gadget are usually in different libraries.
The page is vulnerable as a composition, not as a single script.
Consequences for testing:

- Audit the page as a whole, not library by library in isolation.
- A library with a safe merge can still supply the gadget.
- A library with an unsafe merge is only a write primitive until a gadget on the same page consumes it.
- Removing either side fixes the page; the report should say which side the fix targets.
- Version bumps change both sides independently — retest after any library change.

### Client-side proof discipline

- Prove in a browser you control, on a test page or the live page with canary values only.
- A DOM XSS proof at assessment depth is a controlled marker execution in your own session — for example, a gadget-driven insertion you trigger and screenshot — not a payload left for other visitors.
- Check whether the pollution source requires user interaction (some parsers only run on specific routes or actions) and record the exact steps.
- Note Content Security Policy honestly: CSP may block a script-execution gadget while leaving HTML-injection effects intact. Report what actually fired.

## Deep dive: Server-side impacts

### Authentication and authorization bypass

The highest-frequency server impact pattern:

- Code checks a property that is normally absent for unprivileged requests — a role flag, an admin marker, a verified marker, a tenant override.
- The check is written as a truthiness or equality test against a value the code assumes only trusted configuration can set.
- Polluting that property's default makes the check pass for every object that does not shadow it, including request and session objects built afterwards.

Testing discipline:

- Confirm the write with a canary first.
- Identify the exact check and property from code or behaviour before polluting a real flag.
- Prove the bypass with supplied test accounts only.
- Clean the flag immediately after the proof and verify normal behaviour returns.
- In the report, name the check's location; "auth bypass" without the consuming check is an incomplete finding.

### `child_process` option pollution → RCE

Arteau's original research identified the pattern that still
defines the worst case: Node's `child_process` functions accept
an options object, and options that the application does not set
can be supplied by a polluted prototype.

The options that matter most:

| Option | Effect when polluted | Condition |
|---|---|---|
| `env` | Supplies or extends the child's environment | A spawn call that does not set `env` explicitly |
| `shell` | Changes the executable used to run the command | A spawn or exec call without an explicit `shell` |
| `argv0` / related spawn options | Alters how the child is invoked | Version- and call-specific; verify in the lab |

Honest conditions for the RCE claim — all must hold:

- A working pollution write exists in the same process.
- Application or library code spawns a child process after pollution.
- That spawn call leaves the relevant option unset, so the polluted default is inherited.
- The polluted value actually reaches the spawn (some wrappers rebuild options objects and drop inherited properties).

> [!WARNING]
> At assessment depth, prove this in a lab replica or with a benign child command agreed in scope (for example, a command whose only effect is a callback or a marker file in a test area). Never jump from "pollution confirmed" to "RCE" in a report without the spawn gadget demonstrated or clearly labelled as inferred.

A local illustration of why inherited options matter — this file
only demonstrates option inheritance in your own process and
runs no attacker command:

```js
// Local illustration: options objects inherit polluted defaults.
// Run in a disposable Node.js process only.
Object.prototype.museDemoOption = "inherited-value";

const options = {};
console.log(options.museDemoOption); // "inherited-value"

delete Object.prototype.museDemoOption;
console.log({}.museDemoOption); // undefined
```

### Template-engine option pollution

Template engines read rendering options from merged objects.
Polluted options can change escaping behaviour, alter which
helpers or partials load, or — in engines whose options can
reach code-adjacent features — escalate further.
Testing points:

- Identify the engine and version; option surfaces differ completely between engines.
- Pollute only a canary option first and observe rendering of a test template.
- Any escalation claim needs the engine's own option documentation plus a demonstrated rendering change.
- Engines that compile templates with option-controlled code paths deserve lab-first testing.

### Query and ORM pollution

Data layers that build queries from options objects can inherit
polluted defaults: query limits, filter objects, sort specifications,
or dialect options. Possible effects include widened result sets,
bypassed tenant filters expressed as defaults, and unexpected
query shapes. Prove with test records across two supplied test
tenants at most; never demonstrate cross-tenant access against
real tenant data.

### Denial of service

Pollution denies service when a polluted default breaks a hot path:

- A widely-read property polluted with a type-confused value (object where a string is expected, or vice versa) throws on every request that reads it.
- Polluting iteration-related properties corrupts enumeration in fragile code.
- A polluted numeric default (limits, timeouts) can degrade every subsequent operation.

This impact is real and usually trivially demonstrable — which is
exactly why it must not be demonstrated on a shared target beyond
the canary. Establish the mechanism in a lab, describe it, and
note that the canary proof already establishes the write that
makes it possible.

### Other server-side effects worth one check each

- Session and token option defaults (cookie flags, expiry values) read from merged configuration.
- HTTP client defaults (base URLs, header objects, redirect behaviour) in server-side request libraries.
- Rate-limit and feature-flag defaults evaluated per request.
- Logging and error-handling options whose pollution hides or floods evidence.

## Deep dive: Filter bypasses

Filters against prototype pollution fail in predictable ways.
Test each family below against the deployed filter, one at a time,
and record the matrix of blocked and passing paths.

### Naive string filters

| Filter behaviour | Bypass family | Why it works |
|---|---|---|
| Blocks the literal key `__proto__` | `constructor` + `prototype` path | The filter names one spelling; the prototype has two routes |
| Blocks keys at the top level only | Nest the path one level deeper | Recursive sinks apply the check only where the author remembered |
| Blocks `__proto__` as a substring of the full input | Split the path across parser structure (brackets, nesting) | The parser reassembles what the string filter never saw whole |
| Case-sensitive match | Case variants where the parser or sink normalises case | Only works when a normalisation step exists — verify, do not assume |
| Blocks after one decode | Double encoding where the stack decodes twice | Parser differentials: filter and sink see different strings |

### Key spelling and encoding variants

- JSON allows unicode escapes in keys. A key spelled with an escape sequence decodes to the same string after `JSON.parse`, but a filter that inspects the raw body may not match it. Test whether the filter runs before or after parsing.
- Whitespace and spacing variants in raw JSON keys do not change the decoded key, but they change raw-body pattern matches. Relevant only against raw-body filters.
- Trailing or leading characters in bracket segments depend entirely on parser trimming behaviour; test against the deployed parser, not a specification.
- Duplicate keys and repeated parameters can make the filter inspect one value while the parser keeps another. This borders on parameter-pollution territory — use it only to characterise the filter, and report the mechanism precisely.

### Array-index routes

- Some sinks block object-key paths but merge arrays by index without the same check.
- A payload that steps through an array index and then into a prototype path can pass a filter written only for direct object keys.
- Conversely, some parsers convert numeric bracket segments into array indices automatically, changing the shape the sink receives. Record the parsed shape whenever a lab replica is available.

### Combination routes

- `JSON.parse` preserves the key; the merge follows it. Either stage alone looks safe in isolation — always test the combination that production actually runs.
- A sanitiser applied to the request body may not be applied to a second source (import file, message payload) feeding the same sink. Test every source against the shared sink.
- Framework middleware order matters: a filter mounted after the body parser sees decoded objects; one mounted before sees raw text. The bypass families differ accordingly.

Bypass reporting rule: a bypass is a property of the filter,
not a second vulnerability. Report one finding for the sink,
with a variant table showing which paths the filter blocks
and which it passes.

## Deep dive: Node.js runtime specifics

### What `--disable-proto` actually does

Node.js offers the `--disable-proto` flag with three modes.
Precision here matters, because the flag is often described
as a complete fix. It is not.

| Mode | Behaviour | Testing implication |
|---|---|---|
| `delete` | Removes the `__proto__` accessor from `Object.prototype` | The `__proto__` spelling stops working as an accessor; the `constructor.prototype` route is unaffected |
| `throw` | Accessing `__proto__` throws | Code that legitimately uses the accessor breaks; pollution via other routes remains possible |
| `assign` (default) | Normal accessor behaviour | No protection |

Key facts:

- The flag governs only the `__proto__` accessor property.
- It does not block `constructor.prototype` pollution.
- It does not fix a vulnerable merge; it narrows one path.
- Verify the deployed flags from the process configuration or observed behaviour — never assume the flag is set because it was recommended.

### Frozen prototypes

- `Object.freeze(Object.prototype)` prevents adding or changing properties on the prototype, which blocks the write itself.
- Some frameworks and hardening guides freeze prototypes at startup; some libraries break when prototypes are frozen, which is why deployment is uneven.
- A frozen prototype in a lab check is easy to verify: attempt the canary assignment in a replica and observe the silent failure (or throw in strict mode).
- Freezing is a runtime-wide defence with compatibility risk; recommend it with a testing caveat, not as a one-line order.

### Other runtime notes

- Objects created with `Object.create(null)` have no prototype and do not inherit polluted properties — relevant both as a defence and as a false-negative source when a gadget reads from such an object.
- `Object.prototype` pollution does not cross processes. Microservice boundaries reset the blast radius; monoliths maximise it.
- Bun and Deno implement compatible object semantics for the patterns in this skill, but parser and library ecosystems differ. Confirm the actual runtime before reusing Node-specific claims.
- Node version matters for `child_process` option handling and for flag availability. Record `process.version` equivalents from banners, errors, or supplied build information.

### Safe local experiments

The following self-contained script demonstrates detection and
cleanup semantics in your own Node.js process. It pollutes only
its own process, only with a canary, and removes it before exit:

```js
"use strict";

// Demonstrates why JSON.parse alone does not pollute,
// and why a merge step is required.
const parsed = JSON.parse('{"__proto__": {"demoCanary": "x"}}');
console.log("after parse:", {}.demoCanary === undefined); // true

// Simulate the assignment a naive shallow copy performs:
const target = {};
Object.assign(target, parsed);
console.log("own key present:", Object.prototype.hasOwnProperty.call(parsed, "__proto__")); // true

// Direct prototype write and cleanup, for comparison:
Object.prototype.demoCanary = "x";
console.log("after direct write:", {}.demoCanary === "x"); // true
delete Object.prototype.demoCanary;
console.log("after cleanup:", {}.demoCanary === undefined); // true
```

## Tooling

> [!TIP]
> Capability first: the tools below serve the workflow phases. No scanner replaces the canary-plus-gadget proof.

| Capability | Tool or method | Discipline |
|---|---|---|
| Intercept and replay requests | Burp Suite (Proxy, Repeater, Comparer) | One variable per iteration; save baseline, payload, follow-up, and control as a set |
| Server-side detection assistance | Burp extension implementing server-side prototype pollution scanning concepts (differential canary probes against JSON endpoints) | Treat every extension alert as a lead; confirm manually with the Phase 3 sequence |
| Client-side state inspection | Browser developer tools console | Check fresh objects, not the payload object; test each realm separately |
| Local sink verification | Node.js REPL and small scripts | Disposable processes only; always include the cleanup lines |
| Version inventory | Package manifests, response headers, script URLs on the page | Record exact versions; gadget claims are version-bound |
| Request scripting | curl or a small HTTP script | Log full requests and responses; enforce the engagement rate ceiling |
| Diffing | Burp Comparer or a text diff | Exclude volatile fields (timestamps, nonces) before comparing |

Tooling notes:

- The Server-Side Prototype Pollution Scanner concept, as implemented in Burp extensions from PortSwigger's research line, works by injecting canary properties through JSON endpoints and probing for their effects — the same inference problem described in the observation section. Its value is coverage; its output still needs the manual confirmation sequence.
- Browser console work is the authoritative client-side channel. Extensions and injected scripts run in different contexts and can mislead; verify in the page realm.
- Keep a dedicated lab process for sink experiments. Never experiment with merge behaviour by pasting untrusted utilities into a process holding engagement credentials or tokens.
- Record tool and runtime versions in the report appendix: Node version, library versions, Burp version, and extension version where used.

## Evidence & reporting

Use the Evidence -> Finding -> Path format for every result.

Evidence: the raw, reproducible artifacts.

- Baseline request and response, with status, length, timing, and timestamp.
- Benign nested-object request proving the source accepts structure.
- Canary payload request and the clean follow-up request that observed the canary.
- Negative control pair (sibling key) showing no effect.
- Cleanup request or restart record, plus the post-cleanup observation showing the canary is gone.
- For client-side work: the exact URL, library versions, console output before and after, and the reload result.
- For gadget proofs: the polluted property, its value, and the observed behaviour change, as a separate evidence set from the canary proof.
- Tool outputs labelled as supporting material, never as the finding itself.

Finding: the interpreted result, written once per sink.

- Title naming the source, sink, and confirmed effect, for example: Server-side prototype pollution via JSON body into recursive merge, canary confirmed, authorization gadget confirmed with test accounts.
- Location: method, path, content type, and authentication context.
- The three ingredients: source (parser and input), sink (function, library, version), gadget (property and consuming code) — or an explicit statement that no gadget was confirmed.
- Path matrix: which prototype paths were blocked and which passed, per content type.
- Persistence and blast radius: process model, instance behaviour, and what a polluted default could affect.
- Impact: proven impact first, then clearly labelled plausible impact.
- Severity rationale tied to the gadget and exposure, not to the payload.
- Remediation summary pointing to the Defence notes.

Path: the attack path and the remediation path.

- Entry point and prerequisites: authentication, role, or the victim-visit requirement for client-side chains.
- Steps at a high level: deliver structure, reach the sink, write the default, trigger the gadget.
- Fix path: the parser and sink changes required, sibling endpoints sharing the utility, and the retest steps.
- Retest record: date, tester, original proof and variants replayed, cleanup verified, pass or fail.

Redaction rules: remove session tokens and real personal data from evidence copies; canary names and values are safe to include and should be included exactly, since they are the reproducibility key.

## Defence notes

For developers and for validating fixes:

- Do not merge untrusted objects recursively. The primary fix is architectural: map request data onto an explicit schema of known fields instead of merging it wholesale.
- Validate keys at every depth. Reject or drop `__proto__`, `constructor`, and `prototype` as merge keys at every recursion level, not only at the top. Prefer an allowlist of expected keys over a blocklist of dangerous ones.
- Use schema validation for structured inputs (for example, a JSON Schema or an equivalent validator) so unexpected nested keys never reach a merge.
- Choose data structures that cannot pollute: `Map` and `Set` for attacker-influenced key-value data, and `Object.create(null)` for dictionaries that must be plain objects.
- Use merge utilities with maintained prototype-pollution guards, keep them patched, and still validate input before the merge — library guards are one layer, not the design.
- Freeze the prototype as defence in depth where compatibility allows: `Object.freeze(Object.prototype)` at process startup, tested against the full dependency set before production.
- Configure parsers defensively: honour framework options that reject prototype keys, set sane depth and parameter limits on bracket parsers, and prefer flat query parsing when nesting is not needed.
- Never read security decisions from properties that are expected to be absent. An authorization check that passes when a flag appears is fragile by design; require explicit, positively-set values from trusted sources.
- Set `child_process` options explicitly — especially `env` and `shell` — at every spawn site, so inherited defaults cannot supply them.
- Add regression tests: the canary payloads for every path variant (`__proto__`, `constructor.prototype`, nested and array forms) must fail to produce any effect after the fix, for every source that feeds the sink.
- Audit hand-rolled merge, clone, and defaults helpers in code review with the sink checklist in this skill; custom utilities are the most common sink in modern findings.

## Common mistakes

- Claiming pollution because the payload object contains `__proto__` — that proves parsing, not a prototype write. The proof is the canary on a fresh object or in a clean follow-up request.
- Skipping the negative control, so ordinary application variance looks like a pollution signal.
- Polluting a real security property as the first test instead of a canary.
- Leaving a server-side canary in place after testing, affecting later users of the process.
- Reporting "RCE" from a confirmed write without demonstrating or clearly labelling the `child_process` gadget.
- Treating a blocked `__proto__` payload as a fix without testing `constructor.prototype` and nested variants.
- Testing only the JSON body when the same sink is also fed by query strings, forms, or imports.
- Ignoring clustering: concluding "not vulnerable" when follow-up requests landed on unpolluted instances.
- Confusing prototype pollution with HTTP parameter pollution and writing up the wrong class entirely.
- Assuming `JSON.parse` is either the vulnerability or the defence; it is neither — the merge after it decides.
- Assuming a famous library's current version makes the stack safe without testing the deployed wrapper code.
- For client-side work, testing in the wrong realm and reporting an iframe result as a main-page result (or vice versa).
- Reporting each bypass variant as a separate finding instead of one sink finding with a variant table.
- Demonstrating denial of service on a shared target when the canary already proved the write.

## Worked walkthrough

A complete server-side prototype pollution cycle against a
lab application you build yourself: prove the write with a
canary, characterise the sink, check for a gadget at marker
level, then fix the merge and retest. No third-party target
is touched; the vulnerable code is yours and runs on
loopback only.

> [!CAUTION]
> Run this only against the lab server below or an
> in-scope application named in the authorization record.
> Canary property names must be unique per engagement so a
> polluted prototype is attributable and cleanable.

### Step 1 — Build the lab sink

A settings endpoint that deep-merges a JSON body into a
defaults object with a naive recursive merge — the classic
sink shape:

```javascript
// lab-server.js — deliberately vulnerable lab app, loopback only
const http = require('node:http');

function merge(target, source) {
  for (const key of Object.keys(source)) {
    const value = source[key];
    if (value && typeof value === 'object' && !Array.isArray(value)) {
      if (!target[key] || typeof target[key] !== 'object') {
        target[key] = {};
      }
      merge(target[key], value);   // __proto__ walks into the prototype
    } else {
      target[key] = value;
    }
  }
  return target;
}

const defaults = { theme: 'light', pageSize: 20 };

const server = http.createServer((req, res) => {
  let body = '';
  req.on('data', (chunk) => { body += chunk; });
  req.on('end', () => {
    res.setHeader('content-type', 'application/json');
    if (req.method === 'POST' && req.url === '/settings') {
      const incoming = JSON.parse(body || '{}');
      const merged = merge(structuredClone(defaults), incoming);
      res.end(JSON.stringify({ merged }));
    } else if (req.url === '/check') {
      // Fresh object: any canary here arrived via the prototype.
      const probe = {};
      res.end(JSON.stringify({
        canary: probe.labCanary7f3a9 ?? null,
        isAdmin: probe.isAdmin ?? null,
      }));
    } else {
      res.statusCode = 404;
      res.end('{}');
    }
  });
});

server.listen(18080, '127.0.0.1', () => {
  console.log('lab listening on http://127.0.0.1:18080');
});
```

```bash
node --check lab-server.js
node lab-server.js &
curl -s http://127.0.0.1:18080/check
# expect: {"canary":null,"isAdmin":null}
```

### Step 2 — Prove the write with a canary

Send a merge body whose `__proto__` key carries a unique
canary property, then read a fresh object:

```bash
curl -s -X POST http://127.0.0.1:18080/settings \
  -H 'content-type: application/json' \
  -d '{"__proto__":{"labCanary7f3a9":"polluted"}}'
curl -s http://127.0.0.1:18080/check
# vulnerable: {"canary":"polluted","isAdmin":null}
```

The canary appearing on a fresh object proves the write
reached `Object.prototype`, not merely the merged settings
object. That distinction — instance versus prototype — is
the whole finding; a canary that only appears in the merge
response proves nothing.

Control probe: restart the server, send the same canary as
an ordinary key, and confirm `/check` stays null. The
control separates "the app echoes my input" from "the
prototype was written".

### Step 3 — Characterise the sink and its variants

| Probe | Body shape | What it establishes |
|---|---|---|
| Direct | `{"__proto__":{"labCanary7f3a9":"x"}}` | Baseline sink reachability |
| Constructor path | `{"constructor":{"prototype":{"labCanary7f3a9":"x"}}}` | Whether filtering only `__proto__` would suffice (it would not) |
| Nested | `{"a":{"__proto__":{"labCanary7f3a9":"x"}}}` | Recursion depth handling of the merge |
| Array route | `{"__proto__":[...]}`, index-keyed objects | Array handling in the sink |
| Type confusion | `{"__proto__":"string"}` | Whether non-object values error, assign, or are ignored |

Restart the lab server between probes so each result is
attributable to one body. On a real target, use a fresh
canary name per probe instead of restarting, and record
which canary landed.

### Step 4 — Gadget check at marker level

Pollution is impact only through a gadget: code that later
reads a property the attacker planted. In the lab, the
`/check` endpoint's `isAdmin` read is the stand-in gadget.
Prove the shape, then stop:

```bash
curl -s -X POST http://127.0.0.1:18080/settings \
  -H 'content-type: application/json' \
  -d '{"__proto__":{"isAdmin":true}}'
curl -s http://127.0.0.1:18080/check
# vulnerable: {"canary":...,"isAdmin":true}
```

On an in-scope application the equivalent step is naming
the real reader — an authorization default, a template
option, a `child_process` option — from code review or
documented library behaviour, and proving it at marker
level only. Do not escalate a canary into a real privilege
change or command execution on a target that is not your
lab; the gadget's existence plus the proven write is the
finding, with severity argued from the reader's role.

### Step 5 — Fix the merge, then retest everything

Structural fixes, in order of strength:

1. Schema-validate the body and rebuild the settings object
   from an allowlist of known fields with known types.
   Unknown keys never reach merge code.
2. If a generic merge must exist, reject `__proto__`,
   `constructor`, and `prototype` keys at every depth, and
   merge into `Object.create(null)` targets.
3. Use `Map` for user-keyed data instead of plain objects.
4. Defence in depth: freeze `Object.prototype` where the
   application tolerates it, and consider Node's
   `--disable-proto` modes, understanding they do not stop
   the `constructor.prototype` path alone.

Lab fix for the merge above:

```javascript
const BLOCKED = new Set(['__proto__', 'constructor', 'prototype']);

function mergeSafe(target, source) {
  for (const key of Object.keys(source)) {
    if (BLOCKED.has(key)) continue;
    const value = source[key];
    if (value && typeof value === 'object' && !Array.isArray(value)) {
      if (!target[key] || typeof target[key] !== 'object') {
        target[key] = Object.create(null);
      }
      mergeSafe(target[key], value);
    } else {
      target[key] = value;
    }
  }
  return target;
}
```

Retest matrix: every probe from Step 3 must leave `/check`
null, the normal settings merge must still apply
(`{"theme":"dark"}` round-trips), and sibling endpoints
sharing the sink get the winning probe only. Record
before/after pairs; a fix that blocks the literal canary
payload but passes the constructor path is a failed fix,
reported as such with the variant that demonstrates it.

### Step 6 — Report and clean up

Evidence: lab/target identity, sink location, canary
bodies and `/check` responses, control result, variant
table. Finding: server-side prototype pollution via the
named merge, CWE-1321, with the gadget reader named and
its role argued. Path: JSON body → recursive merge →
`Object.prototype` write → gadget read. Cleanup: restart
or redeploy the lab, confirm the canary is gone, and on a
real target confirm the prototype is clean in a fresh
process — pollution persists for the life of the process,
so "we stopped sending it" is not cleanup.

## Self-check

Before closing any prototype pollution work, confirm every item:

- [ ] Target, scope, permission, accounts, process model, and cleanup path were recorded before the first payload.
- [ ] A clean baseline exists for every tested source.
- [ ] The write was proved with a unique canary, reproduced at least twice, with a negative control.
- [ ] Server-side proofs were observed in a clean follow-up request, not only in the payload response.
- [ ] Cleanup was performed and verified after every server-side test block.
- [ ] Source, sink, and gadget are each named — or the missing gadget is stated explicitly.
- [ ] All path variants were tested: `__proto__`, `constructor.prototype`, nested, and array forms.
- [ ] Every content type feeding the sink was tested.
- [ ] Client-side gadget claims name the library, version, property, and DOM sink.
- [ ] Server-side impact claims separate proven gadgets from labelled inferences, especially for `child_process` RCE.
- [ ] Instance and clustering effects were considered before any negative conclusion.
- [ ] Evidence follows Evidence -> Finding -> Path, with canary names and values recorded exactly.
- [ ] The target was left clean at the end of the session.
- [ ] Remediation names schema validation, key allowlists, and safe data structures explicitly.
- [ ] Retest steps cover the original proof, its variants, and sibling endpoints sharing the sink.

## Sources & references

Primary references consulted for the technique details in this skill. Research papers and vendor documentation are the authority for mechanism; the testing references are the authority for methodology.

- PortSwigger Web Security Academy — Prototype pollution. Lab-backed treatment of client-side and server-side pollution, sources, sinks, and gadgets. https://portswigger.net/web-security/prototype-pollution
- PortSwigger Research — Server-side prototype pollution: black-box detection without reading the prototype, and the scanner methodology built on it. https://portswigger.net/research
- PortSwigger Research — Client-side prototype pollution and DOM XSS gadget research, including library gadget cataloguing. https://portswigger.net/research
- Olivier Arteau — Prototype Pollution Attack in NodeJS, NORTHSEC / HooliCon 2018. The original systematic treatment of merge-based pollution and `child_process` implications. https://github.com/HooliCo/prototype-pollution
- OWASP Web Security Testing Guide — Testing for Prototype Pollution. Detection and testing methodology for JavaScript applications. https://owasp.org/www-project-web-security-testing-guide/
- OWASP Cheat Sheet Series — Prototype Pollution Prevention Cheat Sheet. Defence model: schema validation, key rejection, `Map` usage, and prototype freezing. https://cheatsheetseries.owasp.org/cheatsheets/Prototype_Pollution_Prevention_Cheat_Sheet.html
- CWE-1321 — Improperly Controlled Modification of Object Prototype Attributes ('Prototype Pollution'). MITRE. The weakness definition this skill's findings map to. https://cwe.mitre.org/data/definitions/1321.html
- Lodash security advisories — Prototype pollution in lodash `defaultsDeep` (CVE-2019-8203) and the merge-family advisories (including CVE-2018-16487). Check the deployed version against the advisory database. https://github.com/advisories?query=ecosystem%3Anpm+lodash
- Node.js Documentation — Command-line options: `--disable-proto` modes (`assign`, `delete`, `throw`), and `child_process` options (`env`, `shell`). https://nodejs.org/api/cli.html and https://nodejs.org/api/child_process.html
- MDN Web Docs — Inheritance and the prototype chain; `Object.prototype`, `__proto__`, and `Object.create`. The language-semantics reference for the prototype model section. https://developer.mozilla.org/en-US/docs/Web/JavaScript/Inheritance_and_the_prototype_chain
- `qs` library documentation — Bracket-notation parsing, depth and parameter limits, and prototype-related parsing options. https://github.com/ljharb/qs
- Silas Cutler (s1r1us) — Public prototype pollution research and tooling write-ups on client-side gadget chains. Cited as research background; specific gadget claims in findings must still be verified against the deployed library version. https://github.com/s1r1us

Additional annotated references:

- OWASP Web Security Testing Guide — *Prototype Pollution*
  (WSTG-INJT-22): test objectives, black-box and gray-box
  method, gadget dependence, Kibana CVE-2019-7609 example.
  https://owasp.github.io/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Injection/22-Prototype_Pollution
- OWASP Cheat Sheet Series — *Prototype Pollution
  Prevention*: `Map`/`Set`, `Object.create(null)`,
  freeze/seal limits, and Node `--disable-proto` as
  defence in depth (does not stop `constructor.prototype`).
  https://cheatsheetseries.owasp.org/cheatsheets/Prototype_Pollution_Prevention_Cheat_Sheet.html
- PortSwigger Web Security Academy — *Prototype
  pollution*: client-side and server-side sources, sinks,
  and gadgets with labs.
  https://portswigger.net/web-security/prototype-pollution
- MITRE CWE-1321 — *Improperly Controlled Modification of
  Object Prototype Attributes ('Prototype Pollution')*.
  https://cwe.mitre.org/data/definitions/1321.html
- MDN Web Docs — *Inheritance and the prototype chain*:
  language semantics behind the prototype model section.
  https://developer.mozilla.org/en-US/docs/Web/JavaScript/Inheritance_and_the_prototype_chain
- Node.js documentation — command-line `--disable-proto`
  modes and `child_process` options (`env`, `shell`) for
  the server-side gadget analysis.
  https://nodejs.org/api/cli.html
  https://nodejs.org/api/child_process.html


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-prototype-pollution - server and client side prototype pollution.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_prototype_pollution.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py prototype-pollution --help
```

Sinopsis: `usage: offensive_prototype_pollution [-h] [--url URL] [--js JS] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py prototype-pollution --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py prototype-pollution --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | — |
| `--js JS` | bundle JS, pisah koma |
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
