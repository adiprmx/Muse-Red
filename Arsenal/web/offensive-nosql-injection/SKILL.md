---
name: offensive-nosql-injection
description: NoSQL injection testing for authorized assessments: detect, confirm, and characterize operator injection, authentication bypass, blind regex extraction, and aggregation pipeline injection in MongoDB and related document stores when validating data-access controls. Use when an endpoint passes client-supplied JSON or form data into a NoSQL query.
---

# NoSQL Injection

> Systematic, authorized proof-of-concept testing for NoSQL injection: operator injection, authentication bypass, blind extraction, and pipeline manipulation in document-oriented data stores.

NoSQL injection is what happens when the query itself is data, and the attacker gets to write part of that data. In a relational stack the dangerous moment is a string becoming SQL syntax. In a document store the dangerous moment is quieter: a value the developer expected to be a string arrives as an object, and the object carries operators. A login form that was supposed to ask "is the password equal to this string?" ends up asking "is the password not equal to null?" — and the database, doing exactly what it was told, answers yes and returns the first user in the collection.

That shape is why this class survives in modern stacks that have long since parameterized their SQL. There is no SQL string to escape from, so developers assume there is nothing to inject into. But a MongoDB query is a JSON-shaped document, and any layer that copies client JSON — or client form fields parsed into nested objects — straight into a query filter has handed the client authorship of the query logic. The operators are the syntax. Controlling an operator is controlling the predicate, and controlling the predicate on an authentication query is an authentication bypass; controlling it on a search query is a data oracle; controlling an aggregation pipeline is, in the worst cases, read access to collections the endpoint was never meant to touch and write access through output stages.

This skill is the dedicated methodology for that class. It treats MongoDB as the primary surface, because MongoDB is where the operator model, the driver ecosystem, and the vulnerable application patterns are best documented and most widely deployed. It treats the Node.js, Express, and Mongoose stack in depth, because that is the classic injection context: permissive body parsers, a query-string parser that happily builds nested operator objects out of bracket syntax, and an ORM whose casting behaviour is a partial defence that is routinely mistaken for a complete one. Other engines — CouchDB, Cassandra, Redis-adjacent contexts — are covered at honest survey depth: what genuinely transfers from the MongoDB methodology, what does not, and where the analogy breaks down and a different skill takes over.

The working standard throughout is proof depth, not exploitation depth. Prove that an operator you supplied changed the query's logic, prove an authentication decision flipped for a test account, extract a handful of characters of a test record's field through a blind oracle to prove the channel — then stop, record, and report. The finding is the broken trust boundary between client data and query structure. Everything beyond the minimum stable proof is risk without evidentiary value.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Primary target | MongoDB-backed applications, principally Node.js / Express / Mongoose stacks |
| Secondary targets | CouchDB (Mango selectors), Cassandra / CQL (survey depth), Redis-adjacent command contexts (survey depth) |
| Core weakness | CWE-943 — Improper Neutralization of Special Elements in Data Query Logic |
| Primary channels | In-band result changes, boolean oracles, regex blind oracles, error oracles, timing oracles |
| Classic contexts | JSON request bodies, extended query-string / form parsing (`qs` bracket syntax), aggregation pipeline construction |
| Proof standard | Operator control proven with paired controls; authentication proof on test accounts only; blind extraction to a few characters of a test record only |
| Out of scope by default | Bulk extraction, real-user session takeover, pipeline writes to production collections, destructive operators |
| Sibling skills | SQL injection for relational targets; LDAP and XPath injection skills for directory and XML query targets |

NoSQL injection occurs when attacker-controlled input is incorporated into a NoSQL query in a position where it can change the query's logic — most commonly when a client-supplied object, rather than a scalar value, is accepted as a field's comparison value and its keys are interpreted as query operators. Unlike SQL injection, there is usually no quoting context to break out of and no statement syntax to append. The injection is structural: the input changes the shape of the query document itself.

Three construction patterns account for the overwhelming majority of real cases:

- **Object passthrough.** A request body field is copied into a query filter without type enforcement. The client sends an object where a string was expected, and the object's keys become operators.
- **Parser-shaped objects.** A form or query-string parser that supports bracket notation builds nested objects from flat input. The client never sends JSON at all, yet the application receives — and forwards — an operator object.
- **String-built queries and pipelines.** Query fragments, `$where` JavaScript, or aggregation stages are assembled from client strings. These are rarer, closer in spirit to classic SQL injection, and often more powerful where they exist.

Key concepts the tester must hold throughout:

- **Filter / query document:** the object the application hands to the driver, for example `{"username": "alice", "password": "secret"}`. Equality is implicit; each field maps to a value or to an operator object.
- **Operator object:** a value object whose keys begin with `$`, for example `{"$ne": null}`. Where a scalar was expected, an operator object replaces "equals this" with an arbitrary comparison.
- **Injection position:** the field, array element, pipeline stage, or JavaScript string whose content the client controls.
- **Oracle:** the observable difference that answers a yes/no question — result count, a specific record appearing, a redirect, a status code, response length, an error, or a delay.
- **Casting layer:** any code between the request and the driver that coerces values to declared types. In Mongoose stacks this layer decides whether an operator object survives to reach MongoDB at all.
- **Privilege context:** the database user the application connects as. It bounds what a confirmed injection can reach, especially for aggregation stages that read other collections or write output.

> **The principle:** A finding is complete only when the injection position, the operator or stage that was controlled, the oracle, and a reproducible pair of control requests are all recorded. A scanner alert or a single anomalous 500 is a lead, not a finding.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- An endpoint accepts JSON bodies and passes fields into lookups, search filters, or login queries against a document store, especially a MongoDB-backed Node.js, Express, or Mongoose stack.
- A form or query string uses bracket parameters, nested parameters, or array parameters, and the values plausibly reach a database query.
- A login, password-reset, token-lookup, or tenant-lookup flow depends on client-supplied identifiers whose type the server does not visibly enforce.
- Responses change in count, ordering, or content when a field's value changes shape — for example when an empty value, an array, or a JSON object is supplied where a string is normal.
- Error text names MongoDB, a MongoDB driver, Mongoose casting, CouchDB, or a document-store query parser, or stack traces show query construction from request objects.
- An API exposes flexible filtering: client-built filter objects, search builders, report definitions, or aggregation-shaped parameters.
- Code review flags request objects spread or assigned into query filters, `find` / `findOne` calls fed directly from request bodies, `$where` built from input, or aggregation pipelines containing client-supplied stages.
- Retesting a previously reported NoSQL injection after a fix, to confirm the fix enforces types and operator policy on all variants and sibling endpoints, not only the reported field.

Do not use this skill as the primary method when:

- The target is relational — MySQL, PostgreSQL, SQL Server, Oracle, SQLite, or a SQL API over any engine. Use the SQL injection skill; its syntax, channels, and payload discipline are different.
- The query language is LDAP or XPath. Those are data-query injections under the same CWE-943 umbrella, but their operators, escaping rules, and oracles belong to their own skills.
- The suspected flaw is in a search engine's own query DSL (for example a Lucene-style query-string parser) rather than a document-store filter. Note the overlap, but test that surface with its own grammar.
- The behaviour is only wildcard or pattern abuse in an otherwise correctly typed string field. That is a search-logic issue; classify it honestly rather than inflating it into injection.
- Permission does not cover active probing of the relevant endpoints, or the only available proof would require extracting real user data.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single operator probe until this record exists.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Hostnames, base URLs, applications, and API versions in scope |
| Scope | Included paths, parameters, accounts, tenants, and environments |
| Exclusions | Endpoints, data sets, third-party collections, and actions explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Test accounts, roles, and tenant IDs supplied for the assessment |
| Data limits | Maximum records, proof depth, and prohibited data categories |
| Rate limits | Request-rate ceiling, concurrency ceiling, and quiet hours if any |
| Stop conditions | Errors, latency, lockouts, account impact, or business impact that require pausing |
| Contacts | Technical and escalation contacts for suspected impact |

Authorization rules:

- Authorized use only. Test only systems, accounts, and data named in scope.
- Prefer staging or dedicated test tenants when they mirror production logic and data shapes.
- Use test-owned records first. Authentication bypass proofs run against supplied test accounts, never against a real user's session.
- Extract to proof depth only: a few characters of a test record's field through a blind channel proves the channel. Full credential or personal-data extraction is not a proof technique.
- Never run write-capable aggregation stages (`$merge`, `$out`) or update/delete operations against production collections as a proof technique. If the engagement explicitly authorizes a pipeline-write proof, use a test collection, record the authorization separately, and clean up.
- Respect lockout and availability: authentication probing can lock accounts and regex probing can be expensive on large collections. Stop and report if either impact appears.
- Treat any real personal data encountered incidentally as sensitive evidence: minimize, redact in reports, and handle per the engagement data rules.
- If an injection reaches a collection or system outside scope — for example an aggregation `$lookup` into an unrelated service's collection — stop at the proof that the join is possible, preserve the evidence, and notify the authorizer before any follow-up.

