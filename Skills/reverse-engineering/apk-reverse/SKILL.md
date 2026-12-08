---
name: apk-reverse
description: Reverse engineer Android APK packages end to end: unpacking, jadx decompilation, smali patching, Frida hooking, pinning analysis, and repackaging.
---
# APK Reverse Engineering
Take an Android package from sealed artefact to understood, testable behaviour across its Java, resource, and native layers.

## Overview
- An APK is a signed ZIP archive with a predictable internal structure.
- Understanding an APK means understanding four layers: manifest, code, resources, and native libraries.
- The manifest declares what the app is allowed to do and which components exist.
- Code ships as DEX bytecode, usually decompiled to readable Java-like source for study.
- Smali is the human-readable assembly of DEX and is the layer where precise patching happens.
- Resources carry strings, layouts, network configuration, and often overlooked security settings.
- Native libraries hold performance-critical or deliberately hidden logic behind the JNI boundary.
- Static decompilation answers most questions; dynamic hooking answers the rest on a live device.
- Repackaging proves a patch works but changes the signature, and that change has real consequences.
- Every finding should name its layer: manifest, Java, smali, resource, or native.
- Work on copies: the original APK, its hash, and its signing certificate are evidence.
- Obfuscation is normal in production apps and is a reading problem, not a dead end.
- A decompiler failing on one method does not make the app unanalysable; smali always remains.
- The strongest results combine static reading with runtime observation of the same code path.
- This skill covers triage, decompilation, patching, hooking, pinning analysis, and repack verification.
- It also covers the handoff point where native library analysis becomes a general binary task.

## When to use
- Use this skill when the target is an Android application package and its behaviour must be understood.
- Use it to audit an app you own or are engaged to assess for security-relevant behaviour.
- Use it to locate login, token handling, request signing, or encryption logic inside an app.
- Use it to characterise certificate pinning, root detection, or emulator detection implementations.
- Use it to review a manifest for exported components, dangerous permissions, and misconfigurations.
- Use it when an app must be patched on a test build to verify a suspected behaviour.
- Use it when runtime observation is needed because static code is obfuscated or dynamically loaded.
- Use it for CTF and training targets distributed as APK files.
- Use it to prepare a native library for deeper binary analysis by identifying which library matters.
- Do not use it to bypass protections on apps you have no right to assess.
- Do not use it for iOS packages; the format, tooling, and signing model differ fundamentally.
- Do not use it for pure backend API testing where the app itself is not in question.
- If the decisive logic turns out to live entirely in a native library, hand that library to general binary analysis.
- If the app is a thin web wrapper, the interesting surface may be its web content rather than its DEX code.

## Authorization & scope
- Authorization gate: before any active step, record the target, the scope, and the permission relied on.
- Target means the exact APK: package name, version, SHA-256 hash, and source.
- Scope means what may be done: static only, dynamic on a test device, patching, or repackaging.
- Permission means who authorised the work and on what basis.
- Authorized use only: your own apps, CTF targets, or apps the owner has engaged you to assess.
- Dynamic work belongs on a test device or emulator with test accounts, never on a personal daily device.
- Do not proceed to installation, hooking, or repackaging until that record exists.
- Never redistribute a repackaged build of someone else's app; repackaging is an analysis technique.
- A repackaged build must never be presented as the original; its signature differs and must be disclosed.
- Respect store policies and applicable law; assessment authorization does not grant distribution rights.
- Credentials or tokens recovered from an app are evidence: record, protect, and report them, never reuse them.
- Test accounts used during dynamic analysis should be created for the engagement and removed afterwards.
- Network observation stays within scope: capture the app's traffic, not the device's unrelated traffic.
- If the app handles real user data, stop dynamic work and escalate for a sanitised test environment.
- Document any scope exception immediately, with who approved it and why.
- The authorization record travels with the case notes and is summarised in the final report.

## Workflow
1. Phase 1 - Intake and preservation.
   - Copy the APK into the case folder; never modify the original file.
   - Record SHA-256 hash, file size, package name, and version information.
   - Record the signing certificate fingerprint; it identifies the original publisher.
   - Write the authorization record described in the previous section.
   - Prepare the dynamic environment early: test device or emulator, with tooling verified working.
