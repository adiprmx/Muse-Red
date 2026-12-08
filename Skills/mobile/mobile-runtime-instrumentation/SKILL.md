---
name: mobile-runtime-instrumentation
description: Runtime instrumentation of owned Android and iOS apps with Frida and Objection to test pinning, root and jailbreak detection, and in-app controls at proof-of-concept level.
---
# Mobile Runtime Instrumentation

> Observe and alter a running mobile app on an owned device to prove whether its runtime controls actually hold.

## Overview
Level: Advanced

Static review shows what an app was built to do. Runtime instrumentation
shows what it does when it is running, under conditions the tester controls.
A hook placed on a validation function, a network call, or a cryptographic
operation reveals the arguments, return values, and decision points that
never appear in a decompiled listing, and it lets the tester change one
value at a time to see whether a control fails open, fails closed, or was
never enforced at all.

This skill covers authorized proof-of-concept instrumentation on owned
devices and owned or licensed applications only. The goal is the smallest
demonstration that settles a question: one pinned connection that succeeds
through a test proxy after a bypass, one root check that returns clean on
a rooted lab device after its logic is neutralised, one key observed at
the moment the platform cryptography API receives it. It does not cover
instrumenting third-party apps on other people's devices, extracting real
user data, or building a redistributable bypass for production software.

Three layers structure the work:

- Attachment: how code reaches the target process. Options range from a
  server running on a rooted or jailbroken lab device, to a gadget library
  embedded in a repackaged test build, to a debugger-style attach where
  the platform permits it. Each has a different visibility and stability
  profile, and the choice is recorded as part of the evidence.
- Interception: which functions are hooked and why. Good targets sit at
  decision points: trust managers, certificate verifiers, root and
  jailbreak checks, anti-debug probes, biometric callbacks, and crypto
  entry points. Hooking everything produces noise; hooking the decision
  point produces a finding.
- Observation versus modification: passive observation logs values without
  changing behaviour and carries the least risk. Active modification
  changes a return value or argument to test a control, and every change
  must be reversible, scoped to the lab build, and logged.

Key concepts the tester must hold throughout:

- Process model: Android apps run managed code over a runtime with native
  libraries beneath; iOS apps run native and Swift code with Objective-C
  bridging in places. The hook must match the layer where the decision
  actually happens, not the layer that is easiest to reach.
- Load timing: a check that runs once at startup can only be tested if
  the hook is installed before it executes. Spawn-time instrumentation
  and attach-time instrumentation answer different questions.
- Detection interplay: the instrumentation itself is detectable. A result
  that says the app behaved differently under instrumentation may be a
  finding about detection, not about the control under test.
- State separation: lab accounts, lab data, and lab backends only. Values
  observed in the lab prove how the app handles values; they are never
  evidence about real users.

A finding is complete only when the target build, device state, attachment
method, hook point, observed values, and the effect of any modification
are all recorded together. A screenshot of a bypassed screen without the
hook and the build identity is a claim, not evidence.

Relationship to neighbouring work: static analysis selects the hook
targets and explains what a function was meant to do; network testing
confirms what actually left the device. This skill sits between them,
proving behaviour inside the process at the moment of decision.

## When to use

Use this skill when any of the following applies during an authorized
assessment:

- Certificate pinning is claimed and the client wants behavioural proof
  that a test proxy is refused before a bypass and accepted after it,
  or the reverse after remediation.
- Root or jailbreak detection is a stated control and its coverage needs
  testing: which signals it checks, whether one missed signal defeats
  it, and whether the app fails closed when detection fires.
- Anti-debug, emulator, or tamper checks need verification on a real lab
  device rather than acceptance from a design document.
- Cryptographic behaviour is in question: key origin, key storage, mode
  and padding choices, or whether keys and plaintext pass through
  platform APIs in observable form.
- Local authentication behaviour needs testing: biometric fallback,
  re-authentication triggers, and what the app releases before and after
  the authentication callback succeeds.
- Sensitive logic runs client-side and the assessment must show whether
  values such as prices, entitlements, or feature flags can be altered
  at runtime and accepted by the backend.
- A previous finding needs retesting on a fixed build with the same
  hooks to show the control now holds.

Do not use this skill as the primary method when:

- No owned device or test build is available and permission covers only
  store binaries on third-party hardware.
- The question is purely about backend authorisation; runtime changes
  that the server correctly rejects are a server success, not a client
  finding, and should be reported as such.