## Workflow

```mermaid
flowchart LR
    A["1 · Map the query surface"] --> B["2 · Probe input-shape handling"] --> C["3 · Prove operator control"] --> D["4 · Classify the channel and the impact shape"] --> E["5 · Characterize at proof depth"] --> F["6 · Validate defences and variants"] --> G["7 · Document, report, and retest"]
```

### Phase 1 - Map the query surface

1. Enumerate endpoints that read persistent data: login, token and invite lookup, search, list, filter, detail, export, reporting, and account recovery.
2. For each endpoint, list every input vector: JSON body fields, query-string parameters, form fields, path segments, headers, and cookies.
3. Record the normal shape of each input as the real client sends it: scalar string, number, boolean, array, or nested object. The gap between the normal shape and the shapes the server accepts is the testing surface.
4. Capture a clean baseline request and response for each vector, including status, length, timing, result count, and key body markers.
5. Identify the likely stack from headers, error pages, cookie names, technology signals, and any prior engagement knowledge. Treat the engine and framework as hypotheses to confirm, not facts.
6. Prioritize vectors: authentication and lookup flows first, then unauthenticated search and filter, then authenticated reporting and export.

### Phase 2 - Probe input-shape handling

1. For each field, replay the baseline with the value's shape changed one step at a time: empty string, empty array, single-element array, empty object, and an object with a harmless key.
2. Observe whether the application rejects the shape (validation or cast error), coerces it (stringified, first element taken), or forwards it (result set changes in a query-shaped way).
3. In form and query-string contexts, test whether bracket notation builds nested objects: send the field with a bracketed key and compare against baseline and against a bracketed key that cannot be an operator.
4. In JSON contexts, test whether the content type is enforced. Note endpoints that parse JSON bodies on routes the UI only ever calls with forms, and vice versa.
5. Vary one input at a time. Keep method, headers, session, and all other inputs constant so any differential is attributable.
6. Record every anomaly with the exact request. Shape-dependent behaviour that looks like mere validation may be the edge of an injection; note it and carry it into Phase 3.

### Phase 3 - Prove operator control

1. Pick the field with the clearest shape-dependent behaviour and submit a known operator with an inert, predictable effect, starting from the least surprising: an equality restated as an operator, then a not-equals against an impossible value.
2. Build a control pair: one operator condition that must be true for a known test record and one that must be false, with everything else identical.
3. Reproduce the differential at least twice. A single changed response is not proof.
4. Run a negative control: a benign object or key that is not an operator must not produce the operator's signal. This separates operator interpretation from generic object handling.
5. Decide which operator families the position accepts — comparison, set membership, existence, regex, logical — by testing one representative of each, always against test records.
6. Stop expanding once operator control is stable. Record the exact filter the application is believed to have built, labeled as inferred unless logs or errors confirm it.

### Phase 4 - Classify the channel and the impact shape

1. Classify the channel: in-band (results returned), boolean (a stable true/false difference), error (driver or cast errors), or timing (delay-correlated).
2. If the position is an authentication or lookup predicate, test the bypass shape against a supplied test account only, and record whether the returned identity is the expected test identity, the first record in the collection, or an error.
3. If a regex position is accepted, confirm a regex oracle with anchored prefix probes against a test record before any extraction is contemplated.
4. If the endpoint builds an aggregation pipeline, determine whether client input lands inside a stage value, as a whole stage, or as the pipeline itself. These are three different findings in severity and fix.
5. Identify the privilege context when it can be proven safely — for example from error text or engagement documentation — and record it as confirmed or inferred.
6. Decide the minimum proof the report needs and stop there.

### Phase 5 - Characterize at proof depth

1. For data-access impact, prove reach with a test record or a count differential, not with rows from real collections.
2. For blind channels, extract only enough of a test record's field to prove the oracle is data-bearing — a length plus the first few characters is a complete proof.
3. For authentication impact, prove the logic bypass with a test account and state plainly whose session was and was not obtained.
4. For pipeline impact, prove a cross-collection read with a `$lookup` against a test or known-empty collection where possible; state write-stage risk as inferred unless a write proof was separately authorized.
5. Assess tenant isolation using only supplied test tenants: whether an operator in one tenant's lookup can match another test tenant's record.

### Phase 6 - Validate defences and variants

1. Retest the confirmed position through every content type and parser the endpoint accepts — JSON, form, query string — because each parser builds objects differently.
2. Test sibling fields and sibling endpoints that share the handler or query builder. Fixes are often applied to one field only.
3. Test the same field in array and nested-object positions; casting and validation frequently differ by position.
4. Distinguish an application fix from a proxy or WAF block: a blocked payload in front of a still-injectable backend is a defence-in-depth note, not a closed finding.

### Phase 7 - Document, report, and retest

1. Assemble the evidence pack per the Evidence & reporting section.
2. Write the finding with business impact stated in terms of identity, data, and trust boundaries, not payload cleverness.
3. Propose remediation: strict type enforcement, operator allowlists, schema validation, and least-privilege database users.
4. After a fix, retest the original proof, its parser variants, and sibling fields, and record the retest result with dates.

## Techniques

### How NoSQL query construction differs from SQL

The mental model matters because it decides where the tester looks. A SQL query is a string in a grammar; injection is a string escaping its literal context and becoming grammar. A MongoDB query is a document; injection is a document gaining keys the developer never intended.

| Aspect | Relational / SQL | MongoDB / document store |
|---|---|---|
| Query form | Text statement in a formal grammar | BSON/JSON-shaped document of field predicates |
| Default predicate | Explicit operators in the statement text | Implicit equality per field |
| Operator position | Keywords and symbols in the string | Keys inside a value object, prefixed with `$` |
| Type system | Column types coerce compared values | Comparisons are type-sensitive; values carry BSON types |
| Injection primitive | Break out of a literal, append syntax | Replace a scalar with an operator object |
| Primary defence | Parameterized statements | Strict typing plus operator allowlisting at the boundary |
| Blind oracle | Boolean condition inside a statement | Operator condition, most often `$regex`, evaluated per document |
| Multi-collection access | JOIN written in the statement | `$lookup` stage inside an aggregation pipeline |

Consequences for testing:

- There is often no error to provoke. A well-formed operator object is a valid query; the signal is a changed result set, not a syntax error.
- The payload is structural, so transport encoding is about how the parser builds objects, not about escaping quotes. Quote-escaping defences are irrelevant here.
- Type is a security boundary. A filter that receives the string `"123"` and a filter that receives the number `123` are different queries in MongoDB, and a filter that receives an object is a different class of query entirely.
- The same field can be safe in one position and injectable in another, because casting and validation are per-code-path, not per-collection.

### The query model in brief

A MongoDB `find` filter matches documents field by field. Each field maps either to a value (equality, with type-sensitive comparison) or to an operator object combining one or more operators. Multiple fields are implicitly ANDed. Logical operators (`$and`, `$or`, `$nor`) take arrays of sub-filters. Aggregation pipelines are a separate, more powerful query form: an array of stage documents, each stage transforming a stream of documents.

```javascript
// Equality filter — what the developer intends
db.users.findOne({ username: "alice", password: "s3cret" })

// The same filter with an operator object in the password position —
// what the client can submit if the object is passed through unchecked
db.users.findOne({ username: "alice", password: { $ne: "" } })

// Logical composition
db.users.find({ $or: [ { role: "admin" }, { role: "auditor" } ] })

// Aggregation pipeline form
db.orders.aggregate([
  { $match: { status: "paid" } },
  { $group: { _id: "$customerId", total: { $sum: "$amount" } } }
])
```

Everything in this skill follows from one question: how much of that document — a value, an operator object, a sub-filter, a stage, the whole pipeline — can the client author?

### Operator catalogue

The operators below are the tester's working set. All are documented in the MongoDB manual's query and projection operator reference; behaviour described here follows that reference.

