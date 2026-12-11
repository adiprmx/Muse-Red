---
name: mobile-runtime-instrumentation
description: Runtime instrumentation of owned Android and iOS apps with Frida and Objection to test pinning, root and jailbreak detection, and in-app controls at proof-of-concept level.
---
# Mobile Runtime Instrumentation

> Observe and alter a running mobile app on an owned device to prove whether its runtime controls actually hold.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Static review shows what an app was built to do. Runtime instrumentation
shows what it does when it is running, under conditions the tester controls.
A hook placed on a validation function, a network call, or a cryptographic
operation reveals the arguments, return values, and decision points that
never appear in a decompiled listing, and it lets the tester change one
value at a time to see whether a control fails open, fails closed, or was
never enforced at all.

This skill covers authorized proof-of-concept instrumentation on owned
devices and owned or licensed applications only.

> **The principle:** The goal is the smallest demonstration that settles a question: one pinned connection that succeeds through a test proxy after a bypass, one root check that returns clean on a rooted lab device after its logic is neutralised, one key observed at the moment the platform cryptography API receives it.

It does not cover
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

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the
> permission. Do not attach, spawn, repackage, or proxy traffic until this
> record exists.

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

> [!TIP]
> Tooling supports the workflow; no tool output is itself a finding. The
> app behaviour and, where relevant, the backend response are the evidence.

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

## Frida architecture deep dive

Every hook in the later sections runs on this machinery. Understanding
which component sits where explains most "the hook never fired" and "the
app died on launch" failures, and the architecture itself is part of the
evidence: the attachment mode determines what the app could have detected.

### Components

Frida splits into a controller side and a target side:

- **frida-core** (controller side) runs on the workstation. The `frida`
  CLI, `frida-ps`, `frida-trace`, and the Python/Node bindings are all
  front-ends over it. It speaks to a device over USB (through the
  platform's USB multiplexing), over a network socket, or to a local
  process on the same host.
- **frida-server** (target side, privileged mode) is a daemon that runs
  on the device with root (Android) or jailbreak-level privileges (iOS).
  It enumerates processes, spawns targets, and injects an agent into
  them. One server serves many sessions.
- **frida-gadget** (target side, embedded mode) is the same agent core
  packaged as a shared library (`FridaGadget.dylib` on iOS,
  `libfrida-gadget.so` on Android) that is loaded into the app by the
  app itself — because a repackaged build links it, because the dynamic
  loader is told to preload it, or because another library in the app
  loads it. No server process exists in this mode.
- **The agent** is the code injected into the target process. It contains
  the Gum instrumentation engine (Interceptor, Stalker, Memory, Module
  APIs) and the language runtimes: the Java bridge on Android
  (`Java.use`, `Java.perform`), the Objective-C bridge on iOS
  (`ObjC.classes`), and optionally Swift and .NET bridges as separate
  components. JavaScript agents run on an embedded engine (QuickJS by
  default in current releases, V8 selectable at build time).

Communication between script and controller uses `send()` from the agent
and `rpc.exports` for controller-to-agent calls. A script that only logs
is using the one-way path; a script that waits for the tester to decide
(for example, hold a return value until a command arrives) needs the RPC
path and must be designed for it, because a blocked agent thread is a
blocked app thread.

### Server mode versus Gadget mode

| Property | frida-server | Frida Gadget |
|---|---|---|
| Device requirement | Root (Android) or jailbreak (iOS) | None beyond installing the repackaged build |
| Process footprint | Separate daemon process, default TCP port 27042 when networked, named binary on disk | A library inside the app process; no daemon, no listening port by default |
| Spawn capability | Full: can spawn any app the daemon's privileges allow | None: the gadget lives and dies with its host app |
| Attach capability | Any process the daemon can ptrace/inject | Only the host app |
| Persistence of config | Command-line flags at daemon launch | A `FridaGadget.config` file (JSON) beside the library controls listen/script/interaction behaviour |
| Detection surface | Daemon process, port, agent thread names, injected library mappings | Library mapping and config file inside the app; loader modifications in the binary |
| Typical use in this skill | Primary method on lab devices | Non-rooted/non-jailbroken lab devices, or when repackaging is in scope |

A minimal Gadget config that loads a script file on startup, used in a
repackaged lab build:

```json
{
  "interaction": {
    "type": "script",
    "path": "hooks.config",
    "on_change": "reload"
  }
}
```

With `"type": "listen"` instead, the gadget waits for a controller to
connect (`frida -H <device-ip>:27042 -n Gadget` style attachment against
the gadget's listener), which is the mode to use when the tester wants
interactive control without a server daemon.

### Attach versus spawn semantics

The distinction decides which code a hook can ever see:

- **Attach** (`frida -U -n <process-name>` or `-p <pid>`) injects into a
  process that is already running. Everything the app did before the
  injection — `Application.onCreate`, static initialisers, startup
  pinning handshakes, one-shot root checks — has already happened and
  cannot be re-observed unless the journey can be re-triggered. Attach
  answers questions about steady-state behaviour.
- **Spawn** (`frida -U -f <package>`) starts the process suspended,
  injects the agent, installs the script, and only then resumes
  execution (`--no-pause` skips the manual `%resume` step in the REPL).
  Spawn is the only mode that reliably catches checks that run once at
  startup. Its cost: the process is born under instrumentation, so any
  anti-instrumentation defence gets the first move, and some apps behave
  differently because spawn changes timing and parentage.
- **Spawn gating** (`enable_spawn_gating()` in the bindings, exposed by
  some front-ends) intercepts every new process on the device, which
  matters for apps that fork a checker process or run work in a
  `:remote` Android process. A hook that works in the main process and
  silently never fires in the child process is the classic symptom of a
  multi-process app tested without spawn gating or per-process attach.

Rules that follow from the semantics:

- If a check "does not exist" under attach, retest under spawn before
  reporting absence. If it "does not exist" under spawn either, check
  whether the app is multi-process and whether the decision runs in a
  process that was never instrumented.
- Record the mode in every log header. A bypass demonstrated under spawn
  does not automatically reproduce under attach, and the report must not
  blur the two.
- On Android, spawn requires the server to start the app through the
  platform's zygote machinery; apps with unusual `android:process`
  configurations or instant-app packaging can refuse spawn while
  accepting attach. Record the refusal; it is a setup fact, not a
  finding about the app's defences unless the design claims spawn
  resistance.

### Script lifecycle and reliability

- Scripts run inside the target process. A JavaScript exception in a
  hook callback can destabilise the app; wrap exploratory hooks so a
  logging failure cannot take down the journey under test.
- `Java.perform()` schedules work on a thread attached to the VM. Code
  that touches Java objects outside it fails intermittently, which is
  worse than failing always, because the intermittent version produces
  half-completed runs that look like app behaviour.
- Class loading is lazy on Android. `Java.use('com.example.Foo')` throws
  if the class is not yet loaded in spawn-early contexts; the robust
  pattern is to hook a known-early method and install the real hooks
  once the target class exists, or to use `Java.enumerateLoadedClasses`
  plus a class-loader watch. On multi-classloader apps (plugins,
  dynamic feature modules), `Java.use` searches the default loader;
  `Java.classFactory` with the app's loader is the documented escape
  hatch and its use belongs in the evidence notes.
- Native hooks are address-based. Anything that changes the binary —
  a new build, a different ABI, an updated bundled library — invalidates
  offsets. Export-name hooks survive rebuilds; offset hooks do not, and
  the script header must say which kind it uses.

## Deploying frida-server on Android

Version discipline comes first: the workstation Frida and the device
server must be the same release. A major/minor mismatch produces
connection errors that look like app defences. Check both sides before
every engagement:

```bash
frida --version            # workstation, e.g. 16.5.9
adb shell /data/local/tmp/frida-server --version
```

Install the matching server build for the device ABI (`adb shell getprop
ro.product.cpu.abi` — most current lab devices are `arm64-v8a`), then:

```bash
adb push frida-server-16.5.9-android-arm64 /data/local/tmp/frida-server
adb shell "su -c 'chmod 755 /data/local/tmp/frida-server'"
adb shell "su -c '/data/local/tmp/frida-server &'"
frida-ps -U                # process list over USB proves the server is up
```

Notes that save engagements:

- `/data/local/tmp` is used because it is writable without remounting
  `/system` and executable on typical lab images. On devices where it is
  mounted `noexec`, push to a directory under the root filesystem the
  lab image provides and record the path actually used.
- Running the server under a renamed binary (`frida-server` copied to an
  innocuous name) and on a non-default port
  (`frida-server -l 0.0.0.0:31415`, reached with
  `frida -H <device-ip>:31415 ...`) is a detection-measurement step, not
  a trick: comparing app behaviour against stock and renamed servers is
  how port- and name-based detection is proven. See the
  anti-instrumentation section.
- SELinux on stock-derived images can block injection even with root.
  The lab-standard fix is a permissive lab image or a Magisk policy
  module; record which one the device uses, because "server running but
  attach fails" on a hardened image is an environment fact.
- `frida-ps -Uai` lists installed applications with identifiers — the
  fastest reliable way to confirm the exact package name and whether the
  target is currently running before choosing attach or spawn.

## Java method hooking in depth (Android)

### Overloads and exact signatures

Java and Kotlin overload aggressively, and a hook addressed to the wrong
overload attaches cleanly to a method the journey never calls. Frida
requires the overload to be named by its full parameter type list.
Primitive types use their Java names (`int`, `boolean`, `long`),
reference types use fully qualified names, and arrays use the JVM
descriptor style prefix (`[Ljava.lang.String;`, `[B` for `byte[]`).

```javascript
Java.perform(function () {
  var TokenValidator = Java.use('com.example.auth.TokenValidator');

  // boolean validate(String token, int flags)
  var validate = TokenValidator.validate.overload('java.lang.String', 'int');
  validate.implementation = function (token, flags) {
    console.log('[TokenValidator] validate("' + token + '", ' + flags + ')');
    var result = validate.call(this, token, flags);   // original implementation
    console.log('[TokenValidator] -> ' + result);
    return result;
  };
});
```

Facts this example depends on, all verifiable against the Frida Java
bridge documentation:

- Inside an overload's `implementation`, calling the overload object
  itself (`validate.call(this, ...)`) invokes the original method.
  Calling `this.validate(...)` would re-enter the hook.
- Assigning `implementation` replaces behaviour for that overload only.
  Sibling overloads keep their original code until each is hooked.
- `SomeClass.method.overloads` enumerates every overload, which is the
  basis of the generic tracer further below.
- Static methods are hooked the same way; `this` inside the callback is
  the class, not an instance.

Return-value modification — the smallest active test of a client-side
gate — changes exactly one line of the pattern:

```javascript
Java.perform(function () {
  var LicenseGate = Java.use('com.example.billing.LicenseGate');
  LicenseGate.isProUser.implementation = function () {
    var original = this.isProUser();
    console.log('[LicenseGate] isProUser original=' + original + ' -> forced true');
    return true;
  };
});
```

Here `this.isProUser()` inside the no-overload `implementation` calls
the original, because with a single overload Frida binds the method name
on the instance to the original implementation. The evidence discipline:
log the original value on every call. A gate that was already returning
`true` for the lab account proves nothing when forced.

### Constructors, fields, and live instances

```javascript
Java.perform(function () {
  var Session = Java.use('com.example.net.Session');

  // Constructor hook: $init is the Frida name for constructors.
  Session.$init.overload('java.lang.String', 'long').implementation =
    function (userId, issuedAt) {
      console.log('[Session] new Session userId=' + userId + ' issuedAt=' + issuedAt);
      return this.$init(userId, issuedAt);
    };

  // Field read at a chosen moment (e.g. from a hooked lifecycle method):
  var Activity = Java.use('com.example.ui.MainActivity');
  Activity.onResume.implementation = function () {
    this.onResume();
    console.log('[MainActivity] sessionToken field = ' + this.sessionToken.value);
  };
});
```

Field access uses `.value` on the field wrapper, and the same syntax
writes the field — a write is a modification test and is logged as one.

When the question is about state that already exists (a token minted
before the hook was installed), enumerate live instances instead of
waiting for construction:

```javascript
Java.perform(function () {
  Java.choose('com.example.net.Session', {
    onMatch: function (instance) {
      console.log('[choose] Session instance, userId = ' + instance.getUserId());
    },
    onComplete: function () {
      console.log('[choose] enumeration complete');
    }
  });
});
```

`Java.choose` walks the heap; on a large app it is slow enough to change
timing behaviour. Use it in bounded discovery runs, not in the evidence
run for a timing-sensitive control.

### Class enumeration and targeted search

Static triage rarely names every relevant class, especially under
obfuscation. Enumerate what the runtime actually loaded:

```javascript
Java.perform(function () {
  var matches = [];
  Java.enumerateLoadedClasses({
    onMatch: function (name) {
      if (name.indexOf('com.example.') === 0 &&
          (name.toLowerCase().indexOf('pin') >= 0 ||
           name.toLowerCase().indexOf('trust') >= 0 ||
           name.toLowerCase().indexOf('root') >= 0)) {
        matches.push(name);
      }
    },
    onComplete: function () {
      console.log('[enum] candidate classes:\n  ' + matches.join('\n  '));
    }
  });
});
```

Current Frida releases also expose `Java.enumerateMethods(query)` with a
glob-style query such as `'com.example.*!*cert*'` (class glob, `!`,
method glob), which finds candidate hook points across classes in one
call — useful under obfuscation where class names survive but method
names do not, and vice versa. Whichever enumeration produced the target
list, the list itself goes into the evidence: it shows the search was
over loaded classes, not over guesses.

For interactive discovery, `frida-trace` generates starter handlers from
patterns instead of hand-writing each hook:

```bash
# Java methods whose names mention pinning, in the target package only
frida-trace -U -f com.example.app -j 'com.example.**!*pin*'

# Native exports across loaded libraries
frida-trace -U -n 'Example App' -i '*SSL*' -i '*verify*'
```

Generated handlers are discovery scaffolding. Before any traced run is
used as evidence, replace the broad pattern with named hooks, because a
pattern that matches hundreds of methods changes the app's timing and
can trip the very defences under test.

### Generic method tracing

Once a class is identified as decision-bearing but its internal call
pattern is unknown, trace all of its overloads for one bounded journey:

```javascript
Java.perform(function () {
  var target = Java.use('com.example.security.DeviceChecks');
  var seen = {};
  var clazz = target.class;
  var methods = clazz.getDeclaredMethods();
  for (var mi = 0; mi < methods.length; mi++) {
    var m = methods[mi];
    var name = m.getName();
    if (seen[name]) return;
    seen[name] = true;
    target[name].overloads.forEach(function (overload) {
      var sig = overload.argumentTypes.map(function (t) { return t.className; }).join(', ');
      overload.implementation = function () {
        var args = [];
        for (var i = 0; i < arguments.length; i++) args.push(String(arguments[i]));
        var ret = overload.apply(this, arguments);
        console.log('[trace] DeviceChecks.' + name + '(' + sig + ') args=[' +
                    args.join(', ') + '] -> ' + ret);
        return ret;
      };
    });
  }
  console.log('[trace] DeviceChecks fully hooked');
});
```

Note the call-through mechanism differs from the single-overload case:
with the overload object captured in a closure, `overload.apply(this,
arguments)` invokes the original. Mixing the two idioms up is the most
common cause of infinite recursion in hand-written tracers — the app
hangs, and the hang gets misreported as an anti-tamper response. Verify
every tracer against a known-benign journey before the control test.

## Native hooking in depth

Managed hooks miss every decision taken in native libraries: bundled
TLS stacks, native root checks, crypto implemented in C. The native API
surface that matters for this skill is small and exact.

### Interceptor on exported functions

```javascript
var sslRead = Module.findExportByName('libssl.so', 'SSL_read');
var sslWrite = Module.findExportByName('libssl.so', 'SSL_write');

Interceptor.attach(sslRead, {
  onEnter: function (args) {
    this.buf = args[1];
  },
  onLeave: function (retval) {
    var len = retval.toInt32();
    if (len > 0) {
      console.log('[SSL_read] ' + len + ' bytes');
      console.log(hexdump(this.buf, { length: len, ansi: false }));
    }
  }
});

Interceptor.attach(sslWrite, {
  onEnter: function (args) {
    var len = args[2].toInt32();
    console.log('[SSL_write] ' + len + ' bytes');
    console.log(hexdump(args[1], { length: len, ansi: false }));
  }
});
```

Points of correctness:

- `Module.findExportByName` returns `null` when the library is not
  loaded or the symbol is stripped. Guard every lookup; an unguarded
  `Interceptor.attach(null, ...)` throws and kills the script.
- State that must survive from `onEnter` to `onLeave` goes on `this`,
  which is per-invocation — essential under concurrency, wrong anywhere
  else.
- Return-value replacement is `retval.replace(ptr(0))` in `onLeave`;
  full function replacement (for verification functions that must always
  answer one way) is `Interceptor.replace`, shown in the pinning
  section.
- On Android, many apps link their own TLS copy inside another library
  (Cronet, Flutter, a vendor SDK). Enumerate first:
  `Process.enumerateModules()` filtered by name, and
  `Module.findExportByName(null, 'SSL_read')` searches all loaded
  modules when the owning library is unknown — but it returns the first
  match, so for evidence name the module the address came from:
  `Process.findModuleByAddress(addr).name`.

### Watching file and property access natively

Root checks that bypass the Java layer usually still pass through libc.
Hooking the libc boundary shows the probe set even when the verdict
logic stays native:

```javascript
['open', 'openat', 'access', 'stat', 'fopen'].forEach(function (name) {
  var addr = Module.findExportByName('libc.so', name);
  if (addr === null) return;
  Interceptor.attach(addr, {
    onEnter: function (args) {
      var pathArg = (name === 'openat') ? args[1] : args[0];
      var path = pathArg.readCString();
      if (path !== null &&
          (path.indexOf('/su') >= 0 || path.indexOf('magisk') >= 0 ||
           path.indexOf('Superuser') >= 0 || path.indexOf('/system/xbin') >= 0)) {
        console.log('[' + name + '] root-probe path: ' + path);
      }
    }
  });
});
```

The same shape works for `__system_property_get` (build-tag and
debug-property probes) and, on iOS, for `stat`/`access`/`fopen` plus
`fork` and `dyld` image enumeration probes. The probe list harvested
this way is primary evidence for detection coverage: it is what the app
actually looked for, on this build, not what a checklist says it should.

### Stalker at survey depth

Stalker is Frida's code-tracing engine: it recompiles executed basic
blocks and emits events (block, call, ret, exec). It answers "what ran
between these two points" when no export or method boundary is known —
for example, mapping what a stripped native root-check function calls.

```javascript
var mainThread = Process.getCurrentThreadId();
Stalker.follow(mainThread, {
  events: { call: true, ret: false, exec: false, block: false, compile: false },
  onReceive: function (events) {
    var parsed = Stalker.parse(events, { annotate: true, stringify: false });
    parsed.forEach(function (e) {
      if (e[0] === 'call') {
        var target = ptr(e[2]);
        var mod = Process.findModuleByAddress(target);
        console.log('[stalker] call -> ' + (mod ? mod.name : '?') + '!' + target);
      }
    });
  }
});
// ... perform the single action under study, then:
Stalker.unfollow(mainThread);
Stalker.garbageCollect();
```

Survey-depth rules: follow one thread, for one action, with call events
only. Full tracing is orders of magnitude slower than normal execution,
visibly changes timing checks, and produces data volumes no finding
needs. Stalker's role in this skill is locating the function worth a
permanent Interceptor hook; the hook, not the trace, is the evidence
instrument.

## Objection workflows

Objection is a REPL built on Frida that packages the most common
exploration tasks as commands. It is the fastest way to survey an app
before writing bespoke hooks, and its built-in bypass toggles double as
a calibrated probe: if a single standard toggle defeats a control, that
fact alone is reportable.

Connect and survey:

```bash
objection -g com.example.app explore          # attach to a running app
objection -g com.example.app explore --startup-command 'android sslpinning disable'
frida-ps -Uai                                  # confirm exact package name first
```

Inside the REPL (Android):

```text
com.example.app on (Google: 10) [usb] # env
com.example.app on (Google: 10) [usb] # ls
com.example.app on (Google: 10) [usb] # android hooking list classes
com.example.app on (Google: 10) [usb] # android hooking search classes trust
com.example.app on (Google: 10) [usb] # android hooking list class_methods com.example.auth.TokenValidator
com.example.app on (Google: 10) [usb] # android hooking watch class com.example.auth.TokenValidator
com.example.app on (Google: 10) [usb] # android hooking watch method com.example.auth.TokenValidator.validate --dump-args --dump-backtrace --dump-return
```

iOS equivalents use the `ios` command tree: `ios hooking list classes`,
`ios hooking search classes <pattern>`, `ios hooking list class_methods
<class>`, `ios hooking watch class <class>`, and
`ios hooking generate simple <class>` to emit a starter Frida script for
a class — the bridge from exploration to a versioned evidence script.

Standard toggles, and the caveat structure for each:

```text
android sslpinning disable     # hooks the common Java pinning paths
android root disable           # hooks common Java root-check APIs
ios sslpinning disable         # hooks common NSURLSession/TrustKit paths
ios jailbreak disable          # hooks common file/URL jailbreak probes
```

When these work: the app pins or detects through the well-trodden
managed paths the toggles know about — platform TrustManager, OkHttp
CertificatePinner, common root libraries. One command producing a
working proxy session is a complete, citable result: the control falls
to the standard public bypass.

When they do not work, that is equally structured information, not a
dead end:

- Toggle runs, traffic still refused → pinning lives in a layer the
  toggle does not cover (native stack, Flutter, a second custom check).
  Move down the taxonomy in the next section; do not re-run the toggle
  with more enthusiasm.
- Toggle errors with class-not-found → this build does not use that
  library at all. Record which paths were absent; absence narrows the
  implementation as surely as presence does.
- App exits or hangs when the toggle is applied at startup → suspect
  anti-instrumentation, and switch to the detection-aware methodology:
  attach after launch, apply hooks one at a time, and observe which
  single hook correlates with the exit.

Exploration commands used later in this skill, stated here so their
output is recognisable in evidence logs: `android keystore list`,
`ios keychain dump`, `sqlite connect <path>` from within the app's data
directory after `cd`-ing there via `env` and `ls`, and
`file download <remote-path> <local-path>` for pulling a lab database
or preferences file to the workstation for offline inspection.

Objection's role boundary: it is an exploration and comparison tool.
Evidence runs use the exported, versioned Frida script that the
exploration led to, because an evidence log must show exactly which
hooks were active — a REPL session's implicit state cannot show that.

## SSL pinning bypass taxonomy

Pinning fails to be one control in practice: it is a family of checks
at different layers, and a bypass that addresses the wrong layer
produces the classic false result "pinning is unbreakable" (wrong
layer) or "pinning is absent" (the bypass silently matched a layer the
login flow does not use). Work the taxonomy top-down, testing the proxy
after each single step, and record which layer finally admitted the
session — that layer is the finding.

Baseline for every variant: proxy configured, proxy CA installed in the
recorded trust store, connection refused, exact failure recorded
(exception type on Android, `NSURLErrorDomain` code -1202 on iOS, app
UI behaviour). No bypass claim exists without the refusal half.

### Layer 1 — platform TrustManager (Java, Android)

Apps that rely on the platform TLS stack validate through an
`X509TrustManager`. Installing a permissive one at `SSLContext.init`
covers every connection the app routes through the default context:

```javascript
Java.perform(function () {
  var X509TrustManager = Java.use('javax.net.ssl.X509TrustManager');
  var SSLContext = Java.use('javax.net.ssl.SSLContext');

  var Permissive = Java.registerClass({
    name: 'com.lab.PermissiveTrustManager',
    implements: [X509TrustManager],
    methods: {
      checkClientTrusted: function (chain, authType) {},
      checkServerTrusted: function (chain, authType) {},
      getAcceptedIssuers: function () { return []; }
    }
  });

  var managers = [Permissive.$new()];
  var init = SSLContext.init.overload(
    '[Ljavax.net.ssl.KeyManager;', '[Ljavax.net.ssl.TrustManager;',
    'java.security.SecureRandom');
  init.implementation = function (km, tm, sr) {
    console.log('[pin] SSLContext.init: substituting permissive TrustManager');
    init.call(this, km, managers, sr);
  };
});
```

Android's own Conscrypt stack adds a second managed chokepoint worth
hooking in the same run, because many apps validate there even when
they install their own manager elsewhere:

```javascript
  var TrustManagerImpl = Java.use('com.android.org.conscrypt.TrustManagerImpl');
  TrustManagerImpl.verifyChain.implementation =
    function (untrustedChain, trustAnchorChain, host, clientAuth, ocspData, tlsSctData) {
      console.log('[pin] TrustManagerImpl.verifyChain for ' + host + ' -> accepted');
      return untrustedChain;
    };
```

`verifyChain` returning the untrusted chain is the documented shape of
this well-known hook; if the overload set differs on a given Android
version, enumerate `TrustManagerImpl.verifyChain.overloads` in the
session log and hook each — the log, again, is what makes the bypass
attributable.

### Layer 2 — OkHttp CertificatePinner

OkHttp pins independently of the TrustManager: the chain can be fully
trusted and the connection still dies on the pin comparison.

```javascript
Java.perform(function () {
  var CertificatePinner = Java.use('okhttp3.CertificatePinner');
  CertificatePinner.check.overload('java.lang.String', 'java.util.List')
    .implementation = function (hostname, peerCertificates) {
      console.log('[pin] OkHttp CertificatePinner.check(' + hostname + ') -> skipped');
      // void return: doing nothing is the bypass
    };

  // OkHttp 4.x also verifies through this overload in some paths:
  try {
    CertificatePinner.check.overload('java.lang.String', 'kotlin.jvm.functions.Function0')
      .implementation = function (hostname, cleanedPeerCertificatesFn) {
        console.log('[pin] OkHttp CertificatePinner.check(fn) (' + hostname + ') -> skipped');
      };
  } catch (e) {
    console.log('[pin] Function0 overload absent on this build: ' + e);
  }
});
```

The `try/catch` is deliberate and belongs in evidence scripts: OkHttp's
public surface changed across 3.x/4.x, and a script that states which
overloads existed on this build is stronger than one that silently
assumes. Hostname verification is a separate, weaker check that fails
independently when the proxy presents a certificate for its own name;
hook it separately so the report can say which of the two failed:

```javascript
  var OkHostnameVerifier = Java.use('okhttp3.internal.tls.OkHostnameVerifier');
  OkHostnameVerifier.verify.overload('java.lang.String', 'javax.net.ssl.SSLSession')
    .implementation = function (hostname, session) {
      console.log('[pin] OkHostnameVerifier.verify(' + hostname + ') -> true');
      return true;
    };
```

### Layer 3 — native BoringSSL / OpenSSL

When managed hooks change nothing, the comparison is happening in
native TLS code — Cronet, a bundled OpenSSL/BoringSSL, or a vendor SDK.
The stable chokepoints are the verification-result functions, because
every stack must eventually ask "did this chain verify":

```javascript
var getVerifyResult = Module.findExportByName('libssl.so', 'SSL_get_verify_result');
if (getVerifyResult !== null) {
  Interceptor.replace(getVerifyResult, new NativeCallback(function (ssl) {
    return 0;  // X509_V_OK
  }, 'long', ['pointer']));
  console.log('[pin] SSL_get_verify_result replaced in libssl.so');
}

var setVerify = Module.findExportByName('libssl.so', 'SSL_CTX_set_verify');
if (setVerify !== null) {
  Interceptor.attach(setVerify, {
    onEnter: function (args) {
      console.log('[pin] SSL_CTX_set_verify mode ' + args[1].toInt32() + ' -> 0 (SSL_VERIFY_NONE)');
      args[1] = ptr(0);
      args[2] = ptr(0);   // drop the verify callback as well
    }
  });
}
```

Correctness notes: `SSL_get_verify_result` returns a `long` whose value
0 is `X509_V_OK`; replacing it lies to the caller about the completed
verification, which is exactly the decision point under test.
`SSL_CTX_set_verify` interception prevents verification being requested
in the first place — a stronger intervention, so test it second and
report which of the two the finding rests on. If neither symbol exists
in `libssl.so`, enumerate all modules and search each for the exports;
statically linked stacks export nothing, and the honest next step is
pattern-scanning for the verification function in the owning library,
recorded as an offset hook with the build hash it applies to.

### Layer 4 — Flutter / Dart

Flutter apps do not use the platform TLS stack at all: Dart's
`HttpClient` runs over the BoringSSL copy inside `libflutter.so`, which
is why every Java-layer bypass appears to do nothing. The verification
entry point in that library is
`ssl_crypto_x509_session_verify_cert_chain`:

```javascript
var flutter = Process.findModuleByName('libflutter.so');
if (flutter !== null) {
  var verifyChain = flutter.findExportByName('ssl_crypto_x509_session_verify_cert_chain');
  if (verifyChain !== null) {
    Interceptor.replace(verifyChain, new NativeCallback(function (session, chain, authType) {
      console.log('[pin] Flutter BoringSSL cert-chain verify -> true');
      return 1;
    }, 'bool', ['pointer', 'pointer', 'pointer']));
  } else {
    console.log('[pin] libflutter.so present but verify symbol stripped; ' +
                'fall back to offset/pattern hook for this build');
  }
}
```

On release Flutter builds the symbol is frequently stripped, and the
working method is a byte-pattern scan of `libflutter.so` for the
function (patterns are build-specific and published per Flutter engine
version in public research). State plainly in the report which route
was used; a pattern derived for one engine version silently matching
the wrong function in another is a known source of nonsense results.
Also record the non-hook alternative that sometimes suffices for
traffic visibility: Flutter honours no system proxy by default, so
pair the bypass with proxy-forcing at the network layer (the lab
gateway transparently redirecting the device's traffic) rather than
the app's proxy settings.

### Layer 5 — Xamarin / .NET

Xamarin and MAUI apps validate in managed .NET code
(`SslStream` with a `RemoteCertificateValidationCallback`, or Mono's
BTLS stack), so neither Java hooks nor the platform TrustManager are
on the path. Two working approaches, in order:

1. Native: Mono's BTLS is BoringSSL-derived and lives in the app's
   bundled Mono library. Enumerate modules, find which one exports the
   BoringSSL verify symbols, and apply the Layer 3 replacement scoped
   to that module:

```javascript
Process.enumerateModules().forEach(function (mod) {
  var addr = mod.findExportByName('SSL_get_verify_result');
  if (addr !== null) {
    console.log('[pin] SSL_get_verify_result found in ' + mod.name);
    Interceptor.replace(addr, new NativeCallback(function (ssl) {
      return 0;
    }, 'long', ['pointer']));
  }
});
```

2. Configuration: apps that expose a validation callback returning
   `true` unconditionally, or that ship with
   `ServicePointManager.ServerCertificateValidationCallback` overridden
   in a debug path left enabled, are found by static triage of the
   bundled assemblies (`monodis`/IL inspection of the APK's assemblies)
   and confirmed at runtime by the proxy simply working once the CA is
   trusted. Report that as a code finding with runtime confirmation,
   not as a hook bypass.

### iOS pinning points

The same layering logic applies with iOS symbols: platform validation
runs through `NSURLSession` delegate callbacks and Security framework
trust evaluation (`SecTrustEvaluateWithError`), library pinning through
TrustKit or AFNetworking's `AFSecurityPolicy`, and custom stacks
through their own BoringSSL as on Android. The standard Objection
toggle covers the first two in most builds; the native chokepoint hook
mirrors Layer 3:

```javascript
if (ObjC.available) {
  var SecTrustEvaluateWithError =
    Module.findExportByName('Security', 'SecTrustEvaluateWithError');
  if (SecTrustEvaluateWithError !== null) {
    Interceptor.attach(SecTrustEvaluateWithError, {
      onLeave: function (retval) {
        console.log('[pin] SecTrustEvaluateWithError -> true');
        retval.replace(1);
      }
    });
  }
}
```

Forcing the trust result proves the app delegates its decision to the
platform evaluator; an app that still refuses is comparing pins above
this layer (TrustKit policy, certificate data comparison in app code),
and the next step is hooking the comparison in the app's own classes,
found by the class-search commands in the Objection section.

## Root and jailbreak bypass patterns

Bypass work here is measurement, not conquest: the question is which
signal families the detector consults and whether neutralising one
family flips the verdict. Test and log per family. A detector defeated
by hiding one file path has a different weakness from one that survives
every client-side hook because its verdict is computed server-side from
an attestation token.

### Android signal families and their hooks

**File presence.** Detectors stat a known list (`/system/app/Superuser.apk`,
`/sbin/su`, `/system/bin/su`, `/system/xbin/su`, `/data/local/xbin/su`,
`/data/local/bin/su`, `/system/sd/xbin/su`, `/system/bin/failsafe/su`,
`/data/local/su`, Magisk paths). Neutralise at the Java boundary first:

```javascript
Java.perform(function () {
  var File = Java.use('java.io.File');
  var rootPaths = ['/sbin/su', '/system/bin/su', '/system/xbin/su',
                   '/data/local/xbin/su', '/data/local/bin/su', '/data/local/su',
                   '/system/app/Superuser.apk', '/system/app/SuperSU.apk'];
  File.exists.implementation = function () {
    var path = this.getAbsolutePath();
    if (rootPaths.indexOf(path) >= 0) {
      console.log('[root] File.exists(' + path + ') -> false');
      return false;
    }
    return this.exists();
  };
});
```

If the verdict survives, the probes are native — the libc hook set in
the native section harvests the real probe list, and `access`/`stat`
return values can be filtered there by rewriting `retval` when the path
matches. Report which layer the probes lived in; that is a coverage
fact about the detector.

**Build properties.** `Build.TAGS` containing `test-keys`,
`Build.FINGERPRINT` containing `generic`, and properties such as
`ro.debuggable` and `ro.secure` are read through
`android.os.SystemProperties.get` or reflected fields:

```javascript
  var Build = Java.use('android.os.Build');
  console.log('[root] Build.TAGS original = ' + Build.TAGS.value);
  Build.TAGS.value = 'release-keys';

  var SystemProperties = Java.use('android.os.SystemProperties');
  SystemProperties.get.overload('java.lang.String').implementation = function (key) {
    var value = this.get(key);
    if (key === 'ro.debuggable') {
      console.log('[root] SystemProperties.get(ro.debuggable) ' + value + ' -> 0');
      return '0';
    }
    return value;
  };
```

**Command execution.** Detectors run `su`, `which su`, or `busybox`
through `Runtime.exec` or `ProcessBuilder`. Hooking `exec` shows the
attempt and can make it fail the way it would on a stock device:

```javascript
  var Runtime = Java.use('java.lang.Runtime');
  var execString = Runtime.exec.overload('java.lang.String');
  execString.implementation = function (cmd) {
    console.log('[root] Runtime.exec("' + cmd + '")');
    if (cmd.indexOf('su') >= 0) {
      var IOException = Java.use('java.io.IOException');
      throw IOException.$new('Cannot run program "' + cmd + '": error=2, No such file or directory');
    }
    return execString.call(this, cmd);
  };
```

Throwing the same `IOException` a stock device produces matters: a
detector that treats "exec threw" differently from "exec returned
not-found" is itself revealing a logic branch worth reporting.

**Package enumeration.** Checks for Magisk, SuperSU, and root-manager
package names run through `PackageManager.getPackageInfo` /
`getApplicationInfo`, which throw `NameNotFoundException` for absent
packages. Hook, log the queried names (the query list is the detector's
coverage, verbatim), and let genuinely absent packages throw naturally
— on a rooted lab device the manager app may really be installed, and
forcing the throw for exactly those names is the measured intervention.

**The Magisk ecosystem, at assessment depth.** On modern rooted lab
devices the relevant facts are: Magisk's Zygisk can inject code per-app
(the same primitive this skill uses, which is why "the app detects
Frida but not Zygisk" comparisons are meaningful), denylist features
hide root artefacts from a target app's view, and Shamiko-class modules
extend that hiding. For assessment purposes: test the target app (a) on
the rooted device as-is, (b) with the app on the denylist, and (c) with
instrumentation added. The three-way result separates "detects root"
from "detects this instrumentation" from "detects either" — three
different findings that a single bypass run conflates. Zygisk-Frida
variants, which load the Gadget into the app via Zygisk instead of a
server, belong in the same comparison when server-based attach is
detected: if the app runs clean under Gadget-via-Zygisk but exits
under frida-server, the detection is of the server footprint, and the
report should say exactly that.

**Attestation is the boundary.** Play Integrity and its predecessors
move the verdict off the device: the client collects a token, the
backend decides. No hook in this skill forges a valid token, and a
client-side bypass that opens screens while every sensitive backend
call fails attestation is a *negative* finding for the bypass and a
positive control result. Always pair root-bypass claims with one
backend-accepted action before rating severity.

### iOS jailbreak signal families

The iOS families mirror Android's: known paths (`/Applications/Cydia.app`,
`/Library/MobileSubstrate/MobileSubstrate.dylib`, `/bin/bash`,
`/usr/sbin/sshd`, `/etc/apt`, `/private/var/lib/apt/`), URL schemes
(`cydia://`), sandbox-escape probes (writing outside the container,
`fork()` succeeding), and dynamic-library enumeration. The platform
chokepoint for the file family is `NSFileManager`:

```javascript
if (ObjC.available) {
  var jailbreakPaths = ['/Applications/Cydia.app', '/bin/bash', '/usr/sbin/sshd',
                        '/etc/apt', '/private/var/lib/apt',
                        '/Library/MobileSubstrate/MobileSubstrate.dylib'];
  var NSFileManager = ObjC.classes.NSFileManager;
  Interceptor.attach(NSFileManager['- fileExistsAtPath:'].implementation, {
    onEnter: function (args) {
      this.path = new ObjC.Object(args[2]).toString();
    },
    onLeave: function (retval) {
      if (jailbreakPaths.indexOf(this.path) >= 0) {
        console.log('[jb] fileExistsAtPath:(' + this.path + ') -> NO');
        retval.replace(0);
      }
    }
  });

  var UIApplication = ObjC.classes.UIApplication;
  Interceptor.attach(UIApplication['- canOpenURL:'].implementation, {
    onEnter: function (args) {
      this.url = new ObjC.Object(args[2]).absoluteString().toString();
    },
    onLeave: function (retval) {
      if (this.url.indexOf('cydia://') === 0) {
        console.log('[jb] canOpenURL:(cydia://) -> NO');
        retval.replace(0);
      }
    }
  });
}
```

As on Android, work family by family: file hooks first, then the
`stat`/`access` native layer for apps that probe below Foundation,
then `fork` and `_dyld_image_count`/`_dyld_get_image_name` enumeration
for library-presence checks. The Objection `ios jailbreak disable`
toggle covers the common subset and serves as the calibration run.

## Runtime data extraction

Instrumentation reaches data in its decrypted, in-use form, which is
why storage findings are proven at runtime even when the at-rest format
is well protected. All extraction here is of lab data, on the lab
device, under the recorded scope.

### Preferences and plist files

Android `SharedPreferences` are XML under
`/data/data/<package>/shared_prefs/`; iOS `NSUserDefaults` plists sit in
the app container's `Library/Preferences`. Read them three ways, in
increasing order of intrusiveness: file pull (`file download` in
Objection, or `adb exec-out run-as <package> cat shared_prefs/<file>.xml`
on debuggable lab builds), direct inspection in the Objection REPL
(`ios nsuserdefaults get` on iOS), and live hooks on the read APIs when
the question is which values the app actually consumes:

```javascript
Java.perform(function () {
  var SharedPreferencesImpl = Java.use('android.app.SharedPreferencesImpl');
  SharedPreferencesImpl.getString.implementation = function (key, defValue) {
    var value = this.getString(key, defValue);
    console.log('[prefs] getString("' + key + '") = ' + value);
    return value;
  };
});
```

The hook version answers a question the file cannot: whether a stored
token is ever read after login, or read on every request.

### SQLite databases

App databases live beside the preferences (`databases/` on Android, the
container's `Documents`/`Library` on iOS). In Objection, after `cd`-ing
into the data directory shown by `env`:

```text
com.example.app on (Google: 10) [usb] # sqlite connect app.db
[sql] > select name from sqlite_master where type='table';
[sql] > select * from session_cache limit 5;
```

For hook-level evidence — the app decrypting SQLCipher or Realm content
at query time — hook the query boundary the app actually uses (for
Android's framework SQLite, `android.database.sqlite.SQLiteDatabase`
query/rawQuery overloads) and log lab-row content as it is returned.
The finding shape is consistent: encryption at rest is credited, and
the report states the precise conditions (rooted lab device,
instrumentation, app running) under which plaintext was observable.

### Keystore and Keychain access

Enumerate protected storage before attempting any use of it:

```javascript
Java.perform(function () {
  var KeyStore = Java.use('java.security.KeyStore');
  var ks = KeyStore.getInstance('AndroidKeyStore');
  ks.load(null);
  var aliases = ks.aliases();
  while (aliases.hasMoreElements()) {
    var alias = String(aliases.nextElement());
    console.log('[keystore] alias=' + alias +
                ' isKeyEntry=' + ks.isKeyEntry(alias) +
                ' isCertificateEntry=' + ks.isCertificateEntry(alias));
  }
});
```

Follow with key-property inspection per alias (`KeyInfo` via
`KeyFactory.getKeySpec` reports hardware backing and user-authentication
requirements) — the properties, not key bytes, are the reportable
evidence. Objection's `android keystore list` gives the same inventory
interactively. On iOS, `ios keychain dump` lists items with their
accessibility classes; the class per item (`WhenUnlockedThisDeviceOnly`
versus `Always`, in modern naming
`kSecAttrAccessibleWhenUnlockedThisDeviceOnly` and successors) is the
finding-grade fact, and whether items survive a backup/restore cycle
separates device-bound classes from migratable ones.

Extraction discipline: dump structure and protection properties freely;
dump lab values only where the test question requires it (for example,
proving a lab token is retrievable in plaintext under instrumentation);
never dump a value that belongs to a real account — the stop rule from
the authorization section applies mid-run, not at write-up time.

## Anti-instrumentation defences and detection-aware testing

Instrumentation is itself observable, and mature apps look for it.
Known detection surfaces, each independently testable:

- **Server footprint**: a process named `frida-server` (or its binary
  path under `/data/local/tmp`), a listener on the default port 27042,
  and the D-Bus-style handshake Frida's protocol performs — a scanner
  that connects to the port and speaks the protocol gets a definitive
  answer, which is why port renames alone do not defeat protocol-level
  detection.
- **In-process artefacts**: the agent library appearing in
  `/proc/self/maps` (Android) or the dyld image list (iOS), thread
  names the agent creates (`gum-js-loop`, `gmain`, `gdbus`), named
  pipes and temporary files the runtime creates, and modified function
  prologues where Interceptor has rewritten code in place.
- **Behavioural tells**: spawn-time parentage and timing, `ptrace`
  state, debugger flags (`TracerPid` in `/proc/self/status`,
  `isDebuggerConnected`), and response-time anomalies on hooked
  functions.
- **Commercial RASP products** (the category sold by vendors such as
  Guardsquare, Promon, Digital.ai/Arxan, V-Key and similar) bundle
  these checks with code obfuscation, integrity checksumming, and
  environment attestation, and — critically — report detections to a
  backend, so a client-side "it ran fine" can coexist with a
  server-side risk flag the tester cannot see from the device.

Detection-aware methodology, which converts this from folklore into
measurement:

1. Establish the clean baseline first (Workflow step 3): the app on the
   lab device with no server running and no gadget. Any refusal here is
   about the device state, not instrumentation.
2. Add one artefact at a time: server running but not attached → attach
   with an empty script → attach with the real hooks. The step at which
   behaviour changes names the detection surface.
3. Vary the footprint deliberately: renamed server binary, non-default
   port, Gadget instead of server, attach instead of spawn. Each
   variation that restores normal behaviour narrows the check; record
   the matrix in the evidence, not just the winning combination.
4. Distinguish detection from response. An app may detect and silently
   log, degrade, or exit. Only the observable response is reportable
   from the client side; where the backend is in scope, ask the client
   to check server logs for the lab device during the run — a detection
   that reached the backend is proven differently from one that did
   not.
5. Never conclude "no detection" from "the app kept working". Conclude
   it from the matrix: stock server, default port, spawn mode, known
   hooks — all tolerated. State the matrix either way.

Custom-patched Frida builds and hiding modules exist in public research
precisely because the default artefacts above are well known; using
them is a scope decision (they change what the test proves — the app
may still detect a stock setup an attacker would not bother to hide),
and the report must state which build of the tooling produced each
result.

## iOS specifics

- **Server mode** requires a jailbroken device: the Frida package from
  the Frida Cydia/Sileo repository installs `frida-server`, which runs
  as a launch daemon and is reached over USB with the same `frida -U`
  commands as Android. Record the jailbreak tool and iOS version in the
  device state; checkra1n-class (bootrom) and palera1n-class
  jailbreaks leave different artefacts, and a detection finding may be
  about the jailbreak, not the instrumentation.
- **Gadget mode without a jailbreak** is the standard route for owned
  apps on stock devices: `objection patchipa` injects the gadget and
  re-signs with a development certificate:

```bash
objection patchipa --source Example.ipa --codesign-signature 'Apple Development: Lab Dev (TEAMID1234)'
# produces Example.objection.ipa; install with a device-management tool, then:
objection -N --host 192.0.2.10 -g com.example.app explore
```

  The re-signed build runs under a development profile: record that
  its entitlements differ from the store build (no App Store receipt,
  different team ID), because entitlement-sensitive behaviour —
  keychain access groups, associated domains — can differ for reasons
  that are not findings.
- **Class discovery**: Objective-C's runtime is introspectable, so
  `ios hooking list classes` and `ios hooking search classes` work
  without symbols. For offline triage, `class-dump` extracts the same
  headers from the binary:

```bash
class-dump -H Example.app/Example -o ./headers
grep -R 'CertificatePinner\|TrustKit\|pinning' ./headers | head
```

  Swift classes appear in the Objective-C runtime only where bridged;
  pure Swift logic needs symbol-level work (`nm`, disassembly) and
  native hooks, and a clean Objective-C survey must not be reported as
  full coverage of a Swift-heavy build.
- **Hooking an Objective-C method** uses the method's implementation
  pointer; the canonical shape:

```javascript
if (ObjC.available) {
  var AuthManager = ObjC.classes.AuthManager;
  var method = AuthManager['- isJailbroken'];
  Interceptor.attach(method.implementation, {
    onLeave: function (retval) {
      console.log('[ios] -[AuthManager isJailbroken] -> ' + retval.toInt32() + ' (forced 0)');
      retval.replace(0);
    }
  });
}
```

## Network interception pairing

Instrumentation and proxying are usually run together, and their setup
interactions cause a large share of wasted runs. The working order:

1. **Proxy first, instrumentation second.** Configure the device proxy
   (Wi-Fi proxy settings, or on Android
   `adb shell settings put global http_proxy 192.168.10.5:8080`, cleared
   at teardown with `adb shell settings delete global http_proxy`) and
   run the uninstrumented baseline. If the baseline is not refused,
   pinning may be absent and hooks may be unnecessary.
2. **CA placement decides what "trusted" means.** On Android 7 and
   later (targetSdk 24+), apps ignore user-installed CAs by default and
   trust only the system store. Options, in the order this skill
   prefers them: (a) install the proxy CA into the system store on the
   rooted lab device — generate the Android-format name with
   `openssl x509 -inform PEM -subject_hash_old -in proxy-ca.pem`, rename
   the certificate to `<hash>.0`, push to
   `/system/etc/security/cacerts/` and set mode `0644`; (b) for a
   debuggable test build, add a Network Security Config that trusts
   user CAs for the lab domains only:

```xml
<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <domain-config>
        <domain includeSubdomains="true">lab-api.example.internal</domain>
        <trust-anchors>
            <certificates src="user" />
            <certificates src="system" />
        </trust-anchors>
    </domain-config>
</network-security-config>
```

   (c) rely on the pinning hooks to make trust moot — valid, but then
   the report must not claim the CA was trusted, only that verification
   was neutralised. On iOS, install the proxy profile and then enable
   full trust under Settings → General → About → Certificate Trust
   Settings; a profile installed without the trust toggle is the iOS
   equivalent of a baseline error.
3. **Record the trust state in every capture.** Proxy logs are evidence
   only alongside: CA location (system/user/profile), proxy address,
   whether hooks were active, and the pre-bypass refusal. A capture
   file alone proves a session happened, not which control allowed it.
4. **Non-HTTP channels need their own plan.** WebSockets over the
   proxied connection are visible once TLS is intercepted; raw TCP,
   UDP/QUIC, and gRPC over HTTP/2 each need either app-layer hooks on
   the channel's send/receive functions or a proxy that speaks the
   protocol. Inventory channels from the baseline before promising
   traffic coverage.
5. **Teardown is verified, not assumed.** Remove the proxy setting,
   remove the CA (system-store file or profile), and confirm a normal
   connection succeeds and the proxy sees no further traffic. Leftover
   trust is the highest-impact teardown failure in this skill: it
   silently weakens the lab device for its next use.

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

## Worked walkthrough

Authorized lab example: a tester-owned Android device/emulator and a
lab app build you control. The walkthrough proves one runtime
control (a pinning check) is observable and bypassable in the lab,
then states what that does and does not prove about production.

1. **Baseline.** Install the lab build, point the device at the
   tester proxy, and confirm the pinned endpoint rejects the proxy
   CA while an unpinned endpoint succeeds. Record both: the
   differential is the control existing at all.
2. **Attach.** With frida-server running on the lab device:

```bash
frida-ps -U | grep -i labapp
frida -U -f com.lab.example -l observe.js
```

```javascript
// observe.js -- observation first: log the check, change nothing.
// Frida 17+: bridges are imported, not bundled (see Sources).
import Java from "frida-java-bridge";

Java.perform(() => {
  const Pin = Java.use("com.lab.example.PinningCheck");
  Pin.verify.implementation = function (host) {
    const result = this.verify(host);
    console.log("[pin] host=" + host + " result=" + result);
    return result;               // observe-only: original verdict
  };
});
```

3. **Prove control location.** Trigger the pinned request; the log
   line names the host and verdict. If no log appears, the check
   lives elsewhere (native library, different class) — that negative
   result is recorded, not forced.
4. **Bypass in the lab only.** Flip the return value in a second
   script version, re-run, and confirm the proxy now sees the lab
   endpoint's traffic. This proves the check is client-side and
   single-point in this build.
5. **State the limit.** A lab bypass proves the control's location
   and nature; production impact depends on server-side attestation
   (Play Integrity / App Attest), pin rotation, and whether the API
   trusts the client beyond transport. Report those as separate
   checks, not as assumptions.
6. **Cleanup.** Remove frida-server, proxy CA, and lab build from
   the device; note versions (Frida, app build, Android) in evidence
   so the result is reproducible.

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

## Sources & references

Primary documentation and public research this skill's techniques rest
on. Tool behaviour claims should be re-verified against the version in
hand; APIs cited here are the documented ones at time of writing.

- Frida official documentation — https://frida.re/docs/home/ — modes of
  operation (Server, Gadget, injected), the JavaScript API reference
  (Interceptor, Stalker, Module, Memory), the Java bridge API
  (`Java.use`, overloads, `Java.choose`, `Java.enumerateLoadedClasses`),
  and the Objective-C bridge API.
- Frida Gadget documentation — https://frida.re/docs/gadget/ — gadget
  interaction modes (listen, connect, script) and the
  `FridaGadget.config` format used in the architecture section.
- Objection documentation and wiki — https://github.com/sensepost/objection
  and https://github.com/sensepost/objection/wiki — the `android`/`ios`
  hooking command trees, `sslpinning disable`, `root disable`,
  `jailbreak disable`, keystore/keychain commands, and the
  `patchapk`/`patchipa` workflows.
- OWASP Mobile Application Security Testing Guide (MASTG) —
  https://mas.owasp.org/MASTG/ — the testing-guide sections on runtime
  instrumentation, certificate pinning testing, root/jailbreak detection
  testing, and local storage inspection that this skill's workflow
  parallels.
- OWASP Mobile Application Security Weakness Enumeration (MASWE) and
  the MASVS control set — https://mas.owasp.org/ — the weakness and
  control vocabulary used when rating the findings this skill produces.
- Android Developers documentation on Network Security Configuration —
  https://developer.android.com/privacy-and-security/security-config —
  the Android 7+ user-CA trust behaviour and the
  `network-security-config` format used in the interception section.
- Public Frida community research, including the widely used
  codeshare scripts for TrustManager, OkHttp, and Flutter BoringSSL
  bypass patterns (https://codeshare.frida.re), which the taxonomy
  section re-derives with per-layer attribution rather than copying as
  monolithic bypass bundles.
- Corellium and NowSecure public research on mobile runtime analysis
  and RASP/anti-instrumentation behaviour, used at survey level for the
  detection-surface catalogue (agent artefacts, thread naming, port and
  protocol probing) in the anti-instrumentation section.
- Magisk project documentation — https://topjohnwu.github.io/Magisk/ —
  Zygisk and denylist behaviour referenced in the root-detection
  assessment notes.

Additional verified references:

- Frida, *JavaScript API* documentation —
  https://frida.re/docs/javascript-api/ — Interceptor, Stalker,
  Module/Memory APIs and the Java/Objective-C bridge surface this
  skill hooks through.
- Frida, *Bridges* documentation — https://frida.re/docs/bridges/ —
  from Frida 17.0.0 the Java/ObjC/Swift bridges are no longer bundled
  with the GumJS runtime and must be imported and compiled
  (frida-compile); the REPL and frida-trace still bundle them.
- Frida, *Android* examples — https://frida.re/docs/examples/android/
  — canonical Java-bridge hooking patterns (`Java.perform`,
  `Java.use`, overload selection).
- OWASP MASTG, *MASTG-TECH-0012: Bypassing Certificate Pinning* —
  https://mas.owasp.org/MASTG-TECH-0012/ — Frida/Objection unpinning
  routes and static pin replacement, with per-framework limits.
- Apple Developer, *App Transport Security* —
  https://developer.apple.com/documentation/security/preventing-insecure-network-connections
  — ATS defaults and exception keys behind iOS interception setup.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
