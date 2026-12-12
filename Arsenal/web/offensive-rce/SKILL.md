---
name: offensive-rce
description: Tests web applications for remote code execution through command injection and unsafe deserialization in authorized assessments; use when user input reaches shells, interpreters, or object reconstruction.
---

# Remote Code Execution
Authorized methodology for finding, proving, and reporting remote code execution via command injection and deserialization chains.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> [!CAUTION]
> **Authorization gate.** Record the gate below before sending any injection attempt. RCE testing without a recorded gate is out of bounds for this skill.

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

```mermaid
flowchart LR
    A["1 · Reconnaissance for execution sinks"] --> B["2 · Baseline behaviour"] --> C["3 · Command injection probing"] --> D["4 · Filter and context analysis"] --> E["5 · Deserialization probing"] --> F["6 · Confirmation and impact bounding"] --> G["7 · Cleanup and handover"]
```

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

## Deep dive: command injection mechanics

### How the shell actually parses the injected string

Command injection is a parsing problem before it is a payload
problem. The developer builds one string; the shell tokenizes it
according to its own grammar; any token in the input that the
grammar treats as syntax instead of data changes what runs. The
practical consequence: the same probe behaves differently in
`sh`, `bash`, `cmd.exe`, and PowerShell, and a probe that is inert
in one context is live in another. Characterize the shell first
(from error text, stack traces, platform fingerprinting, and
documented stack behaviour) and only then choose probes.