2. Phase 2 - Structure triage.
   - List the archive contents and note DEX count, library folders, and asset bundles.
   - Identify whether the app is single-DEX or multi-DEX, and whether code loads dynamically.
   - Note bundled frameworks: cross-platform runtimes change where the real logic lives.
   - Check for packer or protector fingerprints before assuming decompilation will be clean.
   - Inventory native libraries per architecture and rank them by size and likely purpose.
3. Phase 3 - Manifest review.
   - Extract the decoded manifest and record package, permissions, and component inventory.
   - Mark every exported activity, service, receiver, and provider, and its permission guard.
   - Identify the launcher activity and the application class; analysis starts at those entry points.
   - Note backup flags, debuggable flags, cleartext traffic settings, and network security config.
   - Record deep link schemes and intent filters; they are externally reachable input surfaces.
4. Phase 4 - Decompilation and Java-layer reading.
   - Decompile the DEX code to Java-like source with a DEX decompiler.
   - Read the application class and launcher activity first to learn initialisation order.
   - Search by theme: authentication, networking, cryptography, storage, web views, device checks.
   - Follow the networking stack: client construction, interceptors, and certificate configuration.
   - Map where tokens and keys are created, stored, and attached to requests.
   - Note decompiler failures per method; those methods get read in smali instead.
5. Phase 5 - Resource and configuration review.
   - Read string resources for endpoints, keys, feature flags, and environment names.
   - Review the network security configuration for cleartext and pinning declarations.
   - Inspect assets and raw resources for bundled configuration, certificates, and web content.
   - Check layouts and navigation graphs only where they clarify a behaviour under study.
6. Phase 6 - Smali confirmation and patching.
   - Drop to smali when decompiled output is missing, wrong, or when a patch is planned.
   - Confirm the exact registers and branch structure before editing any instruction.
   - Patch minimally: flip the deciding branch, force the safe return value, or neutralise the check.
   - Keep a patch log: file, method, original instruction, replacement instruction, reason.
   - Rebuild, align, and sign the modified package with a clearly identified test key.
7. Phase 7 - Dynamic hooking.
   - Verify the instrumentation server on the device matches the client tooling version.
   - Start with observation hooks: log arguments and return values, change nothing.
   - Hook the Java layer first; move to native hooks only when the Java layer is a thin wrapper.
   - Target cryptographic APIs, message digests, and key handling to recover inputs and outputs.
   - Target the networking layer to observe requests as the app constructs them.
   - Only after observation, use hooks that alter return values to test a hypothesis.
8. Phase 8 - Pinning and transport analysis.
   - Determine whether pinning exists, where it is implemented, and what failure looks like.
   - Classify the mechanism: declarative configuration, library-based, custom code, or native.
   - Observe the failure mode on a proxied connection before attempting any neutralisation.
   - Test neutralisation on the test build or through hooks, within scope, and record the method.
   - Report pinning as a design finding either way: present and sound, present and weak, or absent.
9. Phase 9 - Native handoff.
   - Identify which native library implements the behaviour still unexplained at the Java layer.
   - Map JNI registrations: static name-based bindings versus dynamic registration tables.
   - Record exported symbols, imported functions, and the Java methods each native function serves.
   - Hand the library to general binary analysis with that map attached as starting context.
10. Phase 10 - Repack verification and reporting.
    - Install the rebuilt package on the test device and confirm it launches and runs the patched path.
    - Compare behaviour between original and rebuilt builds; note every difference, expected or not.
    - Verify the new signature and state plainly that it is not the publisher's signature.
    - Write the report using the Evidence, Finding, Path structure defined later in this skill.
    - Archive original APK, decompilation, patch log, hooks, and report together.

## Techniques
| APK element | What it contains | What to look for |
|---|---|---|
| AndroidManifest.xml | Components, permissions, app flags | Exported components, debuggable flag, backup settings |
| classes.dex and siblings | Compiled DEX bytecode | Main application code; multiple files mean multi-DEX |
| resources.arsc | Compiled resource table | String and configuration values referenced by code |
| res/ | Layouts, drawables, XML configs | Network security config, provider paths, web assets |
| assets/ | Raw bundled files | Config files, certificates, HTML and JavaScript bundles |
| lib/ per-ABI folders | Native shared libraries | JNI logic, crypto, checks hidden from the Java layer |
| META-INF/ | Signature and manifest digests | Original signer identity and integrity data |
| kotlin/ or similar metadata | Language runtime metadata | Framework fingerprints that shape decompilation |

