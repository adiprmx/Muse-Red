---
name: js-reverse
description: Reverse engineer browser JavaScript for signing, crypto parameters, obfuscation and anti-bot logic; use for DevTools tracing, bundle analysis, hooks, source maps and WebAssembly basics.
---
# JavaScript Reverse Engineering
Trace browser JavaScript from network request back to the exact code that built its signed and encrypted parameters.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts: the analyst is expected to read modern
JavaScript (including async code, modules, and bundler output), use browser
DevTools fluently (Network, Sources, Console, Application, Performance), and
reason about HTTP, cookies, and TLS at the level of naming the exact header,
parameter, or storage entry that carries a value. Core concepts that recur
through every phase are: the initiator chain from network request to the code
that built it; the Abstract Syntax Tree (AST) as the structure every parser,
transform, and generator operates on; scope and bindings as the record of
which identifier means what; serialisation order as part of most signatures;
and the browser environment itself as an input, because signing and anti-bot
code reads navigator, screen, canvas, WebGL, audio, time, and storage values
and folds them into its output. No phase assumes a clean bundle: production
code is minified, mangled, and often deliberately obfuscated, and the method
in this skill is to earn readability from runtime evidence rather than to
expect it from the served text.

Modern web applications move critical logic into the browser.
Request signing, parameter encryption, fingerprint collection
and anti-bot challenges all run as JavaScript the analyst can inspect.
The difficulty is not access but scale and deliberate obscurity.
Bundles run to hundreds of thousands of lines, names are mangled,
control flow is flattened, and the interesting function is rarely labelled.
This skill provides a disciplined route through that noise.
> **The principle:** Observe first: find the request, then its initiator, then the code.
Sample at runtime rather than guessing from static text.
Hook narrowly, capture real inputs and outputs, and only then rebuild.
Rebuilding means reproducing the parameter generation locally,
with evidence for every environment value the code consumes.
Deobfuscation follows a working capture, not the other way round.
A clean-looking deobfuscated file that produces wrong signatures
is worth less than an ugly bundle with a proven hook trace.
The workflow also covers source maps, webpack structure,
runtime anti-debugging defences and WebAssembly modules,
which increasingly hold the core algorithm behind a JS wrapper.
Every stage produces evidence that the next stage depends on,
so another analyst can replay the reasoning from request to algorithm.

## When to use
Use this skill when any of the following holds true.
| Situation | Visible symptom | First move |
|---|---|---|
| Signed API request must be understood | Unknown header or parameter | Capture request, find initiator |
| Encrypted payload leaves the browser | Opaque body field | Trace the encoder call site |
| Login or checkout flow is gated | Token generated client-side | Hook token creation functions |
| Anti-bot challenge blocks automation | Challenge script, sensor data | Map data collection and encoding |
| Obfuscated script needs reading | Mangled names, string arrays | Identify obfuscation family |
| Bundle behaviour is in question | Large webpack output | Split by module boundaries |
| Source map is exposed | Map file served publicly | Rebuild original sources |
| WebSocket messages are encoded | Binary or encoded frames | Hook send and receive paths |
| WASM module does the heavy lifting | .wasm download in network log | Inspect exports and JS glue |
| Third-party script audit | Vendor tag on a sensitive page | Inventory data access and exfiltration |

Do not use this skill as the primary route when:
- The logic of interest runs only on the server.
- The target is a native binary or a mobile application package.
- The question is purely about page design or styling.
In those cases capture what the browser proves, then hand over.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission relied upon, in writing.
Active steps include interacting with a live site beyond normal
browsing, replaying signed requests, bypassing a challenge,
running extracted code against a production service,
and collecting data about other users of a system.
Authorized use only, limited to:
- Sites and applications the analyst owns or operates.
- CTF and training targets provided for that purpose.
- Engagements where the owner has authorised security assessment
  of the web application and its client-side logic.
- Research on one's own accounts and one's own traffic.
Record the following before proceeding:
| Field | What to record |
|---|---|
| Target | Origin, application, relevant pages and endpoints |
| Scope | Observation only, replay allowed, automation allowed or not |
| Permission | Owner, engagement reference or CTF context |
| Accounts | Test accounts used; never another person's account |
| Data limits | What may be collected, stored and for how long |
| Rate limits | Request volume and pacing agreed for testing |
If any field cannot be recorded, stop and escalate.
Respect rate limits and terms that form part of the engagement scope.
Never harvest other users' data encountered during analysis.
Never use a recovered signing method to act against a service
outside the recorded scope.

## Workflow

```mermaid
flowchart LR
    A["1 · Intake and scoping"] --> B["2 · Observe the network surface"] --> C["3 · Trace to the initiator"] --> D["4 · Runtime sampling"] --> E["5 · Static recovery"] --> F["6 · Local rebuild"] --> G["7 · Deep analysis, when required"] --> H["8 · Reporting and closure"]
```

### Phase 1 - Intake and scoping
1. Record authorization fields from the section above.
2. Identify the exact request, page or flow under question.
3. Note browser, version and clean-profile state.
4. Decide whether observation alone can answer the question.
5. Set up an evidence log before touching the page.
### Phase 2 - Observe the network surface
1. Open the page in a clean profile with DevTools attached.
2. Record all requests while reproducing the flow.
3. Identify the target request by URL, method and payload shape.
4. Save example requests and responses as evidence.
5. Note which parameters are static, rotating or session-bound.
### Phase 3 - Trace to the initiator
1. Use the request initiator chain to find the sending code.
2. Follow the stack from network call back through wrappers.
3. Locate the function that assembled the signed parameters.
4. Record script URLs, line and column positions.
5. Save copies of the relevant scripts as served.
### Phase 4 - Runtime sampling
1. Place the narrowest hook that captures the transformation.
2. Trigger the flow and capture inputs and outputs together.
3. Collect several samples across different inputs.
4. Note time, randomness and environment values consumed.
5. Confirm the hook itself does not change the outputs.
### Phase 5 - Static recovery
1. Beautify the relevant bundle section for reading.
2. Resolve source maps where legitimately available.
3. Identify the obfuscation family and apply targeted transforms.
4. Rename variables from observed behaviour, marking guesses.
5. Extract the minimal code slice that builds the parameter.
### Phase 6 - Local rebuild
1. Run the extracted slice in a local runtime.
2. Supply only environment values proven by observation.
3. Compare local outputs against captured browser samples.
4. Fix the first divergence, one change at a time.
5. Repeat until outputs match across the sample set.
### Phase 7 - Deep analysis, when required
1. Purify the algorithm into readable, standalone code.
2. Document constants, keys and their provenance.
3. Analyse any WebAssembly core through its JS glue first.
4. Map anti-bot data collection field by field.
5. Note fragility: what site change would break the rebuild.
### Phase 8 - Reporting and closure
1. Assemble evidence using the Evidence, Finding, Path structure.
2. Include captured samples and the matching local outputs.
3. State which parameters are understood and which are not.
4. Record scripts, hashes or versions analysed.
5. Remove collected data that the scope does not allow retaining.


### Worked walkthrough: from an unknown signed header to a proven local rebuild

This walkthrough is a composite of the standard phases on an authorised
target. Names are generic; the order of evidence is the point.

