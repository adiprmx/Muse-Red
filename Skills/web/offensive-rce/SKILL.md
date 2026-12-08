---
name: offensive-rce
description: Tests web applications for remote code execution through command injection and unsafe deserialization in authorized assessments; use when user input reaches shells, interpreters, or object reconstruction.
---

# Remote Code Execution
Authorized methodology for finding, proving, and reporting remote code execution via command injection and deserialization chains.

## Overview
Level: Advanced

Remote code execution (RCE) is the condition where an attacker can
make a target system run code or commands of the attacker's choosing.
In web assessments it most often appears through two families:

- Command injection: user input is incorporated into an operating
  system command, a shell string, or a process invocation, and the
  input breaks out of its intended data role to control execution.
- Unsafe deserialization: attacker-controlled bytes are fed to a
  deserializer that reconstructs objects, and properties, callbacks,
  or gadget chains in that process run code the developer never
  intended to expose to input.

Other routes (template injection, upload-to-execution, eval-style
sinks, and expression language abuse) can also end at RCE. This skill
focuses on the two families above and shows how to recognize when a
neighbouring finding is actually the final step of an RCE chain.

Why RCE demands extra discipline:

- Impact is immediate and broad: code runs with the privileges of
  the application process, inside its network position and trust.
- Proof is easy to overdo. A single benign marker execution proves
  the finding; exploring the system afterwards is a different,
  separately authorized activity.
- Many RCE surfaces are blind: the output of the executed command
  never appears in the HTTP response, so confirmation techniques
  matter as much as the injection itself.
- Deserialization flaws often hide in places that do not look like
  inputs at all: cookies, view state, session blobs, message queues,
  cache entries, and signed or encrypted tokens.

Core mental model for both families:

1. Locate the sink: where does input stop being data?
2. Characterize control: how much of the executed string or object
   graph does the input actually determine?
3. Choose the least invasive confirmation: in-band output, timing,
   error behaviour, or a controlled out-of-band callback.
4. Stop at proof: record the marker result and report; do not pivot,
   persist, or harvest data under an RCE-testing scope alone.

## When to use

Use this skill when any of the following holds in an authorized test:

- A feature appears to run system tools: ping, DNS lookup, file
  conversion, archive handling, media processing, PDF generation,
  email sending, backup, export, or network diagnostics.
- Parameters contain filenames, hostnames, formats, sizes, or other
  values typically passed to command-line utilities.
- Code review shows process execution APIs, shell invocation,
  template evaluation, or dynamic code loading in scope.
- The application accepts serialized data: Java-style serialized
  blobs, PHP serialized strings, .NET view state or binary formats,
  Python pickle-style data, Ruby marshal data, or custom formats.
- Cookies, hidden fields, or tokens are opaque blobs that change
  with application state and are processed server-side.
- Error messages disclose stack traces mentioning exec, process,
  deserialization, class loading, or unpickling operations.
- A scanner or prior phase flags command injection, code injection,
  or insecure deserialization as a candidate finding.

Do not use this skill when:

- There is no plausible execution or deserialization sink in scope.
- The engagement is limited to passive review; in that case report
  code-level candidates without active confirmation.
- Confirmation would require destructive commands or callbacks to
  infrastructure that is not part of the agreed test setup.
- The target processes serialized data only from a mutually trusted
  internal service with no attacker-reachable path; note the design
  and move on rather than forcing a test case.

## Authorization & scope

Record the gate below before sending any injection attempt. RCE
testing without a recorded gate is out of bounds for this skill.

| Item | What to record |
|---|---|
| Target | Hosts, applications, endpoints, and parameters in scope |
| Scope | Accounts, roles, tenants, and network segments covered |
| Permission | Authorizer name or role, date, and ticket or reference |
| Proof ceiling | Benign marker only, timing only, or callback allowed |
| Callback setup | Tester-controlled domain or server approved for OOB |
| Forbidden actions | No persistence, no data access, no lateral movement |
| Time window | Agreed testing hours, especially for production |
| Emergency contact | Who to call if a test affects service stability |

Authorization rules specific to RCE:

- The default proof is a harmless, reversible marker: a fixed string
  in output, a short sleep for timing proof, an arithmetic result,
  or a single DNS or HTTP callback carrying a unique token.
- Never run commands that modify data, change configuration, create
  accounts, alter logs, or affect other tenants, even if the sink
  would allow them.
