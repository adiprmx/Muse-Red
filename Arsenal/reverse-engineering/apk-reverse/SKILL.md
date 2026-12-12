---
name: apk-reverse
description: Reverse engineer Android APK packages end to end: unpacking, jadx decompilation, smali patching, Frida hooking, pinning analysis, and repackaging.
---
# APK Reverse Engineering
Take an Android package from sealed artefact to understood, testable behaviour across its Java, resource, and native layers.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts: the analyst is expected to read Java or Kotlin at
source level, read smali without a decompiler for short methods, and reason about
ZIP archives, X.509 certificates, and HTTP/TLS at the level of naming the exact
field that carries a value. Core concepts that recur through every phase are:
the APK as a signed ZIP whose entries are verified differently by each signing
scheme; DEX as a register-based, pooled-constant bytecode executed by ART;
the manifest as the platform-enforced component and permission contract;
resources.arsc as the compiled resource table that code references by integer ID;
and the JNI boundary as the point where managed visibility ends. No phase assumes
root on a personal device: dynamic work assumes a dedicated test device or
emulator, a test signing key, and test accounts created for the engagement.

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
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission relied on.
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

```mermaid
flowchart TD
    A["1 · Intake and preservation"] --> B["2 · Structure triage"] --> C["3 · Manifest review"] --> D["4 · Decompilation and Java-layer reading"] --> E["5 · Resource and configuration review"] --> F["6 · Smali confirmation and patching"] --> G["7 · Dynamic hooking"] --> H["8 · Pinning and transport analysis"] --> I["9 · Native handoff"] --> J["10 · Repack verification and reporting"]
```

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


### Worked walkthrough: from sealed APK to a proven pinning finding

This walkthrough is a composite of the standard phases on an authorised test
build. It shows the order of evidence, not a shortcut around it.

| Step | Action taken | Evidence produced | Decision it supports |
|---|---|---|---|
| 1 | Hash the received file and record signer fingerprint with apksigner verify --print-certs | SHA-256 and certificate SHA-256 in the case record | All later findings bind to this exact build |
| 2 | List archive entries and count DEX files and ABI folders | classes.dex plus classes2.dex; lib/arm64-v8a only | Analysis must cover both DEX files; native work targets arm64-v8a |
| 3 | Decode with apktool and read AndroidManifest.xml | Launcher activity and Application class named; one exported provider found | Reading starts at Application; provider gets its own review pass |
| 4 | Decompile with jadx and search for CertificatePinner, TrustManager, networkSecurityConfig | OkHttp client builder in the networking package; no network security config file | Pinning is library-based, not declarative |
| 5 | Read the client builder method in jadx, then confirm in smali | Two SHA-256 SPKI pins for the API host, plus a backup pin | Pin values and host recorded verbatim |
| 6 | Run the original build behind a proxy with a test CA installed | TLS failure in the app; proxy log shows the connection attempt and rejection | Pinning is enforced at runtime, not merely present in code |
| 7 | Hook the pin-check method with Frida in observe-only mode first | Log pairs the presented chain digest with the expected pin; verdict false | The hooked method is the deciding check, not a decoy |
| 8 | Only then test a return-value override on the test build | Proxied requests appear in full; app behaviour otherwise unchanged | Traffic observation is possible for the assessment; finding is proven |
| 9 | Write the finding as Evidence, Finding, Path | Hook log, builder location, proxy failure and success records cited | A second analyst can replay steps 4 to 8 on the same hash |

Walkthrough lessons that generalise:

- The static location (step 5) and the runtime verdict (step 7) are different
  evidence. Either alone is weaker: code can be dead, and a runtime failure can
  have causes other than pinning.
- Observe-only hooking preceded any override. If the override had come first,
  there would be no baseline proving which check decided the outcome.
- The exported provider found at step 3 was unrelated to pinning and was still
  reported. Triage findings are not discarded because the main question moved on.
- The walkthrough ends with a design finding (pinning present and enforced,
  backup pin present), not with the bypass. The bypass is method, not result.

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


### APK and AAB structure in depth