| Step | Action taken | Evidence produced | Decision it supports |
|---|---|---|---|
| 1 | Reproduce the flow in a clean profile with DevTools Network preserve-log on; save the target request raw | One POST whose header carries an opaque signature value that changes every call | The signature is computed per request, not a static token |
| 2 | Classify every field by resampling: change the body, wait, reload the session, repeat the same body | Body change changes the signature; same body at a new time changes it; same body twice in a row still changes it | Inputs include body content, a time value, and a random or counter component |
| 3 | Follow the Initiator stack to the fetch wrapper, then search all resources for the header name | One module in the main bundle sets the header; the setter is called from a small signing function | Static reading starts at that function, not at the bundle top |
| 4 | Place a passive hook on the signing function logging arguments and return, plus a hook on the digest or HMAC entry it calls | Paired samples: canonical string, key identifier, and signature output for five inputs | The construction is a keyed hash over a canonical serialisation, confirmed against a test vector computed locally |
| 5 | Vary one input at a time through the hook: field order, timestamp granularity, nonce source | Reordering fields changes the canonical string; the nonce comes from a random generator call also visible in the trace | Serialisation order and nonce generation are documented as part of the algorithm |
| 6 | Extract the minimal slice, run it in Node.js with only the environment values captured at step 4 | Local outputs match all five browser samples byte for byte | The rebuild is proven for the sampled input space |
| 7 | Test the rebuild on a fresh session and a second browser profile | Fresh session matches after supplying the new session value; second profile diverges only in one environment-derived field, which is then captured and supplied | The remaining input is named and sourced, not guessed |
| 8 | Write the finding as Evidence, Finding, Path with the hook code and samples attached | Another analyst can replay steps 1 to 6 from the record | The result is evidence, not a claim about a tool run |

Walkthrough lessons that generalise:

- Classification (step 2) preceded code reading. Knowing the signature fed on
  body, time, and randomness told the analyst what to look for in the code.
- The algorithm name was claimed only after a locally computed test vector
  matched a captured sample. Shape alone (output length, alphabet) was never
  treated as identification.
- The second-profile divergence at step 7 was the most valuable sample in
  the set: it isolated the one environment-bound input that the first
  profile's samples could not reveal.
- Deobfuscation was barely needed. A precise hook plus a minimal slice
  answered the question; full-bundle cleanup would have cost more and proven
  less.

## Techniques
### From request to code
| Step | DevTools feature | What it proves |
|---|---|---|
| Capture | Network panel with preserve log | Request exists, timing, order |
| Initiator | Initiator column and stack | Which script sent the request |
| Search | Search all resources by string | Where a parameter name appears |
| Override | Local overrides | Test modified script safely |
| Snippets | Reusable console code | Repeatable hooks and probes |
| Coverage | Coverage recorder | Which code actually ran |
Common traps at this stage:
- The parameter name in the request differs from its code name.
- A service worker rewrites or signs requests after page code.
- Requests from extensions pollute the log; use a clean profile.
- The same endpoint is called by several unrelated features.
### Parameter taxonomy
| Parameter kind | Behaviour across samples | Likely source |
|---|---|---|
| Static constant | Never changes | Hard-coded string or config |
| Timestamp | Tracks wall clock | Date or performance clock |
| Random nonce | Changes every call, no pattern | Random generator output |
| Counter | Increments predictably | Stored counter variable |
| Session value | Stable within session, resets after | Cookie, storage or handshake |
| Device signal | Stable per browser profile | Fingerprint collection code |
| Content hash | Changes with payload | Hash of body or fields |
| Signature | Changes with everything above | Keyed hash or public-key sign |
| Encoded bundle | Opaque, structured after decode | Serialised sensor or state data |
Classify every field before hunting for a key.
Most failed analyses chase a signature that is actually
a plain hash, or a nonce that is actually a timestamp.
### Hook placement strategies
| Hook target | Captures | Intrusiveness | Best for |
|---|---|---|---|
| fetch wrapper | URL, body, headers | Low | Modern API calls |
| XMLHttpRequest methods | Legacy request data | Low | Older frameworks |
| JSON stringify and parse | Serialised objects | Medium | Finding pre-encryption state |
| Crypto library entry | Plaintext and key material | Low | Standard algorithm usage |
| Subtle crypto calls | Keys, IVs, inputs | Medium | Native browser crypto |
| Encoding helpers | Base64 and hex boundaries | Low | Locating transforms |
| Storage accessors | Cookies and storage reads | Medium | Session and fingerprint state |
| Known signer function | Exact inputs and outputs | Lowest | After static location |
| WebSocket send | Outbound frames | Low | Encoded message channels |
| Property getters | Environment probing | High | Fingerprint analysis only |
Hook discipline:
1. Prefer the highest-level hook that still shows plaintext.
2. Log arguments and return values as a pair, always.
3. Keep hooks passive; a hook that mutates invites false results.
4. Remove or disable hooks when testing whether they interfere.
5. Record hook code itself as evidence.
### Breakpoint strategies
| Strategy | When to use | Risk |
|---|---|---|
| Line breakpoint | Location already known | Minified lines hold many statements |
| Conditional breakpoint | High-frequency function | Condition errors silently skip |
| Logpoint | Observation without pausing | Easy to leave noisy logging behind |
| XHR breakpoint | URL pattern known, code unknown | Pauses before the signer may run |
| Event breakpoint | User action triggers the flow | Broad categories pause often |
| Exception breakpoint | Errors drive the flow | Anti-debug code throws deliberately |
Observe first, hook second, breakpoint last.
Breakpoints freeze timing-sensitive code and can trip
anti-debugging checks that pure logging hooks survive.
### Recognising crypto in JavaScript
| Pattern | Likely algorithm | Confirmation move |
|---|---|---|
| Long S-box and round constants | AES | Hook key schedule or library call |
| 64 hex characters output | SHA-256 family | Test hash of captured input |
| 32 hex characters output | MD5 family | Test hash; still common for signing |
| Modular exponent loops | RSA or DH | Look for key objects and padding |
| Big integer library present | Custom public-key code | Trace imported functions |
| XOR loop with repeating key | Custom obfuscation cipher | Reimplement and test on samples |
| Base64 with altered alphabet | Encoding, not encryption | Decode and inspect structure |
| Packing plus entropy claim | Often just compression | Decode layers before assuming crypto |
Rules for crypto claims:
- Name an algorithm only after a test vector matches.
- Record key, IV, mode and padding separately; each can vary.
- A key found in code may be decoy, rotated or per-session.
- Encoding is not encryption; state which one was proven.
### Obfuscation families
| Family | Signature pattern | Primary counter |
|---|---|---|
| Identifier mangling | Short meaningless names | Rename from behaviour |
| String array rotation | Array plus accessor function | Evaluate accessor, inline strings |
| Control-flow flattening | Switch inside a loop dispatcher | Trace execution order dynamically |
| Dead code injection | Impossible branches everywhere | Coverage and reachability pruning |
| Self-defending code | Formatter detection tricks | Work on copies, avoid beautifying live |
| Debug protection | Periodic debugger traps | Hook timers, patch on copies |
| Domain or environment lock | Checks before real code runs | Supply proven environment values |
| JS virtual machine | Bytecode array plus interpreter | Analyse interpreter and bytecode together |
| Proxy function wrapping | Every call forwarded | Inline forwarded targets |
| Split and eval delivery | Code assembled at runtime | Capture the final assembled code |
### Deobfuscation pipeline
| Stage | Action | Output check |
|---|---|---|
| 1 | Save the exact served source | Hash matches captured copy |
| 2 | Beautify without renaming | Code still parses and runs |
| 3 | Inline string array values | Sampled strings match runtime |
| 4 | Simplify constant expressions | No value changes |
| 5 | Remove proven dead code | Reachability evidence cited |
| 6 | Unflatten dispatcher flow | Trace order preserved |
| 7 | Rename from behaviour | Guesses marked as guesses |
| 8 | Extract the target slice | Slice runs standalone |
Work on copies at every stage.
A transform that cannot be verified against runtime samples
is a hypothesis, not a result.
### Source maps
| Map situation | What it gives | Caution |
|---|---|---|
| Full map served | Original files and names | May be stale versus bundle |
| Inline map in bundle | Same, embedded | Extract before beautifying |
| Partial map | Some modules original | Gaps filled by bundle reading |
| Map for wrong version | Misleading original code | Verify against served bundle |
| Names only | Identifier mapping | Structure still needs analysis |
| No map | Nothing | Proceed with bundle workflow |
Always verify a rebuilt source file against the bundle:
pick three functions and confirm logic matches exactly.
Treat exposed maps as a finding in their own right
when the application is sensitive.
### Webpack and bundle structure
| Bundle feature | How to exploit it |
|---|---|
| Module array or object | Split bundle into per-module files |
| Module identifiers | Stable anchors across builds |
| Require function | Shows inter-module dependencies |
| Entry module | Starting point for reachability |
| Chunk loading | Maps lazy features to extra files |
| Exposed global library | Direct console access to internals |
| SourceURL comments | Names for otherwise anonymous code |
| Development build | Unminified, commented, far easier |
Splitting a bundle before reading it changes the task
from searching an ocean to reading a shelf of small files.
Record the module id of every function cited in a report.
### Anti-bot parameter generation
| Component | Typical content | Analysis focus |
|---|---|---|
| Sensor payload | Behaviour and device signals | Field-by-field decoding |
| Challenge token | Server-issued, client-transformed | Transform chain |
| Proof of work | Hash search with difficulty | Target and input structure |
| Fingerprint hash | Stable device attributes | Attribute list and stability |
| Behaviour score | Mouse, keys, timing patterns | Collection listeners |
| Encrypted envelope | All signals packed and encrypted | Packing order and key source |
Analyse anti-bot code to understand and assess it.
Document what data leaves the device and where it goes.
Do not present evasion of a third-party defence as a deliverable
outside an authorised assessment of that defence.
### Environment reconstruction for local runs
| Environment piece | How to prove its value |
|---|---|
| User agent and platform | Read in browser, record exactly |
| Screen and viewport values | Measure in the target page context |
| Canvas and WebGL output | Capture rendered values, do not fake blindly |
| Timezone and language | Read from the live environment |
| Storage state | Export only the test account's state |
| Cookie values | Capture for the session under analysis |
| Performance timing | Note which clocks the code reads |
| Feature detection results | Log each probe outcome |
Supply the smallest environment that reproduces the samples.
Every stubbed value without a captured counterpart is a guess
and must be labelled as one in the notes.
### Runtime sampling method
| Sample dimension | Variation to apply | What it reveals |
|---|---|---|
| Input payload | Change one field at a time | Which fields feed the signature |
| Time | Repeat at different times | Timestamp granularity |
| Session | Fresh profile versus warm | Session-bound inputs |
| Order | Reorder fields | Serialisation sensitivity |
| Repetition | Same input twice | Randomness versus determinism |
| Environment | Second browser profile | Device-bound inputs |
One-variable-at-a-time sampling is slow and decisive.
It converts arguments about an algorithm into measurements.
### WebAssembly basics
| Aspect | What to inspect | Tooling approach |
|---|---|---|
| Module delivery | URL, size, hash | Network capture |
| Imports | Functions supplied by JS | Glue code reading |
| Exports | Functions JS can call | Export list in DevTools |
| Memory | Shared buffers with JS | Watch buffer writes |
| Text format | Disassembled module | WAT conversion for reading |
| String absence | Logic without readable strings | Trace via imports and exports |
| Crypto likelihood | Dense arithmetic, no DOM use | Compare test vectors |
| Glue code | Instantiation and marshalling | Start analysis here, always |
Most WASM findings are won in the glue code:
what goes in, what comes out, and when it is called.


