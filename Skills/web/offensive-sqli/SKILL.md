---
name: offensive-sqli
description: SQL injection testing for authorized assessments: detect, confirm, and characterize error-based, blind, and out-of-band injection across engines and ORM layers when validating data-access controls.
---

# SQL Injection

> Systematic, authorized proof-of-concept testing for SQL injection across error-based, blind, out-of-band, and ORM-mediated data access.

## Overview
Level: Foundations

SQL injection occurs when attacker-controlled input is incorporated into a SQL statement without adequate parameterization, allowing the structure of the query to change. The result can range from authentication bypass and data disclosure to unauthorized modification, depending on database privileges and application design. Modern stacks reduce classic injection through parameterized queries and ORMs, but injection persists in raw queries, dynamic ordering and filtering, search builders, reporting endpoints, stored procedures, and second-order flows.

This skill covers authorized testing only, at proof-of-concept level. The goal is to prove that input can alter query logic and to characterize impact with minimal data access: a version string, a boolean differential, a controlled delay, or a single canary row. It does not cover destructive statements, bulk extraction, persistence, or privilege escalation beyond what is needed to describe risk accurately.

Key concepts the tester must hold throughout:

- Injection point: the parameter, header, cookie, JSON field, or stored value whose content reaches the query.
- Context: numeric, quoted string, LIKE pattern, IN list, ORDER BY, LIMIT, table or column identifier, or a nested subquery.
- Channel: in-band (response contains results or errors), blind (only a boolean or timing difference), or out-of-band (database initiates a network interaction to a controlled listener).
- Engine: MySQL/MariaDB, PostgreSQL, Microsoft SQL Server, Oracle, SQLite, and compatible derivatives differ in syntax, functions, error text, and metadata.
- Privilege context: the database account used by the application determines what a confirmed injection could reach; record it when it can be proven safely, and never assume it.

A finding is only complete when the injection point, context, channel, engine, and reproducible differential are all recorded. A scanner alert alone is a lead, not a finding.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- An endpoint accepts identifiers, search terms, filters, sort keys, or report parameters that plausibly map to database queries.
- Responses contain database error text, stack traces naming a driver or ORM, or inconsistent behavior between syntactically similar inputs.
- An API exposes flexible querying: GraphQL arguments, OData filters, JSON query objects, bulk lookup arrays, or export/report builders.
- Authentication, password reset, or tenant-scoping logic depends on values the client supplies and authorization failures are suspected to be query flaws.
- Code review or a prior report flags raw SQL, string concatenation, unsafe query-builder usage, or dynamic SQL inside stored procedures.
- A WAF or filter appears to block naive probes but the underlying query path has not been verified with encoding and syntax variants.
- Retesting a previously reported injection after a fix, to confirm the fix parameterizes all variants and not only the reported payload.

Do not use this skill as the primary method when:

- The issue is NoSQL operator injection, LDAP injection, or XPath injection; those share methodology but need their own syntax and payload discipline.
- The target has no database-backed behavior in scope.
- Permission does not cover active probing of the relevant endpoints.

## Authorization & scope

Gate: before any active step, record the target, the scope, and the permission. Do not send a single injection probe until this record exists.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Hostnames, base URLs, applications, and API versions in scope |
| Scope | Included paths, parameters, accounts, tenants, and environments |
| Exclusions | Endpoints, data sets, third parties, and actions explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Test accounts, roles, and tenant IDs supplied for the assessment |
| Data limits | Maximum rows, proof depth, and prohibited data categories |
| Rate limits | Request-rate ceiling, concurrency ceiling, and quiet hours if any |
| Stop conditions | Errors, latency, lockouts, or business impact that require pausing |
| Contacts | Technical and escalation contacts for suspected impact |

Authorization rules:

- Authorized use only. Test only systems, accounts, and data named in scope.
- Prefer staging or dedicated test tenants when they mirror production logic.
- Use canary and test-owned records first. Avoid accessing real user data; if a proof requires data, use the minimum sample that proves the channel.
- Never run destructive statements. No DROP, TRUNCATE, DELETE, UPDATE, or INSERT against production data as a proof technique.
- Never attempt bulk extraction, credential dumping, or file read/write on the database host as a default step. If the engagement explicitly authorizes a deeper proof, record that authorization separately before proceeding.
- Respect lockout and availability: stop time-based testing if latency begins to affect other users, and report the observation instead of pushing further.
- If an out-of-scope system responds to an out-of-band probe, stop, preserve the evidence, and notify the authorizer before any follow-up.
- Treat any real personal data encountered incidentally as sensitive evidence: minimize, redact in reports, and handle per the engagement data rules.

## Workflow

### Phase 1 - Map the data-access surface

1. Enumerate endpoints that read or write persistent data: search, detail, list, filter, sort, pagination, export, import, login, and reporting.
2. For each endpoint, list every input vector: query string, POST body, JSON fields, XML nodes, headers, cookies, path segments, and file metadata.
3. Note the expected type of each input (integer ID, slug, date, enum, free text) and how the UI normally constrains it.
4. Capture a clean baseline request and response for each vector, including status, length, timing, and key body markers.
5. Identify the likely engine from headers, error pages, technology signals, session behavior, and any prior engagement knowledge. Treat this as a hypothesis to confirm, not a fact.
6. Prioritize vectors: unauthenticated before authenticated, ID lookups and search before low-traffic reporting, and raw-looking parameters before strongly typed ones.

### Phase 2 - Detect candidate injection points

1. Send a single quote and a double quote in string contexts and observe error, status, or length changes against baseline.
2. Send balanced syntax probes: a quote followed by a comment sequence, and a quote-quote pair, to distinguish escaping from true syntax errors.
3. In numeric contexts, send arithmetic differentials: a value, the same value expressed as an expression that evaluates to it, and an expression that evaluates to a different value.
4. Test boolean pairs: a condition that is always true and one that is always false, appended in a syntactically plausible way for the guessed context.
5. Vary one input at a time. Keep method, headers, session, and other inputs constant so the differential is attributable.
6. Record every anomaly, including intermittent ones, with the exact request. Intermittent errors often indicate load-balanced nodes with uneven fixes.

### Phase 3 - Confirm and classify the channel

1. Reproduce the anomaly at least twice. A single 500 response is not proof.
2. Classify the channel: in-band error, in-band union, boolean-blind, time-blind, or out-of-band.
3. Confirm with a negative control: a benign input of similar shape and length must not produce the signal.
4. Confirm with a graded control where possible: two different true conditions and two different false conditions should sort consistently.
5. Measure timing baselines before any delay test: at least five baseline samples, then compare delay samples against the distribution, not a single request.
6. Decide the minimum proof needed for the report and stop expanding once that proof is stable.

### Phase 4 - Fingerprint the engine and context

1. Use engine-specific functions and comment styles to confirm the hypothesis from Phase 1, changing one function at a time.
2. Determine the context precisely: quoted or numeric, number of surrounding predicates, presence of LIKE, IN, ORDER BY, or a subquery.
3. For union-based proofs, determine column count by null-padding increments and column types by placing typed markers in one position at a time.
4. Identify the current database, schema, and database user only when the engagement permits metadata reads and only at proof depth.
5. Note stacked-query behavior: whether a second statement executes at all. Record the result; do not use stacking for modification.

### Phase 5 - Characterize impact at proof depth

1. Prove read impact with metadata or a single known test record, not with bulk rows from real tables.
2. Prove authentication impact, if relevant, only with test accounts and only to show the logic bypass, not to access a real user session.
3. Prove write-path relevance by reasoning from privileges and code paths when direct write proof would be destructive. State clearly that it is inferred.
4. Check second-order potential: whether a stored value later reaches a query in an admin, export, or batch context.
5. Assess tenant isolation: whether an injection in one tenant context can reference another tenant's test records, using only supplied test tenants.