- Do not use an RCE proof to read secrets, source code, environment
  variables, or credentials; if a stack trace volunteers such data,
  record only what the finding needs and flag the exposure.
- Out-of-band infrastructure must be tester-controlled and recorded
  in the gate. Do not direct callbacks at third-party services.
- One proof per sink is enough. Repeating execution to explore the
  host converts testing into unauthorized post-exploitation.
- If execution succeeds in an unexpected environment (for example a
  production worker instead of the staging target), stop, record,
  and notify through the agreed contact before any further step.

## Workflow

### Phase 1 - Reconnaissance for execution sinks

1. Map features that plausibly invoke system functionality:
   diagnostics, converters, importers, exporters, schedulers,
   thumbnailers, report generators, and admin utilities.
2. List parameters that look like command arguments: hosts, files,
   formats, pages, sizes, languages, templates, and options.
3. Review error behaviour with malformed input; verbose errors often
   reveal command names, paths, library names, and runtime types.
4. Fingerprint the stack from headers, cookies, file extensions,
   error pages, and deserialization blob formats.
5. Inventory serialized data flows: cookies, tokens, hidden fields,
   API fields, queue messages, and cache-backed session values.
6. Prioritize sinks by reachability (unauthenticated first) and by
   likely privilege of the executing process.

### Phase 2 - Baseline behaviour

1. Send legitimate input for each candidate feature and record the
   normal response: body, status, timing distribution, and headers.
2. Repeat the baseline several times so timing tests later have a
   trustworthy comparison range.
3. Send benign malformed input (empty, oversized, wrong type) and
   record how errors are presented and logged.
4. Note any asynchronous behaviour: job IDs, polling endpoints, and
   delayed emails or files, since blind sinks often live there.
5. For serialized inputs, capture a genuine blob, decode its outer
   encoding (Base64, hex, URL encoding), and identify its format
   from magic bytes or structure before changing anything.

### Phase 3 - Command injection probing

1. Start with metacharacter probes that are inert if not executed:
   separators and substitutions carrying a harmless marker command.
2. Test one parameter at a time and one separator family at a time,
   recording which probes change behaviour.
3. If output is visible, confirm with an arithmetic or string marker
   whose result cannot appear by coincidence.
4. If output is not visible, move to timing probes with a short,
   agreed delay and compare against the Phase 2 baseline.
5. If timing is inconclusive, use an approved out-of-band callback
   with a unique per-test token to attribute the request.
6. Test argument injection separately: inputs beginning with a dash
   may be parsed as options by the invoked tool even without a shell.
7. Record the exact payload class, parameter, and observed signal
   for every positive and every informative negative.

### Phase 4 - Filter and context analysis

1. Determine the execution context: direct shell string, argument
   array, single tool with fixed arguments, or indirect via a file.
2. Probe which characters survive: separators, quotes, spaces,
   dollar and backtick constructs, newlines, and comment markers.
3. Probe encoding handling: URL encoding, double encoding, Unicode
   forms, and whitespace alternatives the shell or tool accepts.
4. Check whether filtering is blocklist-based (specific strings
   removed) or structural (strict allowlist of characters or values).
5. Test whether filtering happens once or repeatedly, and whether
   it applies to all parameters or only the obvious one.
6. Keep bypass work at proof level: the aim is to show the filter
   does not neutralize the sink, not to build a general evasion kit.

### Phase 5 - Deserialization probing

1. Identify the format precisely: magic bytes, class or type names,
   framework headers, and documented structure for the stack.
2. Send structurally valid but semantically altered blobs: changed
   primitive values first, then changed type or length fields.
3. Observe error classes: a deserialization error proves the blob
   reached the deserializer; a business-logic error suggests it was
   reconstructed and used.
4. Test integrity controls: does the application accept a blob with
   a broken signature, wrong key identifier, or stripped MAC?
5. Where the stack is known to have gadget risk, confirm at the
   lowest level: class-loading or callback behaviour with a benign
   marker, timing signal, or approved callback only.
6. Do not assemble or deliver full exploit chains against the target
   beyond the agreed proof; a controlled local replica is the right
   place to validate chain mechanics if the client requests depth.

### Phase 6 - Confirmation and impact bounding

1. Re-run the minimal proof once to confirm it is reproducible and
   not a transient error or coincidence.
2. Establish the execution context from safe signals only: the
   marker channel used, error text volunteered by the application,
   and the documented architecture. Do not enumerate the system.