| Triage signal | Likely meaning | Next step |
|---|---|---|
| Many DEX files | Large app or multi-DEX build | Decompile all; search across the full output |
| Tiny DEX, huge native library | Logic pushed into native code | Prioritise the native handoff phase |
| Few readable class names | Obfuscation applied | Rely on string references, call graphs, and runtime hooks |
| Decompiler errors clustered in one area | Obfuscation or protector at work there | Read that area in smali; hook it dynamically |
| Dynamic code loading calls | Code arrives after install | Capture the loaded code at runtime before judging coverage |
| Cross-platform runtime markers | Logic lives in a bundled runtime | Analyse the bundle format for that runtime, not just DEX |
| Packed or encrypted DEX | Protector in use | Dump DEX from memory at runtime on the test device |
| No network config, custom client code | Pinning likely hand-rolled | Search trust and hostname verification code directly |

| Smali task | Approach | Pitfall |
|---|---|---|
| Read a decompiler-skipped method | Read registers and control flow directly in smali | Register reuse makes long methods easy to misread |
| Force a boolean check to pass | Change the return constant in the deciding method | The same check may exist in several overloads |
| Neutralise a root check | Patch each detection method's return path | Checks may also live in native code |
| Change a branch outcome | Invert the conditional at the deciding comparison | Inverting the wrong branch breaks unrelated flow |
| Log without a debugger | Insert logging calls around the target instruction | Added calls shift registers if inserted carelessly |
| Edit a string constant | Change the const-string at its single definition | The string may be built or decrypted at runtime instead |
| Patch an integer flag | Adjust the constant loaded before the comparison | Width matters: narrow constants sign-extend unexpectedly |
| Verify a patch | Rebuild, reinstall, and exercise the exact path | Launching the app is not the same as exercising the path |

| Hook target | Layer | What it reveals |
|---|---|---|
| HTTP client request builder | Java | Final URLs, headers, and bodies as the app sends them |
| Response handling | Java | How responses are parsed and which errors are hidden |
| Cipher and digest APIs | Java | Plaintext, keys, inputs, and outputs of crypto operations |
| Keystore access | Java | Which keys the app loads and when |
| Shared preferences and files | Java | What the app persists and in what form |
| WebView bridges | Java | JavaScript-exposed methods and the data crossing the bridge |
| Root and environment checks | Java | Which signals each check tests and its verdict |
| Certificate verification callbacks | Java | Pinning decisions, accepted chains, and failure handling |
| JNI entry points | Native boundary | Arguments crossing from Java into native logic |
| Exported native functions | Native | Direct observation of hidden logic inputs and outputs |

| Pinning mechanism | Where declared or coded | Analysis approach |
|---|---|---|
| Network security config pins | XML configuration | Read the declared pins and the domains they cover |
| Library-based pinning | HTTP client configuration in code | Find the client builder and its pin list |
| Custom trust manager | Hand-written verification class | Read the comparison logic; look for fail-open errors |
| Hostname verification override | Custom verifier class | Check whether any hostname is accepted |
| Native pinning | Inside a native library | Observe verification at the native boundary dynamically |
| No pinning | Default platform verification only | Confirm by observing a successful proxied session |
| Pinning with backup pins | Configuration or code | Note expiry and backup handling as resilience findings |
| Pinning that fails open | Exception paths in verification code | Trace the exception path; a swallowed error is a weakness |

| Repackaging step | Purpose | Consequence if skipped |
|---|---|---|
| Decode with resource support | Editable manifest, resources, and smali | Binary XML cannot be edited reliably by hand |
| Rebuild the package | Produce an installable modified APK | Edits remain untested theory |
| Align the archive | Optimise resource access as the platform expects | Some installs or resource loads misbehave |
| Sign with a test key | Satisfy the platform signature requirement | Unsigned packages will not install |
| Verify the signature | Confirm signing completed correctly | A corrupt signature fails late and confusingly |
| Install over a clean state | Avoid stale data from the original install | Signature mismatch blocks in-place upgrade anyway |
| Exercise the patched path | Prove the patch changes the intended behaviour | An untested patch is a guess, not a result |