- The app processes real user data on the test device and no lab account
  or wiped device alternative exists; stop and renegotiate the setup.
- The engagement forbids repackaging or resigning; gadget-based methods
  are then out of scope and server-based methods must carry the work.

## Authorization & scope

Gate: before any active step, record the target, the scope, and the
permission. Do not attach, spawn, repackage, or proxy traffic until this
record exists.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | App name, package or bundle identifier, exact version and build, source of the binary |
| Scope | Devices, accounts, backends, and techniques approved: attach, spawn, gadget, proxying, modification |
| Exclusions | Apps, accounts, data classes, and techniques explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and evidence the app and device are owned or licensed for testing |
| Device state | Device model, OS version, rooted or jailbroken status, lock state, and owner |
| Accounts | Lab accounts and test data to be used, and their owners |
| Data handling | What may be logged, how logs and dumps are stored, and destruction at close |
| Backend | Lab or staging backend identity; confirmation that production is in or out of scope |
| Safety limits | No persistence, no redistribution of modified builds, no testing on devices carrying real user data |
| Stop conditions | App instability affecting the device, unexpected real data in logs, or detection behaviour that alters device state |
| Contacts | App owner, device owner, and escalation contact |

Additional rules for this skill:

- Owned devices and apps only: the device, the app licence, and the
  accounts must all be the client's or the lab's. Borrowed devices and
  sideloaded third-party apps are out of scope by default.
- Lab data only: create test records whose loss or exposure is harmless.
  If a real value appears in a log incidentally, stop, do not record its
  value, and follow the engagement's handling rule.
- Modified builds never leave the lab: repackaged or resigned test builds
  are evidence artefacts, stored as agreed and destroyed at close. They
  are never installed on anyone else's device.
- Bypass is a test method, not a deliverable: scripts that defeat a
  control are shared only inside the engagement, for retesting, and the
  report describes them by target and effect rather than as a product.
- One change at a time: when several controls interact, modify one hook
  at a time so the result can be attributed to a single control.

## Workflow

1. Scope confirmation: complete the authorization record, naming the
   exact build, device, accounts, backend, and approved techniques.
2. Environment build: prepare the lab device in the recorded state
   (stock, rooted, or jailbroken as the test requires), install the
   unmodified target build, and confirm it behaves normally first.
3. Baseline capture: run the app without instrumentation. Record normal
   network behaviour, normal response to a test proxy, and normal
   behaviour on the lab device state, so later differences are visible.
4. Static triage for targets: from the binary and any available source
   or prior analysis, list candidate decision points: pinning, root or
   jailbreak checks, anti-debug, crypto calls, and auth callbacks.
   Rank them by the question each one answers.
5. Attachment selection: choose server-based attach or spawn, or an
   embedded gadget in a test build, based on device state and scope.
   Record why the method fits and what it cannot show.
6. Hook design: write the smallest hooks that observe the ranked decision
   points. Log inputs, outputs, and call timing. Avoid broad tracing
   except as a short discovery step with a defined stop.
7. Passive observation run: execute the agreed user journeys under
   observation only. Confirm the hooks fire, the app stays stable, and
   the logged values match the lab actions performed.
8. Control test, pinning: attempt the test proxy connection before any
   bypass, record the failure mode, then apply the bypass hook and
   record whether the same connection succeeds and what traffic shows.
9. Control test, platform checks: exercise root, jailbreak, emulator,
   and anti-debug checks in the recorded device state. Note which
   checks fire, which are absent, and what the app does in response:
   warn, degrade, block, or exit.
10. Control test, modification: where scope allows, change one return
    value or argument per test (a check result, a flag, a validated
    amount) and record whether the app and the backend accept it.
    Revert the change before the next test.
11. Crypto and storage observation: trigger the agreed operations and
    record algorithms, modes, key origins, and storage locations as
    observed at the API boundary. Do not exfiltrate values beyond the
    lab log, and redact lab secrets in the report itself.
12. Negative and retest runs: repeat key tests with hooks removed and,
    for fixed builds, with the same hooks applied, to show the control
    state changed rather than the test.
13. Teardown: remove servers, gadgets, proxy settings, test CAs, and
    modified builds. Restore the device to its recorded starting state
    or wipe it per the authorization record.
14. Evidence packaging: assemble hook scripts, logs, proxy captures,
    build identities, and device state into findings using the
    Evidence to Finding to Path structure in the reporting section.