3. Determine reachability conditions: authentication, role, feature
   flag, tenant, or user interaction required to trigger the sink.
4. Check whether the same sink pattern appears in sibling endpoints
   or parameters, testing each with the same minimal proof.
5. Decide the finding boundary: one sink, one parameter, one proof;
   related but unproven candidates are listed as leads, not findings.

### Phase 7 - Cleanup and handover

1. Remove any test artifacts the proof created through normal
   application functions where possible (uploaded outputs, jobs,
   generated files), and record anything that cannot be removed.
2. Verify the feature still behaves normally with baseline input.
3. Package evidence promptly; RCE evidence is sensitive and should
   not linger in shared tooling or tickets beyond the report.
4. Flag any credentials or secrets that errors exposed during
   testing so the client can rotate them as a precaution.

## Techniques

### Command injection: separator and syntax families

| Family | Typical form | Shell or context | Signal when it works |
|---|---|---|---|
| Semicolon separator | input; marker-command | Unix shell string | Marker output or delay after normal output |
| Ampersand chaining | input & marker / input && marker | Unix and Windows shells | Conditional vs unconditional execution differs |
| Pipe | input \| marker-command | Unix shell string | Output replaced or extended by second command |
| Newline injection | input%0a marker-command | Shell strings built from multi-line input | Second line executes as its own command |
| Command substitution | $(marker) or backtick form | Unix shell, inside double quotes too | Substituted result appears inside normal output |
| Process substitution style | Constructs feeding command output as a file | Tools reading file arguments | Tool processes generated content |
| Windows separators | &, &&, \|, and newline equivalents | cmd-style invocation | Same signals on Windows targets |
| Argument injection | Value starting with - or -- | Tool invoked without a shell | Tool behaviour changes as if a flag was passed |
| Option file injection | Argument pointing at a config or response file | Tools that load option files | Tool reads attacker-influenced configuration |
| Wildcard expansion | * or ? in a value the shell expands | Shell globbing in working directories | Tool acts on unintended files in that directory |
| Environment influence | Input reaching variables like PATH-style lookups | Rare; indirect execution contexts | Different binary or library is loaded |
| Second-order injection | Stored value later used in a command | Admin tools, cron-like jobs, reports | Delayed execution when the stored value is used |

### Command injection: confirmation channels

| Channel | Method | Strength | Limitations |
|---|---|---|---|
| Direct output | Marker result appears in the response body | Strongest; unambiguous | Only when the feature echoes command output |
| Reflected partial output | Part of the result appears (headers, filenames, counts) | Strong when marker is unique | Requires a marker that survives truncation |
| Error-based | Injected syntax produces a distinctive error | Medium; shows parsing reached the shell | Errors may be generic or suppressed |
| Timing | Short sleep changes response time measurably | Good for blind sinks | Needs a solid baseline; network jitter adds noise |
| File-based | Command writes a marker the app later serves | Strong if retrieval is in scope | Creates an artifact; cleanup required |
| DNS callback | Lookup of a unique tester subdomain | Strong attribution per test | Proves lookup, which implies execution in context |
| HTTP callback | Request to a tester URL with a unique token | Strong; carries metadata | Egress rules may block or proxy the request |
| Behavioural difference | && vs \|\| probes branch on success or failure | Useful when fully blind | Indirect; combine with timing for confidence |

### Command injection: context and bypass considerations

| Context | What constrains the tester | What to probe |
|---|---|---|
| Full shell string | Quotes and escaping chosen by the developer | Quote breakout, substitution inside quotes |
| Argument array, no shell | Metacharacters are inert data | Argument injection, option parsing, tool-specific flags |
| Fixed tool, user file path | Only the path is controlled | Traversal to tool-readable files, option-file paths |
| Sudo or wrapper script | Wrapper parses input before the real tool | Wrapper parsing, wildcard handling, env handling |
| Blocklist filter | Named commands or characters removed | Whether equivalent syntax survives; report filter weakness |
| Allowlist filter | Strict value set expected | Whether any out-of-set value reaches the sink at all |
| Quoting without escaping | Input wrapped in quotes by code | Embedded quote of the same type |
| Escaping without quoting | Shell-escape function applied | Multibyte and newline edge cases for the runtime |
| WAF in front | Requests inspected before the app | Encoding and case handling differences vs the app |

### Deserialization: format identification