### Phase 6 - Validate defenses and variants

1. Retest the confirmed point with encoding, case, whitespace, and comment variants to understand whether a filter, rather than parameterization, is producing any blocking behavior.
2. Test sibling parameters and sibling endpoints that share the query builder. Fixes are often applied to one parameter only.
3. Test the same vector through alternate content types the API accepts (form, JSON, multipart) because parsers differ.
4. If a WAF is present, distinguish WAF blocking from application fixing: a blocked payload with a still-injectable backend is a defense-in-depth note, not a closed finding.

### Phase 7 - Document, report, and retest

1. Assemble the evidence pack per the Evidence & reporting section.
2. Write the finding with business impact stated in terms of data and trust boundaries, not payload cleverness.
3. Propose remediation: parameterization, allow-listing for identifiers, and least-privilege database accounts.
4. After a fix, retest the original proof, its variants, and sibling vectors, and record the retest result with dates.

## Techniques

### Detection probes by context

| Context | Benign probe pattern | Positive signal | False-positive trap |
|---|---|---|---|
| Quoted string | Single quote alone | Syntax error or 500 vs baseline 200 | Input validation rejecting quotes generically |
| Quoted string | Escaped or doubled quote pair | Normal response restored | Application strips quotes before querying |
| Numeric | Expression equal to original value | Same record returned as baseline | Framework coerces input to integer first |
| Numeric | Expression off by one | Different or empty result set | Pagination or caching masking the difference |
| LIKE pattern | Percent wildcard in search term | Result set broadens predictably | Search implemented in a search engine, not SQL |
| IN list | Single value vs parenthesized pair | Both accepted with consistent results | API parses comma lists in application code |
| ORDER BY | Valid column name vs expression | Ordering changes or error differs | Sort applied in memory after retrieval |
| Date filter | Valid date vs date expression | Equivalent results for equivalent dates | Strict date parser rejects all non-dates equally |
| JSON field | Quote inside nested string value | Error surfaces from data layer | JSON parser error confused with SQL error |
| Header or cookie | Quote in rarely validated header | Error or differential appears | Header never reaches any query |

### Error-based techniques

Error-based injection extracts information or proves control through database error messages returned to the client or logged in a visible response.

| Variant | Mechanism | Typical signal | Notes |
|---|---|---|---|
| Syntax error differential | Malformed input breaks statement parsing | Driver error naming the engine | Proves reachability, not data access |
| Type conversion error | Forced conversion of extracted text to a numeric type | Error text embeds the converted value | Engine-specific; keep values to metadata |
| XML function error | Malformed XML path forces value into error | Error contains the queried string | Common on older MySQL and Oracle patterns |
| Geometry or JSON function error | Invalid argument to a typed function | Error echoes the supplied expression result | Requires verbose errors enabled |
| Duplicate key error | Insert-path condition forces a key collision | Error names the duplicated value | Use only with test records on insert paths |
| Division or overflow error | Conditional arithmetic error | Error appears only when condition is true | Can serve as a boolean oracle without delays |
| Stacked error | Second statement errors visibly | Distinct second error in response | Rare; many drivers disable multi-statements |

Edge cases and signals:

- Custom error pages may hide engine text but preserve status and length differentials; treat those as blind, not error-based.
- Errors may appear only in an API error envelope field, a GraphQL errors array, or a downloaded export file. Inspect the full response, not only the rendered page.
- Intermittent error text across nodes suggests partial deployment of a fix or of verbose-error settings. Record node indicators such as headers or cookies.
- An error that names a table or column is strong context evidence. Quote it verbatim in the evidence pack with secrets redacted.

### Union-based techniques

Union-based injection appends a controlled SELECT whose results are rendered in the normal response. Use it only to prove the channel with metadata or marker values.