## Techniques

The tables below name variants, the conditions each needs, the signals
that confirm success, and the edge cases that most often produce false
conclusions. All tests use lab devices, lab accounts, and lab backends.

### Attachment and injection

How code reaches the process decides what can be seen and how stable
the session is. Record the method for every run.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Server attach to running process | Rooted or jailbroken lab device; server running; app already started | Process enumerated; hook fires on the next triggering action | Startup-only checks already executed and cannot be observed this run |
| Server spawn with early hooks | Same device state; app can be launched by the tooling | Hooks log before the first network or check call completes | Some protections detect spawn gating itself; a refusal here is a detection result, not a failure of the test |
| Gadget in repackaged test build | Repackaging and resigning in scope; test build installable | App starts with the gadget waiting or loading a script; hooks fire without a server | Signature and integrity checks may block the build; that block is reportable, but it also means runtime claims need another method |
| Debugger-style attach | Platform and build permit debugging; debuggable flag or jailbroken state | Breakpoints or watches hit at the target function | Release builds usually refuse; do not treat refusal as a security control unless the design claims it |
| Attach after proxy-only setup | No instrumentation yet; proxy and test CA configured | Baseline refusal or acceptance recorded cleanly | A baseline taken with a CA already trusted can mask pinning; record trust state exactly |

Technique notes:

- Prefer spawn when the question concerns startup checks, and attach
  when the question concerns a later user journey.
- Note architecture and runtime versions in the log; a hook that works
  on one build or ABI may silently miss on another.

### Observing managed and native code

Android and iOS expose different layers. The hook must sit where the
decision is made, which may be below the layer that is easiest to script.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Managed method hook on Android | Target logic in Java or Kotlin; class and method identified | Hook logs arguments and return value on the agreed action | Obfuscation renames symbols; overloads require exact signatures or the hook attaches to nothing |
| Native function hook | Decision in a native library; export or offset identified | Interceptor logs entry and exit for the target call | Stripped or inlined functions may have no clean hook point; absence of a hit does not prove absence of the check |
| Objective-C or Swift method hook on iOS | Class and selector or Swift symbol identified | Hook logs invocation and result during the journey | Swift-only logic may bypass the Objective-C layer entirely; test both layers before concluding coverage |
| Constructor and static-init observation | Check runs during class loading or library initialisation | Early hook logs before any user interaction | Requires spawn-time setup; attach runs will miss it and must not be reported as a negative |
| Broad trace for discovery | Unknown hook targets; short, bounded run agreed | Trace reveals the call sequence that contains the decision point | Tracing is noisy and can change timing; use it to find targets, then replace it with precise hooks for evidence |

Technique notes:

- Verify every hook with a positive trigger: perform the action that
  must call it and confirm the log line appears. A silent hook is an
  unproven hook.
- Log the thread and timestamp where timing matters, such as checks
  that race against a timeout.

### Certificate pinning bypass as a test method

Pinning bypass is used here to reach the traffic inspection stage, and
to prove whether pinning exists at all. Both directions are findings.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Hook the platform trust manager | App uses the standard platform verification path | Proxy connection refused before the hook and accepted after it; traffic visible for lab actions | Apps with a second, custom check still refuse; record the layered result rather than forcing further bypass blindly |
| Hook a bundled network library verifier | App pins inside a common HTTP library rather than the platform | Library hook changes the verification result; proxy session establishes | Library version changes hook points between builds; re-verify per build |
| Hook hostname verification only | Chain is trusted via the test CA but name check fails | Name check hook alone restores the session | Conflating name and chain failures hides which control was weak; test them separately |
| Native pinning hook | Pins compared in native code, often over a bundled TLS stack | Native hook logs the comparison and its result flips under the test hook | Managed-layer bypasses appear to do nothing; that mismatch is the signal to look natively |
| Configuration-level bypass for test builds | Debuggable or test build honours a network security configuration | Proxy works with configuration alone, no hooks | A release build honouring the same configuration is itself a finding; a test build doing so is expected |
| No bypass needed | App accepts the test CA with no hooks | Full lab traffic visible immediately | This is a clean negative for pinning; report it directly, with the trust state recorded |

Technique notes:

- Always record the pre-bypass failure precisely: error type, layer,
  and whether the app showed the user anything.
- Traffic seen after a bypass proves what the app sends; it does not
  by itself prove the backend trusts it. Pair with server-side checks
  where authorisation is the question.