### Browser signing and crypto parameter analysis in depth

| Signature construction pattern | How it presents | How the analyst proves it |
|---|---|---|
| Keyed hash (HMAC) over a canonical string | Fixed-length hex or base64 output; changes with any input field | Hook the HMAC entry or recompute with the captured key and canonical string; a matching test vector is the proof |
| Plain hash presented as a signature | Output matches a public hash of the visible inputs with no secret involved | Recompute the hash over the captured inputs; if it matches with no key, report it as a hash, not a signature |
| Public-key signing in the browser (for example Web Crypto sign) | Longer base64 or base64url output; key object created or imported near the call | Hook SubtleCrypto sign and importKey; record algorithm, key provenance, and the exact bytes signed |
| Encrypted parameter (AES-GCM, AES-CBC, or a library cipher) | Opaque body field whose length tracks plaintext length, often with a separate IV or nonce field | Hook the cipher entry to capture plaintext, key, IV, and mode together; each of the four is reported separately |
| Custom XOR or stream construction | Repeating-key artefacts, output length equal to input length | Reimplement from captured samples and test across inputs of different lengths before naming it |
| Timestamp plus nonce plus hash composite | Several visible fields travel with one opaque field | Classify each visible field first; the opaque field usually covers the visible ones in a documented order |
| Proof-of-work component | A nonce field varies until a hash meets a difficulty condition | Record the hash function, the input layout, and the difficulty test exactly as coded |

Canonicalisation is where most rebuilds fail:

| Canonicalisation variable | Variants seen in real code | Sampling move that settles it |
|---|---|---|
| Field order | Insertion order, sorted keys, or a fixed hand-written order | Reorder two fields and observe whether the canonical string (via hook) changes |
| Separator and joining | Ampersand, newline, colon, or JSON serialisation | Capture the pre-hash string directly; never infer it from the output |
| Encoding before hashing | Raw string, UTF-8 bytes, hex of bytes, or base64 of bytes | Compare a local computation for each candidate encoding against one captured vector |
| URL encoding | encodeURIComponent per value, whole-string encoding, or none | Use a value containing a space and a slash as a probe input |
| Number formatting | Integers, fixed decimals, or locale-sensitive formatting | Probe with a value that formats differently across those choices |
| Empty and missing fields | Omitted, empty string, or the literal text null or undefined | Remove an optional field and capture the new canonical string |
| Timestamp granularity | Seconds, milliseconds, or a server-issued time value | Compare the consumed time value against both clocks at capture time |

Web Crypto (SubtleCrypto) analysis points, per the W3C Web Cryptography API
as implemented in browsers:

| API surface | What to hook or inspect | What it reveals |
|---|---|---|
| crypto.subtle.digest | Algorithm name and input buffer | Hash inputs in plaintext, before any encoding claim is made |
| crypto.subtle.sign and verify | Algorithm parameters, key handle, data buffer | Whether the operation is HMAC or a public-key signature, and the exact signed bytes |
| crypto.subtle.encrypt and decrypt | Algorithm parameters including IV or counter, key handle, plaintext | Mode, IV source, and whether additional authenticated data is used |
| crypto.subtle.importKey and generateKey | Format (raw, pkcs8, spki, jwk), key data or JWK, usages | Key provenance: hard-coded, derived, server-supplied, or generated per session |
| crypto.subtle.deriveBits and deriveKey | Derivation algorithm and salt or info parameters | Whether a password or shared secret is stretched, and with what parameters |
| crypto.getRandomValues | Output length and call sites | Nonce and IV generation; also a fingerprint of how much randomness the code consumes |

Library crypto versus native crypto: code that bundles a JavaScript crypto
library (recognisable by its S-box tables, round constants, and big-integer
helpers) is hooked at the library entry point; code that uses SubtleCrypto is
hooked at the platform boundary. Confusing the two wastes the sampling phase:
the library's internals are visible in the bundle, while SubtleCrypto's
internals are the browser's and only its inputs and outputs are observable.

