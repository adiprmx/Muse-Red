---
name: code-audit-sast
description: Threat-model-driven source code security audit with Semgrep and CodeQL SAST, taint tracking, dangerous sink catalogues, and disciplined triage; use for authorized white-box audits of owned codebases.
---

# Source Code Security Audit

Plan, run, and manually verify a static-analysis-led security audit of source code you own or are engaged to assess, from threat-model scoping through scanner triage to evidence-backed findings.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

A source code security audit is a white-box assessment: the reviewer reads the code
itself instead of probing a running system. That access changes what can be found.
Instead of guessing inputs and observing responses, the auditor traces data from
entry points to dangerous operations, reads the authorization logic directly, and
checks whether a control the scanner assumes actually exists in the code.

> **The principle:** Static Application Security Testing (SAST) is the automated layer of that audit. It does not replace reading code. Its job is to cover ground at machine speed, surface candidate weaknesses with file and line evidence, and give the human reviewer a prioritized queue. The human job is reachability, exploitability, and business impact — the three questions no pattern matcher can answer alone.

This skill covers the full audit loop:

| Layer | What it does | What it cannot do |
|---|---|---|
| Threat model and scoping | Decides where audit effort concentrates | Find any bug by itself |
| Pattern SAST (Semgrep) | Fast syntactic matching, custom banned-pattern rules | Follow data across functions in Community Edition |
| Semantic SAST (CodeQL) | Interprocedural data-flow and taint queries over a code database | See runtime configuration, deployment state, or unmodeled frameworks |
| Manual verification | Confirms source-to-sink paths, controls, and impact | Scale to every line of a large codebase unaided |
| Fix verification | Re-runs the same query and tests the patched path | Prove the absence of all other weaknesses |

Key vocabulary used throughout, following the OWASP and tool documentation:

| Term | Meaning |
|---|---|
| Source | Where attacker-controlled or otherwise untrusted data enters: request parameters, headers, cookies, file uploads, queue messages, deserialized payloads, environment data treated as input |
| Sink | An operation where untrusted data becomes dangerous: SQL execution, OS command execution, HTML rendering, file path construction, outbound HTTP request, deserialization |
| Sanitizer / barrier | A validation, encoding, parameterization, or allowlist step that makes data safe for a specific sink context |
| Propagator | A function or operation that carries taint from one value to another, for example string concatenation or a DTO copy |
| Taint tracking | Analysis that follows data from sources through propagators to sinks and reports a path when no sanitizer intervenes |
| Data flow | Tracking of values where the value itself is preserved; taint tracking extends data flow with non-value-preserving steps such as string formatting |
| Variant analysis | Writing a query from one known bug and running it to find sibling instances of the same pattern, in one codebase or across many |
| Precision | Share of reported findings that are real issues |
| Recall | Share of real issues that the tool reports |
| Baseline | A recorded set of existing findings so that a later scan reports only new findings |
| SARIF | Static Analysis Results Interchange Format, the JSON format both Semgrep and CodeQL can emit for dashboards and code-scanning ingestion |

Weakness naming in this skill uses CWE identifiers, because CWE is the shared
vocabulary between OWASP ASVS 4.0.3 mappings, scanner rule metadata, and the
CWE Top 25. Severity language is kept separate from CWE: a CWE names the kind
of weakness, not how bad a particular instance is.

The audit is anchored to recognized baselines rather than personal preference:

| Baseline | Role in this skill |
|---|---|
| OWASP ASVS 4.0.3 | Verifiable requirements for authentication (V2), session (V3), access control (V4), validation and encoding (V5), cryptography (V6), logging (V7), data protection (V8), communications (V9), file handling (V12), API (V13), configuration (V14) |
| OWASP Code Review Guide | Manual review methodology layered over scanner output |
| CWE Top 25 (2024) | Prioritization signal: weaknesses attackers actually exploit, led by CWE-79, CWE-787, CWE-89, CWE-352, CWE-22 |
| NIST SP 800-218 (SSDF) PW.7 | Process anchor: review and/or analyze human-readable code, record and triage every issue in the team tracker |
| NIST SP 800-218 (SSDF) PW.8 | Boundary anchor: executable testing is a separate practice; SAST findings that need runtime proof hand off there |

A note on currency that matters for honest reporting. The OWASP Code Review
Guide v2 dates from 2017 and its vulnerability chapters track an old OWASP Top
10, so use its method, not its risk list. ASVS 5.0.0 was released in 2025 with
restructured numbering; this skill cites ASVS 4.0.3 IDs because scanner rules,
checklists, and most engagement contracts still key to them. State the version
you used in every report so a reader can translate.

## When to use

Use this skill when any of the following is true:

| Situation | Why SAST-led audit fits |
|---|---|
| Pre-release audit of an application or service | Full source access, time to fix before exposure |
| Post-incident review after a vulnerability was found in production | Variant analysis finds siblings of the known bug |
| Onboarding a legacy or acquired codebase | Baseline scan plus hotspot review gives a first risk map |
| Recurring audit of a high-risk component: auth, payments, file handling, admin surface | Threat-model-driven depth beats uniform shallow coverage |
| A scanner program exists but findings are untriaged or ignored | The triage and tuning workflow here is the missing control |
| A fix for a security bug needs verification | Re-running the originating query plus a regression test proves closure |
| Procurement or compliance asks for code review evidence | SSDF PW.7 and ASVS mapping give auditable structure |

Do not use this skill as the primary method when:

| Situation | Better primary method |
|---|---|
| No source access, only a running target | Dynamic testing and penetration testing |
| The question is whether a deployed configuration is safe | Configuration review and runtime testing (SSDF PW.8) |
| The code is a binary, firmware image, or obfuscated bundle | Reverse engineering workflow |
| The risk is in third-party dependencies themselves | Software composition analysis and supply-chain review; SAST of your own code is complementary |
| The suspected flaw is purely business-logic with no dangerous sink | Manual secure code review led by abuse cases; scanners contribute little |

Trigger phrases that should start this workflow:

- "Audit this repository for security issues."
- "Run Semgrep / CodeQL over this service and triage the results."
- "We fixed one SQL injection; check whether the same pattern exists elsewhere."
- "Review the authentication and authorization code before release."
- "This scanner report has hundreds of findings; tell us which are real."

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active step — no clone, no scan, no query, no test payload — happens before
> the authorization gate below is completed and recorded.

### Authorization gate

Record all of the following before starting:

| Field | What to record |
|---|---|
| Target | Repository identity, owner, branch or commit under review |
| Scope | Directories, services, and languages in scope; explicit out-of-scope list |
| Permission | Who authorized the audit: code owner, engagement letter, or internal mandate; date and reference |
| Data handling | Whether the code contains secrets, personal data, or regulated content, and how excerpts may be stored and shared |
| Environment | Where scans run; confirmation that scanning does not touch production systems |
| Reporting route | Who receives findings, especially critical findings, and through what channel |

Rules that follow from the gate:

- Review only code the owner owns or is engaged to assess. A public repository
  being readable does not by itself create an engagement to audit it for a third
  party; follow the engagement you actually have.
- Stay inside the recorded scope. Code discovered outside scope — a sibling
  service, a vendored fork, a private dependency — is noted as an observation,
  not audited, until scope is extended in writing.