| Format family | Typical stacks | Recognition hints | Integrity control often present |
|---|---|---|---|
| Java native serialization | Java enterprise apps | Stream magic bytes; class names visible in blob | Often none; sometimes signed wrapper |
| Java JSON/XML mappers | Java services and APIs | Type identifiers or class fields in JSON/XML | Allowlist of types when configured strictly |
| PHP serialize | PHP applications | String patterns with type letters and lengths (s:, a:, O:) | HMAC in some frameworks; often absent |
| PHP object via other inputs | PHP apps using unserialize on cookies or uploads | Same string patterns in unexpected places | Rarely signed |
| .NET BinaryFormatter style | Legacy .NET applications | Binary stream with type metadata | Deprecated; presence alone is a concern |
| .NET view state | WebForms applications | Base64 blob in a hidden field | MAC keyed by server secret when enabled |
| .NET JSON type handling | .NET APIs with type name handling | $type-style fields in JSON | Dangerous when type handling is permissive |
| Python pickle | Python services, queues, caches | Opcode-based binary format; protocol markers | None by design; must never face untrusted data |
| Python YAML unsafe load | Python apps parsing YAML config or input | YAML documents with python-specific tags | Safe loader avoids object construction |
| Ruby marshal | Ruby applications and cookies | Versioned binary stream format | Signed or encrypted cookies when configured |
| Node serializers | Node services using custom or library serializers | Function or prototype-bearing payloads in JSON | Rare; schema validation is the real control |
| Go gob and similar | Go internal services | Binary stream between services | Network isolation is usually the control |
| Custom binary formats | Embedded and legacy systems | Fixed headers, length-prefixed fields | Checksums detect corruption, not malice |

### Deserialization: attack progression at proof level

| Stage | Tester action | Observation that matters | Stop condition |
|---|---|---|---|
| Format confirmation | Decode and identify a genuine blob | Format and stack established | Do not modify yet |
| Tamper test | Flip a primitive value, fix lengths or checksums | App accepts and uses the altered value | Proves missing integrity |
| Type confusion test | Change a type or class field to another benign type | Different code path or error class | Shows type control exists |
| Error oracle mapping | Send malformed blobs of several kinds | Distinct errors reveal parser stages | Enough to locate the sink |
| Callback gadget probe | Use a known benign callback-style gadget class for the stack, marker only | Class loading or network callback signal | First positive signal ends this stage |
| Timing gadget probe | Use a gadget path with a measurable delay, where documented for the stack | Delay matches gadget behaviour | Do not escalate to code execution payloads |
| Full chain validation | Only on a local replica at client request | Chain mechanics documented offline | Never required for the finding itself |

### Deserialization: gadget chain concepts

| Concept | Meaning | Why testers care |
|---|---|---|
| Gadget | Existing class whose deserialization logic performs useful (to an attacker) operations | Chains are built only from code already on the classpath or assembly list |
| Magic method | Callback invoked automatically during reconstruction (readObject-style, wakeup-style, destructor-style hooks) | These are the entry points that turn data into behaviour |
| Chain | Sequence of gadgets passing attacker-controlled properties from one to the next | The final gadget reaches a sink such as code loading or process execution |
| Property control | Attacker sets fields that gadgets read as instructions | Depth of control decides whether a chain is plausible |
| Classpath dependence | A chain works only if specific libraries are present | Version and dependency inventory decides exploitability |
| Benign chain | Chain ending in a harmless observable (callback, delay, marker exception) | The correct proof vehicle for assessments |
| Framework mitigations | Look-ahead validation, type allowlists, filters on class names | Test whether the mitigation is enabled and complete |
| Signed blobs | MAC or signature checked before deserialization | If verification is strict, tamper tests fail closed and risk drops sharply |
| Encrypted blobs | Ciphertext hides structure from the tester | Padding and error behaviour may still leak; key handling is the control |

### RCE-adjacent sinks worth checking

| Sink family | Example pattern | Relation to this skill |
|---|---|---|
| Template injection | User input compiled as a template | Often one step from code execution in the template engine |
| Expression language | Input evaluated as an expression | Method access can turn evaluation into execution |
| Dynamic eval | eval, Function constructor, code strings executed | Direct code execution; test with marker expressions only |
| File upload to execution | Stored file interpreted by the server | Coordinate with the file upload skill; proof standards are the same |
| XXE to file or SSRF | Parser features abused via documents | Not RCE alone, but frequently a chain component |
| SQL injection to file write | Database writes a file the server executes | Chain finding; each link needs its own proof |
| Path traversal to config overwrite | Written config later loaded as code | Delayed RCE; record the full chain in the path |
| Log poisoning to inclusion | Log file included by a code path | Requires both a write and an include sink to prove |
| Dependency confusion in build | CI installs attacker-influenced packages | Supply-chain RCE; usually a separate engagement type |