| Operator | Meaning in a filter | Testing significance |
|---|---|---|
| `$eq` | Equal to a value (type-sensitive) | Restating equality as an operator proves the object position is interpreted |
| `$ne` | Not equal to a value | The classic bypass operator: matches every document where the field differs, including, for a missing-field case, documents without the field |
| `$gt` / `$gte` | Greater than / greater than or equal | Range oracles on numbers, dates, and strings; useful for ordered binary search |
| `$lt` / `$lte` | Less than / less than or equal | The complementary half of range oracles |
| `$in` | Field equals any value in an array | Tests candidate sets in one request; also a way to probe type handling per element |
| `$nin` | Field equals no value in an array | Broad-match primitive; paired with `$in` gives a clean control pair |
| `$exists` | Field is present (`true`) or absent (`false`) | Schema discovery: which fields exist on matched documents |
| `$type` | Field holds a value of a given BSON type | Distinguishes string, number, object, array, and ObjectId fields during characterization |
| `$regex` | Field matches a regular expression | The primary blind-extraction oracle; also a pattern-abuse surface on typed string fields |
| `$size` | Array field has exactly this length | Length oracle for array fields |
| `$all` | Array field contains all listed values | Set-membership probing on array fields |
| `$elemMatch` | An array element matches all given conditions | Operator nesting inside arrays; a second injection layer in array positions |
| `$not` | Negates an operator expression or regex | Control-pair construction and filter-logic probing |
| `$and` / `$or` / `$nor` | Logical composition of sub-filters | Where a whole sub-filter is client-controlled, these compose arbitrary logic |
| `$expr` | Aggregation expression used inside a query filter | Compares fields to fields and evaluates expression operators; a richer oracle where accepted |
| `$where` | JavaScript expression evaluated per document | Server-side JavaScript context; see the dedicated deep dive for limits and version caveats |
| `$mod` | Field value modulo divisor equals remainder | Minor oracle; occasionally the only numeric operator a filter accepts |
| `$text` | Text-index search with its own search string syntax | A distinct parser surface where text indexes are used; treat separately from operator injection |

Notes on behaviour that testing depends on:

- `$ne` and `$nin` also match documents where the field does not exist. A bypass built on `$ne` can therefore return an unexpected first document — often an administrator created early in the collection's life. Record which document was returned; do not assume it.
- `$regex` applies to string fields. Against non-string fields it simply does not match, which itself is usable as a type oracle when paired with `$type`.
- Regex matching in MongoDB uses the PCRE-compatible engine documented in the manual, and an unanchored pattern scans anywhere in the string. Anchoring with `^` is what turns it into a prefix oracle.
- `$expr` accepts aggregation expression operators — string, arithmetic, comparison, and conditional families — inside a normal query. Where a filter position accepts `$expr` from the client, the oracle is substantially richer than comparison operators alone, including field-to-field comparison.
- Operator objects can nest and combine: `{ $gte: 10, $lt: 20 }` is one field's value. A position that accepts one operator usually accepts the full object.

### Injection contexts at a glance

| Context | How the operator object arrives | Typical signal | First control pair |
|---|---|---|---|
| JSON body field | Client sends an object as a field value | Result set or identity changes | `$eq` restated vs `$ne` impossible value |
| Query string (extended parser) | Bracket syntax builds the object server-side | Same as JSON, on a GET route | Bracketed operator vs bracketed non-operator key |
| Form body (extended parser) | Same bracket mechanism over POST form data | Login or search behaviour changes | Same as query string |
| Array element | Object inside a client-supplied array reaches `$elemMatch` or a filter position | Element-level match changes | Matching vs non-matching element condition |
| Nested document field | Dotted or nested path field is client-controlled | Sub-document predicate changes | Operator on the nested path vs scalar |
| `$where` string | Client string is concatenated into JavaScript | Error or boolean difference from JS evaluation | True JS expression vs false JS expression |
| Aggregation stage value | Client value lands inside a `$match` or other stage | Pipeline output changes | Operator inside `$match` vs scalar |
| Whole pipeline / stage | Client supplies stage documents or the pipeline array | Unexpected collections or shapes in output | Benign stage vs stage reading a test collection |

## Deep dive: the Node / Express + Mongoose stack

This stack is the classic context for a reason: three individually reasonable defaults compose into an injection. A JSON body parser preserves objects. An extended form parser manufactures objects. A data layer that accepts plain objects as filters executes whatever operators those objects contain. Understanding each layer tells the tester which transports to try and tells the developer which layer actually has to change.

### The vulnerable shape

The canonical vulnerable handler copies request fields into a query without type enforcement:

```javascript
// Vulnerable pattern — request objects flow straight into the filter
app.post('/login', async (req, res) => {
  const user = await User.findOne({
    username: req.body.username,
    password: req.body.password
  });
  if (user) {
    req.session.userId = user._id;
    return res.redirect('/account');
  }
  res.status(401).send('Invalid credentials');
});
```

With a normal form submission, `req.body.username` and `req.body.password` are strings and the filter is an equality check. With a JSON body, the client chooses the type of each field:

```http
POST /login HTTP/1.1
Host: nosql-lab.local
Content-Type: application/json

{"username": {"$ne": null}, "password": {"$ne": null}}
```

The filter that reaches MongoDB is now "username is not null AND password is not null", which matches the first document in the collection. No quote was escaped, no syntax was broken; the query document simply grew operators. Variants of this handler appear with destructuring (`const { username, password } = req.body`), with whole-body passthrough (`User.findOne(req.body)`), and inside generic search handlers that merge request query objects into filters. Whole-body and whole-query passthrough are the most severe form: every field and every operator is client-controlled.

### Body parsers: where the types are decided

| Parser / setting | What the application receives | Injection consequence |
|---|---|---|
| `express.json()` | Parsed JSON with full type fidelity: objects, arrays, numbers, booleans, null | Direct operator objects in any field position |
| `express.urlencoded({ extended: true })` | Objects built by the `qs` library, including nested objects from bracket keys | Operator objects manufactured from flat form/query input |
| `express.urlencoded({ extended: false })` | Flat key/value strings via the built-in querystring parser; bracket keys stay literal key names | Bracket operator injection does not build objects; JSON routes may still be exposed |
| Framework JSON parsing in other stacks | Equivalent type fidelity wherever the language maps JSON objects to maps/dictionaries | Same object-passthrough risk, language permitting |

Testing implications:

- Always test both content types an endpoint tolerates. Routes are frequently reachable with `application/json` even when the UI only ever submits a form, because the JSON parser is mounted globally.
- A 400 or cast error on one content type and acceptance on another is itself a useful map of which parser and casting path handled the request. Record it per content type.
- Content-type confusion is a parser question, not a bypass trick: the finding, if any, is still the query position that accepted the operator.

### `qs` bracket syntax: operators without JSON

The `qs` library parses bracketed keys into nested objects. That single behaviour turns query strings and form bodies into an operator-injection transport on any stack that uses an extended parser:

```text
username[$ne]=&password[$ne]=
```

is parsed as:

```javascript
const parsed = { username: { $ne: "" }, password: { $ne: "" } };
```

A login request carrying that shape as a GET query string:

```http
GET /login?username[$ne]=&password[$ne]= HTTP/1.1
Host: nosql-lab.local
```

or as a form body:

```bash
curl -s -i 'http://nosql-lab.local/login' \
  --data 'username[$ne]=&password[$ne]='
```

reaches exactly the same filter as the JSON object payload, provided the handler reads from the parsed query or body without type checks. The same mechanism builds arrays (`field[]=a&field[]=b`) and deeper nesting (`a[b][$gt]=0`), so any nested filter position the handler forwards can be addressed from flat input.

Parser details that matter in testing:

- `qs` depth, array, and parameter limits exist and are configurable. A payload that fails at one nesting depth may succeed shallower; test the shallowest shape that expresses the operator first.
- Some frameworks bundle their own extended parsing with different defaults. Behaviour must be proven per target with the control-pair method, never assumed from the presence of Express alone.
- Defenders sometimes block the literal string `$ne` in query strings while leaving JSON bodies open, or the reverse. Parser variants are separate test cases in the evidence, not interchangeable payloads.

### Where the pattern hides in real code

| Code shape | Why it is risky | Test focus |
|---|---|---|
| `Model.find(req.query)` / `Model.find(req.body)` | Entire filter is client-authored | Any field, any operator, logical operators at top level |
| `Model.findOne({ field: req.body.field })` | Single field passthrough | That field's operator object |
| Object spread into a filter: `{ ...req.body, tenant: id }` | Client keys merge with server keys; later keys win or coexist | Fields the server believes it fixed, plus added fields |
| Query-builder helpers that merge a `filters` object | The helper trusts its input object | The endpoint that supplies the object, not the helper |
| Search endpoints building `$regex` from input | Pattern itself is client-controlled even when typed as string | Anchor and oracle behaviour of the supplied pattern |
| Report/export definitions stored then executed | Stored filter object fires later in a privileged context | Store with a test marker, then exercise the trigger |