- Remove the test CA and proxy settings at teardown and verify normal
  connections succeed without them.

### Root and jailbreak detection testing

Detection quality is measured by coverage and response, not by whether
a single well-known bypass script changes one result.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| File and path presence checks | Detector looks for known binaries, apps, or writable paths | Hook or filesystem view shows which paths are probed; result flips when one path state changes | Detectors probing many paths may weight them; flipping one may not change the verdict |
| Package and application enumeration | Detector lists installed packages or apps | Enumeration call logged with its result set | Newer platform versions restrict visibility; a detector blinded by the platform is different from one defeated by the tester |
| System property and build tag checks | Detector reads device properties for test or debug indicators | Property reads logged; verdict follows the lab device state | Emulators and lab devices share indicators; separate emulator detection from root detection in the report |
| Native syscall and filesystem checks | Detection implemented below the managed layer | Native hooks show direct probes that managed hooks miss | Managed-layer bypass alone leaves the verdict unchanged; that is evidence of layered detection |
| Runtime integrity and hook detection | Detector looks for instrumentation servers, loaded libraries, or altered code | Detector fires when tooling is present and clears when it is removed | A detector that fires on the lab setup but not on a stealthier setup has a measurable limit; describe the setup exactly |
| Server-side device attestation | Backend requires a platform attestation result | Client-side bypass alone does not produce an accepted attestation | Attestation shifts the finding to the backend check; verify the server actually enforces the result |

Technique notes:

- Test response as well as detection: a warning that can be dismissed,
  a degraded mode, and a hard block are different controls.
- Test each signal family independently before testing them together,
  so the report can say which families the app covers and which it
  misses entirely.

### Anti-debug, emulator, and tamper checks

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Debugger presence checks | App queries debugger state or tracer status | Query logged; app behaviour changes between attached and unattached runs | The instrumentation itself may register as a debugger; distinguish tool artefacts from deliberate checks |
| Timing checks | App compares execution time across a sensitive section | Sensitive section identified; timing values logged in both states | Device load creates false positives; repeat runs before claiming a timing check exists |
| Emulator heuristics | App reads hardware, sensor, or telephony indicators | Indicator reads logged; verdict differs between emulator and hardware | Lab hardware with missing sensors can resemble an emulator; confirm on a second device where possible |
| Signature and installer verification | App verifies its own signature or install source | Verification call and result logged; repackaged build treated as recorded | A gadget build failing this check proves the check, not a bypass failure |
| Code integrity checks | App hashes or verifies its own executable regions | Check fires on the modified test build and passes on the stock build | Checks running only at install or first launch need a fresh-install run to observe |

Technique notes:

- Run every such test twice: once on the cleanest lab setup available
  and once under instrumentation, and report both outcomes.
- A check that crashes the app under test may be a deliberate response
  or a defect; record the behaviour without assuming intent.

### Cryptography and key handling observation

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Platform crypto API hook | App uses the standard cipher, hash, or key agreement APIs | Algorithm, mode, and key origin logged at call time for lab operations | Custom or bundled cryptography bypasses platform hooks; a silent API is a coverage limit, not proof of no crypto |
| Key generation observation | App generates keys during setup or login | Generation call logged with parameters and storage destination | Keys generated once need a fresh install or cleared state to observe |
| Keystore and keychain inspection | Keys or secrets stored in platform protected storage | Listing shows aliases and protection properties without exposing real secrets | Access controls differ per entry; record per-entry protection, not a blanket statement |
| Randomness source check | App generates nonces, salts, or tokens locally | Source API logged; outputs across runs show expected variability for lab data | Do not judge entropy from a handful of samples; report the source used, which is the verifiable fact |
| Encrypted storage decryption point | App encrypts local data with an app-held key | Hook at the decrypt call shows when the key is present in memory during lab use | Memory presence during use is normal; the finding, if any, is key origin, lifetime, or storage, stated precisely |

Technique notes:

- Redact lab key material in reports; the evidence is the algorithm,
  mode, origin, and storage, referenced to the log, not the value.
- Distinguish keys the user controls, keys the device protects, and
  keys hardcoded in the binary; each carries a different risk.

### Local authentication and sensitive-action gating