| Metacharacter or construct | POSIX sh / bash | cmd.exe | PowerShell | Notes for the tester |
|---|---|---|---|---|
| `;` | Separates commands unconditionally | Not a separator | Separates statements | A `;` probe that does nothing suggests cmd.exe or no shell |
| `&` | Backgrounds the previous command | Separates commands unconditionally | Call operator / job start in newer versions | Behaviour differs enough to fingerprint the shell |
| `&&` | Runs next command only if previous succeeded | Same conditional semantics | Supported in PowerShell 7+ | Pair with `\|\|` to build a behavioural oracle |
| `\|\|` | Runs next command only if previous failed | Same conditional semantics | Supported in PowerShell 7+ | Branching on exit status without any output |
| `\|` | Pipes stdout into the next command | Pipes stdout into the next command | Pipes objects, not text | Pipe replaces or extends visible output |
| `$( )` | Command substitution, works inside double quotes | Not supported | Subexpression, also works in expandable strings | Substitution fires even when quoting "looks safe" |
| Backticks | Legacy command substitution | Not supported | Not a substitution operator | Still honoured by sh and bash everywhere |
| `${VAR}` / `$VAR` | Variable expansion | `%VAR%` is the cmd form | `$VAR` expansion | Expansion happens before execution; useful as a probe signal |
| `>` and `>>` | Redirect stdout to a file | Same | Same, with encoding differences | File-write proof needs cleanup; prefer output or callback |
| `<` | Redirect stdin from a file | Same | Limited | Rarely the first probe; relevant to tool input control |
| Newline (`%0a`) | Command separator | Separator in batch contexts | Statement separator | Multi-line fields and headers are classic carriers |
| `#` | Comment to end of line in sh/bash | Not a comment character | Comment character | Commenting out a trailing fixed suffix is a standard move |
| `*` and `?` | Glob expansion by the shell | Expanded by the program, not the shell | Wildcard in some contexts | Globbing can turn a data value into many file arguments |
| Quotes `'` and `"` | Single quotes block expansion; double quotes allow `$`, backtick, `$( )` | One quoting model, no expansion split | Both exist; double quotes expand | Knowing the wrapping quote type decides the breakout |
| `\` | Escape character in POSIX shells | Path separator, not an escape | Escape is the backtick character | Escape handling differences are a frequent filter gap |

Key parsing facts to keep in mind while probing:

- In POSIX shells, expansion order is fixed: brace expansion,
  tilde expansion, parameter/variable/arithmetic/command
  substitution, word splitting, then globbing. A value that
  survives quoting can still be split or globbed later if it is
  re-evaluated by a second shell invocation.
- Double quotes do not neutralize input. Inside double quotes,
  `$( )`, backticks, and `$VAR` still execute or expand. Only
  single quotes fully suppress expansion in POSIX shells, and
  only until the closing quote.
- A command string passed through more than one interpreter
  (for example `sh -c` wrapping a string that itself contains
  another `sh -c`, or a sudo wrapper script) is parsed once per
  layer. Each layer is a separate chance for syntax to activate.
- Windows `cmd.exe` performs `%VAR%` expansion before parsing,
  including inside quoted strings, and its argument quoting rules
  differ from POSIX; probes designed for Unix shells often fail
  silently on Windows targets and vice versa.
- When the application uses an argument array API (no shell), none
  of the rows above apply. Every metacharacter is literal data.
  That context is tested with argument injection instead, below.

### Separator selection by observed behaviour

| Observation during probing | Likely context | Next probe family |
|---|---|---|
| `;` and newline both execute the marker | POSIX shell string | Substitution and quoting tests |
| Only `&&` / `\|\|` change behaviour | Shell present, output consumed or command chained | Behavioural oracle plus timing |
| `&` works but `;` does not | cmd.exe or a Windows invocation | Windows separators and `%VAR%` expansion |
| Nothing executes, but values starting with `-` change tool behaviour | Argument array, no shell | Argument injection against the specific tool |
| Marker executes only after a delay or an admin action | Stored / second-order sink | Agree the trigger, then one callback proof |
| Probes execute locally in a replica but not on target | Filter, WAF, or different shell on target | Filter characterization (later section) |

### Argument injection in depth

Argument injection needs no shell. The application invokes a
fixed program with an argument array, and attacker input becomes
one element of that array. If the element begins with `-` or
`--`, many tools parse it as an option rather than an operand,
and some options make the tool read files, write files, load
configuration, or run helper programs. The sink is real whenever
the developer assumed "no shell" meant "no execution control".

| Tool class | Option behaviour that matters | Why it can end at execution or file control |
|---|---|---|
| Archive tools (tar-style) | Checkpoint/action options can run a command at intervals | A crafted archive operation argument turns extraction into execution |
| Network fetchers (curl/wget-style) | Output-file and config-file options; config files can carry further options | Attacker steers where content is written or which config is loaded |
| Media processors (ffmpeg/ImageMagick-style) | Input/output specifiers, filter graphs, delegate programs | Filters and delegates can read local files or invoke helpers |
| Version control clients | Transport and pager/ext-diff style options | Some transports and helpers execute configured commands |
| Mail and document tools | Attachment, template, and include options | Included files may be interpreted rather than displayed |
| Interpreters invoked as tools | `-e`-style inline code options, startup file options | An option element can become code in the interpreter |

Defensive-shape facts the tester uses to judge plausibility:

- Tools that follow the POSIX convention of treating `--` as
  "end of options" are safe against this only if the developer
  actually inserts `--` before user data. Its absence is the bug.
- GNU-style long options often accept `--option=value` in a single
  array element, so a single controlled parameter can carry both
  the flag and its value.
- Some tools read response/config files whose path is an option;
  chaining an option-file path to a second controlled location
  (an upload, a stored field) is the usual escalation.
- Option injection is version- and build-dependent. Record the
  tool and version evidence (error banners, help text in traces)
  before claiming the route, and validate mechanics in a local
  lab with the same major version where feasible.

Testing order for a suspected argument-injection sink:

1. Confirm the no-shell context: metacharacter probes are inert
   and produce no errors, while normal values work.
2. Send a value that is a harmless known flag for the suspected
   tool (a version or help style flag is ideal where it cannot
   damage state) and watch for behaviour change.
3. Send an unknown flag. A tool error mentioning the option
   confirms option parsing of input, which is the core of the
   finding even before any dangerous option is used.
4. Stop at the least invasive option that proves control. File
   write or command options are demonstrated in the lab replica,
   not against the target, unless the gate explicitly allows a
   marker-level use.

### Blind command injection: confirmation channels in depth

Most real command injection is blind: the command runs, but its
stdout is discarded, redirected to a log, or consumed by a worker
whose result the tester never sees. Confirmation then rests on
side channels. Each channel below is a standard, documented
technique (OWASP Testing Guide, PortSwigger Web Security
Academy); the discipline is in combining them correctly.

| Channel | Mechanism | What it proves | Main failure mode |
|---|---|---|---|
| Conditional timing | `&&` branch runs a short sleep; `\|\|` branch does not (or vice versa) | Input controls execution and exit-status branching | Baseline jitter; needs repeated paired samples |
| Unconditional timing | Separator plus sleep regardless of prior success | A shell parsed the separator | A slow feature can mimic the signal once; repeat it |
| Arithmetic in error behaviour | Injected expression changes an error the app does surface | Evaluation reached the shell or interpreter | Generic error pages hide the difference |
| DNS callback | Command performs a lookup of a unique tester subdomain | Execution plus outbound DNS from the server context | Corporate resolvers may answer without the server executing (rare; correlate token and timing) |
| HTTP callback | Command fetches a unique tester URL | Execution plus outbound HTTP; headers may reveal context | Egress proxying can rewrite or block; record what arrived |
| Redirect-based oracle | In-band feature redirects or errors differently based on a command's exit status | Branching control without output | Requires a feature whose visible behaviour depends on success |
| File drop in web root | Command writes a marker file the web server then serves | Execution plus write location | Creates an artifact; only with explicit gate approval, and clean up |
| Email or message side effect | Command triggers a message to a tester-controlled mailbox | Execution in mail-pipeline sinks | Slow and noisy; agree the mailbox in the gate |

Timing methodology that holds up in a report:

- Collect at least five baseline samples and five probe samples;
  report median and spread, not a single pair of numbers.
- Use a delay long enough to clear jitter (commonly a few
  seconds in labs) but short enough to stay inside the agreed
  window and any request timeouts.
- Pair every sleeping probe with a control probe that is
  identical except for the branch condition, so the only
  variable is whether the sleep executed.
- Watch for server-side timeouts that truncate the delay: a
  response that always returns at the proxy timeout tells a
  different story than one that returns at baseline plus delay.
- If the sink is asynchronous, measure the job's completion
  signal (status endpoint, delivered artifact) rather than the
  submitting request.

Out-of-band methodology:

- One unique token per test case, generated per request, never
  reused across parameters or endpoints.
- Log the token, the exact request sent, and the callback
  timestamp; attribute only callbacks whose token matches.
- A callback proves execution in the environment that made the
  request. Note honestly when the callback source (a resolver, a
  proxy, a worker fleet) leaves the exact host ambiguous.
- No callback is not proof of safety: egress is frequently
  blocked. Fall back to timing before concluding a negative.

## Deep dive: code injection by language runtime

Code injection differs from command injection in one respect:
input is evaluated by the language interpreter itself, so there
is no shell grammar to break out of — the input simply becomes
part of the program. The sinks differ per runtime, but the
testing shape is constant: identify the evaluation context, prove
evaluation with an arithmetic or string marker whose result is
unmistakable, and stop.

### Cross-runtime sink inventory

| Runtime | Eval-class sinks (documented APIs) | Typical carriers of tainted input | Marker proof style |
|---|---|---|---|
| PHP | `eval`, `assert` (string form in old versions), `preg_replace` with the removed `/e` modifier, `create_function` (removed in PHP 8), dynamic `include`/`require` of controlled paths, variable functions and variable variables | Template fragments, serialized config, rule engines, "advanced filter" features, plugin hooks | Arithmetic expression whose result appears in output; string concatenation marker |
| Python | `eval`, `exec`, `compile` plus exec, `__import__` chains, `input` in Python 2 (evaluated), unsafe `pickle.loads`, `yaml.load` with the unsafe loader | Expression fields in admin tools, report formulas, workflow rules, data pipelines | Arithmetic marker; attribute-access marker in a lab replica only |
| Ruby | `eval`, `instance_eval`, `class_eval`, `send` with controlled method names, ERB templates compiled from input, `Marshal.load` | DSL-style configuration, template features, serialized cookies | Arithmetic marker rendered in output |
| Node.js | `eval`, `Function` constructor, `vm` module used as if it were a sandbox, `child_process.exec` with string commands (that is command injection), template engines with code execution by design | JSON-driven rule features, server-side rendering inputs, plugin systems | Arithmetic marker; constructor-access chains validated only in a lab |
| Java | Expression languages (EL, OGNL-style, SpEL-style) evaluated with input, scripting engines (`ScriptEngine.eval`), dynamic class loading | Framework binding errors, template and rule features, admin consoles | Expression arithmetic marker; method-access proof in a lab replica |
| .NET | C# scripting/eval libraries, Razor templates compiled from input, expression trees built from strings | Report builders, templating features, workflow designers | Arithmetic marker in rendered output |

Runtime-specific facts that decide exploitability:

- PHP: `include` of a controlled path is code execution when the
  path resolves to attacker-influenced content (an uploaded file,
  a log file, a session file). This is the classic local file
  inclusion to RCE chain and is proven by the include step, not
  by exploring the included content. The `/e` modifier and
  `create_function` are historical; their presence fingerprints
  an old codebase, which changes the rest of the assessment.
- Python: `eval` on a string is full interpreter access in
  practice; the language offers dunder attribute traversal from
  almost any object, so "the eval only does math" claims should
  be tested with a benign attribute-free arithmetic marker first
  and treated as code execution once evaluation itself is proven.
  The finding is the eval sink; chain depth is a lab exercise.
- Ruby: `instance_eval` on a string is equivalent to eval.
  `send` with an attacker-controlled method name is not code
  execution by itself, but it converts data into arbitrary method
  dispatch on the receiver, which testers record as a strong lead
  and validate carefully at marker level.
- Node.js: the `vm` module is explicitly documented by the Node
  project as not a security mechanism. A feature that "sandboxes"
  user code with `vm` alone should be treated as an eval sink for
  assessment purposes; prove evaluation with an arithmetic
  marker, and leave escape-chain construction to the lab.
- All runtimes: a sink reachable only with administrator rights
  is still a finding when lower-privileged users can influence
  the stored value the admin later triggers (second-order code
  injection), or when the feature is exposed by an API token with
  narrower intended rights.

### Recognizing eval sinks during review and probing

| Signal | What it suggests | Next step |
|---|---|---|
| Error text naming the runtime's parser or compiler | Input reached an evaluator | Arithmetic marker probe |
| A feature advertising "expressions", "formulas", or "custom logic" | Deliberate evaluation feature | Read its documented grammar; test boundary between grammar and host language |
| Response time grows with expression complexity | Evaluation is happening server-side | Timing-supported marker confirmation |
| Input reflected after transformation (case change, reordering) | A template or expression engine processed it | Engine fingerprinting (next section) |
| Stack trace frames naming eval/compile/template classes | Sink located in code | Record frame names as evidence; probe at marker level |

## Deep dive: server-side template injection as an RCE chain

Template injection (SSTI) is a chain, not a single bug class:
input is compiled as template source, the template language can
usually evaluate expressions, and in most engines expression
evaluation can reach host-language objects. Each link is proven
separately and at marker level.

### The chain, link by link

| Link | Question the tester answers | Marker-level method |
|---|---|---|
| 1. Reflection into a template | Is input rendered by a template engine at all? | Engine-agnostic arithmetic probe in each candidate syntax; observe which, if any, evaluates |
| 2. Engine identification | Which engine and version? | Documented syntax differences (delimiter style, filter syntax, error text) distinguish engines |
| 3. Expression evaluation | Does the template evaluate expressions, or only substitute variables? | Arithmetic with an unmistakable result (two multi-digit operands) |
| 4. Object reachability | Can expressions reach host objects beyond the intended context? | In a lab replica of the same engine/version; on target, stop at documented engine behaviour plus evaluation proof |
| 5. Execution sink | Does the engine expose a documented path from objects to code or command execution? | Lab validation; the target finding is stated as template injection with an RCE path per engine documentation |

### Engine behaviour reference

| Engine family | Stack | Expression power by design | Sandbox reality |
|---|---|---|---|
| Jinja2-style | Python | Full attribute access on passed objects; filters and globals extend reach | No built-in sandbox suitable for hostile templates in the general case; the sandboxed environment class exists but is frequently not the one used |
| Twig-style | PHP | Attribute access with getter resolution; functions and filters extensible | A sandbox extension exists but must be explicitly enabled and configured with allowlists |
| ERB | Ruby | Template is Ruby code by design | Any user-controlled ERB is direct code execution; no sandbox concept applies |
| Freemarker-style | Java | Exposes objects placed in the model; built-ins are powerful | Exposure level depends on the configured API exposure setting; defaults have historically been permissive |
| Velocity-style | Java | References resolve methods on model objects | Class and field access controls depend on configuration |
| Handlebars-style | Node / multi | Logic-less by design; helpers are the extension point | Prototype-related issues arise in specific versions and helper patterns rather than by design |
| Smarty-style | PHP | Tags can reach PHP functions in permissive configurations | Security policy mode exists; often not enabled |
| Pebble/Thymeleaf-style expression contexts | Java | Attribute and utility-object access in expressions | Dialect and expression restrictions decide the real surface |

Testing discipline for SSTI:

- Distinguish template injection from simple reflection: an
  arithmetic probe that returns the product proves evaluation;
  the same text returned verbatim proves nothing.
- Use engine-identification probes that are documented syntax
  differences, not payloads copied from cheat sheets without
  understanding; misidentifying the engine wastes the window and
  muddies the report.
- Polyglot probes (one string carrying several engines' syntax)
  are useful for detection but weak for attribution; follow any
  polyglot positive with an engine-specific confirmation.
- Error-based fingerprinting is legitimate evidence: template
  engines leak their name and version in syntax errors, and those
  errors belong in the evidence pack.
- The report states the chain honestly: "input compiles as a
  template in engine X; expressions evaluate; per engine
  documentation and a lab replica of version Y, expressions can
  reach Z" — with the target-side proof kept at evaluation level
  unless the gate authorizes more.

## Deep dive: deserialization routes to RCE, as chains

The earlier sections cover format identification and proof-level
probing. This section treats deserialization RCE the way it
actually occurs: as a chain with four necessary links. A finding
is strong when each link is evidenced; a missing link is stated
plainly rather than assumed.

### The four-link chain model

| Link | Requirement | How the tester evidences it |
|---|---|---|
| Reachability | Attacker-controlled bytes reach a deserializer that reconstructs objects | Tamper test: a structurally valid alteration is accepted and changes behaviour |
| Integrity gap | No signature/MAC verification before reconstruction, or verification is bypassable by design (stripped MAC accepted, key identifier confusion) | Broken-signature blob is still processed past the integrity stage |
| Gadget availability | Classes on the load path have reconstruction-time behaviour (magic methods, callbacks, finalizers) that can be chained toward a sink | Dependency inventory from errors, manifests, or documented stack composition; chain mechanics validated on a local replica |
| Sink reachability | The chain's final gadget reaches code loading, process execution, file write of executable content, or an equivalent | Lab replica result, cited in the report as lab evidence, plus target-side proof at the benign-callback link |

### Per-stack chain notes

| Stack and format | Reconstruction-time behaviour that matters | Integrity control to test | Honest proof ceiling on target |
|---|---|---|---|
| Java native serialization | `readObject` and related callbacks run during reconstruction; filter mechanisms (JEP 290 style) may restrict classes | Presence and strictness of a deserialization filter; signed wrappers | Benign callback gadget signal or filter behaviour; full chains in lab only |
| Java JSON/XML data binding | Type identifiers in the payload select classes to instantiate; setter and constructor logic runs | Default typing settings and allowlist configuration | Type-confusion test showing an unintended benign type is instantiated |
| PHP `unserialize` | `__wakeup`, `__unserialize`, `__destruct`, and `__toString` hooks fire automatically | HMAC options in framework session/cookie handling | Altered object accepted; a documented benign hook effect (error, delay, callback) |
| Python pickle | The format is a small instruction set; reconstruction can invoke callables by design (documented in the Python docs as unsafe for untrusted data) | None exists in the format; the control is architectural (never unpickle untrusted data) | Presence of an unpickler facing attacker bytes is itself the finding; prove reachability with a structurally valid benign pickle |
| Ruby marshal | Object reconstruction restores instances and can trigger hooks on load | Signed/encrypted cookie configuration | Tamper acceptance test on the carrying cookie or field |
| .NET legacy binary formats | Type-driven reconstruction with historical gadget research behind it | Format deprecation status; presence alone signals risk | Format identification plus reachability; chain work stays in the lab |
| Node custom serializers | Reviver functions and prototype-merging behaviour in object revival | Schema validation before revival | Prototype or type behaviour demonstrated with a benign property marker |

Chain-reporting rules:

- Name the links separately in the Path section: reachability
  evidence, integrity evidence, gadget evidence (lab), and the
  target-side proof signal.
- Never present a public gadget chain's existence as proof it
  works on the target; classpath and version decide that, and
  only the lab replica (matching versions) supports the claim.
- If the integrity link fails (signature strictly verified),
  report the surface as hardened and close the lead; do not hunt
  for key material under an RCE-testing scope.

## Deep dive: upload-to-RCE and SSRF-to-RCE chains

### File upload to code execution

An upload becomes RCE when three conditions coincide: the file
is stored, the stored location is reachable, and something
interprets the content as code or configuration. Test each
condition separately; the chain is only as strong as its weakest
evidenced link.

| Link | Variants the tester checks | Evidence |
|---|---|---|
| Storage control | Attacker influences filename, extension, or storage path | Upload responses, download URLs, path behaviour with benign test files |
| Interpreter mapping | Web server or app maps the stored extension/type to a handler (script handler, template engine, include path) | A benign file with a marker expression in the candidate format is processed, not merely downloaded |
| Content control | Stored bytes survive intact (no re-encoding, transcoding, or renaming that breaks the format) | Hash or content comparison of the retrieved benign file |
| Trigger | Direct request, scheduled job, include by another feature, or processing pipeline | The processing event observed with the marker file |

Upload-chain specifics worth explicit tests:

| Vector | Mechanism | Marker-level test |
|---|---|---|
| Double extension / parsing discrepancy | Server and application disagree on which extension decides the handler | Benign file using the discrepancy pattern; check whether it is processed or served as data |
| Configuration upload | A per-directory server configuration file is accepted in an uploadable directory | Only where the stack is documented to honour such files; test with a harmless configuration marker, never an execution directive beyond proof need |
| Archive extraction | Zip/tar entries carry traversal paths or links that land files in interpreted locations | Benign archive with a traversal-named marker text file; observe landing path |
| Image/media processing | A processor (ImageMagick-class) parses attacker content and its delegate/filter system reaches files or commands | Use the processor's documented test-image behaviour; proof is a processing error or read marker, arranged in the lab first |
| Content-Type trust | The app decides handling from the declared type rather than the bytes | Upload a benign file whose declared type and actual content differ; record which one governed |
| Stored file later included | A separate include/import feature pulls the uploaded path | Coordinate with the LFI surface: prove inclusion with a marker string, not code |

### SSRF to RCE

SSRF alone reaches internal HTTP services; it becomes an RCE
chain when an internal service reachable from the application
accepts requests that change state or execute work. The classic
documented shapes:

| Chain shape | Why it can end at execution | Tester's proof standard |
|---|---|---|
| SSRF to cloud metadata, then credential use | Instance metadata can hand out temporary credentials for the host's role | Out of scope for pure RCE testing unless the gate explicitly includes it; record the metadata reachability as an SSRF finding and stop |
| SSRF to an internal admin API | Internal APIs often trust network position and expose job, deploy, or script functions | Reachability plus one harmless read-only internal response; state-changing calls need explicit gate coverage |
| SSRF to a data store with a scripting or command surface | Some stores historically accepted commands over protocols reachable via request forgery variants | Lab demonstration of protocol behaviour; target proof limited to reachability |
| SSRF to container/orchestrator APIs on the local network | Such APIs can start workloads by design | Reachability evidence only under an RCE scope; workload creation is post-exploitation unless separately authorized |
| SSRF in a fetcher that also processes content (converters, preview generators) | The fetched content is fed to parsers and converters — the upload chain entered from the network side | Marker content served from the tester endpoint; observe processing signals |
| Webhook/callback URL features abused as the SSRF entry | Same mechanics, entered through a settings field rather than a fetch parameter | Same standards; note the persistence of the stored URL as part of the finding |

For both chain families, the report's Path section must show
every link with its own evidence. A chain asserted from a single
observation ("upload works, therefore RCE") is a lead, not a
finding.

## Per-class filter and WAF behaviour

Filters fail in class-specific ways. Characterizing which class
a filter belongs to is more valuable than any single bypass,
because the class predicts the whole family of weaknesses and
tells the defender what structural fix is needed.

### Command injection filters

| Filter class | Typical implementation | Characteristic weakness | How the tester characterizes it |
|---|---|---|---|
| Character blocklist | Removes or rejects `;`, `&`, `\|`, spaces | Equivalent syntax survives: newline separators, substitution forms, whitespace alternatives the shell accepts (tabs, IFS-style expansion in POSIX shells) | Probe each separator and whitespace variant singly; record accept/reject per character |
| Command-name blocklist | Rejects known tool names in input | Shell builtins, alternate paths, and indirection remain; the list can never be complete | Probe a builtin-based marker (echo-class) versus an external-command marker |
| Single-pass stripping | Removes the blocked string once | Doubling the string re-forms it after one pass (a documented, generic weakness of strip-once logic) | Send the doubled form of a harmless blocked token and observe acceptance |
| Escaping without quoting | A shell-escape helper applied to a value placed unquoted | Multibyte encodings, newlines, and leading-dash values escape the helper's model | Probe newline and leading-dash cases at marker level |
| Quoting without escaping | Value wrapped in quotes, embedded quotes untouched | Same-type quote in input breaks out | Single quote probe in a double-quoted context and vice versa |
| Regex validation | Pattern approximates a hostname or filename | Anchoring mistakes (missing end anchor, multiline flags) let suffixes through | Test a valid prefix plus separator suffix at marker level |

### Deserialization and code-injection filters

| Filter class | Typical implementation | Characteristic weakness |
|---|---|---|
| Class-name blocklist before deserialization | Reject blobs naming known dangerous classes | Gadgets in allowed classes, renamed or nested type references, and blocklist lag behind library updates |
| Look-ahead validation done incorrectly | A validating reader reconstructs objects while "checking" them | The check itself triggers the behaviour it was meant to prevent |
| Signature checked after parsing | MAC verified on the reconstructed object | Verification order defeats the control; tamper tests reveal it immediately |
| Eval-input sanitizers | Strip keywords such as function names from expression input | The host language's alternate spellings, attribute access, and encoding layers re-express the same call |
| Template sandbox allowlists | Engine sandbox permits listed attributes only | List drift: newly added application objects silently extend the reachable surface |

### WAF behaviour notes

- A WAF and the application parse differently by design: encoding
  layers (URL, double URL, Unicode normalization), content-type
  handling, and multipart parsing are the classic seams. Test
  seam behaviour with inert probes first; a seam that passes an
  inert metacharacter string unchanged is the evidence.
- Distinguish WAF rejection (block page, distinct status) from
  application rejection (normal error path). Conflating them
  produces wrong conclusions about which layer filtered what.
- Rate-based WAF reactions can look like filtering: if probes
  start failing uniformly after a burst, pause and re-baseline
  before recording negatives.
- The deliverable is the characterization, not an evasion kit:
  report which layer filters what, where the seam is, and the
  structural fix (parser-side validation, argument arrays,
  integrity-before-parse).

## Harmless-marker proof discipline in labs

Proof discipline is what separates an assessment from an
incident. The rules below apply in client labs and production
windows alike.

| Principle | In practice |
|---|---|
| Marker, not payload | The executed command or expression computes or emits a fixed, unique, meaningless string or number chosen by the tester |
| Unmistakable result | Choose operands and strings that cannot occur naturally (two large primes multiplied; a random token), so a positive is unambiguous |
| Reversibility | The proof changes nothing durable: no files left, no state altered, no accounts touched; any artifact created is listed and removed |
| One proof per sink | A single confirmed execution establishes the finding; repetition is for reproducibility once, not exploration |
| No data contact | The marker command never reads files, environment, or system information, even "just to check" privileges |
| Time-boxed delay | Timing proofs use the shortest delay that clears jitter and never approach service-affecting durations |
| Callback hygiene | Tokens are unique per test, infrastructure is tester-owned, and listeners are shut down or rotated after the window |
| Lab-first for chains | Anything beyond a single-step marker (gadget chains, option-file chains, template escapes) is built and validated in a local replica before any target contact |
| Stop conditions agreed | The gate names what ends testing immediately: instability, unexpected environment, or data exposure volunteered by errors |
| Evidence over spectacle | A screenshot of a marker in a response outranks any dramatic payload; reports describe the marker, not a weaponized version |

Marker selection reference:

| Channel | Good marker | Poor marker |
|---|---|---|
| In-band output | Product of two five-digit numbers, computed by the target | A common word or `1` — indistinguishable from normal content |
| Timing | Delay paired with a non-delayed control probe | A single long sleep with no baseline |
| DNS/HTTP callback | Random per-test subdomain token logged with timestamps | A shared domain reused across tests and clients |
| File-based | A text file with a unique token string, removed after capture | Any executable or configuration content |
| Error-based | A deliberately distinctive arithmetic error from the evaluator | A generic syntax error that normal input also produces |

## Worked walkthroughs

Each walkthrough is a lab-shaped example of the full method:
baseline, probe sequence, decision points, proof, and reporting.
Payloads shown are marker-level, matching the proof ceiling used
throughout this skill.

### Walkthrough 1: in-band command injection in a diagnostics feature

Scenario: an authorized lab application offers a network
diagnostics page that pings a host supplied by the user.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Record the gate: target, window, marker-only proof, no callback needed | Gate complete | Proceed |
| 2 | Baseline: submit a normal hostname three times | Normal ping output in the response; consistent timing | Feature echoes command output — in-band channel available |
| 3 | Probe: append a semicolon separator plus a marker command that echoes a unique string | Marker string appears after the ping output | Shell string context confirmed |
| 4 | Control: submit the same marker command text without the separator | Marker does not appear; input treated as a hostname | The separator, not the text, caused execution |
| 5 | Reproduce once; test the sibling DNS-lookup feature with the same probe | Sibling is not vulnerable (input validated as a hostname) | Finding bounded to one parameter |
| 6 | Report | Evidence: baseline and probe responses; Finding: command injection, in-band, unauthenticated; Path: form -> host parameter -> shell string -> marker in output | Stop; no further commands run |

Lessons: the control probe (step 4) is what turns a suspicious
response into a finding, and the sibling negative (step 5) is
what makes the report actionable.

### Walkthrough 2: blind command injection confirmed by timing, then callback

Scenario: a file-conversion feature accepts a filename and runs
a converter in a worker. No command output is ever returned.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Baseline: five conversions of a normal file | Completion times cluster tightly (median recorded) | Timing channel viable |
| 2 | Probe A: filename with a separator and a short sleep marker | Completion time rises by roughly the sleep duration | Possible execution; needs a control |
| 3 | Probe B: paired conditional probes — sleep on the success branch only, then on the failure branch only | Only one branch delays | Exit-status branching confirmed: input controls execution, not just parsing |
| 4 | Callback: separator plus a lookup of a unique tester subdomain, if the gate allows OOB | Listener logs the token with a matching timestamp | Independent second channel confirms |
| 5 | Report with medians and spreads, not single samples | Finding: blind command injection in the conversion worker | Stop |

Lessons: paired conditional probes separate "the shell parsed
something" from "the input controls execution", and two
independent channels make a blind finding report-grade.

### Walkthrough 3: argument injection without a shell

Scenario: an image-resize feature passes a user-supplied filename
to a fixed tool via an argument array. All metacharacter probes
are inert.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Baseline and metacharacter probes | Normal resizing; separators treated as literal filename characters | No shell; pivot to argument injection |
| 2 | Probe: filename value that is an unknown long option for the suspected tool class | Error response names the tool and complains about the unrecognized option | Option parsing of input confirmed — the core of the finding |
| 3 | Lab replica with the same tool major version: demonstrate a documented option class (config-file or output steering) at marker level | Option control steers the tool as documented | Chain mechanics evidenced offline |
| 4 | Report | Finding: argument injection; target proof = option parsing, lab proof = documented option impact; fix = `--` separator plus allowlist filenames | Stop |

Lessons: the unknown-option error is not a failed test — it is
the proof that user data is being parsed as options.

### Walkthrough 4: PHP object injection to a marker callback

Scenario: a lab PHP application stores a serialized object in a
cookie with no integrity protection.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Decode the cookie; identify the PHP serialized format and the class name | Format and class established from a genuine blob | Proceed to tamper tests |
| 2 | Tamper: change a primitive property value, fixing the length fields | Application behaviour reflects the altered value | No integrity control; object reconstruction accepts attacker data |
| 3 | Review the application's documented classes (from errors and the lab copy) for magic methods with observable effects | A destructor/wakeup-class hook with a benign observable effect is identified in the lab copy | Marker route chosen |
| 4 | Target proof: altered object triggering only the benign hook effect (an approved callback or a distinctive error) | Signal observed once | Finding proven at marker level |
| 5 | Report | Path: cookie -> unserialize without MAC -> property control -> documented hook effect; full chain mechanics, if requested, belong to the lab appendix | Stop |

Lessons: length fields and re-encoding decide most tamper-test
outcomes; a failed tamper usually means a decoding mistake, not
a control.

### Walkthrough 5: template injection proven to evaluation level

Scenario: a notification-preview feature renders a user-edited
template with a name field substituted in.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Baseline: plain text template renders verbatim | Substitution works; no evaluation yet shown | Probe for evaluation |
| 2 | Arithmetic probes in the documented syntax families of common engines, one at a time | One family's probe returns the computed product; others render literally | Evaluation confirmed and engine family identified |
| 3 | Engine fingerprinting via a deliberate syntax error in that family | Error text names the engine | Evidence recorded |
| 4 | Lab replica of the same engine and version: document the engine's object-reachability behaviour from its official documentation and a replica test | RCE path documented as lab evidence | Target work stops at evaluation proof |
| 5 | Report | Finding: server-side template injection with expression evaluation; Path shows each link and labels which links are lab-evidenced | Stop |

Lessons: evaluation proof plus engine identification is a
complete, honest finding; the escape chain is documentation and
lab work, not target work.

### Walkthrough 6: upload chain assembled link by link

Scenario: a profile feature accepts document uploads; a separate
report feature can include stored files by path.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Upload a benign text file with a unique token; retrieve it | Stored bytes identical; predictable path | Storage and content control evidenced |
| 2 | Test whether stored files are processed anywhere: request the file through the report-include feature with a marker-expression text file in a candidate format | Marker expression is evaluated by the include path (arithmetic result appears) rather than served as text | Interpreter link evidenced |
| 3 | Confirm the trigger conditions (role, feature state) and reproduce once | Chain reproducible under stated preconditions | Finding complete |
| 4 | Cleanup: delete the uploaded test files through the application's own function; verify the feature baseline | Artifacts removed; feature normal | Report with the three links separately evidenced |

Lessons: neither link alone is RCE — the upload alone is
storage, the include alone may be a separate finding — and the
report must show both, plus the trigger, to claim the chain.

### Walkthrough 7: a negative result handled correctly

Scenario: an export feature looks shell-adjacent, and a scanner
flags possible command injection.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Baseline and full separator/substitution probe battery | No behaviour change; inputs with metacharacters are rejected by a strict format validation error | Filter appears structural, not a blocklist |
| 2 | Argument-injection probes | Values with leading dashes rejected by the same validation | No option parsing of unvalidated data |
| 3 | Timing probes against baseline | No deviation beyond jitter | No blind signal |
| 4 | Code-adjacent evidence from errors: stack shows an argument-array API in use | Consistent with all observations | Close as not vulnerable; record the probe set and the validation behaviour as the negative evidence |

Lessons: a well-evidenced negative closes a scanner lead,
protects the client from a false fix cycle, and demonstrates the
probe coverage if the surface is ever questioned.

## RCE in modern deployment contexts

The sink classes above are stable; the environment the code
lands in has changed. Context changes what a proof means and
what the report should say about impact — without changing the
marker-only proof standard.

### How context changes the assessment

| Context | What differs for the tester | What to record |
|---|---|---|
| Containerized application | The executing process is confined; the marker still proves code execution, but host-level claims need evidence the container boundary was crossed, which is out of scope | State "code execution inside the application container" exactly; do not claim host compromise |
| Serverless function | Execution is short-lived and per-invocation; timing probes must fit the function's timeout, and callbacks may originate from shared egress addresses | Note the ephemeral context and the callback source ambiguity |
| Worker / queue fleet | The sink may run on any of several nodes; a proof may not reproduce on demand if routing differs | Record job identifiers and timestamps so the client can find the executing node in their logs |
| Managed platform (PaaS) | The underlying tool set is restricted; some classic marker commands may not exist | Choose markers from what the platform documents as present (interpreter arithmetic beats external commands) |
| CI/CD pipeline | Inputs (branch names, commit messages, workflow parameters) reach shell steps in build scripts; the "application" is the pipeline itself | Treat pipeline definitions as in-scope code; proof is a marker step output in a test run the client authorizes |
| Desktop/Electron-style and thick clients with web surfaces | Web input may reach Node integration or shell handlers in the client | Coordinate scope: the executing machine may be an end user's, which usually lowers the proof ceiling to lab-only |

### Severity calibration

| Factor | Raises severity | Lowers severity |
|---|---|---|
| Authentication | Unauthenticated reachability | Strong authentication plus a rare privileged role |
| Channel | In-band output (immediate, reliable) | Blind with blocked egress (still a finding; exploitation is slower, not impossible) |
| Context | Application runs with broad privileges or beside sensitive workloads | Verified sandbox/container with minimal rights and no sensitive neighbours |
| Chain position | Single-step from input to execution | One link of a chain whose other links are unproven |
| Integrity controls | None, or verification after parsing | Strict signature verification before parsing (usually closes the finding) |
| Population | Same sink pattern across many endpoints/tenants | Isolated sink behind a feature flag |

Calibration rules:

- Severity follows the proven link, not the imagined chain. An
  evaluation-only template proof is reported as template
  injection with an RCE path, at the severity that combination
  earns — not as confirmed host compromise.
- Blindness reduces reliability, not impact. State both: "blind
  channel; execution proven by paired timing and a unique-token
  callback" supports high severity with honest evidence.
- Never let environment speculation inflate the rating. If the
  executing context is unknown, the report says unknown and
  rates on reachability and preconditions, which are known.

### Probe sequencing quick reference

The order below compresses the whole skill into one pass per
sink. Each step is a gate: a negative at an early step redirects
the technique rather than ending the assessment of that sink.

| Order | Probe family | Positive leads to | Negative leads to |
|---|---|---|---|
| 1 | Baseline and format/stack fingerprinting | Informed probe selection | More recon; do not probe blind |
| 2 | Inert metacharacters and syntax probes | Context characterization | Argument-injection family |
| 3 | In-band arithmetic or string marker | Finding (in-band class) | Blind confirmation family |
| 4 | Paired conditional timing | Finding (blind, branching) | Out-of-band family |
| 5 | Unique-token DNS/HTTP callback | Finding (blind, callback) | Stored/second-order analysis |
| 6 | Argument injection (unknown-option probe first) | Finding (no-shell class) | Filter characterization |
| 7 | Blob tamper and integrity tests (deserialization surfaces) | Format-specific proof path | Signature-hardened; close with evidence |
| 8 | Sibling endpoints with the winning probe only | Finding boundary mapped | Report as single-sink finding |

### Retest and fix-verification notes

When the client reports a fix, retest is a bounded exercise with
its own discipline:

| Retest step | What to do | Pass condition |
|---|---|---|
| Replay the original proof | Send the exact recorded probe, unchanged | The marker signal no longer occurs |
| Replay the probe family | Run the separator/option/tamper family the original finding used, at marker level | All variants fail closed |
| Check the structural fix | Confirm from behaviour (and, where provided, the diff) that the fix is structural — argument array, parser validation, integrity-before-parse — not a new blocklist entry for the reported string | A novel marker variant in the same class also fails |
| Check siblings | Re-run the winning probe on the sibling endpoints listed in the original report | Siblings are fixed or were never vulnerable, as recorded |
| Regression evidence | Record requests, responses, and timings exactly as in the original evidence pack | The retest section can stand alone in the report |

Retest rules:

- A fix that blocks only the literal reported payload is a
  failed fix; say so plainly, with the variant that demonstrates
  it, still at marker level.
- A fix that breaks the feature's legitimate function is also
  reported; the goal is a safe feature, not a removed one.
- Close the finding only when the proof, its family, and the
  siblings all fail closed and the baseline feature still works.
- Keep the original evidence pack attached to the retest record;
  a closure claim without the before/after pair is not auditable.

## Sources & references

Primary and authoritative references for the sink classes,
proof discipline, and fixes in this skill. Vendor and
project documentation is the authority for mechanism;
OWASP and PortSwigger material is the authority for testing
methodology. Check deployed versions against advisories
before quoting any version-specific behaviour.

- OWASP Cheat Sheet Series — *OS Command Injection Defense
  Cheat Sheet*. Primary defences: avoid OS commands, escape
  per-OS where unavoidable, parameterise plus allowlist
  validation; argument injection treated explicitly.
  https://github.com/OWASP/CheatSheetSeries/blob/master/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.md
- OWASP Cheat Sheet Series — *Deserialization Cheat Sheet*.
  Why untrusted deserialization is unsafe, integrity and
  allowlist controls, safer data formats. Referenced via
  the series index: https://cheatsheetseries.owasp.org/IndexTopTen.html
- OWASP Web Security Testing Guide — injection testing
  methodology, including command injection test objectives
  and blind confirmation approach.
  https://owasp.org/www-project-web-security-testing-guide/
- PortSwigger Web Security Academy — *OS command
  injection*, *Server-side template injection*, and
  *Insecure deserialization* topic treatments: lab-backed
  detection, blind channels, and gadget concepts.
  https://portswigger.net/web-security
- MITRE CWE-78 — *Improper Neutralization of Special
  Elements used in an OS Command ('OS Command Injection')*.
  Weakness definition findings map to.
  https://cwe.mitre.org/data/definitions/78.html
- MITRE CWE-88 — *Improper Neutralization of Argument
  Delimiters in a Command ('Argument Injection')*. The
  no-shell variant this skill tests separately.
  https://cwe.mitre.org/data/definitions/88.html
- MITRE CWE-502 — *Deserialization of Untrusted Data*.
  Weakness definition for the deserialization routes.
  https://cwe.mitre.org/data/definitions/502.html
- MITRE CWE-94 — *Improper Control of Generation of Code
  ('Code Injection')* and CWE-95 (eval injection): the
  code-injection sink family.
  https://cwe.mitre.org/data/definitions/94.html
- Python documentation — `subprocess` module: argument
  list versus `shell=True` semantics, the structural fix
  for the Python sink class.
  https://docs.python.org/3/library/subprocess.html
- Node.js documentation — `child_process`: `exec` (shell)
  versus `execFile`/`spawn` argument-array behaviour and
  option handling.
  https://nodejs.org/api/child_process.html
- PHP Manual — `unserialize()` security warning and object
  injection prerequisites; `escapeshellarg()` scope and
  limits. https://www.php.net/manual/en/function.unserialize.php
- Oracle Java documentation — serialization filtering
  (JEP 290) and `ObjectInputFilter`: the platform control
  for Java deserialization surfaces.
  https://docs.oracle.com/javase/8/docs/api/java/io/ObjectInputFilter.html
- MITRE ATT&CK — T1059 *Command and Scripting Interpreter*
  and sub-techniques: adversary-behaviour framing for
  execution findings. https://attack.mitre.org/techniques/T1059/

Credibility order used for this file: (1) language/runtime
vendor documentation for sink semantics, (2) MITRE CWE for
weakness definitions, (3) OWASP guidance for defence and
testing method, (4) PortSwigger Academy for lab-proven
detection patterns. Tool documentation is cited for tool
behaviour only, never as proof a target is vulnerable.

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-rce - command injection engine.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_rce.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py rce --help
```

Sinopsis: `usage: offensive_rce [-h] [--url URL] [--cmd CMD] [--delay DELAY] [--seed SEED] [--callback CALLBACK] [--revshell REVSHELL] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py rce --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py rce --evidence ./evidence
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
| `--cmd CMD` | — |
| `--delay DELAY` | — |
| `--seed SEED` | — |
| `--callback CALLBACK` | host listener untuk OOB |
| `--revshell REVSHELL` | lhost untuk payload shell |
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