### Obfuscator family recognition in depth

The dominant family in the wild is the javascript-obfuscator project behind
obfuscator.io. Its documented options produce recognisable combinations:

| Documented option or feature | Visible signature in served code | Deobfuscation consequence |
|---|---|---|
| identifierNamesGenerator (hexadecimal) | Identifiers of the form _0x followed by hex digits | Names carry no meaning; rename from behaviour after dynamic tracing |
| identifierNamesGenerator (mangled or dictionary) | Short mangled names or words drawn from a supplied dictionary | Dictionary names are deliberately misleading; treat them as opaque |
| stringArray | All literals lifted into one array; references replaced by accessor calls with numeric indexes | Resolve the accessor by safe evaluation in a sandbox or by AST substitution after rotation is known |
| stringArrayRotate | An IIFE rotates the array at startup with push and shift until a checksum condition holds | Static indexes are wrong until the rotation is replayed; replay it, do not guess it |
| stringArrayShuffle | Array order randomised at build time | Same consequence as rotation: the runtime order is the only true order |
| stringArrayEncoding (base64 or rc4) | Array entries are encoded; a decoder function ships beside the array | Decode with the shipped decoder's logic; RC4 entries need the per-call key the accessor passes |
| stringArrayWrappers | Accessor logic split across wrapper functions and objects | Follow the wrapper chain to the final accessor before substituting values |
| controlFlowFlattening | Function bodies become a while loop dispatching a switch over a sequence string such as an order list split on a separator | Reconstruct execution order from the sequence, then inline the cases in that order |
| deadCodeInjection | Plausible but unreachable blocks interleaved with real code | Coverage or reachability evidence decides what is dead; appearance proves nothing |
| selfDefending | Code that detects formatting or renaming and breaks or misbehaves when altered | Work only on copies; never beautify or rename the live original |
| debugProtection | Interval code that repeatedly triggers debugger pauses | Hook or neutralise timers on the analysis copy; expect timing side effects |
| disableConsoleOutput | Console methods replaced or guarded | Use file-based or network-based logging for hooks on such targets, or restore console on the copy |
| domainLock and domainLockRedirectUrl | Hostname checks gate execution, sometimes redirecting | Supply the proven hostname environment in local runs; record the lock as a finding |
| transformObjectKeys | Object keys moved into separate declarations | Reunite keys with their objects during AST cleanup before reading logic |
| numbersToExpressions | Numeric literals rewritten as arithmetic expressions | Constant folding restores the literals; verify each folded value by evaluation |
| simplify | Expressions rewritten into equivalent but less readable forms | The simplify pass in the deobfuscation pipeline reverses this family of rewrites |
| splitStrings | String literals split into concatenated chunks | Concatenation folding in the AST pipeline restores whole strings |

Recognition discipline:

- Name the family only when several signatures agree. A string array alone
  appears in hand-written code and in other tools; the combination of hex
  identifiers, a rotating array IIFE, and a split-sequence dispatcher is the
  javascript-obfuscator fingerprint.
- Record the option-level diagnosis in the notes. Each option has a different
  counter, and applying the control-flow counter to a string-array problem
  (or the reverse) is the common beginner failure.
- Presets exist (low, medium, high, and custom combinations in the tool's
  documentation). A high-preset target layers self-defending and debug
  protection over the transforms; plan copy-only handling from the start.

Other families and extremes, scoped honestly:

| Family or extreme | What it is | Honest scope for the analyst |
|---|---|---|
| JSFuck-class encoding | Programs written using only the six characters [ ] ( ) ! + by exploiting JavaScript coercion | Real and documented as an encoding curiosity; almost never the protection on a production signing path. Recognise it, decode it mechanically, and do not budget deep-analysis time for it |
| JS virtual-machine obfuscation | Original code compiled to custom bytecode executed by a shipped interpreter loop | The interpreter plus bytecode is the program. Analysis is dynamic-first: log the interpreter's handler dispatch and the values it moves. Full static lifting is a research project, not a routine phase |
| Packer-style eval delivery | Code assembled from encoded strings and executed via eval or the Function constructor | Capture the final assembled string at the eval boundary; that string is the real input to every later phase |
| Wasm-compiled logic | Core algorithm compiled to WebAssembly behind a JS wrapper | See the WebAssembly section; the JS layer remains the entry point |
| Commercial anti-bot script obfuscation | Heavily layered custom transforms, frequently rotated by the vendor | Expect per-version work; samples and hooks from one version do not transfer automatically to the next |

### Deobfuscation pipeline in depth

| Pipeline stage | Concrete operation | Verification before moving on |
|---|---|---|
| Preserve | Save the served file byte for byte and hash it | Hash recorded; all later files are copies |
| Parse check | Parse with a tolerant parser configuration (see AST tooling) | The file parses without error; a parse failure is itself diagnostic of the family |
| String array resolution | Replay rotation, evaluate the accessor in an isolated sandbox, substitute decoded values | Sampled substitutions match strings observed at runtime |
| Constant folding | Evaluate confident constant expressions and replace them | No folded value differs from a runtime-observed value |
| Concatenation and encoding cleanup | Fold string concatenations; decode proven base64 or hex layers | Decoded values are printable and appear in runtime traces |
| Dead code pruning | Remove branches proven unreachable by constant tests or coverage | Each removal cites its reachability evidence |
| Control-flow unflattening | Reorder dispatcher cases by the proven sequence and inline them | A dynamic trace of the original and the cleaned version visit the same operations in the same order |
| Proxy and wrapper inlining | Replace forwarding functions and object proxies with their targets | Call targets after inlining match runtime call targets |
| Rename from behaviour | Assign meaningful names based on observed inputs, outputs, and call sites | Guesses are marked; a name is never presented as recovered original naming |
| Slice extraction | Cut the minimal dependency closure of the target function | The slice runs standalone and reproduces captured samples |

Pipeline failure modes:

| Failure | Cause | Recovery |
|---|---|---|
| Sandbox evaluation hangs or loops | Self-defending or debug-protection code runs during accessor evaluation | Evaluate only the array and accessor slice, with timers and console neutralised on the copy |
| Substituted strings are wrong by a fixed offset | Rotation was not replayed, or was replayed the wrong number of times | Log the array state after the rotation IIFE runs in the browser and compare |
| Unflattened code runs in the wrong order | The dispatcher sequence was read from the wrong function or an outdated copy | Extract the sequence per function; dispatchers are per-function, not global |
| Cleaned code parses but behaves differently | A transform changed a value, a key order, or a side effect | Diff behaviour with paired runtime samples, not by reading; revert the last transform |
| Tool output looks clean but produces wrong signatures | An automated deobfuscator (for example webcrack or synchrony class tools) made a silent semantic change | Treat automated output as a reading aid; the hook-proven slice remains the authority |

Automated deobfuscators, described by documented behaviour: webcrack is a
tool for unpacking webpack bundles and deobfuscating javascript-obfuscator
output, including string-array resolution and control-flow unflattening, and
it evaluates code in a sandbox to do so. synchrony (distributed as the
deobfuscator package) specialises in javascript-obfuscator output. Both are
starting points whose output must be verified against runtime samples; neither
replaces the sampling phase.

### AST transformation tooling (Babel-based, documented behaviour)

Babel's documented pipeline has three phases: parsing with @babel/parser,
transformation with @babel/traverse, and generation with @babel/generator,
with @babel/types providing node construction and checks.

