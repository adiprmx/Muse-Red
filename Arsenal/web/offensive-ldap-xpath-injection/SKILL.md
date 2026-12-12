---
name: offensive-ldap-xpath-injection
description: LDAP and XPath injection testing for authorized assessments: build correct RFC 4515 filters and XPath expressions by hand, prove login-filter and directory-search injection, run boolean-blind inference against directory and XML data stores, and verify escaping, parameterization, and variable-binding fixes. Use when an application builds LDAP search filters or XPath/XQuery expressions from user input in login forms, directory search, SSO backends, or XML-backed authentication and document queries.
---

# LDAP & XPath Injection

> Two query languages, one root cause: attacker-controlled input concatenated into a structured query until the input stops being data and starts being grammar.

SQL injection gets the attention because SQL is everywhere. LDAP and XPath injection are the same failure in quieter places: a login form backed by a directory, a people-search page, an SSO integration, an XML user store, a document query. The input is concatenated into a filter or an expression, the parser cannot tell where the developer's query ended and the attacker's began, and the logic of authentication or search changes. The tester who only knows SQL payloads will miss these, because neither language forgives SQL habits. LDAP has no comment character, no statement terminator, and no stacked queries. XPath has no comments in expressions either, no union operator over result sets in the SQL sense, and a data model built on node trees rather than rows. Each language must be tested in its own grammar, from first principles, or not at all.

This skill is the dedicated methodology for both. It teaches the LDAP search filter exactly as RFC 4515 defines it, the XPath expression exactly as the W3C specifications define it, and then shows how injection follows from those grammars: wildcard presence tests, filter balancing, boolean-blind inference one character at a time, node-set manipulation, and blind navigation of an XML tree. Everything here is proof-of-concept testing for authorized assessments. The goal is to prove that input can alter query logic and to characterize impact with the minimum data exposure that makes the proof undeniable: one test account logged in without its password, one character of a test record inferred twice by two methods, one node counted. Nothing in this skill requires bulk directory dumps, real credential extraction, or modification of directory or XML data.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Slug | offensive-ldap-xpath-injection |
| Primary weaknesses | CWE-90 (LDAP Injection), CWE-643 (XPath Injection) |
| LDAP authority | RFC 4515 (search filter string representation), RFC 4511 (LDAP protocol), RFC 4514 (DN string representation) |
| XPath authority | W3C XML Path Language (XPath) 1.0; XPath 2.0 as part of the XQuery 1.0 and XPath 2.0 data model family |
| Typical surfaces | Login forms, directory and people search, SSO and federation backends, address-book and group-membership lookups, XML-backed authentication, XML document and configuration queries |
| Channels | In-band (results returned), error (parser or directory errors surfaced), boolean-blind (result/no-result differential) |
| Proof standard | A reproducible differential: a balanced injected filter or expression that changes result logic, plus a negative control that does not |
| Out of scope by default | Bulk directory enumeration, real password or hash extraction, directory writes, XML data modification |

LDAP injection occurs when user input is placed inside an LDAP search filter without RFC 4515 escaping, so characters that are grammar in a filter — parentheses, the asterisk, the backslash — take effect. XPath injection occurs when user input is placed inside an XPath expression without proper quoting or variable binding, so quote characters and expression syntax take effect. In both cases the vulnerable code usually looks innocent: a format string, a concatenation, a query template with a placeholder filled by hand.

Key concepts the tester must hold throughout:

- Injection point: the form field, parameter, header, or stored value whose content reaches the filter or expression.
- Template: the surrounding query the developer intended, reconstructed as exactly as possible. Every payload in this skill is designed against a stated template; a payload without a template is a guess.
- Context: for LDAP, whether input lands in an assertion value, an attribute description position, or a DN. For XPath, whether input lands inside a quoted string literal, in a numeric position, or in a node-test position.
- Channel: whether results come back in-band, whether parser errors are visible, or whether only a boolean difference (results versus no results, login success versus failure) is observable.
- Server dialect: OpenLDAP, Active Directory, ApacheDS, and other directory servers share RFC 4515 grammar but differ in matching rules, limits, and leniency. XPath 1.0 and 2.0 engines differ in available functions and in what an injected expression can reach. Directories also hold sensitive identity data — names, mail addresses, group memberships, account state — so proof depth stays at test records and single characters of test-owned values.

> **The principle:** A finding is complete only when the template, the injected input, the resulting effective filter or expression, and the differential are all recorded. A directory error message alone is a lead, not a finding.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- A login form is backed by LDAP, Active Directory, or an SSO integration, and the authentication path builds a search filter before the bind.
- A people search, address book, group lookup, or account-recovery feature queries a directory with user-supplied names, mail addresses, or identifiers.
- Code review shows string concatenation or format strings feeding an LDAP search, a `DirContext.search` call, a `DirectorySearcher.Filter`, an `ldap_search` filter argument, or equivalent APIs in any language.
- An application authenticates against an XML user store or queries XML documents, configuration, or content with XPath expressions built from request data.
- Responses contain LDAP or directory errors (`Bad search filter`, `Invalid DN syntax`, error 87), XPath parser errors, or XML parser stack traces.
- A search feature returns suspiciously broad results for wildcard-like input, or a login behaves differently for inputs containing parentheses, asterisks, or quotes.
- Retesting a previously reported LDAP or XPath injection after a fix, to confirm the fix escapes or binds every variant and not only the reported payload.

Do not use this skill as the primary method when:

- The suspected flaw is SQL injection or NoSQL operator injection. Those are covered by the SQL injection skill and its own methodology; the grammars, payloads, and defences do not transfer directly, even though the testing discipline does.
- The task is broad Active Directory enumeration, privilege escalation, delegation abuse, or lateral movement. Directory attack methodology beyond the injection point itself belongs to the Active Directory skill; this skill covers what the injection proves and hands off there.
- The issue is XML parser behaviour — external entities, DTD handling, parser hardening. That is XXE territory with its own skill; XPath injection is about expression logic, not parser features.
- Permission does not cover active probing of the relevant login or search endpoints.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single injection probe until this record exists. Login endpoints are the most sensitive surface in this skill: careless probing can lock real accounts, and directory queries can return identity data at scale.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Hostnames, base URLs, applications, and directory-backed features in scope |
| Scope | Included login forms, search endpoints, parameters, and environments |
| Exclusions | Endpoints, directory subtrees, user populations, and actions explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Test accounts in the directory, their DNs, roles, and known passwords |
| Data limits | Maximum entries returned per query, proof depth, and prohibited data categories |
| Lockout policy | The directory or application lockout threshold and the agreed probe budget per account |
| Rate limits | Request-rate ceiling, concurrency ceiling, and quiet hours if any |
| Stop conditions | Lockouts, directory latency, error spikes, or business impact that require pausing |
| Contacts | Technical and escalation contacts for suspected impact |

Authorization rules:

- Authorized use only. Test only systems, accounts, and directory subtrees named in scope.
- Use test accounts and test directory entries for proofs. A login bypass is proved against a test account whose password you deliberately do not use, never by taking over a real user's session.
- Respect lockout thresholds as a hard budget. Count failed attempts per account; blind testing against a login oracle consumes the same budget as password guessing.
- Never modify directory data or XML data as a proof technique. No writes, renames, or password changes through an injection.
- Never extract real password hashes, real personal attributes, or full directory subtrees. One inferred character of a test-owned value proves the blind channel; the channel is the finding.
- Prefer a lab directory or staging replica for filter-grammar exploration. Production probing stays at the minimum the proof requires.
- Treat any real personal data returned incidentally — names, mail addresses, memberships — as sensitive evidence: minimize, redact in reports, and handle per the engagement data rules.
- If a probe returns data far beyond the intended scope (a presence filter that dumps a subtree), stop, preserve one redacted sample as evidence, and notify the authorizer before continuing.

## Workflow

```mermaid
flowchart LR
    A["1 · Map the directory and XML surface"] --> B["2 · Reconstruct the template"] --> C["3 · Detect candidate injection points"] --> D["4 · Confirm and classify the channel"] --> E["5 · Characterize impact at proof depth"] --> F["6 · Validate defences and variants"] --> G["7 · Document, report, and retest"]
```