| Variant | Conditions | Confirming signals | Edge Cases |
|---|---|---|---|
| Biometric callback hook | App gates an action on a biometric or device credential prompt | Success and failure callbacks logged; gated content released only after success in the clean run | Simulating success with a hook proves the gate is client-side only if the backend also accepts the released action; test both |
| Fallback behaviour test | Biometric unavailable or failed on the lab device | App offers the recorded fallback: PIN, password, or denial | A fallback weaker than the primary gate defines the real strength of the gate |
| Re-authentication trigger test | Sensitive actions performed at intervals after login | Each trigger point logged; actions before the trigger use the existing session as designed | Screens reachable without triggering the gate, via deep links or restored state, are the common gap |
| State restoration test | App killed and restored after authentication | Restored state recorded; gated content requires or skips re-authentication as observed | Platform state restoration differs between OS versions; record the version |

Technique notes:

- Prove gating at the backend where the action has server effect; a
  screen that opens but cannot act is a lower severity than an action
  that completes.
- Record lockout and retry behaviour for failed attempts using lab
  accounts only.

### Traffic and backend interaction under instrumentation

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Request and response logging at the app layer | Hooks on the app HTTP stack | Full lab requests logged even where proxying is blocked | App-layer logging may miss other channels such as websockets or native sockets; inventory channels separately |
| Websocket and streaming channel test | App uses persistent connections | Channel setup and lab messages observed at hook or proxy | Pinning and framing differ per channel; do not generalise from the REST result |
| Token handling observation | App stores and attaches session or refresh tokens | Storage location and attachment points logged for lab tokens | Token values are redacted; the finding is storage and transmission behaviour |
| Client-side validation alteration | A validated value changed by hook before submission | Backend accepts or rejects the altered lab value, recorded from its response | Acceptance proves missing server validation; rejection is a control success and is reported as such |

## Tooling

Tooling supports the workflow; no tool output is itself a finding. The
app behaviour and, where relevant, the backend response are the evidence.

| Category | Tooling concepts | Use in this skill |
|---|---|---|
| Instrumentation framework | Frida client and server or gadget, with JavaScript agents for managed and native hooks | Attachment, spawning, and all runtime hooks |
| High-level exploration shell | Objection-style interactive tooling built on the instrumentation framework | Quick environment inspection, storage listing, and standard bypass toggles for comparison |
| Static triage | Decompilers and disassemblers for managed and native code, manifest and plist inspection | Selecting hook targets and confirming signatures |
| Proxy | HTTP and TLS proxy with per-app certificate generation and full logging | Pinning tests and traffic evidence |
| Device tooling | Platform device bridges for install, log capture, file inspection, and process listing | Build management, log collection, and teardown verification |
| Storage inspection | SQLite and plist viewers, keystore and keychain listing concepts | Local storage and protected storage findings |
| Script management | Versioned hook scripts with the build hash recorded per script | Reproducible retests on fixed builds |
| Log handling | Timestamped session logs with lab data redaction | Evidence chain from action to observation |

Tool discipline:

- Record tool and framework versions, device OS version, and target
  build together; hook behaviour is sensitive to all three.
- Keep one script per question. A combined mega-script that bypasses
  everything at once destroys attribution between controls.
- Verify each script on the stock lab run before the control test, so
  a script error is not mistaken for an app defence.
- Treat all logs as sensitive from creation: they contain lab secrets
  and app internals, and are stored and destroyed per the record.

## Evidence & reporting

Report every finding in the chain Evidence -> Finding -> Path.

Evidence: the artefacts that prove the fact.

- Build and device identity: app version and build hash, device model,
  OS version, and recorded device state for each run.
- Hook scripts used, with the exact target class, method, or function
  and the change each script makes.
- Timestamped logs showing the lab action, the hook firing, the values
  observed, and the app or backend response.
- Proxy captures for pinning tests showing refusal before the bypass
  and the lab session after it, with trust state recorded.
- Baseline logs from the uninstrumented run for comparison.

Finding: the precise statement of weakness.

- Name the control, the build, and the observed behaviour in one
  sentence. Example shape: "On build X, the release app accepts a
  proxy certificate after the standard trust-manager hook alone,
  showing pinning is implemented only in the managed layer and absent
  in the native transport used for login."
- State whether the result came from observation or modification, and
  what the single change was.
- Separate client behaviour from backend acceptance; report each half
  with its own evidence.

Path: how the weakness composes into risk.

- Chain the steps: obtain the required device or proxy position,
  apply the demonstrated technique, reach the data or action, and
  note where a real control, such as attestation or server validation,
  breaks the chain.