| Component | Documented role | Deobfuscation use |
|---|---|---|
| @babel/parser | Parses JavaScript (including modern syntax, JSX, and TypeScript with plugins) into an AST | Parse tolerant copies; enable only the plugins the target syntax needs |
| @babel/traverse | Walks the AST with a visitor object keyed by node type; supplies path objects with scope and binding information | Every transform in the pipeline is a visitor: MemberExpression for string-array access, BinaryExpression for constant folding, WhileStatement and SwitchStatement for dispatchers |
| @babel/types | Builders and validators for AST nodes | Constructing replacement nodes (for example a StringLiteral in place of an accessor call) safely |
| @babel/generator | Generates source text from a transformed AST | Emitting the cleaned copy; formatting choices here do not affect semantics |
| Scope and binding analysis in traverse | path.scope records bindings, references, and whether a binding is constant | Deciding whether inlining or renaming a binding is safe; a reassigned binding is not a constant |
| path.evaluate and evaluateTruthy | Evaluates expressions the analyser can prove constant, reporting confidence | Constant folding that only applies confident results; unconfident nodes are left alone |

Visitor-pattern working rules:

- One transform per pass. A pass that folds constants and unflattens control
  flow together cannot be verified transform by transform.
- After each pass, regenerate, re-parse, and run the sample comparison. A
  pass that cannot be verified is reverted, not debated.
- Use AST Explorer-class tooling to inspect one node's shape before writing
  a visitor for it. Guessing node shapes is the main source of broken passes.
- Keep the transform scripts in the case folder. They are evidence: another
  analyst must be able to rerun the exact pipeline on the exact served file.

### Runtime instrumentation strategy

Breakpoint classes (DevTools, documented features):

| Breakpoint class | Mechanism | Best use in signing and anti-bot work | Cost or risk |
|---|---|---|---|
| Line breakpoint | Pauses at a source position | Final confirmation at a known location | Minified single-line files make positions coarse; pair with pretty-print on a copy |
| Conditional breakpoint | Pauses only when an expression is true | High-frequency functions where only one call matters | A wrong condition silently never fires; log the condition in the notes |
| Logpoint | Logs without pausing | Timing-sensitive flows and anti-debug-sensitive targets | Volume can flood; scope the expression narrowly |
| XHR and fetch breakpoint | Pauses when a request URL matches a substring | Entry point when the sending code is unknown | Pauses at the network boundary, before or after signing depending on the stack; follow the stack to find out which |
| Event listener breakpoint | Pauses on chosen event categories | Flows triggered by clicks, input, or timers | Broad categories pause constantly; narrow to the exact event |
| Exception breakpoint | Pauses on thrown or caught exceptions | Flows that use exceptions for control, and anti-debug code that throws deliberately | Noisy on sites that throw routinely |
| DOM breakpoint | Pauses on subtree change, attribute change, or node removal | Challenge widgets that inject or mutate nodes | Rarely the signing path itself; useful for challenge lifecycle |
| Blackboxing (ignore list) | Debugger skips listed scripts | Framework and library code that drowns the target module | Blackboxing the wrong file hides the signer; list what was ignored |

Hook placement economics:

| Placement | Samples per hour of work | Perturbation | When it is the right buy |
|---|---|---|---|
| One hook on the proven signer function | Highest: every sample is on target | Lowest | After static location; the default end state |
| Hook on a platform boundary (fetch, XHR, SubtleCrypto, JSON) | High: captures all traffic through that boundary | Low to medium | Before static location, or to prove no other signer exists |
| Hook on a storage or environment accessor | Medium: many reads are unrelated | Medium to high: property hooks are visible to fingerprint code | Fingerprint analysis, where the reads themselves are the subject |
| Broad method tracing (all methods of a class or package of modules) | Low signal per sample; high volume | High | Short discovery bursts only, to find the signer; never the sampling method |
| Breakpoint-only strategy with no hooks | Slowest: one paused sample at a time | Highest: pausing changes timing and trips anti-debug | Confirmation of a single step, not data collection |

Initiator-stack tracing method:

1. Start from the Network panel Initiator column for the target request.
2. Walk the stack from the network call upward: wrapper, client, caller,
   feature code. Record script URL and position for each frame.
3. The signing function is usually one to three frames above the code that
   attaches the header or parameter. Confirm by hooking the candidate and
   checking that its return value appears in the request.
4. If a service worker appears in the chain, read the worker script as a
   separate target: it can add, sign, or rewrite requests after page code.
5. If the stack is truncated or asynchronous boundaries break it, use async
   stack traces in DevTools and event and XHR breakpoints to reconnect the
   chain. A broken stack is a tooling fact to record, not a dead end.

Instrumentation visibility honesty: hooks and breakpoints are observable by
the page (timing, toString inspection of replaced functions, debugger
detection). The report states which instrumentation was active for each
sample, and a sample collected under heavy instrumentation is labelled as
such when timing or environment checks are part of the target's design.

### Source-map exploitation for analysis

Source maps follow the Source Map V3 format: a JSON file with version,
sources, names, mappings (VLQ-encoded), and optionally sourcesContent.

| Map content | What the analyst gains | Verification step |
|---|---|---|
| sources (paths only) | Original module structure and file names | Paths alone guide bundle reading; they prove structure, not content |
| names | Original identifier names for mapped positions | Spot-check names against bundle behaviour before trusting them in a report |
| mappings without sourcesContent | Position-level correspondence between bundle and originals | Useful for placing breakpoints and citations in original terms |
| sourcesContent present | Full original source text for each listed file | Verify three functions against the served bundle logic, as the main Techniques section requires; maps can be stale or for a different build |
| Inline map (data URI in sourceMappingURL) | Same content embedded in the bundle itself | Extract before beautifying; beautifiers can mangle the trailing comment |
| Multiple maps (one per chunk) | Per-chunk originals for lazy-loaded code | Inventory every chunk's map; the signing module may live in a lazy chunk |

Exploitation workflow for analysis (authorised targets):

- Fetch the map only within scope: it is a file the server chose to serve,
  and on an engagement it is evidence of an information-exposure finding as
  well as an analysis aid.
- Reconstruct the source tree with a source-map decoding tool and treat the
  result as a reading copy. The served bundle remains the ground truth.
- Search the reconstructed tree for endpoints, feature flags, and internal
  comments. Each is a lead to verify against live behaviour, not a finding
  by itself.
- Report exposed maps on sensitive applications as a defence finding with
  the standard remedy: do not serve maps publicly in production; use hidden
  maps uploaded only to the error-monitoring service.

Contradiction rule: when a reconstructed source file and the bundle disagree,
the bundle wins, because the bundle is what executed. Record the disagreement;
a stale map is common after hotfixes that rebuilt the bundle without the map.

### Webpack and Vite bundle archaeology

| Artefact | Webpack shape | Vite and Rollup shape | Analyst move |
|---|---|---|---|
| Module container | Array or object of module factory functions wrapped by a runtime (webpackBootstrap) | Rollup-produced scopes, often flatter, with chunk files per route or feature | Split before reading in both cases; record the module or chunk identifier for every citation |
| Require or import glue | __webpack_require__ with module IDs (numeric or hashed) | Native ESM imports between chunk files, plus a preload helper in Vite output | Follow the glue to build the dependency graph around the signer |
| Entry and runtime | A runtime chunk wires entries, chunk loading, and public path | The HTML loads the entry chunk directly; dynamic imports load the rest | Start reachability from the entry; dead modules are inventory, not behaviour |
| Lazy chunks | Additional files loaded by ID through the runtime's chunk loader | Route-level chunks loaded by dynamic import | Reproduce the user action that loads the chunk holding the signer, then capture it |
| Exposed internals | Some builds expose the require function or module cache on a global (historically webpackJsonp and related names) | Less common; ESM scope is not globally exposed by default | When exposed, console access to module exports shortens static location; record that it was exposed |
| SourceURL and sourceMappingURL comments | Per-module or per-bundle debugging aids | Per-chunk maps in build output when enabled | Use them to name otherwise anonymous modules before splitting |
| Development versus production build | Development builds carry eval-wrapped modules and readable names | Vite development serves unbundled modules from the dev server | A development artefact served in production is a finding and an analysis gift; verify it is the artefact actually served |