- Signature implications are structural, not cosmetic: a resigned app is a different signer identity.
- Updates from the original publisher will not install over a resigned build, and vice versa.
- Features bound to the original certificate, such as key hashes registered with third parties, break after resigning.
- Report every repackaged artefact as a test build signed with the engagement test key.
- Some apps verify their own signature at runtime; expect that check and catalogue it like any other.
- Manifest review findings rank by reachability: an exported component with no permission guard outranks a theoretical one.
- Deeplink handlers deserve targeted review because they accept input from other apps and the web.
- Content providers deserve a dedicated pass: exported providers have a long history of data exposure.
- WebView settings form their own checklist: file access, bridge exposure, and mixed content handling.
- Resource review frequently finds environment endpoints and keys that code search alone misses.
- When decompiled names are obfuscated, anchor analysis on strings, API calls, and library boundaries.
- Framework code is usually identifiable and skippable; application packages carry the behaviour that matters.
- Third-party SDKs should be inventoried, since they add network endpoints, data collection, and their own pinning.
- Dynamic loading means the shipped DEX is not the whole program; coverage claims must say so.
- Runtime DEX dumping belongs on the test device, within scope, with the dump hashed into the case record.
- Hooking discipline: observe first, modify second, and never modify before a baseline trace exists.
- A hook that changes a return value proves what the value controls; log the original value every time.
- Version mismatch between instrumentation server and client is the most common dynamic-analysis failure.
- Emulators are convenient but detectable; some checks behave differently there than on hardware.
- Record device model, OS version, and instrumentation versions for every dynamic finding.
- Native libraries should be triaged per ABI; start with the ABI of the test device.
- Dynamic JNI registration hides function names; resolve the registration table before deep native work.
- If a native library is stripped, its imports and JNI boundary still reveal its role.
- The handoff to native analysis must state which Java methods call into the library and with what data.

| Manifest item | Secure posture | Finding when wrong |
|---|---|---|
| Debuggable flag | Off in release builds | Anyone with device access can attach tooling and inspect the app |
| Backup flag | Off, or backup rules exclude sensitive data | App data extractable through the backup channel |
| Cleartext traffic | Disabled globally, narrow exceptions only | Credentials and tokens cross the network readable |
| Exported activity | Non-exported unless sharing is intended | Other apps can launch internal screens with crafted input |
| Exported service | Permission-guarded | Other apps can invoke background functionality |
| Exported receiver | Permission-guarded for sensitive actions | Forged broadcasts can trigger privileged behaviour |
| Exported provider | Non-exported or guarded, read and write split | Cross-app data read or modification |
| Deeplink scheme | Verified links preferred, input validated | Any app or web page can drive the handler with hostile data |
| File provider paths | Narrowest paths that still function | Over-broad paths expose private files through sharing intents |
| Network security config | Pinned or default-secure, no user CA trust in release | Test certificates silently trusted by production builds |

| Runtime exploration task | Instrumentation approach | What it settles |
|---|---|---|
| Enumerate loaded classes | Runtime class listing filtered by package | Which code actually shipped and loaded, versus what was expected |
| Watch a class's methods | Method-level tracing on the suspect class | Which overload runs and with what arguments |
| Find where a value is built | Stack traces from a hooked sink | The true construction site of a token, header, or signature |
| Test a root check | Return-value override per detection method | Which signal the verdict actually depends on |
| Test pinning | Verification callback override on a test build | Whether pinning is the only barrier to traffic observation |
| Observe encrypted storage | Hook the crypto boundary, not the storage call | Plaintext values without reversing the storage format |
| Follow dynamic loading | Hook the class-loader entry points | The moment extra code arrives and where it comes from |
| Compare builds at runtime | Same hooks against original and rebuilt builds | Whether a patch changed only the intended behaviour |

| JNI handoff item | What to record | Why it matters |
|---|---|---|
| Library name and ABI | Exact file analysed and its architecture | Findings do not transfer blindly between ABIs |
| Loading site | Which class loads the library and when | Establishes when native logic becomes available |
| Static bindings | Java method names matching exported symbols | The fastest map of the native surface |
| Dynamic registration | Registration table location and entries | Recovers names that static binding hides |
| Argument profile | Types crossing the boundary per method | Tells the native analyst what the inputs mean |
| Return contract | What the Java layer expects back | Focuses native reading on the values that decide behaviour |
| Embedded strings | Endpoints, keys, or check names in the library | Often reveals purpose before any disassembly |
| Import profile | Crypto, network, or environment APIs imported | Indicates what the library is capable of doing alone |