- Treat secrets found during the audit as incidents, not findings text. Record
  that a secret was found, its type and location, and route rotation to the
  owner. Do not copy secret values into reports, tickets, or chat.
- Do not run audit queries against shared multi-repository analysis
  infrastructure for codebases outside the engagement.
- If authorization is ambiguous — unclear ownership, unclear engagement, a
  request to audit a competitor's code — stop at the gate and escalate. Do the
  safe part: explain what authorization would be needed.

### Scope record template

```text
AUDIT SCOPE RECORD
Target:            <owner/repo, branch, commit>
In scope:          <paths, services, languages>
Out of scope:      <paths, services, generated code, vendored code>
Authorized by:     <name / role / reference / date>
ASVS target level: <L1 / L2 / L3 and why>
Threat priorities: <top assets and attacker profiles>
Data constraints:  <handling rules for code excerpts and secrets>
Report to:         <recipients and channel>
```

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and inventory"] --> B["2 · Threat-model-driven scoping"] --> C["3 · Baseline automated scans"] --> D["4 · Hotspot and dangerous-API sweep"] --> E["5 · Custom query and rule strategy"] --> F["6 · Authentication and authorization logic review"] --> G["7 · Triage"] --> H["8 · Manual deep dive on confirmed and high-risk areas"] --> I["9 · Fix verification"] --> J["10 · Reporting and tuning handoff"]
```

The workflow has ten phases. Each phase produces an artifact the next phase
consumes; skipping a phase is a recorded decision, not an accident.

### Phase 1 — Intake and inventory

1. Complete the authorization gate and scope record.
2. Inventory the codebase: languages, frameworks, build files, entry points.
   Manifest files reveal the stack: `package.json`, `pom.xml`, `build.gradle`,
   `requirements.txt`, `pyproject.toml`, `go.mod`, `*.csproj`, `Gemfile`,
   `composer.json`.
3. Measure size and shape: lines of code per language, number of services,
   generated versus hand-written code, test versus production code.
4. Identify how the code builds. CodeQL for compiled languages (Java, C#, C/C++,
   Go) needs a build to create an accurate database; interpreted languages
   (Python, JavaScript/TypeScript, Ruby) do not.
5. Record tool versions: Semgrep version, CodeQL CLI version, rule pack
   versions. Results are only reproducible with versions attached.

Exit artifact: scope record plus stack inventory.

### Phase 2 — Threat-model-driven scoping

Uniform coverage of a large codebase at equal depth is not achievable in a
normal engagement, and pretending otherwise produces shallow reports. Scope by
risk, following the OWASP Code Review Guide approach of rating components by
exposure, value of loss, and regulatory weight.

1. List assets: credentials and session tokens, personal data, payment data,
   administrative functions, integrity of records, availability.
2. List entry points: HTTP routes, GraphQL resolvers, queue consumers, scheduled
   jobs, file upload handlers, webhook receivers, CLI entry points, deserialization
   endpoints.
3. Draw trust boundaries: internet to gateway, gateway to service, service to
   database, service to third-party API, tenant to tenant.
4. Apply STRIDE per boundary as a prompt, not a ritual: Spoofing, Tampering,
   Repudiation, Information disclosure, Denial of service, Elevation of privilege.
   For each applicable threat, name the control that should exist and where it
   would live in code.
5. Rank modules: high (internet-facing, handles assets, parses untrusted data),
   medium (internal but privileged), low (offline tooling, test utilities).
6. Set depth per tier: high gets SAST plus full manual verification of hotspots;
   medium gets SAST plus sampled verification; low gets SAST only.
7. Choose the ASVS level: L1 as a floor for any application, L2 as the default
   for applications holding sensitive data, L3 for high-value or safety-relevant
   systems. Record the choice and its reason.

Exit artifact: ranked module list, trust-boundary notes, ASVS target level.

### Phase 3 — Baseline automated scans

Run broad, documented scans before writing any custom query. Reproducibility
matters more than cleverness at this phase.

1. Run Semgrep with curated registry packs matched to the stack (see Tooling).
2. Create CodeQL databases per language and run the security-extended suite.
3. Run a secrets scan and a dependency scan as complementary lanes; file their
   outputs separately so SAST triage is not polluted by dependency CVEs.
4. Save raw outputs (JSON or SARIF) unchanged. Triage works on copies.
5. Record exact commands, configs, versions, and scan duration.
6. Count findings per rule before reading any single finding. The per-rule
   distribution is the first tuning signal: one rule producing most findings
   is usually a modeling gap, not a catastrophe.

Exit artifact: raw scan outputs plus per-rule counts.

### Phase 4 — Hotspot and dangerous-API sweep

Scanners miss what they do not model: internal frameworks, custom wrappers,
and authorization logic. A direct sweep for dangerous APIs closes part of that
gap and is fast.

1. Search the codebase for the sink catalogues in the Techniques section, per
   language present.
2. Search for framework escape hatches: raw query APIs inside an ORM codebase,
   template rendering with escaping disabled, CSRF exemptions, permissive CORS
   configuration, debug endpoints.
3. Search for control locations: where authentication is enforced, where
   authorization decisions are made, where session tokens are minted, where
   cryptographic keys are loaded.
4. Mark each hit as: modeled by scanner, not modeled, or not a sink in context.
   The "not modeled" set drives custom rules in Phase 5.

Exit artifact: hotspot map with modeling gaps listed.

### Phase 5 — Custom query and rule strategy

Write custom checks only for gaps that matter: a past incident pattern, an
internal dangerous helper, a framework the stock rules model poorly.

1. Start from one confirmed instance (a real bug or a deliberately vulnerable
   example in a test fixture).
2. Generalize one step: same sink, any source; or same source, sibling sinks.
   Generalizing further in one jump is how unusable noisy rules are born.
3. For Semgrep: choose pattern mode for banned syntax, taint mode for
   source-to-sink flows (see Tooling for operators and limits).
4. For CodeQL: choose a path query with `isSource`, `isSink`, and, where needed,
   `isBarrier` (sanitizer) and `isAdditionalFlowStep` predicates in a
   `DataFlow::ConfigSig` / `TaintTracking::Global` configuration.
5. Test every rule: it must fire on the vulnerable fixture and stay silent on
   the fixed fixture. Semgrep rule tests use `semgrep --test` with `ruleid:`
   and `ok:` annotations; CodeQL query tests use `codeql test run`.
6. Add metadata: CWE identifier, ASVS reference, severity, and a message that
   tells the developer what to do instead.

Exit artifact: versioned custom rules with passing tests.

### Phase 6 — Authentication and authorization logic review

Scanners are weakest exactly here, because correctness depends on intended
policy. This phase is manual-first; see the detailed checklists in Techniques.

1. Map how identity is established: password, MFA, SSO/OIDC, API keys, service
   tokens. Check each path, not only the primary login.
2. Map session lifecycle: creation, rotation on authentication and privilege
   change, idle and absolute timeout, invalidation on logout and password change.
3. Map authorization enforcement: where checks live (middleware, decorator,
   service layer, query filter), whether they are deny-by-default, and whether
   object-level ownership is checked per record, not only per function.
4. Enumerate endpoints from routing code and diff against the set that carries
   an authorization check. The diff is the review.
5. Check tenant isolation: every query on tenant-owned data must be constrained
   by tenant identity derived server-side, never by a client-supplied value.

Exit artifact: authn/authz map plus a list of unchecked or under-checked paths.

### Phase 7 — Triage

Every scanner finding gets a disposition. Nothing is silently dropped.

1. Deduplicate across tools: the same weakness reported by Semgrep and CodeQL
   is one finding with two evidence sources.
2. For each finding, answer in order: Is the code reachable? Is the input
   attacker-controlled? Does a control the tool did not model intervene? What
   is the impact if exploited?
3. Assign disposition: Confirmed, Needs runtime proof, False positive,
   Acceptable risk (owner decision, with expiry), Duplicate.
4. Assign severity separately from the tool's severity, using exploitability
   and impact in this codebase (see Evidence & reporting).
5. Record the reason for every false positive in one sentence that names the
   intervening control or the reachability fact. "False positive" alone is not
   a reason.
6. Feed recurring false-positive causes back into Phase 5 tuning: model the
   sanitizer, add the barrier, narrow the sink.

Exit artifact: triaged finding register with dispositions and reasons.

### Phase 8 — Manual deep dive on confirmed and high-risk areas

1. Read the full data-flow path of each confirmed finding in source, not only
   the scanner's path excerpt.
2. Look one step beyond the finding: sibling endpoints, the same helper used
   elsewhere, the same developer pattern in adjacent modules. This is manual
   variant analysis.
3. Review business logic that scanners cannot judge: state transitions,
   race conditions on balance or inventory, workflow steps skippable by direct
   API calls, quota and rate-limit enforcement.
4. Check error handling and logging on the paths reviewed: what is logged,
   what is returned to the caller, whether either leaks secrets or personal data.

Exit artifact: confirmed findings with full paths and sibling checks recorded.

### Phase 9 — Fix verification

1. For each fixed finding, re-run the exact rule or query that found it.
2. Read the diff of the fix: confirm the control is applied at the right layer
   and cannot be bypassed by an alternate path to the same sink.
3. Require a regression test that fails on the vulnerable version and passes
   on the fixed version for high-severity findings.
4. Re-scan the changed scope with baseline comparison so the fix commit is
   judged on new findings only.

Exit artifact: verification record per finding: fixed / partially fixed / not fixed.

### Phase 10 — Reporting and tuning handoff

1. Write the report in the Evidence -> Finding -> Path structure (see below).
2. Include scope, method, tool versions, ASVS level, and explicit coverage
   limits: what was not reviewed is stated, never implied away.
3. Hand off tuning: rules added, rules retired, sanitizers modeled, suppression
   list with owners and expiry dates.
4. Schedule the next baseline: SAST value decays as code changes; the baseline
   and the custom rule set are living artifacts.

Exit artifact: final report plus updated baseline and rule set.

## Techniques

### Taint tracking concepts that decide audit quality

Taint tracking is only as good as its model. Every false negative is a missing
source, sink, propagator, or flow step; every false positive is usually a
missing sanitizer or an over-broad source.

| Concept | Practical consequence for the auditor |
|---|---|
| Local (intraprocedural) flow | Stays inside one function. Fast and precise. Semgrep Community Edition taint is documented as intra-function; do not claim cross-function coverage from it |
| Global (interprocedural) flow | Follows data across calls and files. CodeQL global data flow and taint tracking do this; Semgrep Pro engine adds cross-function and cross-file taint |
| Value-preserving flow | Assignment, argument passing, return values. Plain data flow tracks only this |
| Non-value-preserving flow | String concatenation, formatting, arithmetic on tainted values. Taint tracking adds these steps; plain data flow does not |
| Sanitizer correctness | A sanitizer is sink-specific. HTML encoding does not sanitize for SQL; an integer cast sanitizes for SQL numeric context but not for a shell command. Never accept "it was sanitized" without naming the sink context |
| Barrier semantics in CodeQL | `isBarrier` nodes stop taint flow in that configuration. Modeling a validator as a barrier is a strong claim: verify the validator actually rejects or neutralizes for the sink |
| Additional flow steps | Custom propagators: framework DTO mapping, builder patterns, ORM hydration. Missing steps are the most common cause of CodeQL false negatives in enterprise code |
| Stored (second-order) flow | Input saved to a database or queue and later read into a sink. Most SAST models do not follow persistence by default; flag stored flows for manual review |
| Implicit flow | Data influencing control flow rather than being copied. Standard taint tracking largely ignores it; do not promise detection |

Proven-in-the-wild anchor: GitHub Security Lab variant analysis turned single
known bugs into CodeQL queries that found siblings — for example type-confusion
variants in Ghostscript (CVE-2018-19134 family) and an integer-overflow variant
in libssh2 (CVE-2019-17498). The lesson for audits is procedural, not exotic:
one confirmed bug plus a tested query beats a generic full-ruleset rescan when
hunting siblings. Multi-repository variant analysis (MRVA) extends the same
idea across many repositories, but only inside an engagement that covers them.

### Source catalogue (what counts as attacker-controlled)

Do not limit sources to obvious request parameters. The following are sources
unless the threat model proves otherwise:

| Source class | Examples |
|---|---|
| HTTP request data | Query string, form fields, JSON/XML body, headers, cookies, uploaded file names and contents, URL path segments |
| Framework-bound input | Route parameters, GraphQL variables, RPC message fields, WebSocket message payloads |
| Asynchronous input | Queue and topic messages, event payloads, webhook bodies, scheduled-job parameters supplied externally |
| Stored data | Database rows written by any less-trusted actor, cached values, search index documents (second-order source) |
| External service data | Third-party API responses, identity-provider claims, fetched URL content |
| File system and environment | File contents from shared locations, archive entries, environment variables set outside the process trust boundary |
| Deserialized data | Any object graph reconstructed from bytes the attacker can influence |

### Sink catalogue — cross-language classes

| Sink class | CWE | What to verify at the sink |
|---|---|---|
| SQL / NoSQL query execution | CWE-89 / CWE-943 | Parameterized query or bound parameters; no string-built query text |
| OS command execution | CWE-78 | Argument array without a shell; no string interpolation into a command line |
| Code evaluation | CWE-94 / CWE-95 | No eval-family call on influenced data; no dynamic import of influenced names |
| HTML / script rendering | CWE-79 | Contextual output encoding; framework escaping not disabled |
| File path construction | CWE-22 / CWE-73 | Canonicalization plus allowlist or base-directory containment check |
| Outbound HTTP request | CWE-918 (SSRF) | URL allowlist, scheme restriction, resolution checks; user data not controlling host unchecked |
| Deserialization | CWE-502 | No native/binary deserializer on untrusted bytes; type restrictions enforced |
| XML parsing | CWE-611 (XXE) | DTDs and external entities disabled |
| LDAP / XPath / template queries | CWE-90 / CWE-643 / CWE-1336 | Parameterization or encoding appropriate to that interpreter; templates are code, never user-supplied |
| Open redirect | CWE-601 | Redirect target allowlisted or restricted to local paths |
| Log writing | CWE-117 | User data neutralized for line breaks; no secrets written |
| Cryptographic operation | CWE-327 / CWE-338 | Approved algorithm and mode; CSPRNG for security randomness; keys not hardcoded (CWE-798 / CWE-321) |

### Dangerous APIs — Python

| Sink | APIs and patterns | Safer direction |
|---|---|---|
| Command execution | `os.system`, `os.popen`, `subprocess.*` with `shell=True`, `commands.getoutput` (legacy) | `subprocess.run` with an argument list and `shell=False` |
| Code execution | `eval`, `exec`, `compile` on dynamic data, `__import__` with influenced name | Dispatch table; `ast.literal_eval` only for literal parsing |
| SQL | `cursor.execute` with `%`, `.format()`, f-string, or `+` built query; ORM `.raw()` / `.extra()` with interpolation | Bound parameters; ORM query API |
| Deserialization | `pickle.loads` / `pickle.load`, `yaml.load` without SafeLoader, `yaml.unsafe_load`, `marshal.loads`, `shelve` on untrusted data | JSON with schema validation; `yaml.safe_load` |
| Template injection | `render_template_string` with user data as the template (Flask/Jinja2) | Render a fixed template with user data as variables |
| SSRF | `requests.get/post`, `urllib.request.urlopen` with influenced URL | Allowlisted hosts via a single validated fetch helper |
| Path traversal | `open`, `os.path.join` with influenced segment and no containment check | Resolve and verify the result stays under the base directory |
| Weak crypto / randomness | `hashlib.md5`, `hashlib.sha1` for security purposes; `random` module for tokens | `hashlib.sha256` or better for integrity; Argon2id/bcrypt for passwords; `secrets` module for tokens |
| XXE | `xml.etree` / `lxml` parsing without defused settings on untrusted XML | `defusedxml` or parser configuration that forbids DTDs |

### Dangerous APIs — Java

| Sink | APIs and patterns | Safer direction |
|---|---|---|
| Command execution | `Runtime.getRuntime().exec`, `ProcessBuilder` with influenced arguments | Argument array, allowlisted executable, no shell wrapper |
| SQL | `Statement.execute*` with concatenation; JPA/Hibernate `createQuery` / `createNativeQuery` with string-built HQL/SQL | `PreparedStatement` with bound parameters; JPA criteria or named parameters |
| Deserialization | `ObjectInputStream.readObject`, `XMLDecoder`, Jackson `enableDefaultTyping` / permissive polymorphic typing, XStream on untrusted data, SnakeYAML `load` with arbitrary types | Avoid native deserialization of untrusted data; strict type allowlists; `ObjectInputFilter` (JEP 290) as a layer, not a cure |
| XXE | `DocumentBuilderFactory`, `SAXParserFactory`, `XMLInputFactory`, `TransformerFactory` without disabling DTDs/external entities | Set `disallow-doctype-decl` or disable external entities per OWASP XXE guidance |
| LDAP injection | `DirContext.search` with string-built filters | Escaped filter values or parameterized directory APIs |
| Expression / script | `ScriptEngine.eval`, OGNL / SpEL evaluation of influenced expressions | No evaluation of influenced expressions |
| SSRF | `URL.openConnection`, `HttpClient` sends with influenced URI | Central validated fetch with allowlist |
| Weak crypto | `MessageDigest` MD5/SHA-1 for security, `DES`, ECB mode, `java.util.Random` for tokens, hardcoded keys | AES-GCM, SHA-256+, `SecureRandom`, managed keys |

### Dangerous APIs — JavaScript and TypeScript (Node and browser)

| Sink | APIs and patterns | Safer direction |
|---|---|---|
| Code execution | `eval`, `Function` constructor, `vm.runIn*` on influenced code, `child_process.exec` with string commands | `execFile` / `spawn` with argument arrays; no dynamic code evaluation |
| SQL / NoSQL | Template-literal built queries in `mysql`, `pg`, ORM raw methods; MongoDB queries built by merging request objects (`$where`, operator injection) | Parameterized queries; schema-validated query objects; disable operator passthrough |
| XSS (DOM) | `innerHTML`, `outerHTML`, `document.write`, `insertAdjacentHTML` with influenced data; React `dangerouslySetInnerHTML`; Vue `v-html`; Angular bypass-security-trust APIs | `textContent`; framework escaped interpolation; DOMPurify for genuinely-HTML content |
| Prototype pollution | Deep-merge of influenced objects without key restrictions (CWE-1321) | Reject `__proto__`, `constructor`, `prototype` keys; use schema-validated assignment |
| Deserialization | `node-serialize` unserialize-style patterns, `eval`-based parsers, YAML load with custom tags on untrusted data | JSON with schema validation |
| SSRF | `fetch`, `axios`, `got`, `http`/`https` request with influenced URL | Validated fetch helper with allowlist |
| Path traversal | `fs.readFile` / `sendFile` paths built from influenced segments | Canonicalize and contain under a base directory |
| Weak randomness / crypto | `Math.random` for tokens; `crypto.createCipheriv` with ECB or static IV | `crypto.randomBytes` / `randomUUID`; AES-GCM with unique nonce per key |

### Dangerous APIs — Go, PHP, C#/.NET, Ruby, C/C++ (condensed)

| Language | High-signal sinks and patterns |
|---|---|
| Go | `exec.Command` through a shell (`sh -c`) with influenced strings; `database/sql` queries built with `fmt.Sprintf`; `template.HTML` type bypassing `html/template` escaping; `net/http` fetches with influenced URLs; `math/rand` for security tokens (use `crypto/rand`); `encoding/gob` / custom binary decoding of untrusted data without validation |
| PHP | `system`, `exec`, `passthru`, `shell_exec`, `popen`, `proc_open` with influenced strings; `include` / `require` with influenced paths (file inclusion); `unserialize` on influenced data (CWE-502); `mysqli_query` / `PDO::query` with concatenation (use prepared statements); `eval`; `extract` on request arrays |
| C# / .NET | `SqlCommand` with concatenated `CommandText`; `Process.Start` with influenced arguments; `BinaryFormatter.Deserialize` and `SoapFormatter` (documented by Microsoft as dangerous and disabled by default in modern .NET); `JavaScriptSerializer` with permissive resolvers; `XPathNavigator.Select` with built expressions; `Assembly.Load` of influenced bytes |
| Ruby | `system`, backticks, `exec`, `Open3` with interpolated strings; `eval`; `Marshal.load` and `YAML.load` (pre-safe-load defaults in older Psych) on untrusted data; ActiveRecord `where` with string interpolation instead of hash/ binds; `ERB` rendering of influenced templates; `send` with influenced method names |
| C / C++ | `strcpy`, `strcat`, `sprintf`, `gets` (removed from modern C standards — flag any surviving use as legacy), `memcpy` with unchecked lengths (CWE-787 / CWE-125 / CWE-120); `system` / `popen` with built strings (CWE-78); format-string sinks `printf(user_data)` (CWE-134); integer overflow in size calculations feeding allocation (CWE-190) |

### Review hotspots (where manual time pays off most)

| Hotspot | Why scanners underperform there |
|---|---|
| Authorization checks | Correctness depends on intended policy, which is not in the code alone |
| Custom authentication flows, token minting, password reset | Framework modeling rarely covers bespoke flows; small logic errors are critical |
| Tenant isolation filters | A missing query constraint looks identical to correct code syntactically |
| File upload handling | Type validation, storage location, and serving path interact across modules |
| Deserialization entry points | Exploitability depends on gadget availability in the full dependency set |
| Cryptographic key loading and rotation | Scanners flag algorithms, not key provenance |
| SSRF fetch helpers | One central helper decides the posture of every caller; review it once, deeply |
| Admin and debug surfaces | Often excluded from normal routing review; check feature flags and profile-gated endpoints |
| Error and exception paths | Controls frequently exist on the happy path and vanish on the error path |

### Authentication review checklist (SAST-supported)

| Check | ASVS 4.0.3 anchor | Code evidence to demand |
|---|---|---|
| Passwords at least 12 characters allowed and required policy sane; breached-password screening at L2 | V2.1.1, V2.1.7 | Validation code, not UI hints |
| Password storage with Argon2id, bcrypt, scrypt, or PBKDF2 with sound parameters | V2.4.1 | Hash call site and parameters |
| Generic error responses that do not reveal whether an account exists | V2.2.1 area (anti-automation and enumeration guidance) | Shared error path for login and recovery |
| Rate limiting / anti-automation on authentication and recovery endpoints | V2.2.3 | Throttling filter actually applied to those routes |
| Credential recovery uses random, time-limited, single-use tokens sent out of band | V2.5.x | Token generation with CSPRNG, expiry and consumption checks |
| MFA available; step-up for sensitive operations | V2.2.1, V2.8.x | Enforcement point in server code |
| No hardcoded credentials or default accounts | CWE-798 | Secrets scan clean; configuration review |

### Authorization review checklist (SAST-supported)

| Check | ASVS 4.0.3 anchor | Failure pattern |
|---|---|---|
| Access control enforced on a trusted server-side layer | V4.1.1 / V1.4.1 | Check exists only in UI code |
| Deny by default; least privilege | V4.1.3, V4.1.1 | New endpoint ships without a check and is reachable |
| Function-level authorization per endpoint | V4.2.1 | Authenticated low-privilege user calls admin function directly |
| Object-level authorization per record (IDOR prevention) | V4.2.2 / V1.4.x access-control architecture | Changing an ID in the request returns another user's record (CWE-639 / CWE-862 / CWE-863) |
| Authorization fails securely | V4.1.5 | Exception in the check falls through to allow |
| Data-layer queries constrained by caller identity and tenant | V4.1.x | Service fetches by raw ID supplied by the client |

### Session review checklist (SAST-supported)

| Check | ASVS 4.0.3 anchor | Code evidence |
|---|---|---|
| Session tokens generated with a CSPRNG, at least 128 bits of entropy per ASVS session guidance (V3.2.1 in common ASVS summaries; verify exact ID in the version you cite) | V3.2.x | Token generator call site |
| New session identifier on authentication and privilege change (fixation resistance) | V3.2.1 area | Rotation code on login path |
| Cookies carry `Secure`, `HttpOnly`, and an appropriate `SameSite` value | V3.4.x | Cookie construction / framework session config |
| Server-side invalidation on logout | V3.3.1 | Logout handler destroys server state, not only the cookie |
| Idle and absolute timeouts enforced server-side | V3.3.x | Session store expiry logic |
| Tokens never placed in URLs | V3.1.x area | No token-in-query-string patterns in links, redirects, logs |

Note on citation discipline: ASVS summaries on the web disagree on some
sub-numbering between 4.0, 4.0.3, and 5.0. When a report cites an ASVS ID,
verify it against the ASVS text for the version named in the report. This is a
real, recurring contradiction in secondary sources; resolving it by checking
the primary standard is part of the method, not pedantry.

### Triage decision table

Answer in order; stop at the first decisive answer.

| Question | If yes | If no |
|---|---|---|
| Is the flagged code shipped and reachable in the audited build? | Continue | Disposition: not reachable — record why (dead code, test only, feature-flagged off) and still note reactivation risk |
| Is any part of the flagged flow influenced by an attacker under the threat model? | Continue | Disposition: false positive — name the trust fact that makes input safe |
| Does a control between source and sink neutralize for this sink context? | Disposition: false positive — name the control and its location | Continue |
| Can the path be demonstrated or tightly reasoned end to end? | Confirmed | Needs runtime proof — hand to executable testing (SSDF PW.8) with the exact path recorded |
| Is impact material for an asset in the threat model? | Severity by impact and exploitability | Downgrade with reasoning; do not delete |

### False-positive discipline

Published practitioner measurements agree on direction even where numbers
differ: untuned SAST output on real codebases is majority noise. Vendor and
community studies report very different percentages because they measure
different rules, languages, and definitions of "real". Do not quote a single
percentage as a law. Measure your own precision per rule on a labeled sample;
that number, not a blog statistic, decides tuning.

| Discipline | Practice |
|---|---|
| Baseline first | Adopt baseline comparison (Semgrep `--baseline-commit`; code-scanning baseline in CI) so legacy findings never masquerade as new risk |
| Per-rule precision | Sample and label findings per rule quarterly; retire or rewrite the noisiest rules first |
| Model, do not suppress | Prefer teaching the tool (sanitizer, barrier, propagator) over per-line suppression; suppression hides siblings |
| Suppression hygiene | Every suppression carries owner, reason, and expiry; review the suppression list on a schedule; inline suppressions without justification are findings about process |
| Severity vs confidence | Show high-confidence findings in the change gate; route low-confidence audit rules to periodic manual scans. Semgrep's own ruleset guidance makes the same split: `p/ci` is tuned for CI, `p/security-audit` is intentionally noisy and meant for manual audit |
| No silent closure | Bulk-closing findings to clear a dashboard destroys the audit trail SSDF PW.7.2 requires |

### Cross-source synthesis: chains a single tool misses

These combinations come from joining the catalogues above; each step is a
standard technique, the chain is the synthesis.

| Chain | Steps | Why tools miss it |
|---|---|---|
| Stored XSS via second-order flow | Input stored by one service, rendered unencoded by another | Taint models stop at persistence; the two halves scan clean separately |
| SSRF plus cloud metadata | Influenced fetch helper + permissive redirect following + metadata endpoint reachability | The sink looks validated until redirect behavior is read |
| IDOR plus export | Object-level check present on view, absent on export/download twin endpoint | Endpoint enumeration diff, not pattern matching, finds it |
| Deserialization plus gadget in dependency | Untrusted bytes reach a native deserializer; exploitable gadget exists in a transitive dependency | SAST sees the call; SCA sees the library; neither joins them alone |
| Auth bypass via error path | Authorization check throws; catch block proceeds with the operation | Happy-path data flow looks correct; control-flow reading finds it |

## Tooling

### Semgrep — documented behavior used in this skill

Semgrep matches code patterns written in the syntax of the target language.
Rules are YAML with `id`, `languages`, `severity`, `message`, and a pattern
operator. Documented operators include `pattern`, `patterns` (AND),
`pattern-either` (OR), `pattern-not`, `pattern-inside`, `pattern-not-inside`,
`metavariable-regex`, and `metavariable-pattern`. Metavariables (`$X`) bind
consistently; `...` is the ellipsis matching any arguments or statements.

| Need | Documented Semgrep usage |
|---|---|
| Registry scan | `semgrep scan --config p/security-audit --config p/owasp-top-ten .` — multiple `--config` flags compose packs |
| Auto configuration | `semgrep scan --config auto .` detects languages/frameworks and pulls registry rules; needs registry network access |
| Privacy on proprietary code | `semgrep scan --metrics=off ...` disables metrics |
| New-findings-only scan | `semgrep scan --baseline-commit <sha> ...` reports only findings introduced since that commit |
| JSON / SARIF output | `semgrep scan --json --output results.json ...` / `--sarif --output results.sarif` |
| Dataflow traces in output | `semgrep scan --dataflow-traces ...` shows taint traces where available |
| Rule testing | `semgrep scan --test` (or `semgrep --test`) against fixtures annotated with `ruleid:` (expect a finding) and `ok:` (expect none) |
| Rule validation | `semgrep scan --validate --config <rules>` checks rule syntax |

Taint mode rules declare `mode: taint` with `pattern-sources`,
`pattern-sinks`, `pattern-sanitizers`, and optionally `pattern-propagators`.
Sink specifications can use `focus-metavariable` so only a specific argument
counts as the sink, and sources/sinks support options such as `by-side-effect`
in the documented schema — verify option spelling against the rule schema for
your Semgrep version before relying on it.

Edition boundary that must appear in honest reports: Semgrep Community Edition
taint tracking is intra-function (with ongoing intra-file extensions in the
open-source fork ecosystem); cross-function, cross-file taint is a Pro engine
capability. State which engine produced the results.

Registry rules use the Semgrep Rules License for registry content; your own
rules are yours. The community rules repository and the Trail of Bits Semgrep
rules are useful additional packs (`p/trailofbits`); treat third-party rules
as untrusted input — read them before running them on proprietary code at scale.

### CodeQL — documented behavior used in this skill

CodeQL treats code as data: it extracts a codebase into a relational database
and runs queries written in QL, a declarative, object-oriented logic language.

| Step | Documented CodeQL CLI usage |
|---|---|
| Create a database (interpreted) | `codeql database create <db> --language=python --source-root=.` (language identifiers include `javascript-typescript`, `java-kotlin`, `csharp`, `cpp`, `go`, `ruby`, `swift`) |
| Create a database (compiled) | Add `--command="<build command>"` or use build-mode options supported by your CLI version; a failed build means an incomplete database and unreliable results |
| Run a suite | `codeql database analyze <db> codeql/python-queries:codeql-suites/python-security-extended.qls --format=sarif-latest --output=results.sarif` |
| Suites | `<lang>-security-extended.qls` (broader security set), `<lang>-security-and-quality.qls` (security plus quality), `<lang>-code-scanning.qls` (default code-scanning set) |
| Run one query | `codeql database analyze <db> path/to/query.ql --format=sarif-latest --output=out.sarif` or `codeql query run --database=<db> query.ql` during development |
| Inspect packs | `codeql resolve qlpacks` and `codeql resolve queries` |
| Test queries | `codeql test run <test directory>` with expected-results files |

Path queries carry `@kind path-problem` metadata and report the full
source-to-sink path. The modern modular data-flow API (CodeQL 2.13+) expresses
a configuration as a module implementing `DataFlow::ConfigSig` with predicates
such as `isSource`, `isSink`, `isBarrier`, and `isAdditionalFlowStep`, then
instantiates `DataFlow::Global<Config>` or `TaintTracking::Global<Config>`.
The legacy `TaintTracking::Configuration` class style appears in older queries
and older blog posts; it is deprecated. Prefer the modular API in new queries
and say which style an inherited query uses.

Local versus global in CodeQL: `DataFlow::localFlow` / `TaintTracking::localTaint`
reason inside one callable and are faster and often sufficient for a targeted
question; global flow answers cross-function questions at higher cost. Local
taint adds non-value-preserving steps over local data flow — the canonical
example in the CodeQL documentation is a tainted size value flowing into an
allocation call.

Framework modeling is the decisive factor in CodeQL precision on real
applications. Standard libraries model common frameworks; internal frameworks
need model extensions (for example data extension YAML models for sources,
sinks, and summaries in supported languages). Budget modeling time in the plan
instead of discovering the gap in triage.

### Supporting shell tooling (realistic, no invented paths)

| Task | Tooling |
|---|---|
| Fast sink sweeps before scanners finish | `grep -rn` / ripgrep (`rg -n`) with the API names from the catalogues above |
| Structured code queries for ad-hoc questions | The editor's symbol search; `git log`, `git blame`, and `git show` for fix history and variant hunting |
| Secrets lane | A dedicated secrets scanner configured by the team (for example gitleaks or trufflehog class tools); keep its output separate from SAST findings |
| Dependency lane | Language-native audit commands and SCA tooling chosen by the team; results filed as dependency findings, not SAST findings |
| Result handling | SARIF viewers and the code-scanning dashboard the team already uses; JSON outputs parsed with `jq` for per-rule counts |

Never invent a local script path, internal tool name, or flag. If a command is
not in the tool's documented CLI, it does not go in the audit record.

### Choosing between Semgrep and CodeQL on an engagement

| Question | Semgrep-leaning answer | CodeQL-leaning answer |
|---|---|---|
| Need results in minutes on a change? | Yes — pattern scan, baseline mode | Database creation cost dominates |
| Need cross-function taint proof? | Only with Pro engine | Yes — global taint path queries |
| Need a banned-pattern rule today, written by a developer? | Yes — YAML rule in the target language's syntax | QL has a steeper learning curve |
| Need variant analysis across a large codebase from one CVE pattern? | Workable for syntactic variants | Strongest option; this is the Security Lab workflow |
| Language unsupported by one tool? | Check both tools' documented language lists for your versions; coverage differs and changes | Same |

Running both is normal: Semgrep for speed and custom policy, CodeQL for deep
flow. Deduplicate in triage.

## Evidence & reporting

### Structure: Evidence -> Finding -> Path

Every reported item follows the same spine:

```text
EVIDENCE
  Tool / method:      <Semgrep rule id | CodeQL query | manual read>
  Location:           <file path and line range at the audited commit>
  Code excerpt:       <minimal excerpt proving the pattern, secrets redacted>
  Tool versions:      <scanner and rule pack versions>