### Phase 1 - Map the directory and XML surface

1. Enumerate features that plausibly query a directory or an XML store: login, people search, group pickers, account recovery, SSO callbacks, address books, XML import and query tools.
2. For each feature, list every input vector: form fields, query parameters, JSON fields, headers, and stored profile values that later appear in searches.
3. Capture a clean baseline request and response for each vector: status, result count, body markers, and timing.
4. Identify the backing technology from error pages, headers, code review, and engagement knowledge: directory product, XPath engine version, framework LDAP or XML libraries. Treat this as a hypothesis.
5. Obtain the test accounts and test entries you will prove against, with known attribute values, before sending any probe. Prioritize: login filters first (highest impact), then unauthenticated search, then authenticated search and secondary features.

### Phase 2 - Reconstruct the template

1. Infer the intended filter or expression from behaviour: which fields combine, whether login searches by `uid`, `sAMAccountName`, `userPrincipalName`, `mail`, or `cn`.
2. Use code review when available. The exact template string is the single most valuable artifact in this testing; record it verbatim.
3. Without code, probe one field at a time with metacharacters and observe which combinations error, which return nothing, and which return everything.
4. For XPath, infer the expression shape: which element names appear, whether predicates compare `text()`, attributes, or child elements, and whether the context is authentication or document retrieval.
5. Write the hypothesized template down with the injection point marked, design every subsequent payload against it, and revise it whenever observed behaviour contradicts it. A payload that fails against a wrong template proves nothing.

### Phase 3 - Detect candidate injection points

1. In LDAP value contexts, send a single closing parenthesis `)` and observe whether a filter parse error appears. Send a balanced pair `()` as the control: an error from the first and not the second is a strong signal.
2. Send an asterisk `*` alone in a search field. A result set far broader than baseline indicates the asterisk reached the filter as a wildcard or presence operator.
3. Send a backslash and a NUL-adjacent encoding probe where the stack permits, and watch for escaping-related errors or behaviour changes.
4. In XPath string contexts, send a single quote. A parser error, a changed result, or a 500 response is a lead. Send a balanced quote pair as control.
5. Send the classic XPath boolean pair appropriate to the template — a condition made true and the same condition made false — and compare results.
6. Vary one input at a time. Keep method, session, headers, and sibling fields constant so any differential is attributable.
7. Record every anomaly with the exact request. Directory servers behind load balancers can be unevenly patched; intermittent behaviour is evidence, not noise.

### Phase 4 - Confirm and classify the channel

1. Reproduce each anomaly at least twice. A single error page is not proof.
2. Classify the channel: in-band (entries or nodes returned), error-based (parser or directory messages), or boolean-blind (a stable result/no-result or success/failure difference).
3. Confirm with a negative control: a benign input of similar length and shape must not produce the signal.
4. Confirm with a graded control: two different true conditions and two different false conditions must sort consistently through the oracle.
5. For login filters, confirm the bypass against a test account: success with an injected filter and a deliberately wrong password field, failure with the same wrong password and no injection.
6. Decide the minimum proof the report needs and stop expanding once that proof is stable.

### Phase 5 - Characterize impact at proof depth

1. Prove search impact by widening a search to return one additional known test entry, not by dumping a subtree.
2. Prove blind impact by inferring a short, known substring of a test-owned attribute value and verifying it against the known value.
3. Prove authentication impact only with test accounts, only to show the logic bypass, and record whether the resulting session carries the test account's real privileges.
4. Note which attributes or nodes the channel could reach in principle — attribute names observed, sibling elements visible — as labeled inference, separate from what was actually read.
5. Check second-order potential — profile fields, display names, or imported values stored first and later placed into a filter or expression by an admin or batch feature — and whether the same template is reused across features; one vulnerable builder often serves login, search, and recovery at once.

### Phase 6 - Validate defences and variants