| Step | Technique | Signal | Edge case |
|---|---|---|---|
| Column count | Append UNION SELECT with growing NULL list | Error disappears at correct count | ORDER BY position errors can mimic this |
| Column count alt | ORDER BY ordinal increments | Error starts past the real count | Only works when ordering reaches the query |
| Type mapping | Place a unique string marker per column | Marker renders in the response | Numeric columns may reject string markers |
| Type mapping alt | Place numeric and date markers separately | Identifies typed columns | Implicit conversion can hide mismatches |
| Data proof | Select version or current database as marker | Value renders in a result field | Keep to metadata; no real table rows needed |
| Filter evasion | Match original WHERE with an impossible condition | Only union rows render | Original rows may still render in counts or totals |

Notes:

- Comments terminate the trailing query fragment; the comment style must match the engine and the transport encoding.
- Some frameworks render only the first row, only specific fields, or escaped HTML. A marker that appears encoded still proves the channel.
- If results are paginated or sorted after retrieval, the union rows may land on a later page. Check counts and all pages before concluding failure.

### Boolean-based blind techniques

Boolean-blind injection infers one bit at a time from a stable true/false difference in the response when no data or error is returned directly.

| Oracle type | True signal | False signal | Reliability control |
|---|---|---|---|
| Content length | Baseline-length response | Shorter or empty response | Compare against two known-true baselines |
| Status code | 200 for true | 404 or 403 for false | Confirm codes are condition-driven, not rate limits |
| Body marker | Marker string present | Marker absent | Choose a marker unique to the result set |
| Redirect behavior | Redirect to detail page | Redirect to list or error | Follow or not follow consistently |
| Row count field | Count field increments | Count stays at zero | Use counts the API itself returns |
| Response hash | Stable hash for true class | Stable hash for false class | Exclude timestamps, tokens, and ads from hashing |

Method discipline:

- Extract metadata character by character only to proof depth: for example, the first characters of the version string or the length of the database name. Full extraction is out of scope for a standard proof.
- Prefer binary search over linear comparison when checking character values; it reduces request volume and noise.
- Re-verify each inferred character with a second condition form before recording it. Blind inference without verification produces false findings.
- Watch for response caching that freezes the oracle. Add a cache-busting benign parameter if the application tolerates it, and note its use.
- Rate-limit yourself. Boolean extraction is request-heavy; agree the volume in the scope record and stay well under it.

### Time-based blind techniques

Time-based injection uses a conditional delay as the oracle when content does not change at all.

| Engine family | Delay mechanism concept | Signal | Risk control |
|---|---|---|---|
| MySQL / MariaDB | Conditional sleep function | Response delayed only when true | Use short delays; measure baseline jitter |
| PostgreSQL | Conditional pg sleep call | Delay correlates with condition | Avoid in long transactions; watch locks |
| SQL Server | Conditional wait statement | Stacked or batched delay | Often needs statement batching; note driver limits |
| Oracle | Conditional heavy function or sleep package | Delay or timeout pattern | Heavy functions can load the server; prefer sleep |
| SQLite | Conditional heavy computation | Measurable slowdown | No native sleep; keep computation small |

Method discipline:

- Establish baseline latency distribution first: minimum, median, and spread over at least five to ten requests at the same time of day.
- Use the smallest delay that stands clearly above jitter, typically two to five seconds for a proof, never tens of seconds by default.
- Run each timing test at least three times per condition. A single slow response proves nothing on a shared network.
- Interleave true, false, and baseline requests to detect global slowdowns that would otherwise look like positive results.
- Stop immediately if delays begin to queue or affect other sessions. Record partial results as inconclusive rather than forcing a conclusion.
- Time-based proofs are the most disruptive blind channel. Prefer boolean or error oracles whenever they exist.

### Out-of-band techniques

Out-of-band (OOB) injection causes the database server to initiate an interaction, usually DNS or HTTP, to infrastructure the tester controls. Use OOB only when in-band and blind channels fail, and only with listener infrastructure approved in the scope record.