## Deep dive: operator injection

### Proving control with inert operators first

Payload discipline starts inert. The first operator sent should change nothing if the developer's intended query is honoured, and change everything about how the tester interprets the response if it is not:

1. **Restated equality.** Send `{"$eq": "<correct value>"}` for a test record's field. If the position is interpreted as an operator object, the response equals the baseline. If the application stringifies or rejects objects, the response differs — also informative, and harmless.
2. **Impossible inequality.** Send `{"$ne": "<correct value>"}`. The test record must disappear from results. Paired with step 1, this is a complete boolean proof of operator control.
3. **Impossible equality.** Send `{"$eq": "<value that does not exist>"}`. Results must empty. This guards against the trap where `$ne` appears to work only because the endpoint ignores the field entirely.
4. **Non-operator control.** Send `{"probe": "<correct value>"}` — an object without operator keys. Whatever it does (error, empty result, ignored) is the baseline for "object handling" and must differ from the operator signals before operator control is claimed.

Only after those four controls sort correctly does the tester widen to other operator families, one family at a time, always against test records.

### Operator families and what each proves

| Family | Representatives | What acceptance proves | Typical use in a proof |
|---|---|---|---|
| Comparison | `$eq`, `$ne`, `$gt`, `$gte`, `$lt`, `$lte` | Arbitrary predicates on the field | Bypass predicates; ordered oracles |
| Set membership | `$in`, `$nin` | Array-valued conditions accepted | Candidate testing in one request; broad-match controls |
| Existence / type | `$exists`, `$type` | Schema-level probing accepted | Field discovery on matched documents |
| Pattern | `$regex`, `$options` | Pattern evaluation on string fields | Blind extraction oracle; pattern-abuse classification |
| Array | `$all`, `$size`, `$elemMatch` | Conditions inside array fields | Length and membership oracles on arrays |
| Logical | `$and`, `$or`, `$nor`, `$not` | Sub-filter composition | Only where a whole sub-filter position is controlled |
| Expression | `$expr` | Aggregation expressions inside a query | Field-to-field and function-based oracles |
| JavaScript | `$where` | Server-side JS evaluation | Separate deep dive; highest scrutiny, strictest limits |

### Authentication bypass patterns

Authentication queries are the highest-value operator position because the predicate is the security decision. The documented patterns, all proven against test accounts only:

**Pattern 1 — both fields widened.** Username and password both receive `{"$ne": null}` (JSON) or bracket equivalents. The filter matches the first document with both fields present. The session obtained is that document's identity — record it exactly. In many real collections the first user is an administrator seeded at install time, which is why this pattern is rated critical when proven, but the report must state the identity actually obtained in the lab or test tenant, not the identity assumed.

**Pattern 2 — known username, widened password.** With a known test username kept as a scalar and the password widened to `{"$ne": ""}` or `{"$gt": ""}`, the filter reduces to "this user exists". This is the cleaner proof: the identity is deterministic, and it isolates the password predicate as the broken control.

**Pattern 3 — widened username, known password.** Less common in impact, useful diagnostically: it shows which of the two predicates the application actually enforces and whether any second check (for example a post-query password comparison in code) exists. If the application compares a password hash in code after the query, operator bypass of the query alone will fail — record that as a compensating control observed, not as absence of injection, if operator control was still proven on the query.

**Pattern 4 — regex-assisted targeting.** Where comparison operators are filtered but `$regex` survives, a username pattern such as `{"$regex": "^adm"}` combined with a widened password narrows the matched document toward a chosen account class. Use only to demonstrate reach toward a test account with a matching prefix; never to hunt real administrator accounts.

**Pattern 5 — `$in` candidate testing.** A password position accepting `{"$in": ["<candidate1>", "<candidate2>"]}` tests several values in one request. As a proof it demonstrates set-membership acceptance; as an attack it would be credential guessing, which is outside proof scope and usually louder than the finding requires.

What a bypass proof must record:

- The exact request, the identity returned, and how identity was established (profile endpoint, session content, response body).
- Whether the account was a supplied test account. If a non-test identity was returned by a both-fields-widened proof in a production-shaped environment, stop, do not use the session further, and report immediately per the engagement rules.
- Whether any second factor or post-query check intervened.

### Beyond authentication: lookup, tenant, and filter positions

| Position | Injection effect | Proof shape |
|---|---|---|
| Password-reset / invite token lookup | Token predicate widened to match any valid token document | Widened lookup returns a test token record; never redeem a real token |
| Tenant / organization scoping field | Scope predicate widened or negated, crossing tenant boundary | One test tenant's lookup returns the other test tenant's marker record |
| Role / status filter on list endpoints | Filter widened to include privileged or unpublished states | Count and marker differential between scalar and operator requests |
| Price / range filters in search | Range operators replace equality, altering result economics | Documented as logic impact with test records |
| ID lookup accepting objects | `_id` position accepts operators, returning first or arbitrary documents | Operator returns a different test document than the scalar baseline |

### JSON body injection vs query-string injection

The two transports reach the same filter by different roads, and the differences decide test order and fix verification:

| Aspect | JSON body | Query string / form via `qs` |
|---|---|---|
| Type fidelity | Full: numbers, booleans, null, nested objects, arrays | Strings at the leaves; structure from brackets; numbers arrive as strings unless cast |
| Operator spelling | `{"$ne": null}` as a real object | `field[$ne]=` as bracket keys |
| Where seen | APIs, single-page-app backends, mobile backends | Server-rendered forms, GET search endpoints, legacy routes |
| Logging visibility | Bodies often unlogged; payload may be invisible in access logs | Query strings are routinely logged, including by intermediaries |
| Parser limits | Body-size limits | `qs` parameter/depth limits; URL length limits |
| Fix verification | Retest with objects, arrays, and typed scalars | Retest with bracket keys, encoded brackets, and duplicate keys |

Practical notes:

- A `$ne: null` proof and a `$ne: ""` proof are not identical: null comparisons interact with missing fields and BSON type ordering. If one form fails and the other succeeds, record both; the difference is evidence about the data shape.
- URL-encoding brackets (`%5B`, `%5D`) is a transport necessity in some clients, not a filter bypass. Keep the decoded form in the evidence so the request is reproducible.
- Duplicate-parameter behaviour (the same field supplied twice) is parser-defined. If it changes which value reaches the filter, record which copy won; that is a parser differential worth its own line in the report.

## Deep dive: blind extraction via `$regex`

When an injectable position returns no data directly — only "found / not found", a redirect, a count, or a generic page — a `$regex` condition on a string field turns the endpoint into a per-document oracle. This is the NoSQL analogue of boolean-blind SQL injection, with the pattern itself as the condition language.

### The oracle contract

Before extracting anything, establish the contract with a test record whose target field value is known:

1. Anchor a pattern to the known value's first character: `^a` for a value starting with `a`. The oracle must answer true.
2. Anchor a pattern to a wrong first character: `^b`. The oracle must answer false.
3. Repeat both. Only a stable, repeatable pair qualifies the endpoint as an oracle.
4. Confirm a non-regex control (scalar wrong value) also answers false, so the differential is attributable to pattern evaluation and not to generic error handling.

### Character-by-character prefix extraction

The standard method grows a known prefix one character at a time. To test whether the next character of a test record's field is `c`, given known prefix `P`, submit a pattern equivalent to `^Pc` and read the oracle. In JSON form, against a username-keyed lookup whose password field is the oracle:

```json
{"username": "labuser", "password": {"$regex": "^S3c"}}
```

A true answer extends the prefix; the tester then tries the next position. Discipline:

- Extract from test records only, and stop at proof depth: a length plus the first few characters proves the channel end-to-end. There is no evidentiary reason to recover a full field.
- Escape regex metacharacters when the known prefix contains them. A `.` in a password is a wildcard unless escaped as `\\.`, and an unescaped metacharacter silently corrupts the inferred prefix.
- Prefer candidate sets ordered by likelihood for human-chosen values, but verify each inferred character with a second, differently shaped pattern before recording it.

### Binary search with character classes

Linear candidate testing costs up to one request per alphabet position per character. Character classes cut this to a binary search: a class pattern such as `^P[a-m]` asks whether the next character falls in the lower half of the alphabet, and each answer halves the remaining range. For a 64-symbol alphabet, roughly six requests identify a character instead of up to sixty-four.