- Treat split packages and app bundles as scope items: the base package alone may not contain all code or resources.
- When only a bundle is available, record which splits were obtained and which are missing from the case.
- Screenshots and screen recordings are useful dynamic evidence for UI-driven flows that logs describe poorly.
- Accessibility-driven automation can drive repetitive flows, but its actions must be logged like manual ones.
- Background behaviour matters: receivers and scheduled work may hold logic that no screen ever shows.
- Widgets, tiles, and shortcuts are additional entry points and belong in the component inventory.
- Cross-check the manifest against code: components declared but never referenced still expand attack surface.
- Version-to-version diffs of the same app are high-value: decompile both and compare the areas that changed.
- Keep hook scripts small and single-purpose; a library of small hooks survives app updates better than one giant script.
- When an app detects instrumentation and exits, catalogue the detection before attempting any countermeasure.
- Prefer spawn-mode instrumentation when early initialisation logic is the subject, attach-mode for settled state.
- Record whether each dynamic result came from an emulator or physical hardware; some checks diverge between them.

## Tooling
- Terminal and shell: archive listing, hashing, text search across decompiled output, and scripting.
- Use the shell to inventory the APK before opening any heavyweight tool.
- REA: use for structured analysis of native libraries extracted from the package.
- A DEX decompiler (jadx is the common choice): produces Java-like source for the reading phase.
- An APK unpacking and rebuilding tool (apktool is the common choice): decodes resources and smali.
- A dynamic instrumentation framework (Frida is the common choice): Java and native hooking on device.
- A companion instrumentation helper (objection-style tooling): speeds up common runtime exploration tasks.
- The platform bridge tool (adb is the standard): installation, file transfer, logs, and shell access.
- Archive alignment and signing tools from the platform build tools: required for the repack chain.
- A manifest and resource viewer: quick structured reading without a full decode when triage is enough.
- A general disassembler or decompiler: for the native libraries handed off from the Java layer.
- A network proxy with a test CA: for observing transport behaviour and pinning failure modes.
- Log viewing on device: crash and verification errors often explain a silent failure immediately.
- Pin tool versions in the report; decompiler output quality varies noticeably between releases.
- Verify each tool against the test device before the session, not during a failing hook attempt.
- Prefer the decode outputs as searchable text; most questions are answered with disciplined searching.

| Task | Tool category | Typical output |
|---|---|---|
| Inventory the package | Archive lister and shell | Structure map and ABI list |
| Read the manifest | APK decoder | Component and permission inventory |
| Read application logic | DEX decompiler | Searchable Java-like source tree |
| Patch behaviour | Smali editor plus rebuild chain | Signed test build and patch log |
| Observe runtime | Instrumentation framework | Hook logs with arguments and returns |
| Observe traffic | Proxy with test CA | Request log or a pinning failure record |
| Analyse native code | Disassembler via REA | Function map and JNI boundary notes |
| Verify a build | Signature verification tool | Signer identity and integrity result |

## Evidence & reporting
- Structure every result as Evidence, then Finding, then Path.
- Evidence: the raw observation - a manifest entry, a decompiled method, a hook log, a proxy failure, a hash.
- Finding: what the evidence proves, stated narrowly, with the layer named and confidence labelled.
- Path: the steps taken, from APK hash through tool actions to the observation, so the work reproduces.
- Cite code evidence by class and method, plus the decompiled file location in the case folder.
- Cite dynamic evidence by hook name, device, OS version, and the exact input or action performed.
- Keep the patch log as evidence: every smali change with its before and after instructions.
- Report the original signing certificate fingerprint and the test key fingerprint separately and clearly.
- Include negative results: components checked and found correctly guarded are findings too.
- State coverage honestly: which DEX files, libraries, and flows were examined, and which were not.
- When code is dynamically loaded and was not captured, say so; coverage claims must not overreach.
- A minimal report contains: package identity, authorization summary, component inventory, and key findings.
- A full report adds: data-flow notes, pinning assessment, patch log, hook scripts, and native handoff notes.
- Write for a reader who has the APK and the case folder but not your memory of the session.

| Report element | Must contain | Common omission to avoid |
|---|---|---|
| Package identity | Name, version, hash, signer fingerprint | Findings attached to an unidentified build |
| Authorization | Target, scope, permission basis | Dynamic work with no recorded basis |
| Component inventory | Exported components and their guards | Reviewing code while ignoring reachable surface |
| Layer findings | Evidence, Finding, Path per item, layer named | Mixing Java and native claims without distinction |
| Pinning assessment | Mechanism, location, failure mode | Claiming pinning from a config file never exercised |
| Patch record | Each change, its reason, its test result | A rebuilt APK with no record of what changed |
| Limitations | Untested flows, uncaptured dynamic code | Presenting partial coverage as complete |