| Vector | Mechanism | Evidence captured | Constraint |
|---|---|---|---|
| DNS exfiltration of a marker | Database resolves a unique subdomain | Query name and timestamp at listener | Only metadata markers; never real data values |
| HTTP interaction | Database calls a unique URL | Source IP, headers, timestamp | Some engines need elevated privileges or features |
| SMB or file interaction | Database attempts a file path access | Connection attempt at listener | Legacy pattern; often blocked by egress rules |
| DNS-only proof | Lookup of a static unique name | Proves execution without data content | Best default OOB proof: no value encoded at all |

Rules for OOB work:

- Use a unique subdomain or token per test case so callbacks are attributable.
- Encode at most a short synthetic marker. Never encode real table content, credentials, or personal data into a DNS name or URL.
- Confirm the callback source is plausibly the database tier, not the app server, a proxy, or a security scanner that followed the same path.
- Absence of a callback is inconclusive: egress filtering, DNS caching, and disabled features all suppress OOB. Record it as not observed, not as safe.
- Shut down or rotate listener tokens after the test window so late callbacks are not mistaken for new activity.

### Database-specific notes

| Engine | Comment styles | String concatenation | Metadata source | Distinctive behavior |
|---|---|---|---|---|
| MySQL / MariaDB | Hash, double-dash space, C-style | CONCAT function; pipe only in special modes | information_schema | Backtick identifiers; version comments can execute |
| PostgreSQL | Double-dash, C-style | Double-pipe operator or CONCAT | information_schema and pg_catalog | Dollar quoting; strong typing causes cast errors |
| SQL Server | Double-dash, C-style | Plus operator or CONCAT | INFORMATION_SCHEMA and sys views | Bracket identifiers; batching often enabled |
| Oracle | Double-dash, C-style | Double-pipe or CONCAT | ALL and USER views, dual table | Requires FROM dual for bare selects; ROWNUM quirks |
| SQLite | Double-dash, C-style | Double-pipe operator | sqlite_master | Single-file model; limited user and privilege concepts |
| MariaDB vs MySQL | Same family | Same family | Same family | Function availability diverges by version; verify |

Additional engine notes:

- Version comments in MySQL can hide keywords from naive filters while still executing. Note their presence as a filter-bypass observation.
- PostgreSQL cast errors are a rich error oracle but also a common false positive when the application itself casts user input.
- SQL Server error messages often include line numbers and procedure names. Record them; they pinpoint the vulnerable code unit for developers.
- Oracle requires careful handling of the dual table and of date formats; many apparent failures are format issues, not failed injection.
- SQLite is common in mobile backends, local sync APIs, and test fixtures that reach production. Its injection impact depends entirely on the host app.

### Second-order, stored, and wide-context injection

| Pattern | How it arises | Where it fires | Testing note |
|---|---|---|---|
| Second-order | Input stored safely, later concatenated into another query | Admin panel, export, batch job | Plant a test marker, then exercise likely trigger paths |
| Stored procedure dynamic SQL | Procedure builds SQL from parameters internally | Database tier only | Parameterized call does not guarantee safe internals |
| Report builder | User picks columns, filters, and groupings | Scheduled or exported reports | Test identifier positions, not only value positions |
| ORDER BY injection | Sort key or direction reaches the statement | List and dashboard endpoints | Values cannot be parameterized; allow-list is the fix |
| Identifier injection | Table or column name is user-influenced | Admin tools, multi-tenant routers | Quote and allow-list behavior differs per engine |
| LIMIT injection | Page size or offset concatenated as text | Paginated APIs | Some drivers reject parameterized limits, inviting raw code |
| Full-text and JSON paths | Search syntax or JSON path built by string | Search and document stores | Errors may come from the path parser, not SQL itself |
| Bulk ID lookup | Array of IDs joined into an IN clause | Bulk APIs, permission checks | Test array elements individually and as a group |

### ORM and query-builder cases

ORMs parameterize ordinary value bindings, but several patterns reintroduce injection. Treat each row as a review and testing hypothesis.