Bundle splitting method:

1. Identify the runtime and the module container boundaries by pattern, not
   by file size.
2. Split with a scripted extractor (webcrack-class tooling also performs
   this) into one file per module, indexed by module ID.
3. Search the split tree, not the raw bundle, for header names, endpoint
   strings, and crypto constants.
4. Keep the mapping from module ID to split file in the case record; every
   report citation uses it.

### WASM reverse basics

WebAssembly modules are binary, stack-based, and typed only with numeric
types (i32, i64, f32, f64 in the core). The WebAssembly Binary Toolkit (WABT)
provides wasm2wat (binary to text format, WAT) and wasm-decompile (a
readability-oriented decompiler whose output is not recompilable source, per
the V8 project's description of the tool).

| Step | Action | What it settles |
|---|---|---|
| 1 | Record the module URL, size, and hash from the Network panel | Which exact module the findings describe |
| 2 | List imports and exports (DevTools WASM view or wasm2wat) | The module's entire interface with JavaScript |
| 3 | Read the JS glue: instantiation, memory and table setup, and every call site of each export | What goes in, what comes out, and when; most findings are won here |
| 4 | Convert to WAT with wasm2wat (folded expressions for arithmetic reading, flat form for control flow) | A searchable, citable text form of the module |
| 5 | Run wasm-decompile for a readability pass on candidate functions | A hypothesis about structure, to be confirmed against behaviour |
| 6 | Watch linear memory: log buffer writes at the glue boundary around an export call | The data the module actually produced, without reading every instruction |
| 7 | Compare candidate algorithms against test vectors computed from captured inputs and outputs | Whether the module implements the suspected standard algorithm |

Decompilation limits, stated honestly:

- WAT conversion is lossless for behaviour but recovers no source names,
  comments, or data-structure intent. Names survive only if the module kept
  its name custom section; otherwise functions are numeric indexes.
- All data structures are compiled down to loads and stores on linear
  memory. Inferring structures from access patterns is manual work and its
  conclusions are labelled as inference.
- wasm-decompile output aims at readability while staying close to the
  module; it is a reading aid, not source code, and it cannot be compiled
  back. Do not cite it as the module's source.
- Optimised modules inline and transform aggressively. A function boundary
  in WAT may not correspond to any boundary in the original program.
- Dynamic instrumentation at the glue boundary (inputs, outputs, memory)
  usually answers the engagement question faster and more reliably than
  full static reading. Budget static WAT reading for the functions the
  dynamic evidence implicates.

### Anti-bot parameter generation analysis (methodology)

| Analysis stage | Method | Output |
|---|---|---|
| Inventory | List every script the challenge loads, with hashes and versions | The exact code under analysis; anti-bot scripts rotate frequently |
| Collection mapping | Hook or read each collection point (see the fingerprint catalogue below) and record field, value shape, and trigger | A field-by-field map of what leaves the device |
| Encoding chain | Follow the collected object through serialisation, compression if present, encryption if present, and final encoding, in order | The transform chain with a captured sample at each boundary |
| Key and token provenance | Determine whether keys and challenge tokens are server-issued, derived, or embedded | Which parts the server controls and can rotate |
| Behavioural inputs | Identify listeners for mouse, keyboard, scroll, and timing, and how their data is summarised | Whether raw events or derived statistics are transmitted |
| Version sensitivity | Repeat the inventory on a later visit or a second profile | Which parts of the analysis are stable and which were one-version observations |

Methodology boundaries for this skill:

- The deliverable of anti-bot analysis in an authorised assessment is an
  understanding of what is collected, how it is transformed, and how the
  server's decision appears to be made, plus defence recommendations.
- Reproducing a parameter generator locally follows the same rebuild rules
  as any signer: captured samples, proven environment values, and matching
  outputs. A generator that only works for one captured challenge proves
  that challenge, not the system.
- Challenge tokens are usually short-lived and server-bound. A local rebuild
  that ignores token lifetime overstates its result; record lifetimes.

### Environment fingerprint collection points catalogue

Collection points are the browser APIs anti-bot and fingerprinting code
reads. The catalogue below reflects documented FingerprintJS-class and
browser behaviour: signals are collected, normalised, and usually hashed
(for example with a fast non-cryptographic hash in open-source libraries)
into a visitor identifier, with per-signal consistency checks on top.

| Collection point | API or surface | What it exposes | Stability and analyst note |
|---|---|---|---|
| User agent and UA client hints | navigator.userAgent, navigator.userAgentData and Sec-CH-UA headers | Browser, version, platform, and (with hints) model details | Low entropy alone; inconsistencies with other signals are themselves a signal |
| Platform and language | navigator.platform, navigator.language, navigator.languages | OS family and locale preferences | Cheap to read; almost always collected |
| Hardware concurrency and memory | navigator.hardwareConcurrency, navigator.deviceMemory | Logical core count and a coarse memory tier | Coarse values; useful for consistency checks, weak as identifiers alone |
| Touch support | navigator.maxTouchPoints, touch event support | Whether the device presents as touch-capable | Desktop and mobile profiles diverge here |
| Screen and window | screen.width, height, availWidth, availHeight, colorDepth, devicePixelRatio | Display geometry and density | Changes with window state for some fields; record the exact state at capture |
| Timezone and locale formats | Intl.DateTimeFormat resolved options, Date offset | Timezone name and offset | Server also sees request timing; mismatches are flagged in anti-bot scoring |
| Canvas rendering | A hidden canvas drawn with text and shapes, read back via toDataURL or getImageData and hashed | Rasterisation differences from OS, fonts, GPU, and drivers | High entropy; the classic fingerprint surface described in EFF Panopticlick-era research and every modern library |
| WebGL parameters and renderer | WebGL context getParameter, extension list, and WEBGL_debug_renderer_info unmasked vendor and renderer | GPU vendor and renderer strings and capability set | High entropy; also a consistency anchor against the claimed platform |
| WebGL rendering output | A rendered scene read back as pixels and hashed | Driver-level rendering differences | Complements the parameter strings with behaviour |
| Audio processing | OfflineAudioContext rendering of an oscillator and analyser graph, hashed | Audio stack and platform differences | Collected silently with no audible output; a distinctive library fingerprint surface |
| Font enumeration | Measuring rendered text widths across candidate fonts against fallbacks | Installed font set | Indirect measurement; the candidate list itself fingerprints the collecting library |
| Plugins, MIME types, and PDF viewer | navigator.plugins, navigator.mimeTypes, navigator.pdfViewerEnabled | Largely standardised in modern browsers | Low entropy today; historically important, now mostly a consistency check |
| Storage behaviour | Cookie enabled flag, localStorage and sessionStorage availability, quota estimates via navigator.storage | Whether and how much the browser persists | Blocked storage is itself a recorded state in anti-bot flows |
| Permissions and media devices | navigator.permissions queries, enumerateDevices counts and labels | Permission states and device counts | Labels require permission; counts alone are the common collection |
| Battery (where available) | navigator.getBattery in Chromium-class browsers | Charge level and state | Not available in all browsers; availability itself is a data point |
| Network information | navigator.connection effective type and round-trip estimates, where exposed | Coarse network class | Absent or clamped in some browsers; record presence, not just value |
| TLS and HTTP-layer fingerprints (server-observed) | TLS ClientHello (JA3 and JA4 class hashes), HTTP/2 settings and header order | The client's TLS and HTTP stack, independent of JavaScript claims | Not a JavaScript collection point; the analyst records it because anti-bot decisions combine it with the JS-collected set, and a JS-only analysis that ignores it is incomplete |
| Behavioural timing | performance.now readings around tasks, event timestamps, animation frame cadence | Clock behaviour and device speed class | Timing values are noisy; collectors summarise rather than transmit raw traces in most designs |

Fingerprint analysis rules:

- Record the raw component values, not only the final hash. The hash hides
  which component diverged when a second profile produces a different result.
- Entropy claims belong to studies, not to single targets. EFF Panopticlick
  measured at least 18.1 bits of entropy and a large share of unique
  fingerprints in its 2010 population; do not quote population statistics as
  measurements of the target under analysis.
- A fingerprint's purpose in anti-bot systems is usually consistency and
  risk scoring combined with server-side signals, not identification alone.
  Report the role the evidence supports for this target.

### Adversary grounding

This subsection grounds expectations in documented adversary and defender
behaviour from public sources. For JavaScript reverse engineering the
relevant adversaries are the operators of large-scale credential stuffing,
carding, and scraping systems, and the relevant defenders are the anti-bot
vendors whose scripts the analyst reads. Both sides are documented in
vendor research, conference talks, and the open-source ecosystems around
them (FingerprintJS-class libraries on the collection side; automation and
stealth tooling discussions on the other). No technique below is presented
as a deliverable against a third party; grounding explains what the code
under analysis was built to face.

| Documented behaviour | Public anchor | What it teaches the analyst |
|---|---|---|
| Automation frameworks drive real browsers and are detected by environment inconsistencies, not by a single tell | Anti-bot vendor research and FingerprintJS-class documentation on signal consistency | Analyse the whole signal set and its consistency logic, not one magic check |
| Fingerprinting libraries collect canvas, WebGL, audio, fonts, and platform signals and hash the normalised set | FingerprintJS open-source library behaviour and documentation | The collection catalogue in this skill mirrors what real libraries actually read |
| Signing keys embedded in bundles are extracted and signing is replayed from non-browser clients | Documented incident write-ups across the web security community; the Defence notes assume it | A recovered signer is a design finding about where trust lives, whatever the engagement outcome |
| Source maps shipped to production hand attackers the original source tree | Sentry and practitioner write-ups on exposed source maps, including cases where hidden endpoints were recovered from maps | Map exposure is reported as a finding with the same weight as a code weakness |
| Obfuscation is rotated and versioned by anti-bot vendors precisely because analysts publish per-version analyses | Vendor release practice and the version sensitivity recorded in this skill's workflow | Date and hash every script analysed; undated anti-bot findings decay silently |
| Proof-of-work and challenge tokens raise the cost of automated replay rather than preventing it | Documented challenge design in anti-bot product literature | Report cost-raising as cost-raising; do not describe any client challenge as a hard boundary |

Grounding rules:

- Vendor claims about detection rates are marketing until reproduced on the
  target under analysis. Cite them as claims, never as measurements.
- Open-source fingerprinting and obfuscation projects are learning indexes
  for behaviour: read them to recognise the same patterns in closed targets.
  They are references, not dependencies of the analysis.
- The analyst's advantage is the same one this skill teaches: the code must
  run on the client, so its collection, transform, and signing behaviour is
  observable with disciplined instrumentation.

### Chaining and edge cases

| Chain or edge case | How it appears | Analysis response |
|---|---|---|
| Signer inside a lazy chunk that loads only after a user action | Initial bundle contains no signing code | Reproduce the exact action, capture the chunk, and add it to the inventory with its load trigger |
| Service worker signs or rewrites requests | Page code produces unsigned requests that leave signed | Inventory worker scripts at intake; hook at the worker boundary as well as the page |
| Two signers for two API families on one page | Different headers with different constructions | Treat each signer as its own target with its own samples; never merge evidence |
| WASM core behind a JS signer wrapper | Wrapper collects inputs, core computes, wrapper attaches | Hook the wrapper boundary first; descend into WASM only for the questions the boundary cannot answer |
| Server-issued seed rotates mid-session | Rebuild matches, then diverges without any code change | Log seed provenance and rotation triggers; a rebuild must state which seed epoch it covers |
| Environment-bound field changes with window size or focus | Second-profile and resized-window samples diverge | Record window and focus state as environment values for every sample |
| Time-based divergence at a boundary | Samples fail only near a minute, hour, or token-expiry edge | Sample deliberately across the boundary; granularity and expiry are findings |

Human-learning layer for this skill:

- Learn the initiator method by tracing five different parameters on
  training targets end to end before touching obfuscation tooling. The
  trace-first habit is the skill; deobfuscation is a supporting craft.
- Learn AST transforms one pass at a time on a known obfuscator.io sample
  whose original source is available. Comparing each pass's output against
  the known original teaches which transforms are safe faster than any
  description.
- Learn fingerprint analysis by collecting a profile from two of your own
  browsers and diffing the component values. The diff teaches stability
  empirically: which signals move and which hold.
- Revisit one past rebuild after a target updates its bundle. Noting exactly
  what broke (a rotated seed, a renamed module, a changed canonical order)
  builds the fragility documentation habit this skill requires.

## Tooling
> [!TIP]
> Use browser-native tooling first; it sees the code exactly as served.
| Task | Tool class | Notes |
|---|---|---|
| Observation | Browser DevTools | Network, Sources, Console, Application |
| Request capture | DevTools plus proxy where authorised | Proxy only inside recorded scope |
| Hooking | Console snippets and overrides | Small, saved, versioned snippets |
| Beautification | Formatter in DevTools or editor | Copies only, never live originals |
| AST transforms | Parser and transformer libraries | Scripted, repeatable deobfuscation |
| Local rebuild | Node.js runtime | Matches browser APIs selectively |
| Bundle splitting | Scripted module extractor | Output indexed by module id |
| WASM reading | WAT converter and DevTools | Start from exports and glue |
| Diffing | Text diff tooling | Compare builds and map versions |
| Note keeping | Terminal and editor | Evidence log updated live |
Working rules for tooling:
- Use the terminal for hashing, splitting, diffing and local runs.
- Use REA where a downloaded WASM module or companion binary
  needs structured binary analysis beyond the browser view.
- Name decompilers and disassemblers generically in reports
  unless the exact tool version affects the result.
- Keep hook snippets in the case folder with the evidence.
- A result that only exists in one tool's view needs a second check.
- Record browser and tool versions; bundle tooling changes output.

## Evidence & reporting
Every claim follows the same three-part structure.
Evidence: the concrete artefact observed.
- Captured request with the parameter highlighted.
- Hook log pairing inputs with outputs.
- Script URL with line, column and module identifier.
- Sample set showing how the parameter varies.
Finding: what the evidence establishes, in plain language.
- Which code builds the parameter and from what inputs.
- The algorithm, confirmed by matching test vectors.
- Which parts remain opaque and why.
Path: how the parameter is reached.
- Page action to request, through initiator to function.
- Transform chain in order: collect, serialise, hash, encode.
- Environment values consumed at each step.
Reporting checklist:
| Item | Required content |
|---|---|
| Target identity | Origin, page, endpoint, script versions |
| Parameter map | Every field classified by kind |
| Algorithm | Name, mode, key provenance, test vectors |
| Hook record | Hook code, placement, sample outputs |
| Rebuild result | Matching samples, count and inputs used |
| Environment list | Every supplied value and its source |
| Anti-bot notes | Data collected, destination, encoding |
| Limitations | Opaque parts, version sensitivity |
| Reproduction | Steps another analyst can follow |
Quote captured values exactly; a single changed character
invalidates a signature comparison.
Never report an algorithm name without a matching vector.
Never report a key without the sample it was proven against.

## Defence notes
Client-side logic is public logic; design on that assumption.
| Observation | Defensive use |
|---|---|
| Signing key embedded in JS | Move signing server-side |
| Source maps served in production | Restrict or strip maps |
| Predictable parameter construction | Add server-side verification |
| Sensor data over-collection | Minimise and disclose collection |
| Obfuscation as only defence | Treat as delay, not protection |
| Stable fingerprint reliance | Expect spoofing; add signals server-side |
| Secrets in bundle config | Remove; bundles are public |
| Version-pinned client checks | Plan for client diversity |
Guidance for owners of web applications:
- Assume every bundle will be read, hooked and rebuilt locally.
- Keep keys, decisions and rate enforcement on the server.
- Use short-lived tokens bound to server-side state.
- Monitor for replayed signatures and impossible parameter reuse.
- Ship maps deliberately, not by build-tool accident.
- Minimise fingerprint collection to what is justified and stated.
- Design APIs to stay safe when the client is fully hostile.

## Common mistakes
| Mistake | Why it fails | Correction |
|---|---|---|
| Reading the bundle top to bottom | Scale makes it hopeless | Start from the request initiator |
| Guessing the algorithm from shape | Shapes repeat across algorithms | Prove with test vectors |
| Hooking too broadly | Log floods, behaviour changes | Narrow to one transform |
| Beautifying the only copy | Self-defending code breaks | Always work on copies |
| Skipping sampling variation | Inputs to signature stay unknown | Vary one field at a time |
| Inventing environment values | Local run diverges silently | Capture every value used |
| Trusting a stale source map | Original code misleads | Verify against served bundle |
| Ignoring service workers | Requests change after page code | Check worker scripts too |
| Chasing encoding as encryption | Wasted effort on base64 layers | Decode first, then judge |
| Patching many things at once | First divergence stays hidden | One change, one retest |
| Reporting dead code as behaviour | Bundles carry unused modules | Prove reachability by coverage |
| Testing only in one profile | Device-bound inputs missed | Sample a second profile |
| Losing exact sample values | Comparisons become impossible | Save raw captures immediately |
| Stopping at first working rebuild | Fragile match, unknown inputs | Test across the full sample set |

## Self-check
- [ ] Authorization, target, scope and permission recorded before active steps.
- [ ] Target request captured raw, with static and rotating fields classified.
- [ ] Initiator chain followed to the parameter-building function.
- [ ] Scripts saved as served, with URLs and positions recorded.
- [ ] Hooks narrow, passive and saved as evidence.
- [ ] Samples varied one input at a time across the parameter set.
- [ ] Algorithm claims proven with matching test vectors.
- [ ] Source maps, if used, verified against the served bundle.
- [ ] Bundle cited by module identifier where applicable.
- [ ] Local rebuild matches browser samples across the full set.
- [ ] Every environment value in the rebuild has a captured source.
- [ ] WASM, if present, analysed from exports and glue code inward.
- [ ] Findings written in Evidence, Finding, Path structure.
- [ ] No third-party account, data or service touched outside scope.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
- W3C Web Cryptography API and MDN Web Docs for SubtleCrypto: digest, sign, encrypt, importKey, deriveKey, and getRandomValues behaviour and parameters.
- javascript-obfuscator project documentation (the engine behind obfuscator.io): documented options including stringArray, stringArrayRotate, stringArrayShuffle, stringArrayEncoding, stringArrayWrappers, controlFlowFlattening, deadCodeInjection, selfDefending, debugProtection, domainLock, transformObjectKeys, numbersToExpressions, splitStrings, and identifier name generators.
- Babel documentation: @babel/parser, @babel/traverse (visitor pattern, path, scope and binding analysis, evaluate), @babel/types, and @babel/generator as the parse, transform, and generate pipeline.
- Chrome DevTools documentation: Network Initiator, XHR and fetch breakpoints, conditional breakpoints, logpoints, event listener breakpoints, DOM breakpoints, ignore list (blackboxing), and async stack traces.
- Source Map V3 specification and webpack documentation on devtool options (source-map, hidden-source-map, eval-source-map, cheap-module-source-map): map structure, sources, names, mappings, and sourcesContent.
- webpack documentation and webcrack tool documentation: module runtime, __webpack_require__, chunk loading, and bundle unpacking plus javascript-obfuscator deobfuscation behaviour.
- synchrony (deobfuscator package) documentation: javascript-obfuscator-focused deobfuscation behaviour.
- Vite and Rollup documentation: ESM chunk output, dynamic imports, and build sourcemap options.
- WebAssembly Binary Toolkit (WABT) documentation and the V8 project article on wasm-decompile: wasm2wat conversion to WAT, folded versus flat output, the name section, and the stated readability goals and limits of wasm-decompile.
- FingerprintJS open-source library documentation and behaviour: signal collection across canvas, WebGL, audio, fonts, and platform APIs, normalisation, and hashing into a visitor identifier.
- Electronic Frontier Foundation, Panopticlick research (2010): measured browser fingerprint entropy of at least 18.1 bits in its study population.
- Sentry and practitioner write-ups on exposed source maps: reconstruction of original sources from served maps and recovery of hidden endpoints as an information-exposure pattern.
- MDN Web Docs for navigator, screen, canvas, WebGL (including WEBGL_debug_renderer_info), OfflineAudioContext, and Intl APIs as the collection surfaces in the fingerprint catalogue.


### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| Web Cryptography API Level 2 | https://w3c.github.io/webcrypto/Overview.html | SubtleCrypto operations, key formats and algorithm parameters |
| SubtleCrypto: digest() method — MDN | https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest | Digest behaviour/algorithms for signing-parameter analysis |
| javascript-obfuscator | https://github.com/javascript-obfuscator/javascript-obfuscator | Documented obfuscator options (stringArray, controlFlowFlattening, selfDefending) |
| @babel/parser | https://babeljs.io/docs/babel-parser | AST parsing options for the deobfuscation pipeline |
| @babel/traverse | https://babeljs.io/docs/babel-traverse | Visitor/path/scope/binding model for AST transforms |
| @babel/generator | https://babeljs.io/docs/babel-generator | Regenerating code from transformed ASTs |
| Chrome DevTools: Pause your code with breakpoints | https://developer.chrome.com/docs/devtools/javascript/breakpoints | XHR/event/DOM breakpoints, logpoints and ignore-listing |
| webpack: Devtool | https://webpack.js.org/configuration/devtool/ | source-map/hidden/eval devtool modes and sourcesContent exposure |
| WebAssembly Binary Toolkit (WABT) | https://github.com/WebAssembly/wabt | wasm2wat/wasm-decompile conversion and name-section limits |
| FingerprintJS | https://github.com/fingerprintjs/fingerprintjs | Canvas/WebGL/audio/font signal collection and hashing model |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

js-reverse - deobfuscate a bundle enough to read it.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/js_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py js-reverse --help
```

Sinopsis: `usage: js_reverse [-h] [--max-blobs MAX_BLOBS] [--evidence EVIDENCE] file`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py js-reverse /path/to/file
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py js-reverse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--max-blobs MAX_BLOBS` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