## Defence notes
- Assume the shipped APK will be decompiled; never embed secrets that must stay secret.
- Keep keys, tokens, and signing logic server-side wherever the design allows.
- Pinning raises the cost of traffic inspection but is not a substitute for transport encryption or auth.
- Root and emulator detection are signals for a risk engine, not hard security boundaries.
- Obfuscation slows reading; it does not protect a secret that the app itself must use.
- Minimise exported components, and guard every necessary export with a permission.
- Disable debugging and backup features in release builds, and verify on the release artefact.
- Store sensitive data with platform keystore-backed encryption, not hand-rolled schemes.
- Treat WebView bridges as public APIs: anything exposed there is reachable by loaded content.
- Review the network security configuration as code; cleartext exceptions are frequent accidents.
- Test the release build with this same workflow; debug builds hide release-only mistakes.
- Remember the manifest is public: it should declare nothing you would not publish.

## Common mistakes
- Modifying the original APK instead of a working copy.
- Installing or hooking before the authorization record exists.
- Reading decompiled output without ever checking the manifest or entry points.
- Declaring an app unanalysable because one decompiler errored on some methods.
- Staying in the Java layer when the decisive logic plainly lives in a native library.
- Patching smali before confirming the method is the one actually executed.
- Editing smali without tracking register usage, then blaming the rebuild tool for crashes.
- Repackaging without aligning and signing, then treating the install failure as a patch failure.
- Reporting a resigned test build as if it were the publisher's build.
- Hooking with mismatched instrumentation versions and debugging the wrong problem for hours.
- Changing return values in hooks before recording a baseline observation trace.
- Claiming pinning exists because a config mentions it, without observing a failure or success.
- Ignoring dynamically loaded code while claiming full coverage of app behaviour.
- Overlooking exported providers and deeplink handlers while reviewing only activities.
- Leaving test accounts, captured traffic, or recovered tokens in unprotected case files.
- Reporting findings without the APK hash, so nobody can tell which build they describe.
- Searching decompiled code with a single keyword and stopping at the first hit.
- Assuming the first DEX file holds the application class in a multi-DEX build.
- Reviewing only the base package when splits or bundles carry part of the code.
- Trusting a string resource value without checking whether code overrides it at runtime.
- Treating an SDK's network calls as the app's own behaviour without separating the two.
- Forgetting to check the application class, where pinning and checks are often installed early.
- Patching a check in Java while its native twin keeps enforcing the original verdict.
- Rebuilding with a different tool version mid-case and chasing output differences as findings.
- Installing the test build on a device that still holds real accounts or personal data.
- Capturing traffic for the whole device instead of scoping observation to the target app.
- Declaring a WebView safe without inventorying its JavaScript bridge methods.
- Skipping the provider-paths configuration while reviewing file-sharing behaviour.
- Losing the link between a hook log and the app version it was captured from.
- Writing up pinning as absent after testing only one network configuration.
- Handing a native library to binary analysis without its JNI boundary map.

## Self-check
- [ ] Authorization record exists: target, scope, and permission written before active steps.
- [ ] Original APK preserved untouched, with SHA-256 hash and signer fingerprint recorded.
- [ ] Archive structure inventoried: DEX count, ABI libraries, frameworks, packer signals.
- [ ] Manifest fully reviewed: permissions, exported components, guards, and app flags.
- [ ] Entry points read first: application class and launcher activity understood.
- [ ] Decompiled code searched by theme: auth, network, crypto, storage, WebView, checks.
- [ ] Decompiler gaps identified and covered by smali reading.
- [ ] Network security configuration and string resources reviewed.
- [ ] Every patch logged with file, method, original and replacement instructions.
- [ ] Rebuilt package aligned, signed with the test key, and verified before install.
- [ ] Patched path actually exercised on the test device, not merely launched.
- [ ] Hooks observed before they modified anything; baseline traces saved.
- [ ] Pinning classified by mechanism and confirmed by observed behaviour.
- [ ] Native libraries inventoried, with JNI boundary mapped for any handoff.
- [ ] Report follows Evidence, Finding, Path, with coverage and limitations stated.
- [ ] Test builds clearly labelled as resigned; no artefact misrepresents its signer.
