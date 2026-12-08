---
name: js-reverse
description: Reverse engineer browser JavaScript for signing, crypto parameters, obfuscation and anti-bot logic; use for DevTools tracing, bundle analysis, hooks, source maps and WebAssembly basics.
---
# JavaScript Reverse Engineering
Trace browser JavaScript from network request back to the exact code that built its signed and encrypted parameters.

## Overview
Modern web applications move critical logic into the browser.
Request signing, parameter encryption, fingerprint collection
and anti-bot challenges all run as JavaScript the analyst can inspect.
The difficulty is not access but scale and deliberate obscurity.
Bundles run to hundreds of thousands of lines, names are mangled,
control flow is flattened, and the interesting function is rarely labelled.
This skill provides a disciplined route through that noise.
Observe first: find the request, then its initiator, then the code.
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
Authorization gate: before any active step, record the target,
the scope, and the permission relied upon, in writing.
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

## Tooling
Use browser-native tooling first; it sees the code exactly as served.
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