```text
^P[a-m]    true  -> character is in a-m, narrow further
^P[n-z]    asked only if the first answer was false
^P[0-9]    digit class, asked when letter classes both fail
```

Method rules:

- Define the alphabet from the field's real constraints (for example the character set a token generator uses) when known; a wrong alphabet manufactures false negatives at the boundary symbols.
- Keep class boundaries exact and non-overlapping, and include a final single-character confirmation for every inferred character. A class result alone is a range claim, not a character claim.
- Log every request and answer. Blind inference without a log cannot be audited and produces unverifiable findings.

### Length and existence oracles

Often the first question is not a character but a length or a presence:

| Question | Pattern / operator shape | Notes |
|---|---|---|
| Field length is exactly n | `^.{n}$` | The dot matches any character except line terminators; adequate for typical token and password fields |
| Field length is at least n | `^.{n,}` | Paired with the exact-length form, brackets the length quickly |
| Field exists on the document | `$exists: true` on that field | Schema discovery before choosing an extraction target |
| Field has a given BSON type | `$type: "string"` (or the numeric type code) | A regex oracle only works on string-typed values; confirm type first |
| Array field length is n | `$size: n` | Exact-length only; combine two sizes' answers carefully |

### Error and timing oracles

Where the response body never changes, two weaker oracles remain:

- **Error oracle.** Some stacks surface driver or cast errors for malformed patterns while accepting valid ones, or error only when a condition forces evaluation down a particular path. An error differential is usable only if it is condition-driven and repeatable; generic 500s on any object input are parser evidence, not an oracle.
- **Timing oracle.** A pattern engineered to be expensive — deeply nested quantifiers over a long non-matching string is the textbook shape — can delay evaluation measurably when it is evaluated against a matching candidate document and skipped otherwise. This is fragile and potentially expensive on large collections: catastrophic-backtracking patterns can consume real server CPU. Use timing only when no content oracle exists, use the smallest measurable effect, measure a baseline distribution first, and stop at the first sign of service impact. In many engagements the correct decision is to report the boolean channel as proven by design and leave timing unproven.

### Oracle failure modes

| Symptom | Likely cause | Response |
|---|---|---|
| Every pattern answers true | The field is ignored, or the pattern is applied to a different field than believed | Re-run the impossible-equality control; remap the position |
| Every pattern answers false | Field is numeric/ObjectId typed, pattern is being escaped by the app, or regex is stripped | Check `$type`; inspect whether the app wraps input in its own anchors |
| Answers flip between repeats | Caching, load balancing across differently patched nodes, or rate limiting | Add a benign cache-busting parameter if tolerated; record node indicators |
| Extraction contradicts itself mid-string | Unescaped metacharacter in the inferred prefix | Re-derive from the last verified position with escaping |
| Latency climbs as testing proceeds | Expensive unanchored patterns scanning a large collection | Anchor every pattern; reduce rate; pause and report if impact persists |

## Deep dive: aggregation pipeline injection

Aggregation is MongoDB's second query language: a pipeline is an array of stage documents, and each stage — `$match`, `$group`, `$sort`, `$lookup`, `$project`, and others documented in the manual — transforms the document stream. Injection here comes in three grades, and grading correctly matters more than payload variety.

### Grade 1 — operator inside a stage value

The application builds a fixed pipeline but places client input inside a stage, most often a `$match`:

```javascript
// Application-built pipeline, client value inside $match
db.orders.aggregate([
  { $match: { customerId: req.body.customerId, status: "paid" } },
  { $group: { _id: null, total: { $sum: "$amount" } } }
])
```

An operator object in `customerId` behaves exactly as it would in `find`: the predicate widens, and the aggregate now sums over other customers' orders. The proof and the fix are the same as for `find` operator injection; the impact statement should note that aggregates leak information (sums, counts, averages) even when individual documents are never returned — a count or sum differential is itself a boolean oracle over the whole collection.

### Grade 2 — client-controlled stage content

The application lets the client supply the contents of a stage the application chose — for example a client-built `$match` document, a `$sort` specification, or a `$group` key. Impact grows:

- A client `$match` document is a full filter: any operator, any field, including fields the endpoint never exposes. Existence and regex oracles now apply to every field in the collection.
- A client `$sort` or `$project` shapes what is returned and in what order; a `$project` that can add or retain fields can surface fields the API normally suppresses.
- A client `$group` key can aggregate over sensitive fields, turning the endpoint into a statistics oracle over data it was meant to return only as individual, authorized records.

Proof discipline: demonstrate with a test field and a test record. A `$match` on a field the API never exposes, matching a test record planted there, is a complete proof.

### Grade 3 — client-controlled stages or whole pipeline

The application passes client-supplied stage documents — or the entire pipeline array — to `aggregate`. This is query authorship, not injection into a predicate, and it should be reported as such. The stages that decide impact:

| Stage | Capability | Assessment use |
|---|---|---|
| `$lookup` | Joins documents from another collection in the same database | Cross-collection read; the classic privilege-boundary break |
| `$unionWith` | Appends another collection's documents to the stream | Cross-collection read without join logic |
| `$merge` | Writes pipeline output into a collection, creating or updating it | Write capability; proof only against a test collection, only when separately authorized |
| `$out` | Replaces a collection with the pipeline output | Destructive write; never a proof technique against real collections |
| `$facet` | Runs multiple sub-pipelines over the same input | Parallel oracles; multiplies what one request can ask |
| `$graphLookup` | Recursive traversal of a collection | Cross-collection read with relationship traversal |

A `$lookup` proof, at minimum depth, joins a known test collection and shows one marker field from a test document appearing in the output:

```javascript
// Stage shape used only where the client controls stage content,
// proven against a test collection holding a single marker document
const stage = { $lookup: { from: "lab_markers", localField: "_id",
             foreignField: "ownerId", as: "marker" } };
```

Rules for pipeline work:

- Determine the grade before testing impact. Many alarming claims collapse to Grade 1 on inspection, and Grade 1 is still a real finding — grade honestly.
- Never execute `$merge` or `$out` against a non-test collection. The existence of the stage in a client-reachable position, proven by a read stage, is sufficient to state the write risk as inferred.
- Remember the database user bounds the blast radius: a pipeline can only join collections that user can read. Record the privilege evidence separately from the injection evidence.
- Pipeline construction in code review: look for request objects assigned to stage values, pipelines assembled by string templating then parsed, and "flexible reporting" features that accept stage-shaped JSON.

## Deep dive: server-side JavaScript — `$where` and mapReduce

MongoDB historically offered two server-side JavaScript surfaces. Both are real, both are frequently overstated, and the version caveats below follow the MongoDB manual.

### `$where`