| Pattern | Risk | Test focus | Safe alternative |
|---|---|---|---|
| Raw query fragments in ORM | Developer-supplied SQL with interpolation | Any endpoint backed by flagged code | Bound parameters for every value |
| Raw WHERE or ORDER strings | Whole clause supplied as text | Filter and sort endpoints | Builder methods plus allow-listed columns |
| String-formatted queries | Language-level formatting before the ORM call | Search and reporting code | Parameter binding, never formatting |
| Dynamic model or table selection | Identifier chosen from request data | Multi-tenant and admin endpoints | Server-side mapping from enum to identifier |
| Query-builder identifier quoting bypass | User input used as column or alias | Flexible query APIs | Explicit allow-list validation |
| Native query in JPA or similar | Handwritten query with concatenation | Legacy modules behind modern UIs | Named parameters throughout |
| Sequelize, Knex, or similar raw bindings misuse | Binding count or order mismatch | Complex filter endpoints | Reviewed raw use with tests |
| Django or Rails extra/raw methods | Raw SQL escape hatches | Search, analytics, migrations | Parameterized extras; code review gate |
| GraphQL resolver hand-rolled SQL | Resolver builds SQL from arguments | GraphQL APIs | Same discipline as REST: bind all values |
| NoSQL-looking JSON passed to SQL JSON functions | Path or operator built from input | Document-column queries | Validate paths against an allow-list |

ORM-specific working notes:

- A parameterized ORM call can still be vulnerable if the developer binds the wrong variable, for example binding a sanitized copy while concatenating the original. Code-assisted testing should trace the exact variable.
- Like-pattern injection through an ORM is usually wildcard abuse rather than syntax injection. Classify it correctly: escaping of percent and underscore is the relevant control.
- ORM logging in debug or staging often prints the final SQL. When the engagement includes log access, use it to confirm context quickly and to verify the fix.
- Migrations, seeders, and admin import tools frequently use raw SQL and are forgotten in fixes. Include them in sibling checks when in scope.

### Filter, WAF, and encoding bypass considerations

Bypass testing exists to measure whether a control is parameterization or merely pattern blocking. Keep every variant at proof level.

| Bypass class | Idea | What it proves | Caution |
|---|---|---|---|
| Case variation | Mixed-case keywords | Filter is case-sensitive text matching | Engines accept any case; apps may normalize |
| Inline comments | Comments between tokens | Filter does not parse SQL structure | Comment support varies by engine |
| Whitespace alternatives | Tabs, newlines, or comments as separators | Filter expects single spaces | Transport may normalize whitespace first |
| Double encoding | Encoding applied twice, decoded twice in stack | Layered decode mismatch | Only relevant when two decoders exist |
| Unicode and charset tricks | Alternative character encodings | Charset mismatch between filter and database | Can corrupt legitimate data; test with markers only |
| Keyword fragmentation | Comments or version syntax inside keywords | Naive keyword blocklist | Primarily a MySQL-family observation |
| Null byte handling | Embedded null in string | Language and driver handling mismatch | Modern stacks usually reject; note and move on |
| Parameter pollution | Same parameter supplied twice | Parser picks a different copy than the filter | Record which copy the app used as evidence |

Rules:

- A bypass proves the filter is incomplete; it does not raise severity by itself. Severity follows data impact and privileges.
- Do not chain bypasses into extraction during a standard proof. One stable bypass plus the original proof is sufficient.
- If only the WAF blocks and the application is properly parameterized, report the application as not injectable and note WAF behavior separately.

### Chaining and impact reasoning

| Chain | Precondition | Realistic effect | Proof boundary |
|---|---|---|---|
| Injection to auth bypass | Login query uses injectable identifier | Session as a test account | Test accounts only |
| Injection to tenant crossing | Tenant predicate is injectable | Reading another test tenant marker | Supplied test tenants only |
| Injection to stored XSS | Injected or stored value later rendered raw | Script execution in another context | Coordinate with XSS testing; marker only |
| Injection to SSRF-like OOB | Database can make network calls | Callback to controlled listener | Synthetic markers only |
| Injection to file access | Engine and privileges allow file functions | Often claimed, rarely needed | Do not read host files without explicit authorization |
| Injection to privilege insight | Metadata exposes roles and grants | Accurate risk statement | Metadata at proof depth only |