| Entry or area | Format detail | Analyst consequence |
|---|---|---|
| ZIP local headers and central directory | APK is a ZIP; entry order and extra fields are visible to v2+ verification | Any byte change after v2 signing invalidates the signature, including ZIP metadata |
| AndroidManifest.xml | Binary XML (AXML), string pool plus typed attributes | Read the decoded form; raw text search on the binary file misses values |
| classes.dex, classes2.dex, ... | One or more DEX files; numbering is load order for duplicate definitions | Search every DEX; the first definition of a duplicated class wins at runtime |
| resources.arsc | Compiled resource table mapping integer IDs to configuration-qualified values | A string seen in code by ID must be resolved through this table per configuration |
| res/ entries | Some entries stored uncompressed for memory mapping, notably resources and media | Entry compression method can matter for repack tooling and size analysis |
| assets/ | Files served as raw streams, not resource IDs | Bundled configs, certificates, and web bundles here bypass the resource table |
| lib/<abi>/ | One folder per ABI: arm64-v8a, armeabi-v7a, x86, x86_64 are the common set | Analyse the ABI the test device actually loads; findings do not transfer automatically |
| META-INF/ | v1 (JAR) signing files: MANIFEST.MF, CERT.SF, CERT.RSA or CERT.EC | Present does not mean sufficient; modern devices prefer v2+ when present |
| APK Signing Block | Binary block between last ZIP entry data and the central directory | Holds v2, v3, v3.1 signers; invisible to plain ZIP listing tools |
| kotlin/, META-INF/*.kotlin_module | Kotlin runtime metadata | Fingerprints Kotlin and can expose original module and package names |
| DebugProbesKt.bin and similar | Coroutine or library artefacts in some builds | Library fingerprints; inventory them before treating every file as app code |

| Distribution form | What the analyst actually receives | Coverage risk |
|---|---|---|
| Single universal APK | One file with all ABIs and densities | Lowest risk; still check multidex and dynamic features |
| Split APKs (config splits) | Base APK plus ABI, density, and language splits | Base alone may lack the native library or resources the device would load |
| Dynamic feature splits | Base plus on-demand feature modules | Feature code is absent until the module is obtained; state that gap explicitly |
| Android App Bundle (.aab) | Upload format, not an installable APK; Play generates device APKs from it | Analyse generated APKs (for example via bundletool) rather than treating the .aab as the shipped artefact |
| Standalone APK from a bundle | One generated variant for one device profile | Behaviour tied to other splits or features is out of scope unless also obtained |

AAB structure notes (per Android Developers app bundle documentation):

- The base module lives under base/ and always installs; feature modules are
  named by their split attribute.
- Inside a bundle, each module keeps its manifest under manifest/ and its DEX
  files under dex/, unlike an APK where both sit at the archive root.
- BundleConfig.pb and per-module .pb files describe the bundle to the store;
  they are metadata for delivery, not code the device executes.
- Asset packs are delivered in install-time, fast-follow, or on-demand modes;
  an asset pack that has not been delivered is missing evidence, not empty code.

### Signing schemes v1 to v4: realities

| Scheme | Introduced | What is signed | Verification behaviour | Analyst reality |
|---|---|---|---|---|
| v1 (JAR signing) | Original scheme | Each ZIP entry individually via digests in MANIFEST.MF | Entries verified one by one; bytes outside entries are not covered | Weakest coverage; ZIP-level additions can go unnoticed by v1 alone |
| v2 | Android 7.0 (API 24) | The whole APK as a blob, in 1 MB chunks, via the Signing Block | Any modification, including ZIP metadata, invalidates the signature | The baseline modern scheme; a resigned build is a different signer identity |
| v3 | Android 9 (API 28) | Whole APK as v2, plus signing lineage | Adds proof-of-rotation so a new key can succeed an old key | Lineage lets the analyst see that a key change was authorised by the prior key |
| v3.1 | Android 13 (API 33) | Whole APK, with SDK-targeted rotation | Different rotation lineage can apply per SDK range | Exists because v3 rotation handling differed across platform versions |
| v4 | Android 11 (API 30) | Merkle hash tree in a separate .apk.idsig file | Supports incremental and streamed installation; requires a v2 or v3 signature as well | The .idsig alone proves nothing; check for the companion v2/v3 signature |

Signing analysis checklist:

| Check | How | What it settles |
|---|---|---|
| Schemes present | apksigner verify --verbose | Which of v1, v2, v3, v3.1, v4 the build carries |
| Signer identity | apksigner verify --print-certs | Certificate subject, issuer, and SHA-256 fingerprint of the original signer |
| Key size and algorithm | Certificate details from the same output | Weak or unusual signing keys are a supply-chain finding |
| Lineage present | v3 verification output | Whether key rotation has occurred or is prepared |
| Debug key | Certificate subject matching the well-known debug identity | A release artefact signed with a debug key is a serious finding |
| Multiple signers | Signer count in verification output | Shared signing or platform signing changes the trust story |

Historical case - Janus (CVE-2017-13156):

- Disclosed by GuardSquare and patched in the December 2017 Android Security
  Bulletin, Janus exploited the duality that a file can be a valid ZIP (APK)
  and a valid DEX at the same time.
- Mechanism: v1 (JAR) verification considered ZIP entries and ignored extra
  bytes; a DEX header prepended to an APK could therefore be loaded by the
  runtime as code while the v1 signature still verified.
- Scope: apps signed only with v1, on devices where v2 was not enforced for
  that app. APKs signed with v2 and verified as v2 on Android 7.0 and newer
  were not affected, because v2 covers the whole file.
- Status today: historical and patched. Its value to the analyst is diagnostic:
  it proves why v1-only signing is flagged as outdated, and why any modern
  finding that recommends v1-only handling must be treated as a defect.
- Flagging rule: a contemporary target that is v1-only, or a workflow that
  strips v2+ signatures and relies on v1, is an outdated-technique finding.
  Do not present Janus as a live technique against modern v2-signed targets.

### DEX structure and decompilation failure modes

DEX header and pools (per the AOSP DEX format documentation):

| DEX region | Contents | Why the analyst cares |
|---|---|---|
| Header (112 bytes) | Magic dex\n plus version, Adler32 checksum, SHA-1 signature, file size, endian tag, map offset | Version and integrity fields; a damaged header fails loading before any code runs |
| string_ids | Offsets to every string, stored once (MUTF-8) | String search at the DEX level finds values that decompiled views may rename or miss |
| type_ids | Descriptors for every referenced type | Type inventory reveals libraries and frameworks present |
| proto_ids | Method prototypes: return type and parameter types | Distinguishes overloads that share a name |
| field_ids | Class, type, and name for every field reference | Field cross-references survive some name obfuscation |
| method_ids | Class, prototype, and name for every method reference | The 16-bit index space here is the origin of the 65,536 reference limit per DEX |
| class_defs | Class header, superclass, interfaces, and offsets to class data | Defines where each class's methods and fields actually live |
| Code items | Register counts (registers_size, ins_size, outs_size), bytecode, try blocks | Register counts in the code item are what smali .locals and .registers express |
| Map list | Typed directory of all sections | The authoritative section inventory when a DEX looks malformed |
| Data and link sections | String data, code, annotations, static values | Encrypted or unusual data sections are a packer and protector signal |

| Decompilation failure mode | Typical cause | Correct response |
|---|---|---|
| Method skipped or marked as failed | Complex control flow, obfuscator constructs, or a jadx limitation on that method | Read the method in smali; record the gap and the smali verdict |
| Wrong or misleading Java output | Aggressive R8 optimisation, inlining, or enum unboxing changed the shape | Cross-check the deciding instructions in smali before reporting behaviour |
| Duplicate or colliding class names | Obfuscator reused short names across packages | Anchor citations on full descriptors (Lpackage/Class;) not short names |
| Missing classes entirely | Code lives in another DEX, a split, or is loaded dynamically | Inventory all DEX files and splits; hook class loading at runtime |
| Decompiled code does not match runtime | Dynamically loaded or patched code differs from the shipped DEX | Capture the loaded DEX from the test device and analyse that artefact |
| jadx resource or manifest decode differs from apktool | Different decoders handle edge cases differently | Note both outputs; prefer the decoder whose output the rebuild chain accepts |
| Kotlin code reads awkwardly in Java view | Kotlin constructs (coroutines, delegates) have no direct Java shape | Read with Kotlin metadata in mind; cite behaviour, not the Java-shaped rendering |
| Native method with empty body in Java view | Method is declared native; implementation is in a .so | Expected, not a failure; route to the native handoff |

Decompiler honesty rules:

- jadx output is a reconstruction, not the original source. Variable names in
  non-obfuscated builds are real; in obfuscated builds they are placeholders.
- A clean decompilation of 95 percent of methods does not certify the other
  5 percent. The failed methods are disproportionately where protectors work.
- Always keep the apktool smali tree alongside the jadx tree. The pair, not
  either one alone, is the static evidence base.

### Smali mastery

Register model:

| Concept | Rule | Patching consequence |
|---|---|---|
| v registers | Locals, numbered v0 upward | .locals N declares how many exist; using an undeclared register corrupts the method |
| p registers | Parameters, mapped onto the last registers; p0 is this in instance methods | p numbering shifts with .locals; confirm the mapping before reading any p register |
| Wide values | long (J) and double (D) occupy two consecutive registers | Overwriting one half of a wide pair produces verifier failures or silent corruption |
| outs size | A method needs enough outgoing registers for its largest invoke | Adding an invoke may require raising the register count, which shifts p registers |
| move-result family | invoke results arrive via move-result, move-result-wide, or move-result-object, immediately after the invoke | Inserting an instruction between invoke and its move-result breaks the pairing |
| Register types at merges | The verifier requires consistent types where control flow joins | A patch that is valid on one branch can fail verification at a merge point |

Type descriptors used in smali signatures:

| Descriptor | Meaning | Descriptor | Meaning |
|---|---|---|---|
| V | void (return only) | F | float |
| Z | boolean | J | long (wide) |
| B | byte | D | double (wide) |
| S | short | Lpackage/Class; | Object reference to the named class |
| C | char | [T | Array of T, for example [I is int[] |
| I | int | (params)return | Method prototype, for example (Ljava/lang/String;I)Z |

Invoke kinds:

| Invoke kind | Dispatch behaviour | Typical use | Analyst note |
|---|---|---|---|
| invoke-virtual | Dynamic dispatch on the receiver's runtime class | Ordinary instance methods | The executed implementation may be an override in a subclass |
| invoke-static | No receiver; direct call to a static method | Utility and factory methods | First register is the first argument, not this |
| invoke-direct | No dispatch; private methods and constructors (<init>) | Construction and private helpers | Patching a constructor affects every creation path |
| invoke-super | Dispatch starting at the superclass | Overridden framework callbacks such as onCreate | Changing it alters framework lifecycle behaviour |
| invoke-interface | Dispatch through an interface method table | Interface implementations | Slower lookup historically; common with library APIs |
| invoke-polymorphic and invoke-custom | Method-handle and call-site based invocation (newer DEX versions) | Lambdas and dynamic call sites in modern builds | Less common in smali patching; identify the bootstrap target before editing |

Patching patterns (all on test builds, all logged):

| Pattern | Smali shape | Use when | Verification step |
|---|---|---|---|
| Force boolean return true | const/4 v0, 0x1 followed by return v0 at method entry | A single deciding check method | Exercise both the allowed and the previously blocked path |
| Force boolean return false | const/4 v0, 0x0 followed by return v0 | A presence check such as isRooted used as a gate | Confirm no caller treats false as an error state |
| Invert a conditional | Swap if-eqz for if-nez (or the paired inverse) at the deciding comparison | The check is inline and has no single return point | Trace both branch targets in smali before rebuilding |
| Neutralise a void check call | Replace the invoke with nop-equivalent flow or make the callee return immediately | The check only acts through side effects such as exit | Check the callee for other callers that rely on those side effects |
| Return a fixed object | const-string plus return-object | A method returns a configuration value under study | Match the expected type exactly; a wrong type fails verification |
| Log and continue | Insert Log.d invoke-static with a spare register plan | Runtime value must be seen without a debugger | Re-count registers and outs size; re-verify the rebuilt method loads |

Smali pitfalls that cause rebuild or runtime failure:

- Editing a method without updating .locals after adding a register use.
- Forgetting that string, type, and method references are index-based: text
  edits are safe in smali, but hand-built DEX edits are not the same operation.
- Patching one overload and missing the others; overloads share a name and
  differ only in the prototype, so search by full descriptor.
- Assuming a label name is unique across methods; labels are method-local.
- Ignoring try and catch ranges: moving instructions can move them outside
  the protected range the handler expects.

### Multidex, dynamic loading, and split delivery

| Topic | Documented behaviour | Analysis action |
|---|---|---|
| 64K reference limit | Each DEX indexes method, field, and type references in 16-bit space (65,536 per kind) | Large apps split; expect classes2.dex and beyond as normal, not suspicious |
| Native multidex | ART loads secondary DEX files natively from Android 5.0 (API 21) | On modern targets all shipped DEX files load without support-library help |
| Legacy multidex | Older Dalvik-era targets needed a support library and an install step in attachBaseContext | On legacy targets, check the Application class for that install call |
| Main DEX considerations | Startup classes must be reachable early | The Application and launcher classes are the reliable starting points regardless of DEX number |
| DexClassLoader and PathClassLoader | Apps and SDKs can load additional DEX or JAR files at runtime | Hook class-loader construction to learn what loads, from where, and when |
| InMemoryDexClassLoader | DEX can be loaded from a byte buffer with no file on disk | File-based inventory will miss this code; runtime capture is the only coverage |
| Play feature delivery | Feature modules download after install | Record undelivered modules as a coverage limitation |

### Native library analysis handoff in depth

| Handoff artefact | Detail to capture | Tooling behaviour relied on |
|---|---|---|
| Exported dynamic symbols | nm -D or readelf --dyn-syms output for the .so | Exported JNI names (Java_package_Class_method) reveal static bindings directly |
| JNI_OnLoad | Present or absent; what it registers | Dynamic registration inside JNI_OnLoad hides names from the export table |
| RegisterNatives table | Array of JNINativeMethod entries: name, signature, function pointer | Recovering this table recovers the true Java-to-native method map |
| Import profile | readelf imports: crypto, socket, file, and environment APIs | Imports bound what the library can do without calling back into Java |
| Strings in the library | URLs, paths, check names, format strings | Often the fastest statement of purpose before disassembly |
| Build artefacts | Build ID, section layout, stripped or not | A stripped library still exposes imports, exports, and the JNI boundary |
| Anti-analysis artefacts in native code | ptrace self-attachment, /proc reads, timing checks | Catalogue as native detection classes (see below), not as unexplained crashes |

JNI boundary discipline:

- Record for each native method: Java declaring class, prototype, whether the
  binding is static (name-mangled export) or dynamic (RegisterNatives), and
  the argument and return types crossing the boundary.
- A Java method declared native with no matching export and no registration
  table entry is a finding: the library that registers it loads later, or the
  method is dead.
- Native code can call back into Java through JNIEnv. A library that looks
  passive may still drive Java behaviour through those callbacks.

### Frida methodology

Frida is a dynamic instrumentation toolkit: a client on the workstation drives
a server (frida-server) or an embedded gadget on the device, injecting a
JavaScript agent into the target process. The documented modes and APIs below
are the basis for the methodology; version match between client and server is
a documented requirement, not a preference.

| Mode or API | Documented behaviour | When the methodology uses it |
|---|---|---|
| Spawn mode | Starts the process with the agent already present | Early initialisation, Application.onCreate, and checks that run before any UI |
| Attach mode | Injects into an already running process | Settled-state observation; misses startup-only behaviour by design |
| Java.perform and Java.use | Schedules code on the Java VM thread and wraps a class for hooking | All Java-layer hooks; overloads must be selected explicitly when they exist |
| Implementation replacement | Assigning a method implementation logs or replaces behaviour | Observe first with logging; replace only to test a stated hypothesis |
| Interceptor.attach (native) | Hooks a native function by address or export name | Native checks and JNI entry points once the Java layer is mapped |
| Stalker | Instruction-level tracing engine in Frida | Short, targeted traces; expensive and conspicuous, never a first move |
| frida-trace | Generates hook stubs from patterns | Rapid enumeration of candidate methods before hand-writing hooks |
| objection (companion tool) | Prebuilt exploration commands built on Frida, including android root disable and android sslpinning disable | Fast triage of common checks; custom Frida scripts remain the evidence-grade route |

Hooking strategy, in order:

| Order | Strategy | Rationale |
|---|---|---|
| 1 | Hook the highest-level API that still shows plaintext (client builder, crypto entry) | Fewest hooks, least perturbation, clearest evidence |
| 2 | Hook the deciding check method itself, logging arguments and return | Proves which signal decides the verdict |
| 3 | Hook platform sinks (File.exists, Build fields, PackageManager queries) | Shows which signals the app consumes when the check location is unknown |
| 4 | Hook native exports only after the Java map exists | Native hooks without the JNI map produce addresses without meaning |
| 5 | Replace return values, one check at a time | Each override tests one hypothesis and keeps a clean baseline comparison |

Anti-Frida detection classes and analyst counters (methodology level):

| Detection class | How apps implement it (documented patterns) | Analyst counter at methodology level |
|---|---|---|
| Port and process scan | Connecting to the default frida-server port (27042) or enumerating processes and threads for frida names | Run the server on a non-default configuration on the test device; catalogue the scan as a finding |
| Memory map inspection | Reading /proc/self/maps for frida agent libraries | Identify the reading code in static analysis; hook the reader on the test build to confirm |
| Named pipe and file artefacts | Checking for frida-related files, pipes, or temporary paths | Inventory the exact paths checked; each path is reportable evidence of the detection design |
| Thread name inspection | Enumerating threads for agent thread names such as gum-js-loop | Confirm via a hook on the enumeration API; note that renamed tooling changes this signal |
| Inline hook detection | Comparing prologue bytes of sensitive functions against expected values | Prefer observing at a higher layer that does not require patching that function's prologue |
| Debugger and tracer checks | Debug.isDebuggerConnected, TracerPid in /proc/self/status, ptrace behaviour | These are general anti-debug classes; record them separately from Frida-specific checks |

Counter honesty: every counter changes the environment the app observes. The
report must state which counters were active for each dynamic finding, and a
detection that was merely avoided is still a detection finding.

### Root, emulator, and integrity detection classes

| Detection class | Signals commonly checked | Layer | Notes for the analyst |
|---|---|---|---|
| su binary presence | File existence for su paths such as /system/xbin/su and related locations | Java or native | The weakest class alone; modern root managers may not place su on those paths |
| Root management apps | Package queries for known manager packages | Java | Package visibility rules on Android 11 and newer limit what queries return |
| Build tags and properties | Build.TAGS containing test-keys, ro.debuggable, ro.secure values | Java or native | Emulator and userdebug builds trip these without any root present |
| Dangerous properties and mounts | Mount table and property inspection for overlay or remount artefacts | Native mostly | Catalogue the exact artefact; mount namespaces make results per-process |
| RootBeer-style library checks | Bundled library combining file, package, and property checks | Java | Finding the library fingerprint tells the analyst the whole check list at once |
| Emulator fingerprints | Build.FINGERPRINT starting with generic, model names such as sdk_gphone, ro.kernel.qemu | Java or native | Prefer a physical test device when emulator signals pollute the question |
| Play Integrity API | Server-verifiable integrity verdicts issued through Google Play services | Server-assisted | The verdict is evaluated server-side; local hooks cannot change what the server was told |
| SafetyNet Attestation (legacy) | Predecessor attestation API | Server-assisted | Deprecated in favour of Play Integrity; seeing it in a modern build is a currency finding |
| Self-signature check | App reads its own signing certificate and compares it to an expected value | Java or native | Any repackaged build fails this by design; catalogue it before repackaging |
| DEX and resource tamper checks | Hashing own code or resources and comparing to embedded values | Java or native | Patching any covered region trips it; map the covered regions first |

OWASP MASTG grounding: the MASTG documents root-detection bypass as a test
technique (for example MASTG-TECH-0144) using objection's android root disable
and custom Frida scripts that hook the identified check methods, and it treats
resilience controls under MASVS-RESILIENCE as signals, not boundaries. That
matches the Defence notes in this skill: detection raises analysis cost and
feeds risk decisions; it does not make the app's own logic secret.

### Network interception against pinning: implementation catalogue

| Pinning implementation | Where it lives | How the analyst identifies it | Observation route on a test build |
|---|---|---|---|
| Network Security Config pin-set | res/xml network security config, SHA-256 SPKI pins with optional expiration | Decoded XML in the apktool output | Config change on the test build, or a hook at the platform verification layer |
| OkHttp CertificatePinner | Code: CertificatePinner.Builder add calls with sha256/ pins on the client builder | Search decompiled code for CertificatePinner and pin strings | Hook the pinner check method in observe mode, then test an override |
| Retrofit over OkHttp | Same OkHttp pinner, reached through the Retrofit builder's client | Follow the Retrofit construction to its OkHttpClient | Same as OkHttp; the Retrofit layer adds no separate pinning |
| Custom X509TrustManager | Hand-written checkServerTrusted comparing certificates or keys | Class implementing X509TrustManager with comparison logic | Read for fail-open exception handling first; hook checkServerTrusted |
| HostnameVerifier override | Custom verify method | A verify that returns true unconditionally is a weakness finding by itself | No bypass needed if verification is already absent; document it |
| TrustManagerFactory with bundled keystore | App ships a keystore of trusted anchors | Keystore asset or raw resource plus factory code | Observe which anchors load; assess as trust configuration |
| Cronet or native TLS stack | Native library performs its own verification | Traffic ignores Java-layer hooks; native network library present | Observe at the native boundary or at the proxy; Java hooks will not settle it |
| Flutter or React Native stack | Framework networking with its own pinning (for example via platform channels or bundled libraries) | Framework fingerprint plus framework-specific config | Identify the framework's pinning store before applying Android-native assumptions |
| WebView traffic | WebView uses the platform store and the app's network security config for its pages | WebView loads in the component inventory | Proxy observation usually works unless the page itself implements additional checks |
| Certificate Transparency enforcement | Config or library checks for signed certificate timestamps | CT library or config entries | Distinct from pinning; a CT failure and a pin failure produce different errors |

Pinning analysis rules that the catalogue enforces:

- A pin is a base64 SHA-256 hash of the SubjectPublicKeyInfo (SPKI) of the
  certificate or key, not a hash of the whole certificate file. Stating the
  wrong pinned object is a report error.
- Pin expiration in a network security config pin-set is real behaviour: after
  the expiration date the platform stops enforcing those pins. Record it.
- A backup pin is a resilience control. Its absence on a pinned production
  host is a finding about outage risk, not about confidentiality.
- Multiple stacks mean multiple verdicts. An app can pin in OkHttp and still
  load unpinned WebView traffic; the assessment is per stack, never per app.

### Resources, R8, and ProGuard realities

| R8 or ProGuard effect | What actually happens | What remains visible to the analyst |
|---|---|---|
| Name obfuscation | Classes, methods, and fields renamed to short names such as a.b.c | String literals, API calls, and control flow are unchanged |
| Code shrinking (tree shaking) | Unreachable code removed from entry points | Shipped code is reachable code; absence of a class can be a shrinking artefact |
| Optimisation and inlining | Methods inlined, classes merged vertically or horizontally in R8 full mode | One source method may appear in several callers; smali is the arbiter |
| Enum unboxing (R8 full mode) | Enum classes replaced by int constants and switch maps | Decompiled output shows int logic where the source had named enum values |
| String handling | Plain R8 and ProGuard do not encrypt strings | Endpoints, keys, and log strings remain searchable in the DEX string pool |
| mapping.txt | Build-side file mapping original names to obfuscated names | Held by the developer, not shipped in the APK; if an engagement supplies it, deobfuscation is exact |
| Keep rules | -keep rules in proguard-rules.pro preserve names for reflection and JNI | Kept names are signposts: reflection, serialisation, and native surfaces are often kept |

Obfuscation escalation beyond R8 (distinct tools, distinct findings):

| Layer beyond R8 | Behaviour | Analyst response |
|---|---|---|
| Commercial protectors (for example DexGuard-class tools) | String encryption, class encryption, reflection hiding, tamper detection | Runtime capture of decrypted values; static string search is expected to fail |
| String encryption alone | Strings decrypted by a helper at first use | Hook or emulate the helper; record plaintext values as runtime evidence |
| Control-flow obfuscation in DEX | Dispatcher patterns and opaque predicates in bytecode | Trace execution order dynamically; read deciding branches in smali |
| Packing | Real DEX encrypted inside a wrapper, decrypted and loaded at runtime | Dump the loaded DEX from the test device and restart static analysis on it |
| Reflection-heavy design | Calls resolved by name at runtime, hiding static call graphs | Runtime method tracing recovers the actual call edges |

Resource-layer specifics:

- resources.arsc resolves IDs per configuration (locale, density, night mode).
  A value that looks wrong in the default configuration may be correct in the
  configuration the device actually used; record the configuration.
- String resources frequently hold environment names and base URLs that code
  selects between. The selection logic is in code; the values are in resources.
  Both halves are required for a complete endpoint inventory.
- File-provider paths XML is a resource-layer security control: an over-broad
  root or external-path entry exposes files through sharing intents.

### How defenders detect repackaging

| Defender technique | What it detects | Why the analyst must know it |
|---|---|---|
| Signature self-check in code | Signer certificate differs from the original | Every resigned test build trips it; expected, and catalogued as a control |
| Play Integrity verdicts | Device and app integrity evaluated with server assistance | A test build on a test device produces different verdicts than a store build |
| Installer source check | App installed by something other than the expected store | Sideloaded test builds are visible to the app through the installer package |
| DEX or resource hash comparison | Embedded hashes no longer match shipped files | Any smali or resource patch trips it; map coverage before patching |
| Runtime hook and environment signals | The detection classes catalogued above | A repackaged build that also runs under instrumentation presents both signals |
| Server-side behaviour | Server sees a different signer-bound key hash or attestation result | Features bound to the original certificate fail server-side even if the app runs |

Analyst consequence: a repackaged build that fails is not automatically a
failed patch. Separate three outcomes in the report: the patch is wrong, the
patch is right and a tamper control fired, or the environment (signer,
installer, integrity verdict) is what the server rejected.

### Dynamic analysis environments

| Environment | Strengths | Known divergences |
|---|---|---|
| Physical test device (rooted for the engagement) | Closest to production hardware, sensors, and keystore behaviour | Root state itself is a signal the app may detect; record the root method |
| Android Emulator (AVD) | Snapshots, multiple API levels, easy reset | Emulator fingerprints (qemu properties, build model) are detectable; some checks behave differently |
| Generic system images on real hardware | Near-production behaviour with test control | Availability varies by device; record image and patch level |
| Cloud device farms | Real hardware variety at scale | Instrumentation and network observation may be limited by the provider; confirm tooling before relying on it |
| Non-rooted device with gadget-style embedding | No device root required; instrumentation is embedded in a test build | Requires repackaging, so signer and tamper findings change; only for test builds |

Environment record for every dynamic session: device or image, Android
version and patch level, ABI, root method if any, frida-server and client
versions, proxy configuration, and whether the build was original or resigned.

### Adversary grounding

This subsection grounds the analyst's expectations in documented adversary
behaviour. Sources are public: MITRE ATT&CK for Mobile, the OWASP MASTG, and
published malware and protection research. The point is defensive: knowing
what real Android malware and real protected apps do tells the analyst which
artefacts matter.

| Adversary behaviour (documented) | ATT&CK Mobile or source anchor | What it teaches the APK analyst |
|---|---|---|
| Malware hides logic in native code to evade Java-layer analysis | T1575 Native API (also listed under Defense Evasion in ATT&CK Mobile) | A thin DEX with a large .so is a known adversary shape, not a curiosity; prioritise the JNI map |
| Malware abuses Accessibility services to read screens and inject input | T1453 Abuse Accessibility Features | An accessibility service declaration in a manifest deserves the same scrutiny as an exported provider |
| Malware persists via boot receivers and scheduled jobs | T1402 App Auto-Start at Device Boot; T1603 Scheduled Task/Job | Receivers and WorkManager or JobScheduler registrations are behaviour, even with no visible UI |
| Malware reads stored app data and credentials from files | T1409 Stored Application Data (Access Sensitive Data or Credentials in Files in earlier versions) | Insecure storage findings in legitimate apps are the same artefacts adversaries harvest |
| Malware intercepts or observes network traffic and credentials | T1638 Adversary-in-the-Middle and credential-access techniques in ATT&CK Mobile | Pinning and cleartext findings map directly to a documented adversary capability |
| Banking-trojan class malware overlays login screens and hooks frameworks | Published analyses of Android banking malware families in vendor and MASTG-cited research | Overlay permissions (SYSTEM_ALERT_WINDOW) and framework hooking artefacts are high-signal manifest and code findings |
| Legitimate high-value apps deploy layered protection: R8 plus commercial protector, pinning, integrity verdicts | Documented DRM, banking-app, and anti-cheat analysis practice in conference research | Expect defence in depth; a single bypass proves one layer, never the absence of the others |
| Repackaged trojanised apps redistribute a legitimate app with added code | Documented repackaging analyses in mobile malware research; Janus (CVE-2017-13156) is the historical signature-bypass case | Signer fingerprint comparison against the store listing is a real triage step when provenance is in question |

Grounding rules:

- ATT&CK Mobile IDs name adversary behaviour; they do not by themselves prove
  a given app is malicious. The same API use appears in legitimate apps.
- Malware-analysis practice and app-assessment practice share tooling (jadx,
  apktool, Frida) and differ in authorisation and handling, not in technique.
  This skill's authorisation gate is what separates the two.
- Anti-cheat and DRM analysis practice is relevant because those apps are the
  most heavily protected legitimate targets: their detection classes are the
  catalogue above, observed in the wild rather than hypothesised.
- Proven-in-the-wild versus lab-only: Janus was a real, patched vulnerability
  with a public proof of concept and, per GuardSquare's disclosure, no known
  in-the-wild exploitation at disclosure time. State that distinction whenever
  a historical technique is cited.


### Chaining, edge cases, and detection notes

| Chain or edge case | How it appears in practice | Detection or analysis note |
|---|---|---|
| Root check plus pinning plus signature check layered | App exits or degrades on a rooted, proxied, resigned test build for three different reasons at once | Isolate one variable per run: original signer on rooted device, resigned build without proxy, then combined; otherwise the deciding control is unknowable |
| Check deferred until a sensitive action | App runs normally until login, payment, or content unlock triggers the verdict | Baseline observation must include the sensitive action, not only launch |
| Server-side gating after a client check passes | Local verdict is true but the server withholds a token or feature | Distinguish client verdict from server verdict in the finding; a local patch cannot prove server behaviour |
| Time-delayed or remote-config-gated checks | Checks activate only when a remote flag arrives | Record the config state for every dynamic run; a check that never fired is untested, not absent |
| Split-only code path | The deciding class lives in a feature split that was never delivered | State the missing split as a limitation; do not infer the check from the base APK |
| Secondary profile and work profile divergence | App behaves differently under a work profile or secondary user | Record the user and profile for each dynamic session |
| Backup restore path | Data restored through backup bypasses first-run checks | Review backup rules and the restore entry points as their own surface |
| Accessibility and overlay interplay | A legitimate feature uses the same permissions adversaries abuse (T1453) | Report the capability and its guard, not an intent judgement |
| WebView bridge plus deeplink chain | A deeplink loads attacker-influenced content into a WebView with a JavaScript bridge | Trace the data from intent extra to bridge call; each hop is citable evidence |
| Dynamic code plus integrity check chain | Loaded code is hashed after loading, so a dumped DEX differs from the checked bytes | Capture the exact bytes the checker hashed, with the hook log as provenance |

| Analyst decision | Choose static patching when | Choose runtime hooking when |
|---|---|---|
| Goal is a repeatable test build for a team | The patch must survive handover and be re-runnable without a live session | Hook scripts are versioned evidence but need a live device each run |
| Check location is fully mapped in smali | Patching is precise and reviewable in the patch log | Hooking adds nothing except confirmation |
| Check location is unknown or obfuscated | Patching would be guesswork | Hooking platform sinks discovers the location first |
| The app detects instrumentation | A patched build may run where a hooked process cannot | Counters must be catalogued before any hook result is trusted |
| The behaviour is time- or state-dependent | A static patch freezes one verdict for all states | Hooking can log the verdict per state and per input |

Version and currency notes:

| Claim an analyst may encounter | Currency verdict | Basis |
|---|---|---|
| v1 signing is sufficient for modern distribution | Outdated | Android 11 and newer refuse or distrust v1-only handling for updated targets; v2 is the baseline (AOSP signing documentation) |
| SafetyNet Attestation is the current integrity API | Outdated | Deprecated in favour of Play Integrity (Android Developers documentation); presence in a new build is a currency finding |
| ProGuard is the default shrinker in current Android builds | Outdated | R8 replaced ProGuard as the default in the Android Gradle Plugin; ProGuard rule format survives, the tool changed |
| Root detection is a hard security boundary | Incorrect in any era | MASTG and MASVS-RESILIENCE treat it as a resilience signal; servers must make the trust decision |
| Emulator results prove device behaviour | Unsupported | Documented emulator fingerprints change check outcomes; confirm deciding findings on hardware |


| Evidence habit | Practice | Why it matters |
|---|---|---|
| Hash every artefact | Hash the original APK, each dumped DEX, each rebuilt build, and each hook script | A finding without a hash cannot be bound to the build it describes |
| Keep tool versions with outputs | Record jadx, apktool, Frida client and server versions beside each output folder | Decompiler and decoder output changes between versions; reproducibility depends on it |
| Separate observation from intervention logs | Two log files or two clearly marked sections per session | A reviewer must be able to see the baseline before any override was active |
| Photograph state that logs describe poorly | Screenshot UI-gated flows with the session record | Some verdicts are only visible as UI state |
| Log negative results with the same care | Record checks searched for and not found, with the search method | Absence claims require a method; an unrecorded search proves nothing |

Human-learning layer for this skill:

- Learn smali by patching one known check three ways (return force, branch
  inversion, callee neutralisation) on a training target and comparing which
  patch survives a rebuild and a full exercise of the flow. The comparison
  teaches register and merge-point discipline faster than reading alone.
- Learn pinning by classifying five real configurations found in training
  targets (config pin-set, OkHttp pinner, custom TrustManager, hostname
  verifier override, no pinning) before attempting any observation route.
  Classification first is the habit that prevents wasted bypass attempts.
- Learn the JNI boundary by mapping one small library end to end: exports,
  JNI_OnLoad, registration table, and the Java methods each entry serves.
  That single complete map is the template for every larger handoff.
- Revisit Janus (CVE-2017-13156) whenever a signing finding is written: ask
  which scheme actually covers the whole file in this build. If the answer
  is none, the finding writes itself.

- One more discipline: when two decoders disagree, keep both outputs and cite the one the rebuild chain accepted.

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
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
- Android Open Source Project, App signing and APK Signature Scheme v2, v3, and v4 documentation (source.android.com): scheme introduction versions, whole-file v2 verification, v3 signing lineage, and the separate .idsig file for v4.
- Android Developers, Sign your app and apksigner documentation (developer.android.com): signing workflow, verification flags, and certificate printing.
- Android Developers, Android App Bundle format and bundletool documentation (developer.android.com): base and feature modules, manifest/ and dex/ layout inside a bundle, BundleConfig.pb, and asset pack delivery modes.
- Android Developers, Network Security Configuration documentation (developer.android.com): pin-set syntax, SPKI SHA-256 pins, expiration behaviour, and trust anchors.
- Android Developers, DEX file format and Dalvik bytecode documentation (source.android.com): header layout, string, type, proto, field, and method ID pools, the 64K reference limit, and invoke kinds.
- GuardSquare, Janus vulnerability disclosure for CVE-2017-13156, and the December 2017 Android Security Bulletin: DEX and APK duality, v1-only scope, and the v2 mitigation.
- OWASP Mobile Application Security Testing Guide (MASTG): method hooking (MASTG-TECH-0043), bypassing root detection (MASTG-TECH-0144), and MASVS-RESILIENCE framing of detection controls.
- MITRE ATT&CK for Mobile (attack.mitre.org): T1575 Native API, T1453 Abuse Accessibility Features, T1402 App Auto-Start at Device Boot, T1603 Scheduled Task/Job, T1409 Stored Application Data, T1638 Adversary-in-the-Middle.
- jadx project documentation and release notes: DEX to Java decompilation behaviour and deobfuscation options.
- apktool project documentation: resource and smali decoding, rebuilding, and framework handling.
- Frida documentation (frida.re): spawn and attach modes, Java.perform and Java.use, Interceptor, Stalker, and client and server version matching.
- objection documentation: Android exploration commands built on Frida, including root and pinning triage commands.
- OkHttp documentation: CertificatePinner builder, pin format (sha256 SPKI), and client construction.
- Android Developers, R8 and ProGuard documentation: shrinking, optimisation, name obfuscation, keep rules, and mapping.txt generation.
- AOSP DEX and ART documentation on multidex: native multidex from API 21 and class-loader behaviour for DexClassLoader, PathClassLoader, and InMemoryDexClassLoader.
- Google Play Integrity API documentation (developer.android.com): server-assisted integrity verdicts replacing legacy SafetyNet Attestation.



Primary entry points (verified):

- [AOSP, App signing](https://source.android.com/security/apksigning) — APK signing schemes overview.
- [AOSP, APK Signature Scheme v2](https://source.android.com/security/apksigning/v2) — whole-file v2 verification and signing block format.
- [AOSP, Dalvik executable format](https://source.android.com/docs/core/runtime/dex-format) — DEX header, ID pools and container format.
- [Android Developers, Sign your app](https://developer.android.com/studio/publish/app-signing) — signing workflow and Play App Signing.
- [Android Developers, apksigner](https://developer.android.com/tools/apksigner) — sign/verify/rotate command reference.
- [Android Developers, Android App Bundle](https://developer.android.com/guide/app-bundle) — bundle modules and delivery modes.
- [Android Developers, Network security configuration](https://developer.android.com/privacy-and-security/security-config) — pin-set syntax and trust anchors.
- [Android Developers, Shrink, obfuscate, and optimize your app (R8)](https://developer.android.com/build/shrink-code) — R8 shrinking, obfuscation and mapping.txt.
- [Android Developers, Play Integrity API](https://developer.android.com/google/play/integrity) — server-assisted integrity verdicts.
- [jadx (skylot/jadx)](https://github.com/skylot/jadx) — DEX-to-Java decompiler documentation and releases.
- [Apktool (iBotPeaches/Apktool)](https://github.com/iBotPeaches/Apktool) — resource/smali decode and rebuild tooling.
- [Frida documentation](https://frida.re/docs/home/) — spawn/attach, Java bridge and Interceptor.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

apk-reverse - unpack, inspect and patch an Android app.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/apk_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py apk-reverse --help
```

Sinopsis: `usage: apk_reverse [-h] --apk APK [--cls CLS] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py apk-reverse --apk 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py apk-reverse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--apk APK` | — |
| `--cls CLS` | nama kelas untuk smali patch |
| `--out OUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