### Blind and asynchronous RCE patterns

| Pattern | Where it appears | Confirmation approach |
|---|---|---|
| Fire-and-forget jobs | Queued conversion or export workers | Callback or timing via job completion behaviour |
| Stored trigger | Payload runs when an admin views or processes data | Agree the trigger account and window in the gate |
| Scheduled execution | Cron-like reports using stored parameters | Observe one scheduled cycle; do not accelerate it |
| Webhook workers | Background fetchers and processors | Tester-controlled endpoint as the data source |
| Email pipeline | Generated mail content processed by tools | Marker in delivered test mailbox only |
| Cache-backed blobs | Serialized data read by many nodes | One tamper test may surface on a different service |

## Tooling

| Tool | Role in this skill |
|---|---|
| Browser with developer tools | Triggering features, inspecting opaque cookies and hidden fields, observing timing and errors |
| Burp Suite via Burp MCP | Intercepting requests, mutating parameters and serialized blobs byte-precisely, replaying probes, and capturing evidence |
| Terminal with curl | Repeatable timing measurements, scripted baseline comparisons, and header capture |
| Python interpreter | Decoding Base64, hex, and URL layers; parsing blob structure; computing hashes and length fields |
| Hex viewer / editor | Inspecting magic bytes and editing binary blobs without corrupting surrounding structure |
| Language runtimes (local lab) | Building a local replica to validate deserialization behaviour safely when the client requests chain depth |
| DNS and HTTP callback listener | Tester-controlled out-of-band confirmation infrastructure with per-test unique tokens |
| Timing harness (shell loop or script) | Collecting repeated response times to separate injected delay from jitter |
| Version and dependency references | Checking whether a fingerprinted library version is associated with known deserialization risk |

Tooling notes:

- Keep callback infrastructure dedicated to the engagement, with
  unique subdomains or tokens per test case so signals attribute
  cleanly to one request.
- Decode blobs in layers and save each layer; most tamper failures
  come from a missed encoding or length field, not from the idea.
- Use the local lab for anything iterative or chain-like. The live
  target receives only the final minimal proof.
- Record tool and runtime versions used locally; deserialization
  behaviour differs meaningfully between library versions.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format.

Evidence (collect for each sink):

- The baseline request and response, plus the timing distribution
  for any feature later tested with delay probes.
- The exact probe request: parameter, payload class, and encoding,
  preserved as sent, not paraphrased.
- The observed signal: marker output excerpt, measured timings for
  baseline versus probe, error text, or callback log line with the
  unique token and timestamp.
- For deserialization: the original blob hash, the decoded format
  identification, the precise fields altered, and the application's
  response class for each variant.
- Preconditions demonstrated: account, role, and steps needed to
  reach the sink.
- Cleanup record: artifacts created by proofs and how each was
  removed or handed to the client for removal.

Finding (state clearly):

- The sink type: command injection (shelled or argument), unsafe
  deserialization (format and stack), or a chained combination.
- The proven effect at marker level, stated without extrapolation:
  for example, a separator in the host parameter executed a marker
  command and its output appeared in the response.
- The execution context as evidenced (application process, worker,
  or unknown) without claiming privileges that were not observed.
- Severity reasoning based on reachability, authentication needed,
  and blindness of the channel, not on imagined post-exploitation.

Path (show the chain):

- Entry point -> control gained -> confirmation channel -> result.
- Example shape: diagnostics form -> host parameter concatenated
  into a shell string -> semicolon probe ran a marker command ->
  marker returned in-band -> unauthenticated RCE at proof level.
- Deserialization example shape: session cookie -> Base64 blob is
  native serialized data with no integrity check -> altered type
  field reached a callback gadget -> approved DNS callback fired
  -> deserialization RCE risk proven at marker level.

Reporting rules:

- Distinguish proven execution from strong suspicion. A class name
  in an error is a lead; a marker result is a finding.
- Include negative results for sibling parameters tested with the
  same probes; they bound the finding and guide the fix.