FINDING
  Title:              <weakness in plain language>
  CWE:                <CWE id and name>
  ASVS:               <requirement id(s), version stated>
  Severity:           <Critical / High / Medium / Low> with reasoning
  Confidence:         <Confirmed / Needs runtime proof>
  Affected scope:     <endpoints, tenants, data classes>

PATH
  Source:             <entry point and attacker control>
  Flow:               <propagators, step by step with locations>
  Missing control:    <the sanitizer / check that should exist and where>
  Sink:               <dangerous operation and location>
  Impact:             <what an attacker gains, tied to threat-model assets>
  Remediation:        <specific fix at the right layer, plus regression test>
  Verification:       <how closure will be proven: re-run query, test>
```

### Severity reasoning

| Factor | Raises severity | Lowers severity |
|---|---|---|
| Attacker position | Unauthenticated remote | Privileged insider only |
| Reachability | Default route, all tenants | Feature-flagged, internal-only path |
| Data at stake | Credentials, payment data, cross-tenant records | Public or synthetic data |
| Control stack | No compensating control | Independent control verified in code and config |
| Exploit prerequisites | Single request | Multi-step chain with unlikely preconditions |

Tool severity is an input, never the verdict. A scanner "ERROR" on unreachable
code is not a high finding; a scanner warning on an unauthenticated
cross-tenant path may be critical.

### Report contents

| Section | Contents |
|---|---|
| Executive summary | Scope in one paragraph, counts by severity, the three findings that matter most |
| Scope and method | Scope record, threat priorities, tools and versions, exact configs, ASVS level |
| Coverage and limits | What was not reviewed, which engine editions were used, modeling gaps |
| Findings | One Evidence -> Finding -> Path block per finding, ordered by severity |
| False-positive summary | Counts and the systemic causes (unmodeled sanitizer, dead code) without listing every item |
| Tuning appendix | Rules added or retired, models added, suppression list with owners and expiries |
| Verification appendix | Fix-verification results per finding after remediation |

### Handling rules for evidence

- Pin every excerpt to the audited commit; line numbers without a commit rot.
- Redact secrets and personal data in excerpts; describe, do not reproduce.
- Keep raw scanner outputs unchanged alongside the report; the triaged register
  references them, it does not replace them (SSDF PW.7.2 record-and-triage duty).
- A finding that cannot state its Path does not ship as Confirmed; it ships as
  Needs runtime proof with the missing link named.

## Defence notes

The audit exists to produce these fixes. Prefer fixes at the layer that makes
the weakness class disappear, not the instance.

| Weakness | Preferred defence | Avoid |
|---|---|---|
| SQL injection (CWE-89) | Bound parameters / parameterized queries everywhere; allowlists for identifiers (table, column, sort) that cannot be bound | Escaping by hand; blocklists of SQL keywords |
| Command injection (CWE-78) | Argument-array execution without a shell; allowlisted executables | Sanitizing a shell string |
| XSS (CWE-79) | Framework auto-escaping kept on; contextual encoding; DOMPurify-class sanitizer only where HTML input is a feature | Disabling escaping (`|safe`, `v-html`, `dangerouslySetInnerHTML`) on influenced data |
| Path traversal (CWE-22) | Canonicalize, then verify containment under an intended base directory; serve files by internal ID | Stripping `../` substrings |
| SSRF (CWE-918) | One validated fetch helper: scheme allowlist, host allowlist, DNS-resolution and redirect re-validation | Per-call ad-hoc URL checks |
| Deserialization (CWE-502) | Do not deserialize untrusted bytes with native formats; use data-only formats with schema validation | Gadget blacklists as the primary control |
| XXE (CWE-611) | Disable DTDs and external entities in parser configuration | Post-parse filtering |
| Broken access control (CWE-862/863/639) | Central server-side authorization, deny by default, object-level checks in the data layer | Hiding UI elements; client-side checks |
| Weak password storage | Argon2id or bcrypt with current parameters (ASVS V2.4.1) | Fast hashes (MD5/SHA-256) for passwords, custom KDFs |
| Hardcoded secrets (CWE-798) | Managed secret store, rotation, least-privilege credentials | Secrets in code, config committed to version control, or images |
| Insufficient logging (CWE-778) / log injection (CWE-117) | Structured security event logging (auth failures, authorization denials — ASVS V7), neutralized user data in entries | Logging secrets, tokens, or full personal data |
| Race conditions on state (CWE-362) | Atomic operations, transactions, idempotency keys on money-like operations | Check-then-act without locking |

Defence-in-depth note: a WAF rule, a scanner gate, or a framework default is a
layer, not the fix. The fix lives in the code path the audit traced.

## Common mistakes

| Mistake | Why it fails | Correction |
|---|---|---|
| Reporting raw scanner output as findings | Most untuned output is not confirmed risk; credibility dies in the first review meeting | Triage every item; ship only dispositioned findings |
| Claiming cross-function taint coverage from Semgrep Community Edition | Documented CE taint is intra-function | State the engine; use CodeQL global flow or Pro taint for cross-function claims |
| Writing new queries in the deprecated CodeQL `Configuration` class style without noting it | Legacy API is deprecated since the modular API arrived (2.13+) | Use `ConfigSig` modules for new work; label inherited legacy queries |
| Treating a sanitizer as universal | Sanitizers are sink-context specific | Name source, sanitizer, and sink together in every clearance |
| Ignoring stored / second-order flows | Scanners stop at persistence by default | Manually review write-then-read pairs across services |
| Auditing only the happy path | Error paths drop controls | Include exception and fallback branches in path reading |
| No baseline, then drowning in legacy findings | Old debt hides new risk | Baseline at audit start; gate changes on new findings |
| Suppressions without owner or expiry | The suppression list becomes a blind spot registry | Owner, reason, expiry, scheduled review |
| Citing ASVS or CWE IDs from memory or from a secondary summary | Sub-numbering differs between versions; wrong IDs misdirect fixes | Verify IDs against the named version of the standard |
| Quoting a universal false-positive percentage | Studies measure different tools, rules, and definitions; numbers are not transferable | Measure per-rule precision on your own labeled sample |
| Copying a rule or query from a public repository without reading it | Rules are code; unreviewed rules misfire or miss | Read, test on fixtures, then adopt; note the source and its license |
| Scanning generated and vendored code as first-party | Inflates counts, wastes triage, offends owners | Exclude with recorded reasoning; scan first-party code |
| Forgetting fix verification | "Fixed" commits often move or narrow the bug | Re-run the originating query and require the regression test |

## Worked walkthrough

Goal: take one scanner hit in a tester-owned lab service from raw
alert to confirmed finding to verified fix, using the exact discipline
this skill requires — source, propagator, sink, sanitizer check, and a
re-test that proves the fix rather than assuming it.

### Step 1: the lab target

Create a scratch directory (never inside the audited repo) with a
deliberately vulnerable handler and a safe twin, so the rule must
distinguish them:

```python
# lab_app.py — tester-owned lab code, not production
import sqlite3