- State the lab-proven impact exactly: which lab data was visible or
  which lab action completed, and how impact would scale for real
  accounts using the same build, without asserting unproven access.
- Record detection: whether the app or backend logged, alerted on, or
  blocked the instrumented session, and how visible the method was.

Severity guidance:

- Backend-accepted alteration of a sensitive value, or a gate bypass
  that completes a real action, rates highest in this skill.
- Pinning absent or bypassed by a single standard hook rates by the
  sensitivity of the traffic it exposes on an untrusted network.
- Detection that warns but allows full use rates lower than detection
  that blocks, and both rate above no detection at all.
- Observation-only results, such as weak crypto parameters at the API
  boundary, rate by the data they protect and the feasibility of
  reaching the same values without lab device access.

## Defence notes

Defences are recorded so findings can be retested and effective
controls receive credit in the report.

| Weakness | Primary defences | Verification signal |
|---|---|---|
| Pinning absent or single-layer | Pin in the transport actually used, including native stacks; fail closed; plan pin rotation | Standard hooks on one layer no longer establish a proxy session |
| Root or jailbreak detection with gaps | Cover file, package, property, and native signal families; respond with blocking for high-risk actions; add server attestation | Single-signal changes no longer flip the verdict; attestation enforced server-side |
| Client-only gating | Require server validation for sensitive actions and values; bind actions to fresh authentication | Hook-simulated success opens the screen but the backend rejects the action |
| Weak crypto at the API boundary | Platform keystore-backed keys, modern modes, no hardcoded keys, keys scoped per purpose | Hooks observe strong parameters and hardware-backed key properties |
| Tokens in weak storage | Protected storage with access controls, short lifetimes, binding where supported | Storage inspection shows protected entries and expired lab tokens are refused |
| No tamper or integrity response | Signature and integrity verification with a server-visible result | Modified test builds are refused or reported, stock builds unaffected |
| Silent failure under instrumentation | Log control failures and attestation results server-side; alert on anomalies | Instrumented lab sessions appear in backend logs during retest |

Note the layering principle: a client control raises the cost of an
attack on the device; a server control decides whether that attack
matters. Reports should always state which of the two a finding
defeats, and credit the other where it holds.

## Common mistakes

- Testing a debug or repackaged build and reporting the results as if
  they came from the release build.
- Skipping the uninstrumented baseline, then attributing normal app
  behaviour to a hook or a bypass.
- Using a combined bypass script and claiming each individual control
  is weak, when only the combination was ever tested.
- Reporting a hook that never fired as proof that a check does not
  exist.
- Confusing a screen that opens after a simulated callback with an
  action the backend accepted.
- Observing traffic after a bypass and reporting the data exposure
  without noting the position and trust state the bypass required.
- Logging real user data because the lab device was not wiped or the
  lab account was not used.
- Leaving a test CA, proxy setting, server process, or modified build
  on a device that returns to normal use.
- Generalising from one Android or iOS build to the other platform,
  or from one OS version to another, without testing them.
- Treating emulator-only results as hardware results, especially for
  biometrics, keystore backing, and attestation.
- Publishing hook scripts or modified builds outside the engagement
  as a ready-made bypass for production software.
- Asserting a cryptographic weakness from algorithm names alone
  without the mode, key origin, and usage the hooks actually showed.

## Self-check

Before closing an engagement using this skill, confirm every item:

- [ ] Authorization record completed, naming build, device, accounts, backend, and techniques, before any attachment.
- [ ] Device and app confirmed owned or licensed for testing, in the recorded state.
- [ ] Uninstrumented baseline captured for network, proxy, and platform-check behaviour.
- [ ] Every hook verified with a positive trigger before its results were used.
- [ ] Pinning tested before and after bypass, with trust state and failure mode recorded.
- [ ] Root, jailbreak, emulator, and anti-debug checks tested per signal family and for response, not just detection.
- [ ] Modification tests changed one value at a time and backend acceptance was checked separately.
- [ ] Crypto observations record algorithm, mode, key origin, and storage, with lab secrets redacted.
- [ ] All runs used lab accounts and lab data; incidental real data, if any, handled per the record.
- [ ] Modified builds, test CAs, proxy settings, and servers removed at teardown and the removal verified.
- [ ] Findings written as Evidence -> Finding -> Path, separating client behaviour from backend acceptance.
- [ ] Effective controls credited where they blocked, detected, or limited a technique.
- [ ] No finding asserts access or impact beyond what the lab run proved.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