`$where` accepts a JavaScript expression or function that is evaluated for each document; the document is referenced as `this` (or as the function's first argument). A filter such as:

```javascript
db.users.find({ $where: "this.role === 'auditor'" })
```

is legitimate in trusted code. Injection arises when client input is concatenated into that JavaScript string, at which point the flaw is JavaScript injection executed by the database server, with the expression able to compare fields and return arbitrary boolean results — a full oracle in one position.

What the manual and current documentation establish, and what a report may state:

- `$where` cannot use indexes efficiently and forces per-document evaluation; the manual has long steered users toward `$expr` and aggregation expressions for the same logic.
- `$where` expressions must not reference subqueries, and the operator is restricted compared with full server scripting: it is an expression context, not a general program with database commands.
- Server-side JavaScript execution can be disabled at the server with the `--noscripting` option (and the corresponding configuration setting), which disables `$where`, `mapReduce`, and the deprecated `group` command together.
- Because the risk is well understood, many hardened deployments and some framework defaults avoid `$where` entirely. Its absence in a target is normal; its presence with client input inside it is the finding.

> [!WARNING]
> Testing discipline for `$where` positions: prove evaluation with a true expression and a false expression against a test record (`"1==1"`-style constant expressions first, then a field comparison on the test record). Do not attempt to reach shell, filesystem, or database-command capability from `$where`; the documented context does not provide it, and claims otherwise need extraordinary evidence.

### mapReduce and the deprecated server-side surface

The manual deprecated the `mapReduce` command in MongoDB 5.0 in favour of aggregation pipelines, and older surfaces such as `db.eval` were removed in earlier major versions (deprecated in 3.0, removed in 4.2). The assessment relevance today is narrow:

- Legacy applications may still build map/reduce functions from strings, including client input. Where found, treat it as the `$where` pattern with a larger code surface and report the deprecated dependency itself as part of the risk.
- Do not present mapReduce injection as a current, general technique. State the server version evidence, state that the surface is deprecated, and keep the proof at the boolean-oracle level.

## Deep dive: Mongoose behaviour

Mongoose sits between Express and the MongoDB Node.js driver, and its casting layer is the reason identical payloads succeed against one endpoint and fail against its sibling. Testing without a model of this layer produces contradictory notes; testing with it produces a precise map of where the defence holds.

### Schema casting as a partial defence

When a query filter is built for a model, Mongoose casts filter values against the schema paths they target. The consequences for operator injection:

- For a path declared as `String`, Mongoose attempts to cast the filter value to a string. An operator object in that position may be cast away, rejected with a cast error, or — depending on version, position, and options — survive. Behaviour differs between top-level fields, nested paths, arrays, and `Mixed` paths, and it has changed across major versions. Never state a universal rule; prove per position.
- Paths declared as `Mixed` (or documents queried without a schema, through the raw driver or a `lean` code path that bypasses parts of casting) apply little or no type enforcement. Operator objects pass through.
- Fields not present in the schema interact with the `strictQuery` option (below). An application that queries on ad-hoc fields is often less protected than its schema suggests.
- Update operations, `findOneAndUpdate` bodies, and aggregation pipelines have their own casting behaviour, separate from `find` filters. A fix verified on `find` says nothing about the update path until that path is retested.

The honest summary for reports: schema casting reduces the attack surface incidentally, as a side effect of type coercion. It was not designed as a complete injection defence, it is version- and position-dependent, and applications that rely on it alone remain exposed in the positions it does not cover.

### `strictQuery`

`strictQuery` controls what Mongoose does with filter keys that are not schema paths. When enabled, unknown keys are stripped from filters; when disabled, they are passed to MongoDB. Its default follows the schema's `strict` setting in recent Mongoose versions, and applications can set it per schema or globally. Assessment relevance:

- With `strictQuery` disabled, a client who can add fields to a filter object can predicate on any field in the stored documents, including internal fields the API never exposes.
- Stripping unknown keys does not fix operator injection on known paths. The two controls address different halves of the problem and a report should name which half a fix actually covers.

### `sanitizeFilter` and related options

Mongoose provides a `sanitizeFilter` query option (and a corresponding global setting) aimed directly at this class: when enabled, values in a query filter that look like operator objects are wrapped so they are treated as literal values (wrapped in `$eq`) rather than as operators, unless the query is explicitly marked as trusted. Assessment relevance:

- Where `sanitizeFilter` is enabled, expect classic operator payloads on filtered positions to stop working while unfiltered positions (raw driver calls, pipelines, other models without the option) remain testable. Record which positions were covered.
- Like all option-based defences, coverage is only as complete as its application. Sibling endpoints and models are separate test cases.

### `populate` and adjacent issues

`populate` replaces stored references with documents from another collection. It is not itself an operator-injection primitive, but two adjacent behaviours belong in an assessment of a Mongoose stack:

- If client input controls the path or the match criteria used in a populate call, the client gains influence over a second query against a second collection — test it with the same operator-control method as any other filter position.
- Populated output can expose fields of the referenced documents that the API's own projection discipline never intended to return. Classify that as an exposure finding supported by the injection or control evidence, not as injection itself.

### Driver-level notes

Below Mongoose, the Node.js MongoDB driver passes query documents through essentially as given — that fidelity is its job. Applications that drop to the driver for "flexible" queries inherit the full operator surface with no casting at all. In code-assisted assessments, a driver-level call fed from request data is the single highest-priority position to test.

## Survey: CouchDB, Cassandra / CQL, and Redis-adjacent contexts

These engines share the word "NoSQL" with MongoDB and very little else. This section states what transfers, what does not, and where the methodology of this skill ends.

### CouchDB

CouchDB stores JSON documents and offers two query surfaces: predefined views (JavaScript map functions defined in design documents) and Mango queries through the `_find` endpoint, whose selector language deliberately resembles MongoDB's — selectors are JSON objects with operators such as `$eq`, `$gt`, `$in`, and `$regex`.

What transfers:

- If an application builds a Mango selector from client JSON without type or operator discipline, the object-passthrough pattern applies almost unchanged: a client-supplied operator object in a selector field widens the predicate. The proof method — inert operator, control pair, test records — is identical.
- Selector positions in authentication-adjacent lookups carry the same bypass logic as MongoDB login filters.

What does not transfer:

- View functions are developer-defined JavaScript; clients invoke views by key, they do not supply the function. There is no `$where`-style client JavaScript surface in normal application flow.
- CouchDB's own HTTP API, its `_users` database, and its replication and permissions model raise separate issues (authentication, authorization, and API exposure) that are not query injection and belong in a general API assessment.
- Design-document and server-configuration write access, if exposed, is a critical misconfiguration finding in its own right, not an injection finding.

Honest depth note: Mango selector injection is documented by CouchDB's own selector reference and follows directly from it; beyond that pattern, public methodology for CouchDB injection is thin, and this skill does not invent depth the sources do not support.

### Cassandra and CQL

CQL, the Cassandra Query Language, is deliberately SQL-shaped: `SELECT ... WHERE` statements with a restricted predicate grammar — equality and range comparisons on key columns, `IN` lists, and `ALLOW FILTERING` for non-key predicates. There is no operator-object model, because CQL statements are text and clients do not submit JSON filter documents.

What transfers:

- The underlying weakness class is the same: if an application builds CQL statements by string concatenation from client input, the statement's logic can be altered. The methodology for that case is the SQL injection skill's — contexts, quoting, boolean differentials — adapted to CQL's grammar, not this skill's operator method.
- Prepared statements are the primary defence, exactly as parameterization is for SQL. A code review that finds concatenated CQL has found the Cassandra analogue of SQL injection.

What does not transfer:

- `$ne`-style object payloads, bracket-syntax manufacturing of operators, `$regex` blind extraction, and pipeline injection have no CQL counterpart. CQL has no client-supplied operator objects, no aggregation pipeline, and no server-side JavaScript query surface.
- CQL's restricted grammar (no joins, limited predicates, no subqueries in the SQL sense) bounds impact differently. Do not import MongoDB impact language into a CQL finding.

### Redis-adjacent contexts

Redis is a data-structure store driven by commands, not a query language. There is no filter document to inject into, so "NoSQL injection" against Redis resolves into different classes:

- **Command injection:** if client input is concatenated into a command invocation — especially through a shell, a loosely typed client call, or a key/value pattern the application treats as trusted — the flaw is command construction, assessed with command-injection methodology.
- **Lua scripting:** Redis executes Lua scripts supplied by the client of the connection (`EVAL`). An application that lets end users influence script text has a server-side code-execution surface by design confusion, not by injection subtlety; report it plainly as such.
- **Pattern abuse:** client-controlled glob patterns in `KEYS`-style operations, or unanchored scan patterns, are availability and information issues (expensive scans, keyspace enumeration), classified as logic and exposure problems.

What transfers from this skill is only the discipline: prove control with inert inputs and test records, respect the availability impact of expensive operations, and classify the flaw by what it actually is. The payloads and operators in this skill do not apply.

## Tooling

> [!TIP]
> Capability first: this work needs exact request replay with full control over body shape and content type, response comparison that survives volatile fields, a way to iterate one variable at a time, and — for blind work — a scripted loop with logging and rate discipline. Tools serve those capabilities; no tool substitutes for the manual control pair that proves operator control.

| Tool | Use in this skill | Discipline |
|---|---|---|
| Terminal (`curl`) | Replay exact requests in JSON, form, and query-string shapes; diff and time responses | Save commands and outputs verbatim for evidence |
| Browser developer tools | Observe the request shapes the real client sends, including content types | Test the request the app actually sends, not a guessed one |
| Burp Suite via Burp MCP | Intercept, repeat, and vary requests systematically; compare responses | Drive Repeater-style iteration through the MCP bridge; one variable changed per iteration |
| Burp history and search | Find sibling endpoints sharing a field or handler | Review history before expanding the tested surface |
| Custom scripts (Python or shell) | Regex-oracle loops with statistics, logging, and rate ceilings | Automate only after the oracle is proven stable by hand |
| `mongosh` or a database client (when credentials are supplied) | Verify casting behaviour, schema shape, and fix behaviour directly | Read-only account preferred; never required for a web proof |
| NoSQLMap | Automated probing of MongoDB and CouchDB injection points on authorized targets | Supporting material only; every automated claim reproduced manually before it becomes a finding |

### Manual workflow with `curl`

Baseline login request, JSON shape, against the lab target used throughout this skill:

```bash
curl -s -i 'http://nosql-lab.local/login' \
  -H 'Content-Type: application/json' \
  --data '{"username":"labuser","password":"LabPass123"}'
```

Restated-equality control — the response must match the baseline if the object position is interpreted:

```bash
curl -s -i 'http://nosql-lab.local/login' \
  -H 'Content-Type: application/json' \
  --data '{"username":"labuser","password":{"$eq":"LabPass123"}}'
```

Impossible-inequality control — the test account must now fail:

```bash
curl -s -i 'http://nosql-lab.local/login' \
  -H 'Content-Type: application/json' \
  --data '{"username":"labuser","password":{"$ne":"LabPass123"}}'
```

Known-username bypass proof, test account only — the password predicate is widened while the identity stays deterministic:

```bash
curl -s -i 'http://nosql-lab.local/login' \
  -H 'Content-Type: application/json' \
  --data '{"username":"labuser","password":{"$ne":""}}'
```

The same position through the form parser, exercising `qs` bracket construction:

```bash
curl -s -i 'http://nosql-lab.local/login' \
  --data 'username=labuser&password[$ne]='
```

And through a query string on a GET search endpoint, with a regex prefix oracle against a test record:

```bash
curl -s 'http://nosql-lab.local/search?owner[$regex]=%5Elab'
```

For response comparison, capture status and size per request and diff bodies after removing volatile fields (session tokens, timestamps). A one-line timing loop for baseline work:

```bash
for i in 1 2 3 4 5; do
  curl -s -o /dev/null -w '%{http_code} %{size_download} %{time_total}\n' \
    'http://nosql-lab.local/search?q=lab'
done
```

### Burp workflow

1. Capture the real login and search requests from the application's own traffic; send them to Repeater.
2. In Repeater, change exactly one thing per tab: content type, then value shape, then operator. Label tabs with the control they represent (baseline, restated equality, impossible inequality, non-operator object).
3. Use the response length, status, and a stable body marker as the comparison set; use Comparer on the baseline/true/false trio before claiming an oracle.
4. Search proxy history for the same field names on other endpoints before widening the test surface by hand.

### Scripted oracle work

A blind loop is justified only after the manual oracle contract (see the `$regex` deep dive) is stable. The script must log every request and classified answer, enforce the engagement's rate ceiling, and stop on repeated errors rather than retrying through them. Keep the alphabet, the escaping rule for metacharacters, and the per-character confirmation step in the script's header comment so the extraction is auditable.

### NoSQLMap

NoSQLMap is a long-standing open-source Python tool that automates parts of MongoDB and CouchDB injection testing: it can probe a supplied URL and parameter for operator-injection behaviour and, against vulnerable MongoDB targets, enumerate database and collection information through the injection. Use it the way this library uses any automation:

- Run it only against targets and parameters named in the scope record, after manual probing has already characterized the endpoint.
- Treat its output as leads. An automated "vulnerable" verdict becomes a finding only when the manual control pair from this skill reproduces it.
- Record the exact invocation and version in the evidence pack, and do not enable any extraction-oriented options beyond the engagement's proof-depth limits.

## Evidence & reporting

Use the Evidence -> Finding -> Path format for every result.

Evidence: the raw, reproducible artifacts.

- Baseline request and response for each tested position, with status, length, timing, and timestamp.
- The control set for each claimed position: restated equality, impossible inequality or equality, and the non-operator object control, each with its response classification.
- For authentication proofs: the exact request, the identity returned, and how that identity was established.
- For blind proofs: the oracle contract requests, the request/answer log, the alphabet and escaping rules used, and the characters proven — labeled as a test record's data.
- For pipeline proofs: the grade claimed (stage value, stage content, whole stage/pipeline), the stage documents sent, and the marker evidence returned.
- Tool outputs, including exact commands and versions, labeled as supporting material rather than as the finding itself.
- Screenshots only when they clarify a rendered result; raw HTTP evidence is primary for this vulnerability class.

Finding: the interpreted result, written once per injectable position.

- Title naming the endpoint, field, and mechanism, for example: NoSQL operator injection in the login password field via JSON body.
- Location: method, path, content type and parser, field position, and authentication context.
- Mechanism: the filter or pipeline the application is believed to have built, labeled confirmed (by error, log, or code) or inferred (from behaviour).
- Defence behaviour observed: casting, validation, or options that blocked some variants, stated per position so partial defences are visible rather than averaged away.
- Impact: proven impact first — identity obtained, oracle established, collection reached — then clearly labeled plausible impact based on privileges and data sensitivity.
- Severity rationale tied to the predicate's role (an authentication predicate outranks a cosmetic filter), exposure, and database privileges, not to payload cleverness.
- Remediation summary pointing to the Defence notes.

Path: the attack path and the remediation path.

- Entry point and prerequisites: authentication, role, tenant, or prior steps.
- Steps an attacker would need at a high level, without a weaponized runbook: reach the position, replace a scalar with an operator object or stage, and affect the stated decision or data.
- Blast radius: which endpoints, fields, collections, and tenants share the handler, parser, or query builder.
- Fix path: the code change required, the sibling positions to audit, and the retest steps that will prove the fix.
- Retest record: date, tester, original proof replayed across all parser variants, and pass or fail outcome.

Redaction rules: remove session tokens, real personal data, and credentials from evidence copies; keep an unredacted original only where the engagement rules require it and store it as directed.

## Defence notes

For developers and for validating fixes:

- Enforce scalar types at the boundary. A field that should be a string must be rejected or coerced when it arrives as an object or array — before it reaches any query. Schema validation of request bodies (types, required fields, no additional operator-shaped objects) is the primary control for this class.
- Apply an operator allowlist where operators are genuinely needed. If a search feature legitimately accepts range filters, accept only the named operators for the named fields, constructed by server code — never pass a client object through and hope.
- Prefer explicit query construction: build filters field by field from validated scalars. Treat whole-body and whole-query passthrough (`find(req.body)`, `find(req.query)`, spreading request objects into filters) as a defect on sight in code review.
- Use the framework controls, but do not rely on any one of them: enable Mongoose's `sanitizeFilter` where filters are built from external data, set `strictQuery` deliberately, and keep schemas typed — then still validate at the boundary, because each control covers only part of the surface.
- Disable server-side JavaScript where it is not needed (`--noscripting` / the corresponding configuration), and never build `$where`, mapReduce functions, or pipeline stages from client strings.
- Treat aggregation pipelines as code. Pipelines and stage documents must be server-authored; client input may supply validated scalar values inside stages, never stage structure. Audit `$lookup`, `$merge`, and `$out` reachability specifically.
- Apply least privilege to the application's database user: read/write only the collections the service needs, no access to unrelated collections, so a pipeline injection cannot join or write across the database.
- Validate on every parser path. JSON, form, and query-string inputs must pass the same type enforcement; a fix applied to the JSON route while the form route still builds operator objects is not a fix.
- Return generic errors to clients and log driver and cast errors server-side with request correlation IDs; alert on spikes of cast errors and on query shapes containing unexpected operators.
- Add regression tests: the original proof requests — object values, bracket keys, array shapes — stored as tests, must fail to produce any differential after the fix.

## Common mistakes

- Declaring a finding from a scanner alert or a single changed response, without the control set that separates operator interpretation from generic object handling.
- Testing only the JSON body and missing the bracket-syntax route through the extended form and query-string parser — or the reverse.
- Assuming Mongoose casting makes a stack safe, and skipping `Mixed` paths, unknown fields, update operations, pipelines, and raw driver calls.
- Reporting a both-fields-widened login proof as "administrator access" without recording which identity was actually returned.
- Using `$ne: null` and `$ne: ""` interchangeably and misreading a type-driven failure as a defence.
- Extracting a full real credential through a regex oracle when a few characters of a test record prove the channel.
- Forgetting to escape regex metacharacters in a known prefix, then reporting self-inflicted contradictions as application behaviour.
- Claiming pipeline write impact from a Grade 1 stage-value injection, or executing `$merge` / `$out` against real collections to prove it.
- Overstating `$where`: claiming shell or command capability from a context the manual documents as an expression evaluator.
- Importing MongoDB operators and impact language into Cassandra/CQL or Redis findings, where the mechanism is statement concatenation or command construction.
- Ignoring the availability cost of unanchored regex probing on large collections until the service degrades.
- Retesting only the exact reported payload after a fix and missing sibling fields, sibling endpoints, and the other parser.
- Treating a WAF block on `$ne` strings as a fix while the backend still accepts the operator through an unblocked encoding or content type.

## Worked walkthrough

One complete proof loop on tester-owned data: baseline, operator
injection, blind-oracle confirmation, fix, retest. The script is a
lab model of MongoDB operator semantics -- equality plus `$ne`,
`$gt`, `$regex` over in-memory test records -- so the loop runs
anywhere with Node.js and no database. Against a real authorized
target the same four probes go over HTTP to the login endpoint
(`curl` shapes are in Tooling), and the oracle is the response
differential instead of a function return.

> [!CAUTION]
> Test accounts and test records only. The proof standard is
> operator control demonstrated on data you own; extracting real
> credentials or sessions is never part of the proof, here or on a
> real engagement.

Save as `nosql_lab.js` and run `node nosql_lab.js`:

```js
// Lab-only model of MongoDB operator semantics (no database, test data).
const users = [{username: "alice", password: "correct-horse-lab"},
               {username: "bob",   password: "bob-lab-pass"}];
function match(doc, filter) {           // equality + $ne/$gt/$regex subset
  return Object.entries(filter).every(([k, v]) => {
    if (v && typeof v === "object") {
      if ("$ne" in v) return doc[k] !== v.$ne;
      if ("$gt" in v) return doc[k] > v.$gt;
      if ("$regex" in v) return new RegExp(v.$regex).test(doc[k]);
      return false;
    }
    return doc[k] === v;
  });
}
const findOne = f => users.find(u => match(u, f)) || null;
// Vulnerable handler: request fields copied straight into the filter
const loginVuln = body =>
  findOne({username: body.username, password: body.password});
// Fixed handler: enforce scalar types before the query is built
const loginFixed = body => {
  if (typeof body.username !== "string" ||
      typeof body.password !== "string") return null;
  return findOne({username: body.username, password: body.password});
};
const probes = [
  ["baseline wrong password", {username: "alice", password: "wrong"}],
  ["operator injection $ne",  {username: "alice", password: {"$ne": null}}],
  ["blind regex prefix ^c",   {username: "alice", password: {"$regex": "^c"}}],
  ["blind regex prefix ^z",   {username: "alice", password: {"$regex": "^z"}}],
];
for (const [name, body] of probes) {
  console.log(name.padEnd(26),
    "vuln:", loginVuln(body) ? "MATCH " + loginVuln(body).username : "no match",
    "| fixed:", loginFixed(body) ? "MATCH" : "no match");
}
```

Expected output:

```text
baseline wrong password    vuln: no match | fixed: no match
operator injection $ne     vuln: MATCH alice | fixed: no match
blind regex prefix ^c      vuln: MATCH alice | fixed: no match
blind regex prefix ^z      vuln: no match | fixed: no match
```

Reading the four rows as the assessment: row 1 is the baseline
control -- wrong password, no match, both handlers. Row 2 is
operator control: `{"$ne": null}` replaced "password equals this"
with "password is not null", and the authentication decision
flipped for the test account. Rows 3-4 are the blind oracle
contract: `^c` matches and `^z` does not, so the channel answers
yes/no questions about the stored value character by character --
proven to proof depth on a test record, and stopped there. The
fixed column is the retest: strict scalar-type enforcement before
the filter is built closes all three operator shapes at once,
because an operator object can no longer reach the query.

| Report element | From this walkthrough |
|---|---|
| Injection position | `password` field of the login filter |
| Operator controlled | `$ne`, then `$regex` as the blind channel |
| Oracle | Match / no-match differential, paired controls |
| Proof depth | Test account only; two oracle answers, no extraction |
| Fix | Type enforcement at the boundary; retest all variants |
| Residual checks | Sibling fields, `qs` bracket form, aggregation positions |

## Self-check

Before closing any NoSQL injection work, confirm every item:

- [ ] Target, scope, permission, accounts, and stop conditions were recorded before the first probe.
- [ ] A clean baseline exists for every tested position and every content type.
- [ ] Operator control was proven with the full control set, including a non-operator object control.
- [ ] JSON, form, and query-string parser paths were each tested for every in-scope position.
- [ ] Authentication proofs used supplied test accounts, and the identity actually returned is recorded.
- [ ] Blind extraction stayed at proof depth on test records, with a complete request/answer log.
- [ ] Pipeline claims are graded (stage value, stage content, whole pipeline) and no write stage touched a real collection.
- [ ] `$where` and JavaScript claims match the documented behaviour and the server version evidence.
- [ ] Mongoose casting, `strictQuery`, and `sanitizeFilter` behaviour were recorded per position, not assumed.
- [ ] Other-engine findings are classified by their real mechanism, not by MongoDB analogy.
- [ ] Evidence follows Evidence -> Finding -> Path with raw requests preserved.
- [ ] Impact separates proven facts from labeled inferences.
- [ ] Remediation names type enforcement and operator allowlisting explicitly.
- [ ] Retest steps cover the original proof, its parser variants, and sibling positions.

## Sources & references

Primary references consulted for the technique details in this skill. Vendor documentation is the authority for operator behaviour, parser behaviour, and version caveats; the testing references are the authority for methodology.

- OWASP — NoSQL Injection Cheat Sheet. Operator-injection patterns, Node.js examples, and the defence model of input validation and operator discipline. https://cheatsheetseries.owasp.org/cheatsheets/NoSQL_Injection_Cheat_Sheet.html
- OWASP — Testing for NoSQL Injection (WSTG-INPV-05.6), OWASP Web Security Testing Guide. Detection and confirmation methodology for NoSQL-backed inputs. https://wstg.owasp.org/v4.1/4-Web_Application_Security_Testing/07-Input_Validation_Testing/05.6-Testing_for_NoSQL_Injection/
- CWE-943 — Improper Neutralization of Special Elements in Data Query Logic. MITRE. The weakness definition this skill's findings map to. https://cwe.mitre.org/data/definitions/943.html
- PortSwigger Web Security Academy — NoSQL injection. Lab-backed treatment of operator injection, authentication bypass, and blind extraction with `$regex`. https://portswigger.net/web-security/nosql-injection
- MongoDB Manual — Query and Projection Operators. The authoritative reference for `$ne`, `$gt`, `$in`, `$regex`, `$exists`, `$expr`, `$where`, and the remaining operator catalogue. https://www.mongodb.com/docs/manual/reference/operator/query/
- MongoDB Manual — `$where` and server-side JavaScript. Behaviour, restrictions, and the `--noscripting` control for `$where`, `mapReduce`, and `group`. https://www.mongodb.com/docs/manual/reference/operator/query/where/ and https://www.mongodb.com/docs/manual/core/server-side-javascript/
- MongoDB Manual — Aggregation Pipeline Stages. Stage semantics for `$match`, `$lookup`, `$unionWith`, `$merge`, `$out`, and `$facet`, including the mapReduce deprecation in favour of aggregation. https://www.mongodb.com/docs/manual/reference/operator/aggregation/
- Mongoose Documentation — Queries, `strictQuery`, and the `sanitizeFilter` option. Casting behaviour and the framework-level controls discussed in the Mongoose deep dive. https://mongoosejs.com/docs/queries.html and https://mongoosejs.com/docs/guide.html
- `qs` library documentation. Bracket-notation parsing of query strings into nested objects, and its depth, array, and parameter limits. https://github.com/ljharb/qs
- Apache CouchDB Documentation — Mango queries and the `_find` selector language. Selector operators and their semantics. https://docs.couchdb.org/en/stable/api/database/find.html
- Apache Cassandra Documentation — CQL reference. Statement grammar, predicate restrictions, and prepared-statement guidance. https://cassandra.apache.org/doc/latest/cassandra/cql/
- NoSQLMap project. Automated MongoDB and CouchDB injection probing; behaviour described in the Tooling section. https://github.com/codingo/NoSQLMap
- MongoDB Manual — Security Checklist. Authentication, role-based access control, network exposure, and disabling server-side JavaScript where unused; the deployment-side companion to the operator references above. https://www.mongodb.com/docs/manual/administration/security-checklist/
---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-nosql - NoSQL injection (MongoDB) operator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_nosql.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py nosql --help
```

Sinopsis: `usage: offensive_nosql [-h] [--url URL] [--user-field USER_FIELD] [--pass-field PASS_FIELD] [--delay DELAY] [--extract] [--max-len MAX_LEN] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py nosql --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py nosql --evidence ./evidence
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
| `--user-field USER_FIELD` | — |
| `--pass-field PASS_FIELD` | — |
| `--delay DELAY` | — |
| `--extract` | — |
| `--max-len MAX_LEN` | — |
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