State inferred impact as inferred. A report that separates proven impact from plausible impact is more credible and more actionable than one that merges them.

## Tooling

Use tools to repeat and measure precisely, not to replace manual confirmation. Every automated claim must be reproduced manually before it becomes a finding.

| Tool | Use in this skill | Discipline |
|---|---|---|
| Terminal (curl or equivalent) | Replay exact requests, diff responses, time samples | Save commands and outputs verbatim for evidence |
| Browser developer tools | Observe real request shapes, storage, and client behavior | Test the request the app actually sends, not a guess |
| Burp Suite via Burp MCP | Intercept, repeat, and vary requests systematically; compare responses | Drive Repeater-style iteration through the MCP bridge; keep one variable changed per iteration |
| Burp history and search | Find sibling endpoints sharing a parameter name | Review history before expanding scope of testing |
| sqlmap | Automated detection and channel confirmation on authorized targets | Start with detection-only settings; disable extraction defaults; verify every hit manually |
| Custom scripts (Python or shell) | Boolean and timing oracle loops with statistics | Log every request and response class; enforce rate ceilings in code |
| DNS and HTTP listener (tester-controlled) | Out-of-band callback capture | Unique tokens per case; approved infrastructure only |
| Database client (when credentials are supplied) | Verify schema, privileges, and fix behavior directly | Read-only account preferred; never required for a web proof |
| Diff and hashing utilities | Compare baseline, true, and false responses | Exclude volatile fields before comparing |
| Spreadsheet or notebook | Request log, timing samples, and inference records | One row per request; no result recorded from memory |

Tooling notes:

- Through Burp MCP, use the proxy history to establish baselines and the repeater workflow to hold all request parts constant except the probe.
- Configure sqlmap conservatively: low threads, explicit risk and level, no operating-system or file-system options, and no dump options in a standard assessment. Record the exact command line in the evidence pack.
- Automate blind inference only after the oracle is proven stable manually. Automation on an unstable oracle manufactures false data at scale.
- Keep tool versions in the report appendix. Engine behavior and tool output formats change between versions.

## Evidence & reporting

Use the Evidence -> Finding -> Path format for every result.

Evidence: the raw, reproducible artifacts.

- Baseline request and response, with status, length, timing, and timestamp.
- Probe request and response for each claimed signal, minimally redacted.
- Negative control and graded control results.
- Timing table for time-based claims: baseline samples, true samples, false samples, and the delay used.
- Callback log excerpt for out-of-band claims: token, timestamp, source, and the exact interaction observed.
- Tool outputs, including the exact sqlmap or script configuration, labeled as supporting material rather than as the finding itself.
- Screenshots only when they clarify a rendered result; raw HTTP evidence is primary for this vulnerability class.

Finding: the interpreted result, written once per injectable point.

- Title naming the endpoint, parameter, and channel, for example: Boolean-blind SQL injection in the product search filter parameter.
- Location: method, path, parameter position, and authentication context.
- Engine and context, with the confidence level for each (confirmed by error text, confirmed by function behavior, or inferred).
- Root cause: how the input reaches the statement, referencing code or behavior observed, without speculation beyond the evidence.
- Impact: proven impact first, then clearly labeled plausible impact based on privileges and data sensitivity.
- Severity rationale tied to exposure, privileges, and data, not to the mere presence of injection.
- Remediation summary pointing to the Defence notes.

Path: the attack path and the remediation path.