1. Retest the original payloads after a fix and confirm no differential remains.
2. Test sibling metacharacters the fix might have missed: for LDAP, each of `*`, `(`, `)`, `\`, and NUL; for XPath, both quote characters and predicate syntax.
3. Test encoding variants the stack might decode after the escaping layer: URL encoding, double encoding, and Unicode forms the framework normalizes.
4. Test sibling fields and sibling endpoints that share the builder.
5. Verify the fix is structural — escaping per RFC 4515, a parameterized directory API, or XPath variable binding — and not a blocklist of the reported payload strings.

### Phase 7 - Document, report, and retest

1. Record the template, the injected inputs, the effective filter or expression after injection, and the differential, for every finding.
2. Attach raw requests and responses, with real personal data redacted and test data intact.
3. Map each finding to CWE-90 or CWE-643 and describe impact in terms of what was proved, with inferences labeled.
4. Write retest steps a developer can run: the original payloads, the controls, and the expected post-fix behaviour.
5. Hand off deliberately: broad directory attack paths to the Active Directory workstream, SQL or NoSQL findings to their own skills, with the boundary stated in the report.

## Techniques

### LDAP detection probes by context

Assertion-value context — the common case, input inside a filter item:

```text
*          presence or wildcard behaviour; compare result count to baseline
)          unbalanced close; a filter parse error is a lead
()         balanced control; should behave like an ordinary no-match value
\          escaping probe; watch for errors or changed matching
a*         prefix substring probe against a known test value starting with a
*a         suffix substring probe; expensive on many servers, use sparingly
```

Attribute-position context — rarer, input influences the attribute description itself:

```text
uid)(|(uid=*     attempts to close the item and compose a new filter branch
*|(uid=*         malformed in most templates; use as an error differential only
```

DN context — input placed into a distinguished name rather than a filter:

- DN grammar is RFC 4514, not RFC 4515. The special characters are `,`, `=`, `+`, `<`, `>`, `#`, `;`, `\`, and `"`, plus leading or trailing spaces and a leading `#`. A comma in a username that becomes `cn=<input>,ou=people,dc=example,dc=com` can shift the entry's position in the tree if unescaped.
- Test DN contexts separately and report them as their own finding class; the fix is RFC 4514 escaping, not filter escaping.

### XPath detection probes by context

Quoted string literal context — input inside `'...'` in a predicate:

```text
'            single quote; parser error or behaviour change is a lead
''           balanced control in some templates; compare against the single quote
' or '1'='1 true-family probe; see the authentication section for exact grammar
' or 1=1 or ''='   single-field true probe that consumes a trailing quote
"            double quote; matters when the template quotes with double quotes
```

Numeric context — input compared to a number without quotes:

```text
0            baseline false-leaning value
1            baseline true-leaning value, template dependent
1 or 1=1     expression-level true; a changed result set indicates injection
1 and 1=2    expression-level false control
```

Node-test and path context — input influences element or axis selection:

```text
*            wildcard node test; a suddenly broad result set is the signal
..           parent step in some template shapes
] | //* [1   predicate escape attempts; expect errors, record them as leads only
```

### Error signals worth recording

LDAP and directory signals:

- LDAP result code 87 (`LDAP_FILTER_ERROR`) surfaced in application errors or logs, and messages containing `Bad search filter`, `Invalid filter`, `Unbalanced parenthesis`, or the directory product's own filter parser wording.
- Result code 32 (`no such object`) versus 0 (`success`) differentials driven purely by metacharacters, and sudden result code 4 (`size limit exceeded`) from a single wildcard probe — evidence the filter widened dramatically.

XPath and XML signals:

- `XPathException`, `TransformerException`, `Invalid expression`, or engine-specific parser messages naming the expression, and stack traces naming `javax.xml.xpath`, Saxon, libxml2 xpath internals, `System.Xml.XPath`, or the framework's XML layer.
- A 500 on a lone quote that disappears when the quote is doubled or removed.

Errors open the investigation. Only a controlled differential — true versus false, injected versus control — closes it as a finding.

### First confirmation payloads

LDAP search template `(cn=INPUT)` against a directory holding a known test entry:

```text
INPUT = *            -> (cn=*)            presence: returns every entry that has a cn
INPUT = test*        -> (cn=test*)       prefix substring: returns test entries
INPUT = zzz*         -> (cn=zzz*)        negative control: returns nothing
```

XPath authentication template:

```xpath
//users/user[username/text()='INPUT1' and password/text()='INPUT2']
```

```text
INPUT1 = ' or '1'='1     INPUT2 = ' or '1'='1
effective predicate: username/text()='' or '1'='1' and password/text()='' or '1'='1'
```

Because `and` binds more tightly than `or` in XPath, the effective predicate is true for a node whenever its username comparison is empty-string false but the trailing `'1'='1'` on either side holds — in practice this classic pair returns the first user node in the document on most vulnerable implementations. Record the exact effective expression in the evidence; precedence is part of the proof.

## Deep dive: the LDAP search filter, RFC 4515

Injection is grammar abuse, so the grammar comes first. RFC 4515 defines the string representation of an LDAP search filter. The ABNF, simplified only in whitespace, is:

```text
filter     = "(" filtercomp ")"
filtercomp = and / or / not / item
and        = "&" filterlist
or         = "|" filterlist
not        = "!" filter
filterlist = 1*filter
item       = simple / present / substring / extensible
simple     = attr filtertype assertionvalue
filtertype = equal / approx / greater / less
equal      = "="
approx     = "~="
greater    = ">="
less       = "<="
present    = attr "=*"
substring  = attr "=" [initial] any [final]
initial    = assertionvalue
any        = "*" *(assertionvalue "*")
final      = assertionvalue
extensible = [attr] [":dn"] *(":" matchingrule) ":=" assertionvalue
             / [":dn"] ":" matchingrule ":=" assertionvalue
```

Read it as the attacker reads it:

- Every filter is fully parenthesized. There is no implicit grouping and no operator precedence to exploit; composition is explicit nesting.
- `&`, `|`, and `!` appear immediately after the opening parenthesis. They are the only composition operators.
- A filter list is one or more complete parenthesized filters side by side: `(&(a=b)(c=d)(e=f))`.
- An item is a single test against a single attribute: equality, approximate match, ordering comparison, presence, substring, or an extensible match using a matching rule OID.
- The assertion value runs until the closing parenthesis of its item. That is why the closing parenthesis is the most powerful character an attacker owns in a value context: it ends the item, and everything after it is new grammar.

Core filter shapes, all valid RFC 4515:

```text
(uid=alice)                                   equality
(uid=*)                                       presence: entry has a uid attribute
(cn=Ali*)                                     substring: prefix
(cn=*lic*)                                    substring: contains
(cn=*ice)                                     substring: suffix
(&(uid=alice)(objectClass=person))           AND composition
(|(uid=alice)(uid=bob))                       OR composition
(!(accountLocked=TRUE))                       NOT composition
(uid>=1000)                                   greater-or-equal (ordering matching rule)
(mail~=alice@example.com)                     approximate match (server-defined)
(userAccountControl:1.2.840.113556.1.4.803:=2) extensible match on userAccountControl: bitwise rule OID
(memberOf:1.2.840.113556.1.4.1941:=CN=Admins,DC=example,DC=com)
                                              extensible match on memberOf with a matching rule
```

### Escaping rules — the exact five

RFC 4515 section 3: inside an assertion value, five byte values must be escaped, each as a backslash followed by two hexadecimal digits:

| Character | Meaning in a filter | Escaped form |
|---|---|---|
| `*` | Substring wildcard / presence operator | `\2a` |
| `(` | Opens a filter or item | `\28` |
| `)` | Closes a filter or item | `\29` |
| `\` | Escape introducer | `\5c` |
| NUL (U+0000) | String terminator in many stacks | `\00` |

Rules that matter when testing and when verifying fixes:

- Any other byte may also be escaped the same way; escaping is always safe, never required beyond the five.
- Assertion values are UTF-8. A non-ASCII character may appear literally or as the escaped bytes of its UTF-8 encoding: `é` is `\c3\a9` byte-wise. Servers and libraries differ in whether they accept the literal form in every context — a differential worth probing when a fix claims to escape.
- The escape is exactly backslash plus two hex digits. A lone backslash before a non-special character is undefined behaviour across servers: some treat it as a literal backslash, some as an error, some strip it. Never build a payload that depends on a lone backslash being interpreted one specific way; record which way the target interprets it.
- Escaping applies to assertion values in filters. DN components follow RFC 4514 with a different special set; an application that escapes for one grammar and uses the value in the other is still vulnerable in the second context.

### What is not in the grammar

Three absences shape all LDAP injection technique:

- There is no comment character. Nothing in RFC 4515 lets a filter ignore its remainder. SQL habits — append a comment and ignore the template's tail — do not exist here.
- There are no statements. A filter cannot be terminated and followed by a second operation. There is no LDAP equivalent of stacked queries inside a search filter.
- There is no string quoting. Assertion values are not quoted; parentheses and the operators are structural wherever they appear unescaped. Delimiters are the grammar itself.

Every bypass in the next section is a consequence of these absences: the attacker cannot cut the template's tail off, so the tail must be consumed — balanced, absorbed into a harmless item, or turned into part of a composition whose logic the attacker controls.

## Deep dive: where filters get built

LDAP injection lives where code assembles a filter from request data. Know the shapes on sight.

Login search-then-bind — the dominant pattern:

1. The application binds to the directory with a service account.
2. It searches for the user with a filter built from the supplied username.
3. If exactly one entry returns, it attempts a second bind as that entry's DN with the supplied password.

The injection surface is step 2. A widened or altered filter changes which entry — or how many entries — reach step 3. Some implementations then skip or weaken step 3 when the search itself included a password comparison; those are the fully bypassable ones.

Search-and-compare login — the filter checks the password itself:

```text
template: (&(uid=USER)(userPassword=PASS))
```

The application treats "search returned an entry" as "credentials valid". Both fields are injection points, and the password field is often the less scrutinized one.

Direct-bind login — no search filter:

- The application constructs a DN such as `uid=USER,ou=people,dc=example,dc=com` and binds directly. The surface is DN injection (RFC 4514 context), not filter injection; test it with DN metacharacters and report it separately.

Directory search features:

- People and address-book search: `(cn=*INPUT*)`, `(|(cn=INPUT*)(mail=INPUT*))`, and similar convenience filters. Developers pre-place wildcards here, which makes injected wildcards harder to spot and substring inference easier to hide.
- Group and membership lookups: `(member=USERDN)`, often fed by a stored profile value — a classic second-order source.
- Account recovery and provisioning checks: existence tests such as `(mail=INPUT)` whose boolean answer is directly observable.

SSO and federation backends:

- SAML and OIDC integrations that resolve the authenticated name into a directory entry with a filter, and LDAP-backed authentication modules in web servers, VPN portals, and appliances, where the filter template is a configuration string with a placeholder such as `%s` or `{user}`.
- Framework authentication providers (Spring LDAP, Apache Shiro's LDAP realm, and similar) are safe through their query builders and vulnerable when an application bypasses them with a hand-built filter string.

Code smells that predict the flaw in review: string concatenation or format calls producing a filter; a filter in configuration with a placeholder substituted by raw request data; escaping that handles quotes — LDAP filters do not use quotes, so quote-escaping code on a filter means the developer defended the wrong grammar.


## Deep dive: login-filter injection

Login filters are where LDAP injection pays out, and where inaccurate folklore does the most damage. Work from templates, not from payload lists.

### Shape 1 — wildcard presence on a single-field search

Template: the application searches `(uid=USER)` and proceeds with the first entry returned.

```text
USER = *
effective filter: (uid=*)
meaning: every entry that has a uid attribute
```

If the application then binds as that entry with the supplied password, the password still has to match that entry — the wildcard alone has not bypassed anything. The bypass appears when the implementation trusts the search: legacy and homegrown flows that treat "the search found the user" plus a separate, weaker check as authentication, or that include the password in the same filter (Shape 3). Record which flow the target implements before claiming impact; a wildcard that merely enumerates is an information disclosure finding, not an authentication bypass, and conflating the two destroys a report's credibility.

### Shape 2 — the password inside the filter

Template: `(&(uid=USER)(userPassword=PASS))`, success means "an entry returned".

Attack A — wildcards in both fields:

```text
USER = *
PASS = *
effective filter: (&(uid=*)(userPassword=*))
meaning: any entry that has both attributes; the first match authenticates
```

Attack B — balanced OR composition through the username field. This is the canonical no-comment bypass, and it is worth deriving rather than memorizing. The template tail after USER is `)(userPassword=PASS))`. The attacker cannot delete that tail, so the payload makes the tail harmless:

```text
USER = admin)(|(uid=*
PASS = anything
substituted:  (&(uid=admin)(|(uid=*)(userPassword=anything)))
parsed:       AND(
                (uid=admin),
                OR( (uid=*), (userPassword=anything) )
              )
```

The OR branch is satisfied by `(uid=*)` alone, so the password comparison no longer decides anything, while every parenthesis the template supplied is consumed exactly once. The filter is valid RFC 4515. That is the whole technique: close the current item, open a composition you control, and let the template's remainder become a branch whose truth you arrange.

Derive every variant the same way and discard what does not parse: a payload copied from a list that does not balance against your written template is noise, and sending it teaches you nothing the `)` probe did not already tell you.

### Shape 3 — filter termination myths, stated accurately

> [!WARNING]
> Folklore imported from SQL claims LDAP payloads "terminate the filter" or "comment out the rest". Both claims are false for LDAP, and reports must not repeat them:

- There is no comment character in RFC 4515. Sequences such as `#`, `--`, or `/*` inside an assertion value are ordinary value bytes with no grammatical effect.
- There is no terminator. A filter is a single balanced expression; the directory server parses the whole string the application sends.
- What practitioners informally call "termination" is balancing: the injected text closes the constructs it needs closed and opens constructs that absorb the template's tail, as in Attack B.
- Some servers and client libraries are lenient — they stop parsing at the first complete filter and ignore trailing characters. Where a target demonstrably does that, a payload such as `admin)(uid=*` against a wrapping template can succeed by truncation. That leniency is a server behaviour to prove and record for that target, never a property of LDAP to assume.

### Shape 4 — AND/OR precedence does not exist here

LDAP composition is explicit nesting; `&` and `|` do not have relative precedence because each operator owns exactly the filter list inside its own parentheses. When a payload seems to "change precedence", what actually changed is the nesting the injected parentheses created. In evidence, always show the parsed tree, not a flat string with imagined precedence.

### Enumeration through the login and search surface

With an in-band search channel, substring filters turn a search box into a directory oracle — `(cn=a*)`, `(cn=b*)`, then `(cn=ad*)` narrowing a known prefix. Enumerate test entries and the test subtree, not the production tree: a prefix walk against a known test entry proves the channel with a handful of requests. Record result limits and the server's size limit (result code 4) when they truncate results; a truncated set is not a complete enumeration and must not be reported as one. Distinguish "the filter widened" from "the application displayed more data" — different findings when display-layer authorization is also missing.

## Deep dive: boolean-based blind LDAP extraction

When the channel is boolean — a search that shows results or a "not found" page, a login that succeeds or fails, a recovery flow that says an account exists or does not — the directory becomes an oracle that answers one question per request: did this filter match an entry?

### The oracle contract

Before inferring anything, establish and record:

1. The exact observable difference between match and no-match: body text, result count, status code, redirect target.
2. Stability: repeat the same true condition and the same false condition at least three times each; both must answer consistently.
3. A negative control: a condition that is false by construction (a substring test against a random string) must answer "no-match".
4. The request budget: lockout thresholds for login oracles, rate limits for search oracles, and the total number of inferences the proof needs.

An unstable oracle produces confident, wrong data. If controls do not sort cleanly, the finding is "boolean differential observed, oracle unstable" — report that, and do not publish inferred values.

### Substring inference, character by character

The workhorse is the substring filter. Suppose a test entry has `uid=alice` and a search template lets you AND an additional condition on a target attribute — directly, because the template has several fields, or through a balanced injection into one field. The inference questions are:

```text
(description=A*)     does description start with A?
(description=Al*)    does description start with Al?
(description=*l*)    does description contain l anywhere?
(description=*ce)    does description end with ce?
```

Prefix walking is the reliable strategy:

```text
position 1: test A*, B*, C*, ... until one matches   -> first character
position 2: test <c1>A*, <c1>B*, ...                 -> second character
continue until <known-prefix>* matches nothing new and the equality test confirms the full value
```

Worked miniature against a test entry whose `description` is known to the tester to be `Lab-7`, purely to verify the method end to end:

```text
(description=L*)     match      -> prefix "L"
(description=La*)    match      -> prefix "La"
(description=Lab*)   match      -> prefix "Lab"
(description=Lab-*)  match      -> prefix "Lab-"
(description=Lab-7*) match      -> prefix "Lab-7"
(description=Lab-7)  match      -> equality confirms the complete value
```

Verification against a known test value is not optional theatre: it proves the method reads the attribute you think it reads, in the position you think it reads, before anyone trusts the same method against a value they cannot check.

### Ordering comparisons and faster inference

Where the attribute has an ordering matching rule — true for most string attributes via caseIgnoreOrderingMatch or similar — `>=` and `<=` items give a comparison oracle:

```text
(cn>=m)    true means the value sorts at or after "m"
(!(cn>=m))  there is no "<" item in RFC 4515; "sorts before m" is this negation of ">="
```

Binary search over the sort order cuts the requests per character from alphabet-sized to roughly five or six for typical character sets. Two cautions:

- Directory string matching is usually case-insensitive for these attributes (caseIgnoreMatch). The oracle often cannot distinguish `A` from `a`; report inferred values with that ambiguity stated, and never present case as proven when the matching rule folds it.
- Ordering follows the matching rule's collation, not raw byte order. Characters outside the tested set — digits, punctuation, non-ASCII — must be included in the search space explicitly or the inference silently stalls at the first unexpected character.

### Presence and existence questions

The cheapest blind questions need no inference at all: `(attribute=*)` asks whether the entry carries an attribute, `(objectClass=person)` its class, `(memberOf=CN=...)` a group membership where `memberOf` is maintained. Existence answers about test entries prove the channel; existence answers about real people are personal data, and the authorization and data limits decide whether asking is in scope at all.

### Blind-extraction discipline

- Infer the minimum: a known test value, or the first few characters of a test-owned value, then stop. The finding is the channel, not the content.
- Log every request and its oracle answer in order. An inference that cannot be replayed from the log is not evidence.
- Watch lockout and rate budgets continuously; blind work is high-volume by nature and is the easiest way to degrade a directory or lock accounts accidentally. If the application paginates or truncates, confirm the observable tracks the filter, not the presentation.

## Deep dive: LDAP injection in Active Directory contexts

Active Directory speaks LDAP, and RFC 4515 grammar applies unchanged. What changes is the implementation around the grammar. Testers moving from OpenLDAP-style targets to AD must adjust expectations, not payloads' syntax.

What transfers directly:

- Filter composition, presence, substring, and extensible items parse the same way.
- The escaping set is the same five characters; AD does not forgive an unescaped parenthesis.
- Search-then-bind and search-and-compare login flaws exist in AD-backed applications exactly as in any directory, and the balanced-OR bypass derives the same way against the same templates.
- Blind substring inference works against AD attributes with case-insensitive matching rules, which is most of the string attributes an application queries.

What AD changes:

- Attribute names differ. Applications query `sAMAccountName`, `userPrincipalName`, `displayName`, `mail`, `memberOf`, and `objectCategory` where a generic directory would use `uid` and `cn`. Template reconstruction must use the names the application actually sends; a payload against `uid` in an AD shop usually tests an attribute nobody queries.
- Case-insensitivity is pervasive. `sAMAccountName` matching folds case, so blind inference cannot recover case from AD string attributes — state that limit in evidence rather than guessing.
- Wildcard behaviour has operational edges. AD indexes many attributes, but leading-wildcard substring filters (`(cn=*son)`) are notoriously expensive and can be slow enough to look like a timeout or a defence. A slow response to a leading wildcard is an AD performance fact first; treat it as a lead, not a signal, until a prefix substring control answers normally.
- Extensible match carries AD-specific matching rules, including the bitwise rules `1.2.840.113556.1.4.803` (LDAP_MATCHING_RULE_BIT_AND) and `1.2.840.113556.1.4.804` (BIT_OR), and the transitive chain rule `1.2.840.113556.1.4.1941` (LDAP_MATCHING_RULE_IN_CHAIN) used for nested group membership, for example `(memberOf:1.2.840.113556.1.4.1941:=CN=Group,DC=example,DC=com)`. Injection that reaches an extensible position can ask account-state questions (for instance testing bits of `userAccountControl`) that plain equality cannot express. Prove such questions against test accounts only.
- Some attributes are not string-searchable in the naive way. `objectGUID` and `objectSid` are binary; equality filters need the escaped byte representation, not the display string. A payload built from the string form fails for data-format reasons, not because the point is safe.
- Result limits are administrative. AD's default `MaxPageSize` of 1000 and application-level paging mean wide presence filters truncate; an AD search that "returned everything" usually returned the first page. A search base near the domain root can also chase referrals to other partitions, widening an injected filter's reach — note the search base in every AD finding.
- The bind is the boundary. Many AD integrations bind with the user's own credentials after the search; an injected filter that returns an unexpected entry still needs that entry's password at bind time unless the application skips the bind or compares passwords in the filter. As with generic LDAP, name the exact flow before claiming bypass.

Hand-off boundary: once an injection proves directory read or an authentication bypass in an AD environment, deeper questions — enumeration strategy, privilege paths, delegation, persistence — belong to the Active Directory methodology. This skill's job ends at a well-evidenced injection finding with the AD dialect facts recorded.

## Deep dive: XPath syntax essentials

XPath is an expression language for addressing parts of an XML document. Injection technique is impossible to reason about without the expression model, so here it is in working form.

### The data model and location paths

An XPath 1.0 expression evaluates against a context node and returns one of four types: a node-set, a boolean, a number, or a string. A location path is a sequence of steps separated by `/`; each step has an axis, a node test, and zero or more predicates.

```text
/child::users/child::user[attribute::id = 3]
```

Abbreviated syntax — the form applications and payloads actually use:

| Abbreviation | Meaning |
|---|---|
| `/` at the start | Start from the document root |
| `//name` | `/descendant-or-self::node()/child::name` — find `name` at any depth |
| `.` | The context node itself |
| `..` | `parent::node()` — the parent of the context node |
| `@name` | `attribute::name` |
| `name` alone | `child::name` |
| `*` | Any element node (in a child step) |
| `text()` | Text-node children of the context node |

Principal axes a tester needs: `child`, `parent`, `ancestor`, `descendant`, `following-sibling`, `preceding-sibling`, `attribute`, and `self`. Axis direction matters for positional predicates: `ancestor::user[1]` is the nearest ancestor, because reverse axes count in reverse document order.

### Predicates

A predicate `[...]` filters a node-set: for each node, the predicate expression is evaluated with that node as context, and the node survives if the result is true — or, if the result is a number, if it equals the node's position. That numeric rule is why `user[1]` selects the first `user` and why injected numeric expressions behave positionally.

```xpath
//user[username = 'alice']
//user[@role = 'admin']
//user[position() = last()]
//user[username/text() = 'alice' and password/text() = 's3cret']
```

Comparison semantics that surprise testers arriving from SQL:

- `=` between a node-set and a string is existential: `username = 'alice'` is true if any node's string value equals the string. It is not a single-row comparison.
- `!=` is not the negation of `=` over node-sets; both can be true for a multi-node set. Blind logic built on `!=` is unreliable — build it on `not(...)` instead.
- `and` binds more tightly than `or`. Parentheses in the expression override both.

### Functions that carry the testing

XPath 1.0 core functions used throughout this skill:

```text
string(node-set)        string value of the first node in document order
string-length(string)   character count; string-length() uses the context node
substring(s, start)     1-based; substring(s, start, length) takes a slice
substring-before(s, x)  part of s before the first x
substring-after(s, x)   part of s after the first x
concat(a, b, ...)       string concatenation
contains(s, x)          substring test
starts-with(s, x)       prefix test
count(node-set)         number of nodes
name(node-set)          element or attribute name of the first node
local-name(node-set)    name without any namespace prefix
normalize-space(s)      trims and collapses whitespace
boolean(x)              type conversion used to force a boolean oracle
not(x)                  negation
true() / false()        boolean constants
```

### XPath 2.0 — what changes

XPath 2.0, published alongside XQuery 1.0, keeps the 1.0 core and adds capabilities that widen an injection's reach when the engine is 2.0:

- Sequences replace node-sets; expressions can manipulate ordered collections of nodes and atomic values.
- String literals may escape a quote by doubling it: `'it''s'` is valid 2.0 and an error in strict 1.0 processing — a reliable version differential.
- New functions include `lower-case()`, `upper-case()`, `matches()` (regular-expression matching), `replace()`, `tokenize()`, `string-join()`, and `ends-with()`; quantified expressions (`some` / `every`), `if ... then ... else`, and `for` expressions give injected logic far more structure than 1.0 predicates allow.
- `doc()` and `collection()` can reach external documents where the engine permits external access; whether they are available to an injected expression depends on the engine's configuration and is a fact to test, not assume.

Engine identification matters: Java's built-in `javax.xml.xpath` is XPath 1.0 only; Saxon supports 2.0 and later; .NET's `System.Xml.XPath` core is 1.0 with extension mechanisms. Record the engine and version basis in the finding, because the payload set that is even syntactically possible depends on it.

## Deep dive: XPath injection

### XML-backed authentication — the classic family, in real grammar

Template (XPath 1.0), an XML user store queried for a login:

```xpath
//users/user[username/text()='USER' and password/text()='PASS']
```

The application logs the caller in when the expression returns a node. Both inputs sit inside single-quoted string literals. The injection primitive is the quote: close the literal, then write expression.

Payload pair 1 — the textbook form:

```text
USER = ' or '1'='1
PASS = ' or '1'='1
effective: //users/user[username/text()='' or '1'='1' and password/text()='' or '1'='1']
```

Precedence does the work: `and` groups first, so the predicate reads `username='' OR ('1'='1' AND password='') OR '1'='1'`, and the final true term makes the predicate true for every user node. The application takes the first node — typically the first account in the document, often an administrator in small hand-rolled stores. That "first node" behaviour is part of the impact statement: say which account the proof actually landed on (a test account in a test document, by arrangement).

Payload pair 2 — targeting a known test username:

```text
USER = alice' or '1'='1
PASS = ' or '1'='1
effective predicate: username/text()='alice' or '1'='1' and password/text()='' or '1'='1'
```

In practice pair 1 already returns nodes; pair 2 is useful when the application additionally checks that the returned node's username matches the submitted one — the first node whose username is `alice` satisfies that check while the password condition is bypassed by the trailing true term. Verify which node was returned; do not assume.

Single-field form — when only one input is available or the password field is validated separately:

```text
USER = ' or 1=1 or ''='
effective: username/text()='' or 1=1 or ''='' and password/text()='...'
```

The leading segment makes the whole `or` chain true regardless of the password term that follows, and the trailing `''='` consumes the template's closing quote so the expression stays balanced. Count the quotes in the effective expression before sending anything: an odd, unconsumed quote is a syntax error, not a bypass.

Comment folklore, corrected for XPath as it was for LDAP: XPath 1.0 expressions have no comment syntax. (XPath 3.0, via XQuery, adds `(: ... :)` comments, but a 1.0 or 2.0 expression context will not honour them.) Every working payload balances quotes and consumes the template's tail; none of them "comments out" anything.

### Document and search queries — node-set manipulation

Template: a document search such as:

```xpath
//catalog/book[title/text()='INPUT']
```

Injection goals differ from authentication: widen the node-set, step outside the intended subtree, or reach sibling data.

```text
INPUT = ' or 1=1 or ''='          widen: every book node matches
```

Stepping out of the predicate entirely, when the input sits in a path position or a loosely quoted context:

```xpath
'] | //users/user[password/text()='x
```

That shape closes the string, closes the predicate, unions with a second path (`|` is XPath's node-set union operator), and opens a new predicate that absorbs the template's remainder. It parses only against templates whose remaining tail fits the opened predicate — derive it per template, count brackets as carefully as LDAP parentheses, and expect most real templates to need their own variant. The union operator is the honest XPath analogue of SQL's UNION: it merges node-sets from two paths, which is why result-widening in document queries is usually easier than in authentication predicates.

Attribute contexts: when input lands in an attribute comparison (`//user[@id='INPUT']`), the same quote primitive applies. When input lands unquoted in a numeric comparison (`//item[price < INPUT]`), no quote is needed at all:

```text
INPUT = 999999 or 1=1        in a price < INPUT template shape, re-derives the logic numerically
```

Match the payload family to the context; sending quote payloads at a numeric context produces parser errors and nothing else.

### What injection cannot do here

XPath is a query language over a document already loaded: injection changes what is selected; it does not by itself write, execute code, or read files. File and network reach appear only when the surrounding stack exposes them — XSLT extension functions, a 2.0 engine permitting `doc()` to external URIs, or application code acting on returned nodes. Report those as chained findings with the chain shown, never as properties of XPath injection alone.

## Deep dive: blind XPath

When a query's results are not returned — only success/failure, a count, or a generic page — the expression itself becomes the oracle. Blind XPath is slower than blind LDAP in one respect: the whole document is usually in memory and there is no index helping you, but the function set is richer.

### The boolean oracle

Establish the oracle with a pair the template cannot confuse:

```text
true condition:   ' or boolean(//users/user[1]) or ''='
false condition:  ' or boolean(//nonexistent[1]) or ''='
```

Adapt the exact wrapper to the template; the invariant is that one condition is true by construction and the other false by construction, and the observable page difference between them is the channel. Repeat each three times and add a benign control before inferring anything.

### Length first, then characters

Blind work always starts with size, because size bounds the job:

```xpath
string-length(//users/user[1]/password/text()) = 8
string-length(//users/user[1]/password/text()) > 8
```

Binary-search the length with `>` comparisons, then walk characters with the 1-based `substring`:

```xpath
substring(//users/user[1]/password/text(), 1, 1) = 'a'
substring(//users/user[1]/password/text(), 2, 1) = 'b'
```

Combined into a single boolean question inside an authentication-style template:

```text
USER = ' or substring(//users/user[1]/password/text(),1,1)='a
```

Whether that exact wrapper parses depends on where USER sits in the template; when it sits inside the very predicate being tested, self-reference to the same node-set is legal XPath and works, but a cleaner oracle usually comes from a search or lookup feature whose expression is independent of the value under test. Choose the feature whose template makes the inference expression simplest, and record the effective expression for the first and last inference.

Faster inference options, when the engine and template allow:

- `contains()` and `starts-with()` against a growing known prefix mirror the LDAP substring walk and skip positions already known, and ordering comparisons on single characters (`substring(...) > 'm'`) binary-search the alphabet in about five questions per character for letters.
- XPath 1.0 string comparison is codepoint-based equality for `=`; there is no case folding. Unlike the directory case, blind XPath can distinguish case — one of the few places the XML side is the more precise oracle.

### Navigating the tree blind — count() and name()

Before extracting values, map the document's shape through the oracle:

```xpath
count(//users/user) = 3                       how many user nodes exist
count(//users/user[1]/*) = 4                  how many children the first user has
name(//users/user[1]/*[1]) = 'username'       the first child's element name
name(//users/user[1]/@*[1]) = 'id'            the first attribute's name
```

Character-walk `name()` results with the same substring method to learn element and attribute names you cannot see. This is how a tester proves reach — "the expression can address the `password` child of the third `user` node" — using a test document whose contents are known, before anyone discusses what the same reach means on production data. Keep production probing at shape-and-existence level for test nodes; content inference belongs to test documents and explicitly authorized proofs.

### Blind discipline

- Prove the full method against a test document with known values first: length, then every character, then an equality check on the reconstructed value.
- Log each question and answer in order; the reconstruction must be replayable from the log.
- Watch for documents that change between requests (regenerated XML, reordered nodes). Positional references such as `user[1]` are only stable if document order is; re-validate position anchors whenever results look inconsistent.
- Namespaces change everything silently: in a namespaced document, an unprefixed `user` step matches only no-namespace elements in XPath 1.0. A blind test that finds "nothing" may be testing the wrong namespace, not a safe application. Record how the application registers namespace prefixes when that is knowable.

## Deep dive: XQuery injection

XQuery is a superset context: full FLWOR expressions (`for`, `let`, `where`, `order by`, `return`), function definitions, and external variables. Applications expose it through XML databases and content repositories, and the injection pattern is the same — input concatenated into a query string.

Vulnerable shape:

```xquery
let $results := //book[title = "INPUT"]
return $results
```

Quote breakout works exactly as in XPath, because the comparison is XPath. XQuery adds two things:

- More grammar after the breakout. An injected fragment can close the predicate and the `let`, then supply its own `return`, when the input position and surrounding code allow — the same balancing discipline, over a larger grammar. Derive against the actual query text; do not spray FLWOR fragments at a predicate context.
- Comments exist here: XQuery (and XPath 3.0) support `(: nested :)` comments. In a genuine XQuery string context, an injected `(:` can comment out a template tail — the one place in this skill where a comment trick is real. Prove the engine actually parses the context as XQuery before relying on it, and record that proof.

The defence is also sharper in XQuery: external variables are the parameterization mechanism — `declare variable $title as xs:string external;` with the query comparing `//book[title = $title]`. A value bound to `$title` by the engine can contain any characters at all; it is data in a typed variable and can never become query grammar. In review, `declare variable ... external` plus engine-side binding is the fix; string concatenation into the query text is the flaw, however careful the escaping looks.

## Encoding and escaping contexts

Injection succeeds or fails at the boundary where bytes become grammar. Test each transformation the stack applies, in the order it applies them.

LDAP contexts:

- Application layer: the value as the user typed it. This is where RFC 4515 escaping must happen — at filter construction, on the value, every time.
- Transport encodings: URL encoding in web forms is decoded by the framework before the filter is built; `%2a` in a request is `*` by the time it matters. Test both raw and encoded metacharacters, and double-encoded forms where a proxy and the framework each decode once.
- LDAP URLs (RFC 4516): filters embedded in an `ldap://` URL are percent-encoded; a filter value containing a literal `?`, `/`, or `%` changes URL parsing before LDAP parsing. Applications that build LDAP URLs from input have two parsers to defeat, and testers should say which parser a given payload addresses. Assertion values are UTF-8 on the wire; where a stack normalizes Unicode before building the filter, test the normalized form, because that is what the directory sees.
- DN versus filter: a value escaped correctly for a filter is not thereby escaped for a DN, and vice versa. The special sets differ (`*`, `(`, `)`, `\`, NUL versus `,`, `=`, `+`, `<`, `>`, `#`, `;`, `\`, `"`, edge spaces). A fix verified in one context must be re-verified in the other.

XPath contexts:

- Quote selection: XPath 1.0 string literals have no escape for their own delimiter. A value containing a single quote cannot be safely placed in a single-quoted literal by escaping — the correct constructions are choosing the other delimiter when the value lacks it, or building the literal with `concat()` (`concat('it', "'", 's')`). Any "escape the quote with a backslash" fix is wrong for XPath and remains vulnerable; flag it on sight in review.
- XPath 2.0 doubling: `''` inside a single-quoted literal is an escaped quote in 2.0 engines and a syntax error (or two adjacent literals) in 1.0 contexts. A fix that doubles quotes is engine-version-dependent; verify against the actual engine.
- XML layer versus expression layer: `&quot;`, `&apos;`, and numeric character references are resolved by the XML parser when the expression sits inside an XML document (for example an XSLT stylesheet), before the XPath engine runs. Input that looks safely entity-encoded at rest may be a raw quote by evaluation time. Test the value as the XPath engine receives it, not as it appears in the file, and record the full decoding chain (HTML, URL, XML) in the evidence when an encoded variant is the one that works.

## Tooling

> [!TIP]
> Capability first: this work needs exact request replay, a way to hold every part of a request constant except one field, a local directory and XML document you fully control for method verification, and a log disciplined enough to replay a blind inference. Tools serve those needs; none of them replaces deriving a payload against a written template.

| Tool | Use in this skill | Discipline |
|---|---|---|
| Terminal (curl or equivalent) | Replay exact requests, diff responses, script oracle loops | Save commands and outputs verbatim for evidence |
| Burp Suite via Burp MCP | Intercept login and search traffic, iterate payloads in Repeater, compare responses | One variable changed per iteration; keep the template written beside the session |
| `ldapsearch` (OpenLDAP client) | Verify filter grammar and matching behaviour against a lab directory you control | Lab and explicitly authorized targets only; read-only searches |
| Local lab directory (OpenLDAP, ApacheDS, or an AD lab) | Prove payloads and blind methods against known entries before touching the target | Test entries with known attribute values; reset between runs |
| Local XML/XPath evaluator (`xmllint`, Saxon, or a language REPL) | Parse-check effective expressions and verify precedence before sending them | Every injected expression is parse-checked locally first |
| Custom scripts (Python or shell) | Boolean-oracle loops for LDAP substring and XPath substring inference | Log every question and answer; enforce rate ceilings in code |
| Browser developer tools | Observe the real request shape of search and login features | Test the request the application actually sends |

`ldapsearch` verification against a lab directory — the flags that matter:

```bash
# Anonymous, simple search of a lab directory: one subtree search, all attributes
ldapsearch -x -H ldap://127.0.0.1:389 -b "dc=example,dc=com" -s sub "(uid=alice)"

# Bind as a lab service account, return only the attributes under study
ldapsearch -x -H ldap://127.0.0.1:389 \
  -D "cn=reader,dc=example,dc=com" -w 'lab-password' \
  -b "ou=people,dc=example,dc=com" -s sub "(cn=Lab*)" cn description

# Limit discipline on wide filters: cap entries and time, request DNs only
ldapsearch -x -H ldap://127.0.0.1:389 -b "dc=example,dc=com" \
  -z 20 -l 5 -LLL "(objectClass=person)" dn
```

Flag key: `-x` selects simple authentication, `-H` the server URI, `-D` the bind DN, `-w` the bind password (lab credentials only in examples), `-b` the search base, `-s` the scope (`base`, `one`, `sub`, `children`), `-z` the size limit, `-l` the time limit, and `-LLL` suppresses comments and version output in LDIF. A filter that surprises you in `ldapsearch` against the lab will surprise you worse through a web application; the lab is where grammar questions get answered.

Burp workflow notes: establish the baseline login and search requests in Repeater first, and start every payload iteration from the baseline tab, not from the previous payload. Use response length and a stable body marker (result count text, "not found" string) as the recorded oracle — never memory of what the last response "looked like". Scanner extensions may flag LDAP and XPath injection; treat every automated hit as a lead requiring a manual balanced-payload proof and a negative control.

Automation boundary: script the oracle only after it is proven stable by hand, and cap the script's request count to the proof's needs. Automated blind extraction pointed at real data is bulk extraction with extra steps, and it is out of scope by default in this skill.

## Evidence & reporting

A complete finding for either language contains:

1. The template: the filter or expression as the developer wrote it, from code review, or reconstructed and labeled as reconstructed with the observations that support it.
2. The injection point and context: field, parameter, and position inside the template (assertion value, DN, string literal, numeric, path).
3. The injected input and the effective filter or expression after substitution, shown parsed — the LDAP tree or the XPath precedence made explicit.
4. The differential: baseline, injected-true, injected-false, and negative-control responses, with status, length, and the decisive body markers.
5. The proof's scope discipline: which test account or test entry was used, what was actually read (existence, one character, a full test value), and what was deliberately not read.
6. The dialect facts relied on: directory product or XPath engine and version basis, matching-rule behaviour (case folding), and any server leniency proved.
7. CWE mapping: CWE-90 for the LDAP finding, CWE-643 for the XPath finding, with the affected feature named.
8. Retest instructions: the original payloads, the controls, and the expected post-fix behaviour for each.

Impact language rules:

- Separate proved facts from inference. "The filter returned the test administrator entry" is a fact; "the same filter would expose all 4,000 directory entries" is an inference — label it and give its basis. Never claim a bypass from a wildcard alone without stating the authentication flow that makes it a bypass.
- Redact real personal data in evidence; test entries stay unredacted so the proof remains checkable. Report one finding per vulnerable builder or template, with a variant table for the payloads, rather than one finding per payload.

## Defence notes

For developers, and for validating fixes:

LDAP:

- Escape every user-supplied value placed in a filter, exactly per RFC 4515: `*` to `\2a`, `(` to `\28`, `)` to `\29`, `\` to `\5c`, and NUL to `\00`. Use the LDAP library's escaping function (for example Java's or the OWASP-recommended encoder for the stack) rather than a hand-rolled replacement chain; order-of-replacement bugs in hand-rolled escapers are a recurring bypass.
- Prefer parameterized directory APIs that keep values out of the filter string entirely: query builders and filter templates offered by maintained LDAP libraries (Spring LDAP's query API, UnboundID's filter construction, ldap3's abstractions in Python, and equivalents) where the value is passed separately and encoded by the library.
- Escape values placed in DNs per RFC 4514, as a separate step with its own function. Filter escaping does not cover DN contexts.
- Validate with allow-lists where the value's shape is known: account names, mail addresses, and identifiers have grammars of their own, and rejecting filter metacharacters in an identifier field is legitimate defence in depth — layered under escaping, never instead of it.
- Bind securely and query narrowly: least-privilege service accounts, search bases scoped to the subtree the feature needs, and size limits set server-side so a widened filter cannot return the whole directory.
- Never place password comparisons in a search filter. Search for the entry, then bind as the entry; the bind is the credential check. Return generic errors to clients, log filter parse errors server-side with correlation IDs, and alert on error-rate spikes at login and search endpoints.

XPath and XQuery:

- Bind values as variables; never concatenate them into the expression. In Java, compile the expression once and resolve variables through an `XPathVariableResolver`; in Saxon, set variables on the compiled expression's controller or use the s9api binding; in XQuery, declare external variables and let the engine bind them.
- Precompile expressions. A compiled expression with variable placeholders has a fixed structure; user data can only ever be a value. This is the XPath equivalent of a prepared statement and is the primary control.
- Where variable binding is genuinely unavailable, construct string literals correctly: choose the delimiter absent from the value, or build the literal with `concat()` segments. Backslash-escaping quotes is not an XPath mechanism and does not fix anything.
- Restrict the engine: disable external document access (`doc()`, `collection()`, DTD and extension functions) where the feature does not need it, and run evaluation with a hardened factory configuration.
- Validate numeric contexts by parsing the input as a number before it reaches the expression; an unquoted context has no literal boundary to protect it. Apply least privilege to the document set, too: an expression evaluated over a store that includes credential material will eventually be asked for it, so keep authentication data out of general-purpose XML query scope.
- Add regression tests: the original proof payloads, stored as tests, must produce no differential after the fix — for both languages, across every field that shares the builder.

## Common mistakes

- Importing SQL folklore: expecting LDAP or XPath payloads to "comment out the rest" when neither grammar (in the versions in play) has expression comments.
- Sending payload lists without a written template, then reporting the inevitable parse errors as "not vulnerable".
- Claiming an authentication bypass from a wildcard search without establishing the search-then-bind or search-and-compare flow.
- Forgetting the negative control, so ordinary application variance reads as a boolean oracle.
- Presenting case-sensitive blind LDAP results when the attribute's matching rule folds case.
- Treating a leading-wildcard timeout on Active Directory as a defence instead of an indexing cost.
- Using `!=` over node-sets as if it were `not(... = ...)`, and building blind XPath logic on the error.
- Ignoring namespaces: testing unprefixed steps against a namespaced document and declaring the point safe.
- Escaping quotes with backslashes in XPath and calling it a fix.
- Verifying a fix only in the filter context while the same value flows unescaped into a DN.
- Extracting real directory or document content to prove a channel that a test entry already proved, or burning account lockout budgets with login-oracle blind loops and calling the resulting lockouts a denial-of-service finding.
- Reporting each payload variant as a separate finding instead of one finding per template with a variant table.

## Worked walkthrough

Authorized lab example: a local directory and XML file you own, with
test entries only. The walkthrough proves filter/expression logic
control, then proves the escaping/binding fix with the same inputs.

### LDAP half: filter construction and escaping

```python
# lab_ldap.py -- stdlib only; models filter construction, no server.
def escape_filter_value(v: str) -> str:
    # RFC 4515 Section 3: escape * ( ) \ and NUL as \xx hex.
    out = []
    for ch in v:
        if ch in "*()\\\x00":
            out.append("\\%02x" % ord(ch))
        else:
            out.append(ch)
    return "".join(out)

def vulnerable_filter(user: str) -> str:
    return f"(&(uid={user})(objectClass=person))"

def fixed_filter(user: str) -> str:
    return f"(&(uid={escape_filter_value(user)})(objectClass=person))"

for probe in ["alice", "*", "alice)(uid=*", "a\\2a"]:
    print(probe)
    print("  vuln :", vulnerable_filter(probe))
    print("  fixed:", fixed_filter(probe))
```

Reading: `*` becomes a presence filter in the vulnerable version and
a literal `\2a` in the fixed one; `alice)(uid=*` breaks out of the
first clause only when unescaped. Against a real lab directory
(OpenLDAP in a container, test entries only), the same probes run
through `ldapsearch` with the lab base DN and a lab bind account:

```bash
# Lab directory only; -x simple bind, test account, capped results.
ldapsearch -x -H ldap://127.0.0.1:389 \
  -D "cn=lab-reader,dc=lab,dc=example" -W \
  -b "dc=lab,dc=example" -z 5 -l 5 \
  "(&(uid=alice)(objectClass=person))" dn
```

### XPath half: variable binding vs concatenation

```python
# lab_xpath.py -- requires lxml (pip install lxml); a full XPath 1.0
# processor, unlike ElementTree's subset. Expression built two ways.
from lxml import etree

DOC = b"""<users>
  <user><name>alice</name><role>user</role></user>
  <user><name>bob</name><role>admin</role></user>
</users>"""
root = etree.fromstring(DOC)

def vulnerable(name: str):
    # String-built predicate: the injection surface under test.
    return root.xpath(f"./user[name='{name}']")

def fixed(name: str):
    # True variable binding: the value never becomes grammar.
    return root.xpath("./user[name=$name]", name=name)

for probe in ["alice", "alice' or '1'='1", "nobody"]:
    print(probe, "vuln:", len(vulnerable(probe)),
          "fixed:", len(fixed(probe)))
```

Expected: the tautology probe returns both users from the
vulnerable version and zero from the fixed one; `alice` returns one
from both. That differential — same input, logic control only where
concatenation happens — is the proof. Report the effective filter /
expression for each probe, keep proof to test entries, and retest
sibling fields and the DN context separately, since DN escaping
(RFC 4514) is a different character set from filter escaping.

## Self-check

Before closing any LDAP or XPath injection work, confirm every item:

- [ ] Target, scope, permission, accounts, lockout budget, and stop conditions were recorded before the first probe.
- [ ] The template for each tested feature is written down, with the injection point marked.
- [ ] Every payload was derived against that template and parse-checked for balance (parentheses for LDAP, quotes and brackets for XPath).
- [ ] Each claimed signal was reproduced at least twice with a negative control.
- [ ] The channel is classified: in-band, error, or boolean-blind, with oracle stability demonstrated for blind work.
- [ ] Blind methods were verified end to end against a known test value before any inference was trusted.
- [ ] Case-folding and matching-rule limits are stated wherever inferred values are reported.
- [ ] Authentication impact names the exact flow (search-then-bind, search-and-compare, direct bind) it was proved against.
- [ ] Proof stayed at test accounts, test entries, and test documents; no real personal data was extracted and no directory or XML data was modified at any point.
- [ ] Directory dialect or XPath engine facts are labeled confirmed or inferred, with their basis.
- [ ] Evidence follows template -> payload -> effective query -> differential, with raw requests preserved.
- [ ] Remediation names RFC 4515 escaping or parameterized APIs for LDAP, and variable binding with precompiled expressions for XPath.
- [ ] Retest steps cover sibling fields, sibling contexts (DN versus filter), and encoding variants.

## Sources & references

Primary references consulted for the technique details in this skill. The RFCs and W3C specifications are the authority for grammar; the OWASP material is the authority for testing and prevention practice.

- IETF — RFC 4515: Lightweight Directory Access Protocol (LDAP): String Representation of Search Filters. The filter ABNF, composition operators, substring and extensible items, and the section 3 escaping rules used throughout this skill. https://www.rfc-editor.org/rfc/rfc4515
- IETF — RFC 4511: Lightweight Directory Access Protocol (LDAP): The Protocol. Search operation semantics, result codes (including 87 filter error and 4 size limit), and bind behaviour. https://www.rfc-editor.org/rfc/rfc4511
- IETF — RFC 4514: Lightweight Directory Access Protocol (LDAP): String Representation of Distinguished Names. The DN escaping set distinguished from filter escaping in this skill. https://www.rfc-editor.org/rfc/rfc4514
- OWASP — LDAP Injection Prevention Cheat Sheet. Escaping rules, parameterized API guidance, and the defence model used in the Defence notes. https://cheatsheetseries.owasp.org/cheatsheets/LDAP_Injection_Prevention_Cheat_Sheet.html
- OWASP — Testing for LDAP Injection (WSTG-INPV-07), OWASP Web Security Testing Guide. Detection and login/search injection methodology. https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/07-Testing_for_LDAP_Injection
- OWASP — Testing for XPath Injection (WSTG-INPV-09), OWASP Web Security Testing Guide. XPath injection identification and blind testing methodology. https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/09-Testing_for_XPath_Injection
- OWASP — XPath Injection Prevention Cheat Sheet. Variable binding and safe literal construction guidance. https://cheatsheetseries.owasp.org/cheatsheets/XPath_Injection_Prevention_Cheat_Sheet.html
- CWE-90 — Improper Neutralization of Special Elements used in an LDAP Query ('LDAP Injection'). MITRE. https://cwe.mitre.org/data/definitions/90.html
- CWE-643 — Improper Neutralization of Data within XPath Expressions ('XPath Injection'). MITRE. https://cwe.mitre.org/data/definitions/643.html
- W3C — XML Path Language (XPath) Version 1.0. Location paths, axes, predicates, and the core function library. https://www.w3.org/TR/xpath-10/
- W3C — XML Path Language (XPath) 2.0 (Second Edition). Sequences, the expanded function set, and string-literal quote doubling. https://www.w3.org/TR/xpath20/
- W3C — XQuery 1.0: An XML Query Language (Second Edition). FLWOR expressions, external variables, and XQuery comment syntax. https://www.w3.org/TR/xquery/
- Microsoft Learn — Active Directory search filter documentation and matching rule OIDs, including the bitwise rules 1.2.840.113556.1.4.803 and 1.2.840.113556.1.4.804 and the in-chain rule 1.2.840.113556.1.4.1941. https://learn.microsoft.com/en-us/windows/win32/adsi/search-filter-syntax

Additional verified references:

- IETF — RFC 4513: *Lightweight Directory Access Protocol (LDAP):
  Authentication Methods and Security Mechanisms*. Simple-bind forms,
  the unauthenticated-bind trap (DN with zero-length password,
  Section 5.1.2), and confidentiality requirements for bind.
  https://www.rfc-editor.org/rfc/rfc4513
- IETF — RFC 4510: *Lightweight Directory Access Protocol (LDAP):
  Technical Specification Road Map*. Which RFC governs which part of
  LDAPv3, so grammar, protocol, and authentication claims cite the
  right document. https://www.rfc-editor.org/rfc/rfc4510
- W3C — *XQuery and XPath Data Model (XDM) 3.1*. Node/sequence model
  behind blind XPath inference and node-count oracles.
  https://www.w3.org/TR/xpath-datamodel-31/
- OpenLDAP Project — *OpenLDAP Software Administrator's Guide*.
  Server-side filter evaluation, limits, and ACL behaviour used to
  sanity-check lab directory responses.
  https://www.openldap.org/doc/admin/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-ldap-xpath - injection into directory and XML query parsers.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_ldap_xpath.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py ldap-xpath --help
```

Sinopsis: `usage: offensive_ldap_xpath [-h] [--url URL] [--kind {ldap,xpath,both}] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py ldap-xpath --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py ldap-xpath --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | ?user=FUZZ |
| `--kind {ldap,xpath,both}` | — |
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