- Handle RCE evidence as sensitive: payloads and callback tokens
  go in the report's restricted section, not in tickets or chat.
- State the proof ceiling that was agreed and confirm in writing
  that testing stayed inside it.

## Defence notes

| Layer | Defensive practice |
|---|---|
| Avoid the shell | Call tools with argument arrays and no shell interpretation wherever possible |
| Allowlist input | Validate parameters against strict formats (hostnames, filenames, enumerations) before any use |
| Parameterize | Keep user data out of command strings entirely; pass values as separate arguments |
| Least privilege | Run the application and its workers under accounts with only the access the feature needs |
| Tool restriction | Constrain which binaries are reachable (PATH control, containers, sandboxes) for high-risk features |
| No unsafe deserialization | Never deserialize untrusted data with native object formats; prefer plain data formats with schemas |
| Integrity first | If serialized state must cross a trust boundary, sign it and verify before any parsing |
| Type allowlists | Where object mapping is unavoidable, allowlist types and reject everything else by default |
| Dependency hygiene | Remove unused libraries that supply gadget surface; patch deserialization CVEs promptly |
| Egress control | Restrict outbound traffic from app servers so blind exploitation and callbacks are harder |
| Detection | Log and alert on deserialization errors, unexpected child processes, and shell metacharacters in inputs |
| Error handling | Return generic errors; stack traces and command text belong in protected logs only |

Additional notes for defenders:

- Replacing a blocklist with a parser is the durable fix for command
  injection: validate the value as the data type it claims to be.
- Deserialization mitigations must run before object construction;
  filtering after reconstruction does not remove the risk.
- Treat every cookie, token, and message that carries serialized
  objects as part of the attack surface in design reviews.
- Add regression tests that replay the reported proof payloads;
  they should fail closed after the fix.
- Review workers and schedulers with the same rigour as web
  endpoints; blind sinks in jobs are still RCE.

## Common mistakes

| Mistake | Why it weakens the test | Better approach |
|---|---|---|
| Starting with heavy payloads | Risks damage and teaches nothing about the sink | Begin with inert probes and marker proofs |
| Claiming RCE from an error message | Errors show parsing, not execution | Confirm with output, timing, or callback |
| Ignoring the baseline | Timing claims become unprovable | Measure normal timing first, repeatedly |
| Testing only visible features | Workers and stored triggers hide blind sinks | Map asynchronous and second-order flows |
| Treating no-shell contexts as safe | Argument injection still controls tools | Probe option and file-argument behaviour |
| Modifying blobs without decoding layers | Corrupt blobs test nothing | Decode fully, alter one field, re-encode exactly |
| Assuming a signature exists | Many blobs are merely encoded, not signed | Run the tamper test and observe acceptance |
| Building full chains on the live target | Exceeds proof ceiling and stability limits | Validate chains on a local replica if needed |
| Repeating execution to explore | Crosses into post-exploitation | One proof per sink, then report |
| Reading system data to prove privilege | Violates scope and creates exposure | State context only from volunteered signals |
| Forgetting sibling endpoints | The same sink pattern usually repeats | Test siblings with the same minimal proof |
| Leaving callback tokens ambiguous | Signals cannot be attributed | Unique token per test case, logged with time |

## Self-check

- [ ] Target, scope, permission, proof ceiling, and callback setup
      recorded before the first probe was sent.
- [ ] Execution and deserialization sinks were mapped across
      visible, asynchronous, and stored flows.
- [ ] Baselines (response and timing) were captured for every
      feature tested with active probes.
- [ ] Command injection probes varied one parameter and one syntax
      family at a time, with negatives recorded.
- [ ] Blind sinks were confirmed by timing against baseline or by
      a unique-token callback on approved infrastructure.
- [ ] Argument injection was tested for no-shell contexts, not
      only shell metacharacter cases.
- [ ] Serialized blobs were fully decoded and identified before
      any tampering, and integrity controls were tested explicitly.
- [ ] Deserialization proof stopped at benign callback, timing, or
      marker behaviour; no full chain was run on the live target.
- [ ] Every proof used the agreed harmless marker; no destructive
      command, persistence, or data access occurred.
- [ ] Execution context claims match only what evidence shows.
- [ ] Test artifacts were cleaned up or listed for the client.
- [ ] Findings are written as Evidence -> Finding -> Path, with
      proven execution separated from unproven leads.
- [ ] Defence notes give the structural fix for each sink, not
      only a filter suggestion.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