- Entry point and prerequisites: authentication, role, tenant, or prior steps.
- Steps an attacker would need at a high level, without a weaponized runbook: reach the parameter, alter query logic through the confirmed channel, and affect the stated data or decision.
- Blast radius: which data sets, tenants, or functions share the query path.
- Fix path: the code change required, the sibling locations to audit, and the retest steps that will prove the fix.
- Retest record: date, tester, original proof replayed, variants tried, and pass or fail outcome.

Redaction rules: remove session tokens, real personal data, and credentials from evidence copies; keep an unredacted original only where the engagement rules require it and store it as directed.

## Defence notes

For developers and for validating fixes:

- Parameterize every value with bound parameters or prepared statements. Parameterization is the primary control; escaping and filtering are not substitutes.
- Never build SQL by string concatenation or language-level formatting, in any layer, including stored procedures, triggers, reports, and migrations.
- Allow-list identifiers that cannot be bound: table names, column names, sort columns, and sort directions must map through a server-side enum.
- Validate types at the boundary: integers parsed as integers, dates parsed as dates, and enums checked against fixed sets, before any query runs.
- Escape LIKE wildcards when user input is used inside a pattern, and specify the escape character explicitly.
- Apply least privilege: the application database account should have only the grants its functions need, no host file access, and no administrative rights.
- Separate accounts per service and per tenant pattern where feasible, so one injection cannot reach every data set.
- Return generic errors to clients. Log detailed database errors server-side with request correlation IDs, and alert on error-rate spikes.
- Disable stacked queries and dangerous engine features at the driver level when the application does not need them.
- Add regression tests: the original proof payloads, stored as tests, must fail to produce any differential after the fix.
- Audit ORM escape hatches in code review: raw queries, raw clauses, and identifier interpolation deserve the same scrutiny as handwritten SQL.
- Treat WAF rules as defense in depth only. A virtual patch buys time; it is not the fix and should carry an expiry and an owner.

## Common mistakes

- Declaring a finding from a scanner alert without a manual differential.
- Testing only the most obvious parameter and missing headers, cookies, JSON fields, and sort or filter positions.
- Using a single timing sample and reporting network jitter as injection.
- Extracting large volumes of real data to prove a point that metadata or a test record would have proved.
- Running destructive or write statements to demonstrate impact.
- Confusing input validation errors, parser errors, or search-engine syntax errors with database errors.
- Assuming an ORM means safety and skipping raw fragments, identifier positions, and stored procedures.
- Ignoring second-order flows: the store request looks safe, so the trigger request is never tested.
- Reporting every bypass variant as a separate finding instead of one finding with a variant table.
- Stating engine, privileges, or data sensitivity as fact when they were only inferred from a banner or a guess.
- Forgetting negative controls, so normal application variance looks like an oracle.
- Retesting only the exact reported payload after a fix and missing sibling parameters that share the builder.
- Encoding real data into out-of-band DNS names, leaking it to resolvers and logs along the path.
- Hammering a time-based oracle without rate discipline and degrading the service for real users.

## Self-check

Before closing any SQL injection work, confirm every item:

- [ ] Target, scope, permission, accounts, and stop conditions were recorded before the first probe.
- [ ] A clean baseline exists for every tested vector.
- [ ] Each claimed signal was reproduced at least twice with a negative control.
- [ ] The channel is classified: error, union, boolean-blind, time-blind, or out-of-band.
- [ ] The engine claim is labeled confirmed or inferred, with its basis stated.
- [ ] Timing claims rest on multiple baseline, true, and false samples.
- [ ] Proof stayed at metadata or test-record depth; no bulk or real data was taken.
- [ ] No destructive statement was executed at any point.
- [ ] Out-of-band tests used unique tokens and synthetic markers only.
- [ ] ORM raw paths, identifier positions, and sibling parameters were checked.
- [ ] Second-order trigger paths were considered for every stored input.
- [ ] Evidence follows Evidence -> Finding -> Path with raw requests preserved.
- [ ] Impact separates proven facts from labeled inferences.
- [ ] Remediation names parameterization and identifier allow-listing explicitly.
- [ ] Retest steps are defined for the original proof and its variants.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