DB = sqlite3.connect(":memory:")
DB.execute("CREATE TABLE users (id INTEGER, name TEXT)")
DB.execute("INSERT INTO users VALUES (1, 'lab-alice'), (2, 'lab-bob')")


def get_user_vulnerable(user_id: str) -> list:
    # String formatting puts attacker input inside the SQL grammar.
    query = f"SELECT id, name FROM users WHERE id = {user_id}"
    return DB.execute(query).fetchall()


def get_user_safe(user_id: str) -> list:
    # Parameter binding keeps input out of the grammar entirely.
    return DB.execute(
        "SELECT id, name FROM users WHERE id = ?", (user_id,)
    ).fetchall()


if __name__ == "__main__":
    print("vulnerable, normal input:", get_user_vulnerable("1"))
    print("vulnerable, injected input:", get_user_vulnerable("1 OR 1=1"))
    print("safe, injected input:", get_user_safe("1 OR 1=1"))
```

Run `python3 lab_app.py`. The vulnerable path returns both lab rows
for `1 OR 1=1`; the safe path returns none, because the whole string
is bound as one value. That pair of behaviours is the ground truth the
static analysis must reproduce.

### Step 2: a taint rule that encodes the finding

```yaml
# rules/sql-format.yml
rules:
  - id: lab-sql-string-format
    languages: [python]
    severity: ERROR
    message: >-
      User-controlled data reaches SQL execution through string
      formatting instead of parameter binding (CWE-89).
    mode: taint
    pattern-sources:
      - patterns:
          - pattern: $FUNC(..., $PARAM, ...)
          - pattern-inside: |
              def $FUNC(..., $PARAM, ...):
                  ...
    pattern-sinks:
      - patterns:
          - pattern: $DB.execute($QUERY, ...)
          - pattern: $DB.execute($QUERY)
    pattern-sanitizers:
      - pattern: int(...)
```

Run it the way a CI gate would, with JSON output kept as evidence:

```bash
semgrep --config rules/sql-format.yml --json --output semgrep-lab.json lab_app.py
python3 -m json.tool semgrep-lab.json | head -60
```

Expected result: one finding on the `execute` call inside
`get_user_vulnerable`, none inside `get_user_safe`. If both or neither
fire, the rule is wrong, not the code — fix the rule before trusting
it on the real codebase. This positive/negative pair is the minimum
test fixture every custom rule in the engagement carries.

### Step 3: manual confirmation, the part scanners cannot do

For the real codebase, walk the reported flow by hand and record each
hop with file and line:

| Hop | Question to answer in writing |
|---|---|
| Source | Which request field, header, file, or queue message enters, and is it attacker-controlled at the trust boundary that matters? |
| Propagators | Which assignments, formatting, concatenation, or helper calls carry it — and does any hop change its type or encoding? |
| Sanitizer check | Is there validation, and is it an allow-list that constrains the value's grammar, or a block-list that merely removes known-bad substrings? |
| Sink | What exactly executes, with which database account's privileges? |
| Reachability | Which route and role reach this code, and is the feature flag on in production? |

A finding is confirmed when every row has a concrete answer. A scanner
hit whose source turns out to be a server-side constant is closed as a
false positive with that reasoning recorded, not silently deleted.

### Step 4: fix and re-test

Apply the parameter-binding fix to the vulnerable function, then
re-run both proofs:

```bash
python3 lab_app.py
semgrep --config rules/sql-format.yml --error lab_app.py; echo "exit=$?"
```

Acceptance criteria, all three required: the injected input returns
no extra rows, the scanner exits clean (`--error` makes findings fail
the command, which is how the rule becomes a regression gate), and the
normal input still returns its row, proving the fix did not break the
feature. In the engagement report this becomes one evidence bundle:
rule, before/after scanner output, manual flow table, and the fix
diff — the same bundle shape for every confirmed SAST finding.

> [!TIP]
> A rule with no negative fixture is a hypothesis. The safe twin in
> the lab is what turns "the scanner fired" into "the scanner
> distinguishes vulnerable from safe", which is the claim the report
> actually makes.

## Sources & references

Standards and official guidance:

- OWASP Application Security Verification Standard (ASVS) 4.0.3 — requirement IDs in V1–V14, including V2.4.1 (credential storage), V3 session requirements, V4 access control, V5 validation/encoding.
- OWASP Code Review Guide v2 — manual review methodology; note its age (2017) and pair its method with current risk lists.
- OWASP Secure Code Review Cheat Sheet — baseline vs diff-based review types, review process steps, checklist structure.
- OWASP Cheat Sheet Series — SQL Injection Prevention, XXE Prevention, Deserialization, Input Validation, SSRF Prevention cheat sheets (control details per weakness).
- MITRE CWE database and CWE Top 25 Most Dangerous Software Weaknesses (2024) — CWE-79, CWE-787, CWE-89, CWE-352, CWE-22 at the top of the 2024 list; CWE definitions used for all weakness naming.
- NIST SP 800-218, Secure Software Development Framework (SSDF) v1.1 — PW.7 (review/analyze human-readable code; PW.7.2 record and triage) and PW.8 (test executable code).

Tool documentation (primary):

- Semgrep documentation (semgrep.dev/docs) — rule syntax, pattern operators, taint mode (`pattern-sources`, `pattern-sinks`, `pattern-sanitizers`, `pattern-propagators`), CLI flags (`--config`, `--baseline-commit`, `--metrics=off`, `--json`, `--sarif`, `--dataflow-traces`, `--test`, `--validate`), Community Edition versus Pro engine taint scope.
- Semgrep rule schema and Registry rulesets documentation — `p/ci` versus `p/security-audit` tuning intent; Semgrep Rules License for registry rules.
- CodeQL documentation (codeql.github.com/docs) — data flow and taint tracking guides per language, local vs global flow, modular data-flow API (`DataFlow::ConfigSig`, `TaintTracking::Global`), path queries (`@kind path-problem`), CLI reference (`database create`, `database analyze`, `query run`, `test run`, `resolve`), query suites (`security-extended`, `security-and-quality`, `code-scanning`).
- Microsoft .NET documentation — `BinaryFormatter` obsolescence and danger guidance.

Practitioner and research sources (used as indexes and corroboration, ranked below primary docs):

- GitHub Security Lab research posts — variant analysis workflow; Ghostscript type-confusion variants (CVE-2018-19134 family); libssh2 integer overflow variant (CVE-2019-17498); Gradle path traversal found via modeled queries and variant analysis (CVE-2023-35947). CVE identifiers cross-checked against their CVE/NVD records.
- Trail of Bits Semgrep rules and differential-review methodology material — custom rule packs and diff-focused, risk-first review practice.
- Public practitioner triage writing on SAST false positives (precision/recall trade-off, baseline suppression, per-rule tuning) — used for direction only; no single published percentage is treated as authoritative, and the skill instructs measuring local precision instead.
- Semgrep community rules repository and registry — example rule structure and ruleset composition (repository material consulted as a learning index under its stated licensing; no rule text copied).
- Verified entry points: OWASP ASVS https://asvs.owasp.org/ ·
  OWASP Secure Code Review Cheat Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html ·
  CWE Top 25 (2024) https://cwe.mitre.org/top25/archive/2024/2024_top25_list ·
  NIST SSDF project https://csrc.nist.gov/projects/ssdf ·
  Semgrep taint-mode overview
  https://docs.semgrep.dev/writing-rules/data-flow/taint-mode/overview ·
  CodeQL data-flow analysis in Python
  https://codeql.github.com/docs/codeql-language-guides/analyzing-data-flow-in-python/

## Self-check

- [ ] Authorization gate completed and scope record written before any scan ran.
- [ ] Threat model ranked the modules; depth followed risk, not convenience.
- [ ] Tool and rule-pack versions recorded; raw outputs preserved unchanged.
- [ ] Semgrep edition and CodeQL API style stated wherever coverage is claimed.
- [ ] Every scanner finding has a disposition with a one-sentence reason.
- [ ] Every confirmed finding states a complete source-to-sink Path.
- [ ] Sanitizer clearances name the sink context they clear for.
- [ ] Authentication, authorization, and session checklists worked from code evidence, not interviews alone.
- [ ] Stored flows, error paths, and export/admin twin endpoints explicitly considered.
- [ ] ASVS and CWE identifiers verified against the versions named in the report.
- [ ] Secrets encountered were routed for rotation and never copied into the report.
- [ ] Fix verification re-ran the originating rule or query for each closed finding.
- [ ] Coverage limits are stated plainly; nothing unreviewed is implied safe.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

code-audit-sast - rule-based source review.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/code_audit_sast.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py code-audit-sast --help
```

Sinopsis: `usage: code_audit_sast [-h] [--max-hits MAX_HITS] [--evidence EVIDENCE] [root]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py code-audit-sast --max-hits 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py code-audit-sast --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--max-hits MAX_HITS` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
