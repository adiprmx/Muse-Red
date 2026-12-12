---
name: offensive-mobile
description: Authorized Android and iOS application penetration testing using OWASP MASTG methods, static and dynamic analysis, and runtime instrumentation on owned apps.
---

# Mobile App Pentesting
Android and iOS application testing, structured by OWASP MASTG, for apps you own or are explicitly authorized to assess.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts. The operator is expected to already: read a decoded AndroidManifest and an Info.plist without guidance; decompile an APK to Java-like code and read smali when the decompiler fails; read a Mach-O binary's strings, classes, and linked libraries; attach a runtime instrumentation session to a process on a rooted or jailbroken test device; and read an HTTP request/response pair in an interception proxy. Core concepts the rest of this file builds on: the app sandbox and its per-platform storage classes; the component/IPC model (intents and Binder on Android, URL schemes and app extensions on iOS); the platform key stores (Android Keystore, iOS Keychain and Secure Enclave) and their access-control semantics; transport defaults that depend on the app's target API level or its ATS configuration rather than on the device alone; and server-side attestation (Play Integrity on Android, App Attest on iOS) as the only integrity verdict a client cannot simply lie about. An operator who cannot yet do one of the above pairs with someone who can for that phase; the phases are ordered so static work, which needs no device, comes first.

A mobile application is not a small web client. It ships its code, its embedded secrets, its API contracts, and often its business logic to a device the tester fully controls. It stores data in platform sandboxes that other apps, backups, and forensic tools may reach. It talks to backends that frequently trust it far more than they should, because the request came from the official app. Mobile pentesting exists to measure the gap between what the app assumes about its environment and what a hostile device, a hostile network, or a hostile user can actually do.

This skill covers Android and iOS together because most products ship both, share a backend, and fail in parallel ways: hard-coded keys, broken certificate validation, sensitive data in logs and backups, weak local authentication, exported or deeplink-reachable functionality, and server-side checks that were implemented only in the client. Platform sections separate where the mechanics differ: APK structure, manifests, intents, and keystore on Android; IPA structure, plists, URL schemes, keychain, and FairPlay encryption on iOS.

The methodology follows the OWASP Mobile Application Security Testing Guide (MASTG) and rates findings against the OWASP MASVS control families: storage, cryptography, authentication, network communication, platform interaction, code quality, resilience, and privacy. Testers should name the MASTG test or MASVS control a finding maps to, so the development team can retest against a public standard rather than a private opinion.

Work proceeds in layers, cheapest and safest first:
- Static analysis of the package as shipped, without running it.
- Dynamic analysis of the running app on a test device or emulator you control.
- Runtime instrumentation to observe and alter behaviour, validate client-side controls, and extract the exact requests the app makes.
- Network analysis between the app and its backend, including certificate pinning behaviour.
- Backend-facing tests driven by what the app reveals, only where the backend is in scope.

Every bypass in this skill, of pinning, root or jailbreak detection, or anti-debugging, exists for one authorized purpose: to let the tester observe the app they are assessing.

> **The principle:** A bypass is a test enabler, never the finding itself.

The finding is what the bypass lets you see: the plaintext traffic, the unprotected storage, the server that accepts a forged request.

## When to use
Use this skill when:
- You own an Android or iOS app, or hold written permission from its owner, and need a security assessment before release or after a major change.
- An engagement scope explicitly names a package name or bundle identifier, a build, and the backend environment it talks to.
- You need to validate a specific concern: whether a key can be extracted, whether pinning holds, whether local authentication can be bypassed on a test device, or whether sensitive data survives in backups.
- A bug bounty program explicitly includes the mobile app and the testing techniques you plan to use, and its rules permit instrumentation on your own device.
- A compliance or procurement review requires evidence mapped to OWASP MASVS or MASTG.
- An incident involves a cloned, repackaged, or data-leaking app and you need to reproduce, on your own build, how the data or functionality was reached.
- You are retesting fixes from a previous mobile assessment and need the same cases run the same way.

Do not use this skill when:
- The app belongs to a third party and no authorization or program scope covers your testing.
- The task is ordinary functional QA, store submission, or performance testing with no security scope.
- The backend is in scope but the app is not, or the reverse. Test only the side that is authorized and record the boundary.
- The build is a personal copy extracted from someone else's device or account. Work only with builds the owner provides or that you obtain through your own test accounts.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No installation, instrumentation, interception, or backend request begins until this section is completed in the engagement notes.

Record all of the following:
- App identity: package name on Android, bundle identifier on iOS, marketing version and build number, and the source of the build (owner-provided file, internal distribution, or store build obtained with a test account).
- Permission source: engagement letter, ticket, program scope, or written owner approval, with date and approver name or role.
- Devices: test devices or emulators you own or that the owner provided, their OS versions, and whether they are rooted, jailbroken, or stock. Record which results come from which device state.
- Accounts: test accounts created for the assessment, their roles, and any premium or administrative entitlements attached to them.
- Backend scope: which environments the app may talk to during testing (development, staging, or production), which API hosts are in scope, and any endpoints explicitly excluded.
- Allowed actions: static analysis, dynamic analysis, instrumentation, pinning and detection bypass on test devices, interception of your own traffic, controlled backend requests with test accounts.
- Forbidden actions: testing against other users' data or accounts, extracting or keeping real user data found during testing, publishing extracted keys or tokens, denial of service, and submitting forged transactions to production systems.
- Data handling: where packages, decompiled output, captures, and screenshots are stored, who may see them, and when they are destroyed.
- Store and signing constraints: whether repackaging or re-signing test builds is permitted, and on which distribution channel, if any, a modified build may be installed. Modified builds never go to public stores.

Scope rules:
1. Test only the named app and build. An update released mid-engagement is a new target until the owner adds it.
2. Use only test accounts and test data. If a test reaches real user data by accident, stop, record the minimal fact of exposure, and notify the contact without copying the data.
3. Backend testing follows the app. Do not expand into web or API penetration testing beyond what the app itself exercises unless that scope is written down separately.
4. Rooted and jailbroken results must be labelled as such. A control that fails only on a compromised device is a different risk from one that fails on a stock device, and the report must not blur them.
5. Delete packages, decompiled sources, captures, and extracted material at the end of the engagement per the data handling record.

## Workflow

```mermaid
flowchart LR
    A["1 · Intake and lab setup"] --> B["2 · Package and static analysis"] --> C["3 · Local storage and data protection review"] --> D["4 · Runtime instrumentation and control validation"] --> E["5 · Network and backend-facing analysis"] --> F["6 · Platform interaction review"] --> G["7 · Resilience and anti-analysis review"] --> H["8 · Reporting and cleanup"]
```

### Phase 1 - Intake and lab setup
1. Complete the Authorization & scope record and confirm the exact build under test.
2. Prepare one stock device or emulator profile and, separately, one instrumentable profile per platform in scope.
3. Install the app cleanly, create test accounts, and walk the full app once as a normal user, noting features, login flows, offline behaviour, and payment or entitlement surfaces.
4. Record the app's declared permissions, network hosts contacted on first run, and any certificate or integrity warnings.
5. Set up evidence storage: one folder per phase, with a naming scheme that ties every artifact to a date, build, and device state.

### Phase 2 - Package and static analysis
1. Unpack the package and inventory its contents: code, native libraries, assets, configuration files, embedded certificates, and bundled web content.
2. On Android, parse the manifest for exported components, intent filters, deeplink schemes, backup flags, debuggable flag, cleartext settings, and permission declarations.
3. On iOS, parse the property lists for transport security exceptions, URL schemes, queried schemes, usage descriptions, and entitlements.
4. Decompile or disassemble to a readable form and map the code: entry points, authentication, session handling, cryptography, storage, networking, and webview usage.
5. Search systematically for secrets and endpoints: keys, tokens, passwords, private URLs, cloud configuration, analytics identifiers, and feature flags.
6. Review native libraries and third-party SDKs for known vulnerable versions using owner-provided dependency data and scanner output.
7. Run an automated static scan, then treat every automated result as a lead to verify by reading the code, not as a finding.

### Phase 3 - Local storage and data protection review
1. Exercise the app to generate realistic data: log in, view sensitive screens, transact with test data, background and kill the app, and use offline mode.
2. Inspect the platform storage locations the app owns: preferences and plist files, databases, caches, files, keystore and keychain entries, and logs.
3. Check what survives in backups, what appears in screenshots or the app switcher snapshot, and what the keyboard or clipboard can capture.
4. Test whether sensitive values are encrypted at rest, what key protects them, and where that key lives. A key stored beside the data it protects is a finding.
5. Verify deletion claims: log out and account deletion should remove or invalidate local sensitive data as the product promises.

### Phase 4 - Runtime instrumentation and control validation
1. Attach instrumentation to the running app on the instrumentable profile and enumerate loaded classes or modules, methods of interest, and registered handlers.
2. Trace security-relevant calls: cryptographic operations with their algorithms, modes, keys, and initialization vectors; storage writes; authentication checks; and integrity verdicts.
3. Validate client-side controls by altering return values on the test device: local login and biometric gates, entitlement checks, forced-upgrade and maintenance blocks, and root or jailbreak verdicts. Record which controls are enforced again by the server and which are not.
4. Inspect webviews at runtime: loaded URLs, JavaScript bridges, file access settings, and navigation handling.
5. Keep every hook script used, versioned and attached to the evidence, so results are reproducible.

### Phase 5 - Network and backend-facing analysis
1. Configure interception of your own device traffic and install the required certificate on the test profile only.
2. If pinning blocks interception, apply a bypass on the test device and record the pinning mechanism found: library, configuration, or custom code.
3. Capture the full API surface the app exercises: hosts, paths, methods, headers, tokens, request signing, and error behaviour.
4. Replay and modify requests using only test accounts: change object identifiers, roles, prices, quantities, and entitlement flags, and observe whether the server enforces authorization independently of the client.
5. Test session behaviour: token lifetime, refresh, logout invalidation, device binding claims, and behaviour after password change.
6. Check transport configuration directly: TLS versions and validation, cleartext endpoints, mixed content in webviews, and certificate error handling.

### Phase 6 - Platform interaction review
1. On Android, invoke exported activities, services, receivers, and providers from a separate test app or shell, and test deeplinks with crafted parameters.
2. On iOS, invoke URL schemes and universal links with crafted parameters and test inter-app data passing, pasteboard use, and custom keyboard or extension surfaces.
3. Test intents, schemes, and links that trigger sensitive actions such as password reset, payment confirmation, or account linking, for confirmation and authentication requirements.
4. Review permission usage against features: a permission requested but never used, or used for an undisclosed purpose, is a privacy finding.
5. Check repackaging resilience where in scope: signature verification, integrity checks, and how the backend responds to a modified client, tested only with your own test build.

### Phase 7 - Resilience and anti-analysis review
1. Inventory the protections present: root or jailbreak detection, emulator detection, debugger detection, instrumentation detection, integrity checks, and obfuscation quality.
2. Attempt standard bypasses on the test device and record time and effort honestly. The result calibrates resilience claims; it is not a contest.
3. Assess what a bypass unlocks. Protections that guard nothing sensitive are low value either way; protections guarding keys, entitlements, or offline content matter.
4. Review obfuscation by attempting to locate the same sensitive logic found in Phase 2. If it is trivially findable, say so with evidence.

### Phase 8 - Reporting and cleanup
1. Convert every verified result into Evidence -> Finding -> Path entries mapped to MASTG tests and MASVS controls.
2. Separate stock-device results from rooted or jailbroken results in every finding.
3. Remove test accounts or hand them to the owner, delete captures and decompiled output per the data handling record, and uninstall modified builds.
4. Walk the owner through the highest-risk path, usually a client-trust failure against the backend, and the server-side fix that closes it.
5. Agree on retest scope: the same build lineage, the same cases, and the new build identifier recorded before retesting starts.

## Techniques
The tables below are the working reference. Verify each lead in code or at runtime before reporting it.

### Static analysis targets
| Target | Platform | Signal | Edge case |
|---|---|---|---|
| Hard-coded API key or secret | Both | Key string in code, resources, or native library with a plausible service pattern | Public identifiers such as analytics IDs are not secrets; prove the key grants access or stop at a note |
| Embedded private key or certificate password | Both | Key material or its password recoverable from the package | A public certificate alone is expected for pinning; the private key is the finding |
| Debuggable build shipped | Android | Manifest debuggable flag true in a release build | Test and internal builds differ; confirm the build channel under test |
| Backup allowed with sensitive data | Android | Backup flag true and Phase 3 finds tokens or personal data in the backup set | Encrypted or excluded data changes the rating; inspect contents, do not assume |
| Transport security exceptions | iOS | Plist exceptions allow arbitrary loads or per-domain cleartext | Exceptions scoped to a media CDN differ from exceptions for the API host |
| Cleartext traffic permitted | Android | Network security config or manifest allows cleartext for API domains | A global cleartext allowance used by one legacy endpoint is still the exposure |
| Sensitive logging in release | Both | Log statements printing tokens, credentials, or personal data reachable in release code | Verify the logging path compiles into the tested build, not only in debug source |
| Outdated vulnerable SDK | Both | Dependency inventory matches a version with known exploitable issues | Confirm the vulnerable feature is actually used before rating |
| Webview with JavaScript bridge | Both | Bridge exposes native methods to loaded content | Risk depends on which origins can load content and which methods are exposed |
| Weak obfuscation of sensitive logic | Both | Keys, checks, and endpoints readable in near-original form | Obfuscation is a resilience control, never the primary defence; rate accordingly |

### Local storage findings
| Variant | Platform | Signal | Edge case |
|---|---|---|---|
| Token in plain preferences or plist | Both | Session token readable in the app sandbox without decryption | Short-lived, device-bound tokens reduce impact; record lifetime and binding |
| Sensitive database unencrypted | Both | Database opens directly and tables hold personal or financial test data | Field-level encryption may protect only some columns; inspect per table |
| Key stored beside ciphertext | Both | Encryption key in the same file, preferences, or a constant in code | Platform keystore or keychain wrapping changes the verdict; trace the key path fully |
| Data in cache or temp files | Both | Downloaded documents, images, or responses persist in cache after logout | OS-managed cache eviction is not a deletion guarantee |
| Secrets in logs | Both | Device log during normal use contains tokens or personal data | On modern OS versions log access is restricted; state the access needed |
| Snapshot leaks sensitive screen | Both | App switcher snapshot shows account or payment data | Some platforms mask automatically with the right lifecycle handling; test the actual build |
| Clipboard exposure | Both | Copying a code or password leaves it readable by other apps or syncs it | Universal clipboard and clipboard managers widen the audience on some platforms |
| Backup extraction | Both | Backup of the test device yields app data including session material | Platform backup encryption settings and exclusions decide the real exposure |

### Cryptography misuse
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Hard-coded symmetric key | Key constant in code or resources | Tracing shows the same key on every install | Per-device keys derived from a hard-coded secret are still shared secrets |
| Static or predictable IV | IV constant, zero, or derived from the data | Cipher trace shows repeated IV with the same key | Some modes tolerate this differently; name the mode in the finding |
| ECB mode | Block mode set to ECB for multi-block data | Identical plaintext blocks produce identical ciphertext in test data | Single-block or hashed data may not demonstrate the weakness; use suitable test data |
| Custom cryptography | Home-grown cipher, encoding presented as encryption, or key stretching absent | Code review shows the construction | Encoding such as Base64 is not encryption; say so plainly when products claim otherwise |
| Weak randomness | Predictable generator used for tokens, nonces, or keys | Code shows the generator class or function at the sensitive call site | Confirm the generated value is security-relevant, not a UI shuffle |
| Certificate validation disabled | Trust manager or delegate accepts any certificate | Interception with an untrusted certificate succeeds without any bypass | Distinguish a debug-only code path from the release build behaviour |
| Broken hostname verification | Verifier returns true unconditionally or is not set | A certificate for a different host is accepted in testing | Test on the instrumentable profile and label device state |

### Authentication and session issues
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Local-only login gate | Password or PIN check exists only in client code | Instrumentation flips the verdict and the app opens with no server session | If no sensitive data or function is reachable, impact is limited to local data |
| Biometric gate without key binding | Biometric prompt result trusted as a boolean | Simulated success unlocks data that should require key use | Correct designs bind the biometric to a keystore or keychain key operation |
| Offline entitlement trust | Premium state stored as a local flag | Editing the flag on the test device unlocks paid features with no server check | Server-delivered content may still be protected; test what actually unlocks |
| Token never expires locally | Refresh and expiry handled only when the server complains | Old captured token from a test account still works after long periods | Coordinate with backend scope; the proof is a replay with a test account |
| Logout does not invalidate | Token remains valid after logout | Replay after logout succeeds | Local deletion without server invalidation is the common root cause |
| Password change keeps sessions | Other sessions survive a credential change | Second test session remains valid after the change | Some products allow this by design; report against the owner's stated policy |
| Credential in deeplink or intent | Login or reset data passed via inter-app channel | Crafted link on the test device triggers a logged-in or reset state | Confirmation and expiry controls decide severity |

### Network and pinning behaviour
| Mechanism | How it appears | Test approach | Common weakness |
|---|---|---|---|
| No pinning | Any user-installed CA is trusted on older configurations | Intercept with a test CA and observe | Modern platform defaults distrust user CAs for apps; verify per build |
| Configuration-based pinning | Pins declared in network security config or plist-style config | Bypass at the framework layer on the test device and note the config | Backup pins absent, expiry handling forces a fail-open |
| Library pinning | Networking library validates pins in code | Hook the library validation point during testing | Debug builds of the same library path sometimes skip validation |
| Custom pinning | Hand-rolled comparison of certificate or public key | Trace the comparison and its failure branch | Failure branch logs and continues, or compares the wrong value |
| Pinning plus fallback | Secondary cleartext or unpinned channel exists | Exercise fallback features: support upload, legacy API, webview content | The fallback, not the main channel, is usually the finding |
| Webview traffic outside pinning | Web content loads over separately validated TLS | Load test content and intercept that channel independently | Bridge exposure plus weak webview TLS compounds the risk |

### Runtime instrumentation patterns
| Goal | Approach | Evidence produced | Caution |
|---|---|---|---|
| Observe cryptography | Hook standard cipher entry points on each platform and log algorithm, mode, key, and IV for test operations | Trace showing real parameters for a named user action | Never log or retain keys belonging to real users; test accounts only |
| Observe storage | Hook file, database, preferences, and keychain or keystore calls | Ordered list of what is written, where, and in what form | Volume is high; filter to the feature under test |
| Validate a client check | Override the verdict method for a login, entitlement, or integrity check | Before and after behaviour with the same test account | Always pair with the server-side check result |
| Map hidden functionality | Enumerate classes, modules, and routes; invoke test-only or dormant screens where safe | Inventory of functionality not reachable from the UI | Dormant admin or debug screens that reach the backend are findings, not curiosities |
| Inspect webview bridges | Enumerate exposed bridge objects and methods at runtime | Method list tied to the origins allowed to call them | Do not invoke destructive bridge methods against production backends |
| Defeat anti-analysis for access | Apply standard bypasses for debugger, root or jailbreak, and instrumentation detection on the test device | Record of which detections fired and which bypass worked | The bypass enables testing; report the detection quality separately under resilience |

### Platform interaction attacks
| Variant | Platform | Signal | Edge case |
|---|---|---|---|
| Exported component without permission | Android | A separate test app or shell starts the component and reaches sensitive function or data | Components exported implicitly by intent filters are the classic miss |
| Provider data leak | Android | Content provider query from a test app returns app data | Read and write permissions must be tested separately |
| Deeplink hijack or confusion | Both | A test app registering the same scheme receives links meant for the target, or the target accepts crafted links | Verified app links and universal links reduce but do not eliminate parameter abuse |
| Sensitive action via link | Both | Crafted link performs or pre-fills a transfer, reset, or linking action | A confirmation screen bound to a valid session may be sufficient defence; test it |
| Pasteboard snooping or leakage | iOS-led, both | App reads pasteboard on launch or leaves sensitive values on it | Newer OS versions notify or restrict; record OS version with the result |
| Insecure inter-app credential passing | Both | Credentials or tokens passed in intents, schemes, or shared storage readable by other apps | Shared keychain groups and app groups need the same scrutiny on iOS |
| Screenshot and recording allowed on sensitive screens | Android-led | Secure-surface flag absent on payment or credential screens | Some products accept this risk deliberately; report against stated policy |

### MASVS coverage mapping
| MASVS family | Representative tests in this skill | Typical headline failure |
|---|---|---|
| Storage | Sandbox inspection, backup extraction, snapshot and clipboard review | Token in plain preferences readable after logout |
| Cryptography | Cipher tracing, key storage review, randomness and mode checks | Hard-coded key with a static IV protecting offline data |
| Authentication | Local gate validation, biometric binding, session lifecycle replay | Client-only entitlement honoured by the server |
| Network | Interception, pinning inventory, cleartext and webview channel review | Validation disabled or a fallback channel unpinned |
| Platform interaction | Exported components, deeplinks, providers, bridges, permissions | Crafted link performs a sensitive action without confirmation |
| Code quality | Dependency inventory, exported debug features, injection surfaces in web content | Dormant debug screen reachable in a release build |
| Resilience | Detection inventory, bypass effort, obfuscation review | Sensitive logic and keys readable in near-original form |
| Privacy | Permission purpose review, identifier and tracking inventory, log review | Undisclosed collection found in traffic or logs |

### Backend request tampering matrix
| Field to alter | Test request change | Secure server response | Insecure signal |
|---|---|---|---|
| Object identifier | Replace an ID with one belonging to a second test account | Denied or not found | The other account's test data is returned |
| Role or tier field | Submit a higher tier than the test account holds | Field ignored or change denied | Entitlement or admin data becomes available |
| Price or amount | Lower a price, quantity, or fee in a test transaction | Server recalculates and rejects mismatch | Test order completes at the altered amount |
| User identifier in body | Change the account ID while keeping the token | Mismatch rejected | Action applies to the named account |
| Feature flag | Enable a server-gated flag from the client | Flag has no server effect | Restricted feature activates |
| Timestamp or nonce | Replay an old signed test request | Replay rejected as stale or duplicate | The same request succeeds twice |
| File type or size | Upload a type or size the UI forbids, within test limits | Server validates and rejects | Server stores or processes the forbidden file |

### Android attack surface map
Read the merged manifest first: libraries contribute components, so the shipped surface is larger than the app module's own manifest suggests.

| Surface | Where declared | First test | MASVS / MASTG anchor |
|---|---|---|---|
| Exported activities | Manifest `android:exported`, intent filters | Start each from a test app; check for auth bypass and sensitive data display | MASVS-PLATFORM-1; MASTG-TEST-0364 |
| Exported services | Manifest, AIDL interfaces | Bind/call each; check caller validation and returned data | MASVS-PLATFORM-1; MASTG-TEST-0365 |
| Exported broadcast receivers | Manifest and runtime registration | Send crafted broadcasts; check action handling and extras trust | MASVS-PLATFORM-1; MASTG-TEST-0366 |
| Content providers | Manifest `android:authorities`, grant flags | Query/insert/update/delete per URI; test path traversal in file providers | MASVS-PLATFORM-1, MASVS-STORAGE-2 |
| Deep links / App Links | `BROWSABLE` filters, `autoVerify`, assetlinks.json | Claim the scheme in a test app; send crafted verified-link parameters | MASVS-PLATFORM-1 |
| WebViews | Code: settings, bridges, URL loading | Load tester-controlled content; enumerate bridge surface | MASVS-PLATFORM-2 |
| FileProvider shares | XML paths config | Request every configured root; look for over-broad roots such as `/` or external storage | MASVS-STORAGE-2 |
| Custom permissions | Manifest `<permission>` | Check protectionLevel; `normal` is requestable by any app and protects nothing | MASVS-PLATFORM-1 |
| Backup / extraction rules | `allowBackup`, `fullBackupContent`, `dataExtractionRules` | Attempt cloud-backup and device-transfer extraction separately on Android 12+ | MASVS-STORAGE-2 |
| Network security config | `res/xml` config referenced from manifest | Parse per-domain cleartext, trust anchors, and pin-set with expiry | MASVS-NETWORK-1/2 |
| Firebase / cloud config | `google-services.json`, strings, assets | Test database/storage rules with test credentials only where in scope | MASVS-STORAGE, MASVS-AUTH |
| Native libraries | `lib/` per ABI | Inventory `.so` files; check for hard-coded keys and unsafe string functions | MASVS-CODE, MASVS-RESILIENCE |
| Accessibility / device-admin requests | Manifest, code | Treat as high-risk capability; verify a genuine feature need | MASVS-PRIVACY, MASVS-PLATFORM |

### iOS attack surface map
| Surface | Where declared | First test | MASVS / MASTG anchor |
|---|---|---|---|
| Custom URL schemes | Info.plist `CFBundleURLTypes` | Register the same scheme in a test app; send crafted URLs | MASVS-PLATFORM-1; MASTG-TEST-0075 (custom URL schemes) |
| Universal links | Entitlements `applinks:`, AASA file | Verify AASA is served over HTTPS without redirects; test parameter handling per path | MASVS-PLATFORM-1 |
| Keychain items | Code: `SecItemAdd`, access groups | Dump item classes and access groups on the test device; check sharing groups | MASVS-STORAGE-1 |
| App groups / shared containers | Entitlements | Inspect group containers for data readable by sibling apps or extensions | MASVS-STORAGE-2 |
| App extensions | Bundled extension bundles | Review share, keyboard, widget, and network extensions as separate binaries with their own surface | MASVS-PLATFORM-1 |
| ATS exceptions | Info.plist `NSAppTransportSecurity` | Enumerate `NSAllowsArbitraryLoads` and per-domain exceptions incl. media-only variants | MASVS-NETWORK-1; MASTG-TEST-0322/0342 (ATS exceptions) |
| Queried schemes | Info.plist `LSApplicationQueriesSchemes` | A long list signals inter-app probing capability; verify feature need | MASVS-PRIVACY |
| Pasteboard use | Code: `UIPasteboard` reads/writes | Check reads on launch, sensitive writes, and expiry options on copied secrets | MASVS-STORAGE-2, MASVS-PRIVACY |
| Background modes | Info.plist `UIBackgroundModes` | Modes without a feature need widen silent data access and exfiltration paths | MASVS-PRIVACY |
| Privacy manifest / required-reason APIs | `PrivacyInfo.xcprivacy` | Compare declared data use against observed traffic and storage | MASVS-PRIVACY |
| FairPlay-encrypted binary | App Store builds | Store binaries are encrypted; dynamic work needs a decrypted dump from a jailbroken test device or an owner-provided build | MASVS-RESILIENCE |
| Entitlements overall | Embedded provisioning profile | Check `get-task-allowed` (debuggable), keychain groups, associated domains | MASTG-TEST-0261 (debuggable entitlement) |

### Exported component analysis, in depth (Android)
Work component by component. The attribute alone is not the finding; reachability plus sensitive effect is.

| Step | Action | What decides the rating |
|---|---|---|
| 1. Enumerate | List every component with `exported=true` or an intent filter, from the merged manifest | Components contributed by SDKs count; developers often do not know they ship them |
| 2. Classify guard | Record `android:permission` and its protectionLevel per component | No permission, or a `normal`-level custom permission, means any installed app can call it |
| 3. Read the handler | Trace what the component does with caller-supplied extras before any authentication | Extras are attacker input: URLs, file paths, account IDs, amounts |
| 4. Invoke | Start/bind/send/query from a separate test app and from the shell | Shell invocation proves less than a test app does; some checks distinguish callers |
| 5. Vary the caller | Repeat as an app with a different signature and with no permissions | Signature-level guards should fail closed here |
| 6. Follow the data | Note data returned to the caller: activity results, provider cursors, service responses | A component that only returns data is still a storage finding (MASVS-STORAGE-2) |
| 7. Check forwarding | Test whether the component forwards a caller-supplied intent onward under its own identity | Forwarding without sanitising is intent redirection (see next table) |

Provider-specific checks:

| Provider behaviour | Test | Failure signal |
|---|---|---|
| `exported` provider without permission | Query all advertised URIs | Rows returned to the test app |
| `grantUriPermissions=true` with broad paths | Request URIs outside the intended share set | Files outside the share set are readable |
| FileProvider with wide XML roots | Traverse configured roots | App-private databases or tokens reachable via `content://` |
| SQL built from caller selection args | Send crafted selection/sort strings | Injection returns rows outside the caller's scope |
| Write access without guard | Insert/update/delete as the test app | Data modified by an app with no relationship to the owner |

### Intent injection and redirection (Android)
Anchored in MASWE-0032 (insecure intents), mapping to MASVS-PLATFORM-1 and MASVS-STORAGE-2, with CWE-927 (implicit intent for sensitive communication) and CWE-940 (improper verification of source of a communication channel).

| Variant | Mechanism | Test | Secure pattern |
|---|---|---|---|
| Implicit intent with sensitive extras | App sends an implicit intent carrying tokens or personal data | Monitor with a test receiver registered for the action | Explicit intents for internal communication (MASTG-BEST-0056) |
| Intent redirection | Exported component takes a nested intent extra and starts it with its own identity | Supply a nested intent aimed at a non-exported component | Never forward caller intents without rebuilding and validating them |
| Mutable PendingIntent with empty base | `PendingIntent` created without `FLAG_IMMUTABLE` and with an implicit base intent | Test app supplies fill-in extras that change the target or payload | Immutable PendingIntents over explicit intents (MASTG-BEST-0063); mutability flag is mandatory for apps targeting Android 12 (API 31)+ |
| Sticky / unprotected broadcasts | Sensitive data sent as a broadcast any app can receive, or spoofed broadcasts the app trusts | Receive it with a test app; spoof it back and observe trust | Permission-protected broadcasts; runtime receivers declare export state (required for apps targeting Android 14) |
| Activity result leakage | `startActivityForResult` flow returns sensitive results to an unverified caller | Call for a result from a test app | Verify caller; return the minimum result |
| Deep-link intent injection | A `BROWSABLE` activity passes link parameters into privileged internal intents | Craft link parameters that select internal screens or actions | Allow-list destinations; validate every parameter server-side for sensitive actions |

### Deep link and URL scheme abuse catalogue
| Property | Android custom scheme | Android App Links | iOS custom scheme | iOS universal links |
|---|---|---|---|---|
| Claim model | Any app can register the same scheme | Domain verified via `assetlinks.json` served from the domain | Any app can register the same scheme; conflicts resolve unpredictably | Domain verified via the AASA file served over HTTPS, no redirects |
| Hijack test | Test app registering the scheme receives links | Hijack of a *verified* link should fail; test unverified fallback paths and scheme fallback | Test app registering the scheme may receive links meant for the target | Test paths excluded in AASA and query/fragment handling per path |
| Parameter abuse | Crafted parameters reach the handler with no origin proof | Origin is proven for the domain, not for parameter safety | Same as Android custom scheme | Same: verification proves the app, not the parameters |
| Sensitive-action risk | Reset, payment, and account-linking links can be intercepted or forged | Lower interception risk; CSRF-style parameter abuse remains | Highest on iOS: no verification exists for schemes | Preferred route; still require in-app confirmation and a valid session for sensitive actions |
| Fragmentation note | Older Android versions resolve scheme conflicts with a chooser; behaviour differs by OEM | Android 15 adds dynamic App Link components in `assetlinks.json`; older versions ignore dynamic rules, and invalid dynamic rules can fall back to broader manifest scope | Behaviour is stable across recent iOS; test on the oldest supported iOS in scope | AASA path rules are evaluated per iOS version; test exclusions on each major version in scope |

Test set for every link handler: missing parameters, duplicated parameters, encoded traversal in path parameters, an `http` downgrade of an `https` link, a link opened while logged out, a link opened into a different account's session, and a link whose parameter is a URL the app then loads in a WebView (link-to-WebView chaining is the classic escalation).

### WebView configuration catalogue
Anchored in MASVS-PLATFORM-2 and the MASWE weakness family behind it: MASWE-0033 (JavaScript bridges), MASWE-0034 (file access), MASWE-0035 (loading untrusted content).

| Setting / API (Android) | Risky value | What it enables | Test |
|---|---|---|---|
| `setJavaScriptEnabled` | `true` with untrusted content | Script execution in the WebView's origin context | Load tester content; not a finding alone — combine with the rows below |
| `addJavascriptInterface` | Bridge object exposed to untrusted origins | JavaScript calls annotated native methods; pre-API 17 builds exposed all public methods incl. reflection to code execution | Enumerate bridge methods from tester content on each origin the WebView can reach |
| `setAllowFileAccess` | `true` | `file://` access from web content | Attempt to read an app-private test file |
| `setAllowFileAccessFromFileURLs` | `true` | File-origin pages read other files | Load a tester `file://` page and read across files |
| `setAllowUniversalAccessFromFileURLs` | `true` | File-origin pages read any origin incl. app files (universal access) | Same, cross-origin |
| `setAllowContentAccess` | `true` | `content://` provider access from web content | Read a tester provider URI |
| `setWebContentsDebuggingEnabled` | `true` in release | Remote debugging of WebView content via developer tooling | Check debuggability of the release build's WebViews |
| Safe Browsing meta-data | Disabled (`android.webkit.WebViewEnableSafeBrowsing` false) | Known-threat URLs load without the platform warning (MASTG-TEST-0399) | Load a Safe Browsing test URL |
| `shouldOverrideUrlLoading` | Loads every navigation in-WebView | Phishing and bridge exposure follow arbitrary redirects | Navigate tester content through redirects off the allow-list |
| Mixed content mode | `MIXED_CONTENT_ALWAYS_ALLOW` | HTTP subresources inside HTTPS pages | Load an HTTP subresource from tester content |

| Setting / API (iOS) | Risky value | What it enables | Test |
|---|---|---|---|
| Legacy `UIWebView` | Present at all | Deprecated engine without WKWebView process isolation | Inventory the binary for the class |
| `WKWebView` script message handlers | Handler registered without origin/frame checks | Any frame, incl. injected iframes, can call native handlers | Post messages from a tester iframe and subresource |
| `javaScriptEnabled` / `allowsContentJavaScript` | Enabled with untrusted content | Same combination risk as Android | Load tester content and probe handlers |
| `WKAppBoundDomains` | Broad registrable domains listed | Domain matching is by registrable domain; a subdomain entry can admit the parent domain's scope | Review the listed domains against intent |
| File URL access (`loadFileURL` granting scope) | Grant broader than the single file/folder needed | Web content reads app-container files | Read a neighbouring test file |
| Custom scheme handlers (`WKURLSchemeHandler`) | Handler serves app data without origin checks | Web content reaches native data paths | Request app-data URLs from tester content |

Preferred modern patterns to credit when found: origin-scoped message listeners instead of a global bridge object, `WebViewAssetLoader`-style serving of local assets over `https://` URLs, Custom Tabs / `SFSafariViewController` for untrusted content (the host app cannot inspect that content, which is the point), and navigation allow-lists enforced in the navigation delegate/client.

### Storage and backup posture, in depth
Android storage locations and their exposure:

| Location | Access model | Test focus |
|---|---|---|
| Internal files / `SharedPreferences` | App-private on a stock device; plain XML for preferences | Plaintext tokens; `MODE_WORLD_READABLE`/`MODE_WORLD_WRITEABLE` are always wrong (deprecated but still seen in old-target apps) |
| SQLite / Room databases | App-private files | Unencrypted sensitive tables; SQLCipher presence and where its key lives |
| External / shared storage | Scoped storage for apps targeting Android 10 (API 29)+, enforced from Android 11 (API 30); legacy behaviour persists for low targets | Sensitive files in shared locations readable by other apps holding media permissions, or by a PC over USB |
| Encrypted storage wrappers | Keystore-wrapped keys (e.g. encrypted preferences) | Whether the wrapping key is hardware-backed and user-authentication-bound |
| Logs (`logcat`) | Restricted on modern Android; readable by the owning app and via debug access | Tokens or personal data in release-build logging |
| Backup: cloud backup and device transfer | Governed separately on Android 12+ by `dataExtractionRules`; legacy `fullBackupContent` before that | Test both paths separately; `allowBackup` alone does not describe either reliably |

iOS storage locations and their exposure:

| Location | Access model | Test focus |
|---|---|---|
| `NSUserDefaults` / plist files | Plaintext in the app container | Any secret or token present is a finding; this store is not for secrets |
| Keychain | Access controlled by accessibility class and access groups (below) | Class choice, group sharing, survival after uninstall |
| App container files | Governed by Data Protection class | File protection class per sensitive file (below) |
| Core Data / SQLite | Plaintext unless encrypted | Same database checks as Android |
| Backups (Finder/iCloud) | Items marked ThisDeviceOnly and files excluded via backup-exclusion do not migrate | Restore a test backup to a second test device and inventory what arrives |

Keychain accessibility classes (iOS) — the class is the finding surface for MASVS-STORAGE-1:

| Class | Available when | Migrates to a new device | Verdict guide |
|---|---|---|---|
| `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` | Device unlocked | No | Strict default for tokens and keys |
| `kSecAttrAccessibleWhenUnlocked` | Device unlocked | Yes, via encrypted backup | Acceptable only when migration is intended |
| `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly` | After first unlock until reboot, incl. background | No | For items background tasks genuinely need |
| `kSecAttrAccessibleAfterFirstUnlock` | After first unlock | Yes | Common default; flag for high-value items |
| `kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly` | Unlocked, passcode set; item destroyed if passcode removed | No | Strongest class; use for the highest-value keys |
| `kSecAttrAccessibleAlways*` | Always | Varies | Deprecated since iOS 12; any use is a finding to justify |

Pair the class with `SecAccessControl` where step-up matters: `.biometryCurrentSet` invalidates the item when biometric enrolment changes; a bare `LAContext` boolean result proves nothing to a server, whereas a signature from a biometry-bound Secure Enclave key does.

Data Protection classes for files (iOS): `NSFileProtectionComplete` (unreadable while locked), `NSFileProtectionCompleteUnlessOpen`, `NSFileProtectionCompleteUntilFirstUserAuthentication` (the default), and `NSFileProtectionNone`. Record the class per sensitive file; the default class on a health or finance file is a reportable gap for MAS-L2-profile apps.

Android Keystore properties to record per key: hardware backing (TEE or StrongBox where present), `setUserAuthenticationRequired`, validity duration per use, purpose restrictions, and whether the key is invalidated on new biometric enrolment. A software-backed key with no user-authentication requirement protecting offline data is materially weaker than the same design hardware-backed, and the report must say which was found.

### IPC and inter-app surfaces beyond components
| Surface | Platform | Test | Risk |
|---|---|---|---|
| Shared keychain access groups | iOS | List groups; check which sibling apps/extensions share items | A weaker sibling app becomes the extraction path |
| App groups shared containers | iOS | Inventory group container files | Same sibling-app exposure for files |
| Pasteboard | Both | Check launch-time reads, sensitive writes, and (iOS) paste options with expiry/local-only flags | Cross-app leakage and silent snooping; newer OS versions notify on paste access — record the OS version |
| Android `FileProvider` + intent grants | Android | Check grant persistence and URI scope | Grants outliving the share action |
| Document / share extensions | Both | Send crafted files and URLs into the extension | Extensions parse attacker files with app privileges and often older code |
| Widgets / app clips / instant surfaces | Both | Inventory mini-surfaces for data display without unlock | Lock-screen data exposure |
| Bluetooth / NFC / nearby APIs | Both | Review pairing, data exchanged, and permission gating where the app uses them | Unauthenticated nearby data exchange |
| Custom keyboards | iOS-led | A keyboard extension with full access can see and transmit keystrokes | Verify the app does not steer users to grant full access without need |

### Network security config review checklist
| Item | Android signal | iOS signal | Pass condition |
|---|---|---|---|
| Cleartext | `cleartextTrafficPermitted` per domain or global; `usesCleartextTraffic` | ATS exceptions per domain; `NSAllowsArbitraryLoads` | No cleartext for any domain carrying app data; legacy media-only exceptions scoped and justified |
| Trust anchors | Config adds user CAs to trust for the app | Enterprise/distributed cert handling in code | Release builds trust system CAs only; user-CA trust is a debug-overrides entry only |
| Debug overrides | `<debug-overrides>` present | ATS relaxed in the release plist | Overrides absent from the shipped release configuration |
| Pin set | Pins with expiry and no backup pin | Pins in code/config without backup | At least one backup pin and a tested rotation path; an expired pin-set must not fail open |
| TLS floor | Custom socket factories or old protocol enablement in code | `NSExceptionMinimumTLSVersion` lowered | Platform defaults (modern TLS) with no downgrade in code |
| Certificate error handling | `onReceivedSslError` proceeding (WebView) | Delegate accepting server trust unconditionally | Errors abort; no proceed-on-error path in release |
| Pinning coverage | Main API pinned; analytics/support/webview hosts unpinned | Same split | Every host carrying session or personal data pinned or explicitly risk-accepted |

Version anchor for interception expectations: apps targeting Android 7 (API 24)+ trust only system CAs by default, so a user-installed test CA will not intercept them without config opt-in or instrumentation; apps targeting API 23 and lower trust user CAs by default. Cleartext is blocked by default for apps targeting Android 9 (API 28)+. State the target level in every network finding, because both defaults follow it, not the device.

### MASVS-mapped test catalogue (execution checklist)
Run every row or record why it is out of scope. IDs are MASVS v2.1.0 controls; test names follow MASTG v2.

| MASVS control | Test | Method | Evidence |
|---|---|---|---|
| STORAGE-1 | Secrets live in Keystore/Keychain, not files | Static search + storage dump | Storage inventory per secret |
| STORAGE-2 | No leakage via backups, logs, snapshots, clipboard, shared storage | Phases 3 checks per platform above | Backup extraction listing; snapshot screenshot |
| CRYPTO-1 | No hard-coded keys protecting sensitive data | Static search + cipher trace | Trace excerpt per protected store |
| CRYPTO-2 | Platform crypto, authenticated modes, secure random | Code review + trace | Algorithm/mode/IV table per operation |
| AUTH-1 | Server performs authentication; no client-only gates | Replay + verdict flipping | Request/response pairs |
| AUTH-2 | Biometric bound to a key operation | Instrumentation of the unlock path | Key-use trace, not a boolean |
| AUTH-3 | Session lifecycle: expiry, refresh binding, logout and password-change invalidation | Replay per event | Per-event replay results |
| NETWORK-1 | TLS everywhere, strict validation, no cleartext | Config review + interception attempts | Config excerpts; interception result per host |
| NETWORK-2 | Identity pinning for developer-controlled endpoints | Pin inventory + bypass attempt | Pin mechanism and failure behaviour per host |
| PLATFORM-1 | IPC used securely: components, intents, links, providers | Tables above | Per-component result table |
| PLATFORM-2 | WebViews hardened | Catalogue above | Per-WebView settings table |
| PLATFORM-3 | No sensitive data in UI leakage surfaces (snapshots, autofill hints, keyboard caches) | UI exercise on sensitive screens | Screenshots; field property review |
| CODE-1 | App is updatable and signature-checked | Build review | Update mechanism description |
| CODE-2 | Dependencies inventoried and free of known exploitable versions in used features | Dependency inventory | Version table with usage confirmation |
| CODE-3 | No debug/development features in release | Manifest/plist + dormant screen enumeration | Debug feature inventory |
| RESILIENCE-1 | Platform integrity validated (root/jailbreak, attestation) | Section below | Verdict-handling evidence, esp. server side |
| RESILIENCE-2 | Anti-tampering / repackaging resistance in proportion | Repackage test build where in scope | Modified-build behaviour |
| RESILIENCE-3 | Anti-static-analysis: obfuscation quality | Re-locate Phase 2 logic in the shipped build | Time-to-locate notes |
| RESILIENCE-4 | Anti-dynamic-analysis: debugger/instrumentation detection | Bypass attempt log | Detections fired and effort per bypass |
| PRIVACY-1 | Data minimised, purposes declared | Permission and traffic inventory vs declared purposes | Purpose-vs-actual table |
| PRIVACY-2 | Tracking/identifiers controlled, consent honoured | SDK and identifier inventory | Identifier table per SDK |
| PRIVACY-3 | Privacy notices and choices functional | Exercise consent and deletion flows | Flow results |
| PRIVACY-4 | No data shared with third parties beyond declarations | Traffic destination inventory | Destination table |

Note on levels, resolved: MASVS v2 removed the old L1/L2/R verification levels from the standard itself. Depth is now chosen via the MAS testing profiles (MAS-L1 baseline, MAS-L2 defence-in-depth for sensitive apps, MAS-R resilience, MAS-P privacy). Reports that cite only deprecated v1 test IDs or L-levels are using a superseded scheme; name the profile used.

### Root and jailbreak detection assessment
OWASP's position, which this skill follows: resilience controls raise attacker cost; their absence does not in itself constitute a vulnerability (MASVS-RESILIENCE). Rate the bypass by what it unlocks, never as a standalone severity.

| Layer | Android signals | iOS signals | Assessment method |
|---|---|---|---|
| Heuristic checks in app code | Known su paths, Magisk artefacts, test-keys build tags, writable system paths | Known jailbreak file paths, Cydia/Sileo presence, fork/sandbox-escape probes, URL scheme probes | Inventory statically; note that every heuristic is hookable |
| Framework / library detection | Commercial RASP or open-source root checks | Commercial RASP or open-source jailbreak checks | Record library and version; test standard bypass effort |
| Key attestation | Android key attestation chain from Keystore | Not applicable in this form | Verify the chain is checked server-side, incl. boot state |
| Server-verified attestation | Play Integrity verdict verified on the server: app integrity (`PLAY_RECOGNIZED`), device integrity (`MEETS_DEVICE_INTEGRITY`; `MEETS_STRONG_INTEGRITY` adds hardware-backed proof and, on Android 13+, a security update within the last year) | App Attest: Secure Enclave key attested by Apple, assertions verified on the server per request | The decisive test: replay requests with no/invalid/replayed verdicts and confirm rejection. App Attest proves a genuine app instance; it is not by itself a jailbreak detector |
| Response design | Hard block vs tiered response | Same | Tiered responses (allow, limit, step up, deny) with a report-only measurement period are the mature pattern; a client-side hard block alone is the weakest |

Legacy note: SafetyNet Attestation is deprecated and replaced by Play Integrity; findings or fixes that still reference SafetyNet as the target design are outdated. Likewise `DeviceCheck` is an Apple framework, not an Android attestation API; do not let a report mix the two platforms' mechanisms.

Effort recording standard: for each detection, record the bypass class used (public hook script, custom hook, binary patch, environment choice such as a non-rooted gadget build), wall-clock effort, and whether detection telemetry reached the server. A detection that fires silently and reports is worth more to the owner than one that only blocks locally.

### Platform version fragmentation effects on findings
The same build behaves differently across versions because many defaults key off the app's `targetSdkVersion` (Android) or the OS version (iOS). A finding is incomplete without the version matrix it was proven on.

| Behaviour | Version hinge | Testing consequence |
|---|---|---|
| Exported by default with intent filters | Android before 12 (API 31): implicit export; from API 31 an explicit `android:exported` is mandatory when a filter exists | Old-target builds in the wild still carry implicitly exported components; check the target, not just the manifest text |
| PendingIntent mutability | Explicit mutability flag required for apps targeting Android 12+ | Mutable-by-omission findings apply to lower targets |
| User CA trust | Target API 24+ distrusts user CAs by default | Interception setup differs per target; a "pinning works" result on an old target may only prove the default |
| Cleartext default | Blocked by default for target API 28+ | A cleartext finding on a low-target app is a default, not a decision; still report it |
| Scoped storage | Introduced Android 10, enforced for target API 30+ | External-storage findings depend on target and on legacy-storage flags |
| Runtime receiver export flags | Required for apps targeting Android 14 | Broadcast spoofing surface differs by target |
| Foreground service types | Required for apps targeting Android 14 | Background data access paths differ; affects offline-collection findings |
| Install floor | Devices on Android 14 cannot install apps targeting below API 23; Android 15 raises the floor to API 24 | The oldest testable configuration moves each release; record the floor of the lab |
| Granular media permissions | Android 13 replaces broad storage reads; Android 14 adds selected-photos partial access | Photo-access findings must name the permission actually held |
| iOS keychain `Always` classes | Deprecated since iOS 12 but still accepted by the API | Presence is a code finding even on current iOS |
| iOS pasteboard transparency | Paste notifications and restrictions arrived progressively (iOS 14 banner, later permission prompts for programmatic paste) | A snooping result must name the iOS version; behaviour is not portable across versions |
| Jailbreak availability | Public jailbreaks lag current iOS and cover limited chip/iOS combinations | Dynamic iOS results often come from older iOS than users run; label them and cover current iOS on a stock device for the controls that allow it |

Reporting rule: every finding states device OS, app target level, and device state. Where a control's behaviour is version-gated, test the oldest and newest configurations in scope and report both results rather than averaging them.

### Adversary grounding
What real mobile adversaries do, from public sources, and the assessment behaviour it justifies. ATT&CK for Mobile is the anchor taxonomy.

| Adversary behaviour (public record) | ATT&CK Mobile anchor | What it means for this assessment |
|---|---|---|
| Abusing Android Accessibility services to read screens, capture input, and act on behalf of the user — a staple of Android banking trojans and spyware | T1453 Abuse Accessibility Features | Inventory accessibility usage in the target app and test overlay/accessibility abuse paths against sensitive screens |
| Collecting protected user data at scale: SMS, contacts, call logs | T1636 Protected User Data (incl. .002 Call Log, .003 Contact List, .004 SMS Messages) — among the most-used Mobile techniques in ATT&CK's dataset | Permission-to-data mapping is a primary test, not paperwork: prove what an app with each granted permission can actually read |
| Reading notifications, including one-time codes, and dismissing them to hide arrival | T1517 Access Notifications | Test notification content on lock screens and whether sensitive notifications persist |
| Capturing clipboard content such as passwords copied from password managers | T1414 Clipboard Data | Clipboard tests in Phase 3 mirror a documented adversary technique, not a theoretical one |
| Audio, screen, and location collection by commodity spyware and stalkerware | T1429 Audio Capture; T1616 Call Control; location tracking techniques | Review sensor permissions and background access against declared features |
| Exploit-led implants (publicly documented examples include Pegasus and the Operation Triangulation campaign) collecting data with no permission prompts at all | T1658 Exploitation for Client Execution; T1575 Native API | For high-risk-user apps, patch currency, platform integrity, and minimising data held on device matter more than permission hygiene; state this honestly instead of implying app-level tests stop this class |
| Hiding logic in native code to resist Java-level analysis | T1575 Native API | Native libraries are in static scope, not an afterthought |
| Scheduling work through platform job schedulers for persistence and timed collection | T1603 Scheduled Task/Job | Inventory WorkManager/JobScheduler and background-mode usage and what each job touches |

Proven-in-the-wild vs lab-only, stated plainly: accessibility abuse, notification capture, clipboard capture, and protected-data collection are documented across large numbers of real malware samples in ATT&CK Mobile. Exploit-chain implantation is proven but rare and resourced. By contrast, many assessment techniques in this file (verdict flipping, bridge enumeration on a test build) are lab methods for measuring the app's resistance; do not report them as if adversaries need them — adversaries use the rows above.

### Worked walkthrough: deep link to WebView to bridge (test build, placeholders)
1. Static: the manifest shows a `BROWSABLE` activity accepting `app://open?url=`; code review shows the parameter passed unvalidated to a WebView that has a bridge object registered and JavaScript enabled. MASVS-PLATFORM-1 and PLATFORM-2 leads, not yet findings.
2. Reachability: a separate test app (and a plain web page in a browser on the test device) opens the link with `url` pointing at tester-controlled content. The app loads it in the WebView with no origin check. Lead confirmed as reachable by any app and any web page.
3. Bridge surface: the tester page enumerates the bridge and calls a read method, receiving a test-account value planted for the test. No production data is touched; the planted value proves the data path.
4. Server check: the bridge method returns only what the local session already holds; no forged server state is accepted when the captured requests are replayed with altered identifiers. Impact is therefore local-data exposure to any link sender, rated accordingly — not inflated to account takeover.
5. Fix verified on the retest build: the link handler allow-lists hosts, external content opens in a Custom Tab, and the bridge is replaced by an origin-scoped message listener. Steps 2-3 now fail at the allow-list.

### Worked example of a complete path
Names below are placeholders from a test engagement, not real targets.

Evidence:
- E1: Static review finds the premium entitlement stored as a plain boolean in app preferences, set after a server check at login.
- E2: On the instrumentable test profile, flipping that boolean unlocks premium screens with no further server call for local content.
- E3: Replaying a premium content request with the standard test account is denied, but after the app is made to send its premium request shape with the test token, the server returns the premium test content.
- E4: Logout deletes the local flag but the token used in E3 remains valid when replayed afterwards.

Finding:
- Premium entitlement is ultimately trusted from the client: the server honours a client-declared state, and session invalidation on logout is incomplete. Mapped to the MASTG platform interaction and authentication tests for client-side enforcement and session handling.

Path:
1. Install the named build and log in with the standard test account (E1 baseline).
2. Flip the local entitlement flag on the test device and confirm local unlock (proven by E2, local impact only).
3. Capture the premium request shape the unlocked app sends (proven by trace).
4. Replay that shape with the unmodified test account token and receive premium test content (proven by E3, server impact).
5. Log out in the app and replay the same token successfully (proven by E4).

Fix:
- Decide entitlement on the server from the account record on every premium request, ignore client-declared entitlement, and invalidate tokens server-side on logout. Retest by repeating steps 2 to 5 on the fixed build: local unlock may remain cosmetically possible, but steps 4 and 5 must fail.

### Cross-platform and hybrid app surfaces
Flutter, React Native, Xamarin/.NET, and Cordova/Capacitor apps fail in their own ways on top of the platform failures above. Identify the framework in Phase 2 (bundle contents and library inventory make it obvious) and add its rows.

| Framework signal | Extra surface to test | Typical failure |
|---|---|---|
| Flutter (`libflutter.so`, `App.framework`) | Dart code is compiled, not absent: inventory the snapshot strings; platform channels are the bridge equivalent | Secrets and endpoints in Dart strings; platform-channel methods callable beyond intent; pinning implemented in Dart while native traffic bypasses it |
| React Native (JS bundle, Hermes bytecode) | The JS bundle ships in the package and is readable or decompilable; native modules are the bridge equivalent | Business logic and keys in the bundle; debug bridge left reachable; OTA update channel (code push) accepting unsigned updates |
| Cordova / Capacitor (bundled `www/`) | The whole web app ships as files; plugin bridges expose device APIs | Allow-list set to `*` so any loaded content reaches every plugin; XSS in bundled content becomes native access |
| Xamarin / .NET MAUI (assemblies) | Managed assemblies decompile cleanly | Same hard-coded secret pattern, in an artefact teams assume is opaque |
| Unity / game engines | Engine activity exported by default in some templates; engine scripting bridge via intent extras has existed in Unity runtime surfaces | Exported engine activity accepting crafted extras; test what the engine does with attacker-supplied launch parameters |
| Shared native libraries (both platforms) | One vulnerable `.so`/framework ships in both apps | A finding proven on Android must be retested on iOS, not assumed |

Framework rule: a cross-platform finding is reported per platform with per-platform evidence. "The framework does it" is never the root cause in a report; the shipped configuration is.

### Token and session deep catalogue
| Token property | Test | Failure signal |
|---|---|---|
| Access token lifetime | Capture issue time; replay at intervals with a test account | Lifetime far beyond the product's stated policy |
| Refresh token binding | Move a test refresh token to a second test device/profile | Refresh succeeds from an unbound context where the product claims device binding |
| Refresh rotation | Refresh twice with the same test refresh token | Reuse of a rotated-out token succeeds (no reuse detection) |
| Token storage class | Locate each token type in storage | Refresh token in a weaker store than the access token (inverted protection) |
| Token in transit to third parties | Inventory every host receiving the session token | Token sent to analytics/support SDK endpoints |
| Token in URLs | Review link, redirect, and WebView flows | Token in a URL means it lands in logs, history, and referrer headers |
| Account switching residue | Log in as test account B after A on the same install | A's data, tokens, or cached content visible to B |
| Multi-device session visibility | Check whether the product lists/revokes sessions | A stolen-token scenario has no user-visible revocation path (report against product policy) |

### Emulator, simulator, and device fidelity
| Capability | Physical device | Emulator / simulator | Rule |
|---|---|---|---|
| Biometric-bound key operations | Real behaviour | Simulated success paths only | Biometric findings require a physical device |
| Hardware-backed keystore / Secure Enclave | Real behaviour | Software emulation; iOS Simulator lacks Secure Enclave behaviour | Key-backing claims require a physical device |
| Play Integrity / App Attest verdicts | Real verdicts | Verdicts differ or are unsupported (App Attest `isSupported` is false in the Simulator) | Attestation findings require a physical device |
| Pinning and TLS behaviour | Real | Generally faithful | Either is acceptable; record which was used |
| Root/jailbreak-dependent results | Real compromised state | Rooted emulator images approximate Android root; no iOS equivalent approximates a jailbreak faithfully | Label the environment precisely; never present an emulator result as a device result |
| Snapshot, clipboard sync, handoff | Real OS behaviour | Partially simulated | UI-leakage findings prefer a physical device |

### Reporting per platform
Identical weaknesses rate and read differently per platform. Split the report's findings by platform even when the root cause is shared code.

| Report element | Android specifics | iOS specifics |
|---|---|---|
| Build identity | Package name, versionName/versionCode, target and min API levels, ABI tested | Bundle ID, marketing version/build, minimum iOS version, device chip generation where relevant (arm64e behaviour differs) |
| Storage findings | Name the exact store: preferences file, database path, external location, backup rule set (cloud vs device transfer) | Name the store plus the Keychain accessibility class or Data Protection class — the class is part of the finding |
| Component findings | Component name, exported value, guarding permission and its protectionLevel | Scheme or universal-link path, AASA state, handler validation |
| Network findings | Target API level (defaults follow it), config file excerpt, pin-set expiry | ATS keys excerpted, exception domains listed individually |
| Resilience findings | Root method family (e.g. systemless root), Play Integrity verdicts observed and server response | Jailbreak status and iOS version of the jailbroken device, App Attest server response; state plainly when current iOS could not be jailbroken and which results therefore come from older iOS |
| Retest condition | Same package lineage, same API-level matrix | Same bundle lineage, same iOS-version matrix |

Shared-code findings (one backend, one design flaw) get one root-cause narrative and two platform evidence sets. Never merge the evidence: a control can hold on one platform and fail on the other through different defaults, and the merged report would hide exactly that.

### Additional worked walkthrough: backup extraction to session replay (test data only)
1. Baseline: on the stock test device, log in with a test account, generate activity, and confirm the session works.
2. Extraction: produce a backup through the platform path in scope (Android device-transfer rules and cloud-backup rules tested as separate runs; iOS Finder backup restored to a second test device). Inventory the app data that arrives, keyed to the storage tables above.
3. Triage: the session token is present in a preferences file inside the Android device-transfer set because `dataExtractionRules` excluded it from cloud backup but not from device transfer — a split that `allowBackup` alone would never have revealed.
4. Replay: restore the extracted data set onto a clean test profile and replay the token against the staging backend with the test account. The server accepts it: the token was neither device-bound nor invalidated.
5. Rating: two findings, not one — a storage/backup finding (MASVS-STORAGE-2: token included in a transferable backup set) and an authentication finding (MASVS-AUTH-3: portable, unbound session). Each carries its own fix: exclude the file from both rule sets or store the token in the Keystore, and bind or shorten the session server-side.
6. Retest: repeat steps 2-4 on the fixed build; both the extraction inventory and the replay must come back negative.

### Push notification, offline content, and telemetry surfaces
| Surface | Test | Failure signal |
|---|---|---|
| Push payload content | Send test pushes carrying realistic test content; inspect lock-screen and notification-log behaviour | Sensitive content in the payload itself instead of a fetch-on-open design |
| Push-driven deep links | Craft push-style links with hostile parameters | Notification links bypass the validation applied to web links |
| Offline downloaded content | Download test content for offline use; inspect storage class and licence checks | Premium/offline content stored unencrypted with a client-only licence check |
| Media DRM configuration | Review the DRM scheme and licence flow at the level the scope allows | Licence or key handling done entirely client-side with no server verdict |
| Analytics and crash telemetry | Inventory events leaving the device during sensitive flows | Screen names, account identifiers, or content identifiers sent to third parties beyond the privacy declaration |
| Support / feedback uploads | Exercise the in-app support upload | Logs or databases bundled into support uploads without user visibility |
| Error and debug endpoints | Review error-report payloads from test crashes | Tokens or request bodies included in crash reports |
| Screenshot in notifications / widgets | Check what widgets and notifications render while locked | Account balances or messages visible without unlock |

### Native and managed code review priorities
| Priority | Where | What to look for |
|---|---|---|
| 1 | JNI / native bridges | Native code receiving Java-layer input without length or type checks; memory-safety issues in parsers of file or network data |
| 2 | Bundled crypto or integrity code in native form | Keys or verdict logic moved to native code as "hiding" — assess by extraction effort, not by assumption |
| 3 | Binary protections (iOS) | Position-independent executable, stack canaries, automatic reference counting — the MASTG binary-protection checks (MASTG-TEST-0228/0229/0230 family) |
| 4 | Binary protections (Android native) | PIE, stack canaries, RELRO on shipped `.so` files |
| 5 | Managed obfuscation mapping | Whether string encryption and control-flow obfuscation cover the sensitive classes found in Phase 2 or only rename them |
| 6 | Third-party SDK versions | Match the dependency inventory against known-vulnerable versions, then confirm the vulnerable feature is used before rating (an unused vulnerable component is a hygiene note) |
| 7 | Update mechanism | Signature verification of any self-update or code-push channel; a channel that can deliver unsigned code outranks most findings in the app |

### Permission and privacy review matrix
| Check | Method | Finding shape |
|---|---|---|
| Permission vs feature | Grant/deny each runtime permission and exercise the feature set | Feature works fully with a permission denied (the permission was never needed) or breaks silently (undisclosed dependency) |
| Permission timing | Note when each permission is requested | Sensitive permissions requested at first launch before any feature context (MASVS-PRIVACY) |
| Identifier inventory | List every identifier leaving the device: advertising ID, vendor ID, install IDs, device fingerprints | Identifiers collected beyond the privacy declaration, or collected after consent withdrawal |
| Consent withdrawal effect | Withdraw consent and re-run the traffic capture | Collection continues unchanged — the consent UI is decorative |
| Account deletion effect | Delete the test account; check local data, server response, and subsequent traffic | Local data persists, or the "deleted" account's identifiers keep being transmitted |
| Third-party destination inventory | List every distinct host receiving data during a full feature walk | Destinations absent from the product's privacy disclosures |

### Engagement planning: coverage by build and device matrix
Plan the matrix before testing starts; gaps discovered at reporting time cannot be retested cheaply.

| Dimension | Minimum coverage | Why |
|---|---|---|
| Builds | The exact store build plus, where provided, a debuggable twin | Store build proves shipped behaviour; the twin saves instrumentation time — findings are proven on the store build |
| Device states | Stock current OS; instrumentable (rooted/jailbroken); stock oldest supported OS | Separates stock findings from compromised-device findings and exposes version-gated defaults |
| Accounts | Unauthenticated, standard, premium/privileged, and a second standard account | Cross-account replay needs two accounts; entitlement tests need the tier pair |
| Network states | Normal, offline, captive-portal style failure, and app-backgrounded transitions | Storage and session flaws surface at transitions, not in steady state |
| App states | Fresh install, upgraded install (previous version's data present), logged-out, account-switched | Upgrade residue and account-switch residue are recurring finding classes |

Upgrade testing deserves emphasis: install the previous release, populate it with test data, then upgrade in place. Data stored under the old version's weaker scheme frequently survives the upgrade untouched, so a fix that protects new installs may leave every existing user exposed — and only this test shows it.

### Platform-specific pitfalls that produce false findings
| Pitfall | Platform | Correction |
|---|---|---|
| Reporting user-CA interception failure as "pinning" | Android | For target API 24+ the platform default already distrusts user CAs; identify the actual pinning mechanism before crediting one |
| Reporting SafetyNet failure as a current control gap | Android | SafetyNet is deprecated; assess against Play Integrity |
| Treating a jailbroken-device result as current-iOS behaviour | iOS | The jailbroken device runs older iOS by necessity; pair it with stock current-iOS testing and label both |
| Calling keychain persistence after uninstall a bug by itself | iOS | Keychain items can survive app deletion by platform design; the finding is failing to clear them on first launch after reinstall, where the product requires it |
| Rating `AfterFirstUnlock` as wrong for all items | iOS | Background features legitimately need post-first-unlock access; rate per item value, not per class name |
| Assuming ATS covers every connection | iOS | ATS governs the standard loading system; custom socket code and some SDK paths sit outside it — test the traffic, not the plist alone |
| Assuming the network security config covers WebView traffic | Android | WebView TLS error handling is a separate path (`onReceivedSslError`); test it separately |
| Crediting obfuscation as encryption | Both | Obfuscated keys are extracted keys with extra steps; report extraction effort honestly and rate the key by what it unlocks |

### Session planning and evidence discipline per phase
| Phase | Time sink to expect | Evidence discipline |
|---|---|---|
| Static (Phase 2) | Decompilation of large or obfuscated builds; merged-manifest reconstruction | Save the decoded manifest and the exact decompiler output version; later claims cite file and class, so keep the tree |
| Storage (Phase 3) | Exercising enough features to populate every store | Snapshot the storage tree before and after each feature so writes are attributable to actions |
| Instrumentation (Phase 4) | Anti-analysis friction on hardened builds | Keep hook scripts versioned; a result without its script is not reproducible evidence |
| Network (Phase 5) | Pinning mechanisms that need per-library bypasses | Capture the bypass method per host; different SDKs pin differently inside one app |
| Platform interaction (Phase 6) | Building the test-app harness for component and link tests | The harness is evidence tooling: keep it, with its own source, in the engagement folder |
| Resilience (Phase 7) | Bypass effort varies by an order of magnitude between apps | Log wall-clock effort per control as you go; reconstructing it afterwards produces fiction |

### Quick triage order for a first day on a new app
1. Decode the manifest/plist and complete both attack surface maps above.
2. Grep the decompiled code for the storage, crypto, WebView, and logging sinks in the catalogues above; framework API names survive obfuscation even when app class names do not.
3. Run the app once on the stock profile with interception attempted; record which hosts accept the test CA and which refuse, per host.
4. Dump the storage tree after a full feature walk and read it before instrumenting anything — the highest-value findings are usually already on disk.
5. Only then start Phase 4 instrumentation, aimed at the leads the first four steps produced.

### Retest delta checklist
A retest is a diff, not a rerun of everything. For each original finding, retest the exact path; then check the neighbouring surface the fix touched.

| Fix pattern | Retest must also check |
|---|---|
| Component un-exported | The feature still works in-app; no SDK re-exports it in the merged manifest |
| Token moved to Keystore/Keychain | Upgrade path: tokens stored by the old version are migrated or invalidated, not orphaned in the old store |
| Pin added or rotated | Backup pin works; expired-pin behaviour; WebView and SDK hosts were not left unpinned by the change |
| Server-side entitlement enforcement | Sibling endpoints enforcing the same entitlement were fixed too, not only the reported one |
| Backup exclusion added | Both Android rule paths (cloud and device transfer) and the iOS restore path retested |
| Attestation enforced server-side | Replay and missing-verdict cases rejected; legitimate older devices in the user base are not locked out contrary to policy |

### Dynamic code loading, OTA bundles, and remote configuration
The signed package is not necessarily the code that runs. Treat every post-install code or behaviour channel as a second release pipeline and audit it with the same suspicion as the store build, because whoever controls it controls the app's permissions, tokens, and data without ever touching the store listing.
| Channel | Where it hides | Test |
|---|---|---|
| Android DEX/JAR loading (`DexClassLoader`, `PathClassLoader`, in-memory loaders) | Plugin frameworks, hotfix SDKs, ad SDKs, "modular feature" loaders | Trace the loader's path argument at runtime; record whether the file sits in app-private storage or a location another app or the user can write, and whether a signature or hash check runs before load |
| Native library loading from writable paths | `System.load()` on a downloaded `.so`, extracted archives | Same provenance question as DEX, plus architecture selection: a fallback path that loads from shared storage is a finding even if the primary path is private |
| Cross-platform OTA bundles (React Native / Expo-style updates, Flutter patches, Lua/JS rule engines) | Update manifests fetched at launch, staged bundle directories | Capture the manifest and bundle URL, the signing key or hash the client verifies, and whether a failed verification falls back to running the bundle anyway |
| Remote configuration and feature flags | Config endpoints returning JSON that gates screens, endpoints, or crypto behaviour | Flip each security-relevant flag in a test build or via interception and record what the client enables; a flag that can disable pinning, attestation, or a paywall client-side is server-trust evidence |
| Server-driven UI | Layout/action payloads rendered by a generic interpreter in the app | Send a test payload (own backend or intercepted response) containing an action type the UI should never honour, such as opening an arbitrary URL or invoking a bridge method, and see if the interpreter executes it |
| Play Feature Delivery / on-demand modules | Split APKs delivered after install | Confirm modules arrive through the store channel with store integrity, and that the app does not accept a sideloaded module of the same name |

Evidence discipline for this family:
1. Record the full provenance chain per artefact: URL or path, transport, integrity check observed (algorithm, where the expected value comes from), storage location and its permissions, and the moment of first execution.
2. An integrity check whose expected hash is fetched from the same origin over the same channel as the artefact proves only self-consistency, not publisher intent; say so explicitly rather than crediting it as signing.
3. Downgrade and replay matter: serve yesterday's signed bundle or config to the test build and record whether version monotonicity is enforced, because a validly signed old bundle with a known flaw is still a rollback path.
4. Kill-switch behaviour is part of the finding: if the update server is unreachable or returns garbage, does the app fail closed on the shipped code or fail open on the last downloaded artefact indefinitely?
5. Rate by reachability of the write primitive. Another app on a stock device being able to plant the loaded file is a different severity from a compromised update server, and both differ from a rooted-device-only path; label the precondition in the finding title.
Detection note for the defence side: runtime-loaded code defeats store review and static scanning of the shipped package, so the report should name the monitoring that would catch a malicious bundle — bundle-signing key custody, manifest change alerting, and client telemetry reporting the loaded bundle version per session.

### Non-HTTP transports: WebSocket, gRPC, QUIC, and raw sockets
Interception proxies see HTTP. A growing share of mobile traffic — chat, live location, trading, game state, telemetry — rides transports the proxy either mangles or never sees, and an assessment that only reports the REST surface has silently scoped itself.
| Transport | What changes for the tester | What to prove |
|---|---|---|
| WebSocket (`wss://`) | Long-lived frames after an HTTP upgrade; pinning and auth often checked only at upgrade | Whether the session token is revalidated during the connection's life, whether frames from a second test account can join the first account's channel/room identifier, and whether message-level authorisation exists or only connection-level |
| gRPC over HTTP/2 | Binary protobuf bodies; method names in `:path`, payloads opaque without the schema | Recover message structure from the app (generated stubs name every field), then apply the same tampering matrix as REST: object identifiers, role fields, and amount fields inside the protobuf, not just headers |
| QUIC / HTTP/3 | UDP-based; TCP proxies and many pinning bypasses simply do not apply, and the connection can migrate across networks | Whether the app falls back to TCP when UDP is blocked (and whether the fallback is weaker), and whether certificate validation on the QUIC path matches the TCP path — test both, they are often different code |
| MQTT / custom binary over TLS or plain TCP | Broker credentials frequently embedded or shared across installs; topic ACLs are the authorisation layer | Whether one test device can subscribe to another test account's topic, publish to command topics, or connect with the embedded credential from off-device |
| Raw sockets with app-level crypto | The app invented its own framing/encryption over a socket, outside ATS and network-security-config reach | Key provenance (embedded vs negotiated), replay protection (nonce/sequence), and whether the custom layer authenticates the server at all or only encrypts toward whoever answers |

Method that keeps this honest:
- Start from a packet capture, not the proxy, for one full feature walk; list every destination, port, and protocol the app actually uses, then reconcile against the proxy log. Destinations in the capture but not the proxy are the non-HTTP surface, quantified.
- For each such flow record: transport security (TLS version, validation behaviour under a test CA), authentication material and its scope, and whether the flow survives logout — a socket that keeps streaming after logout is a session finding regardless of protocol.
- Message-level tampering needs a frame-aware tool or instrumentation at the send/receive call site; mutating ciphertext proves nothing. Hook above the crypto layer so plaintext frames are the evidence.
- Long-lived connections hide expiry bugs: hold a connection open past token expiry and past a server-side password change on the test account, and record whether the server cuts it or honours it indefinitely.
- Report coverage explicitly per transport. "Network testing complete" while the chat socket was never decoded is the mobile equivalent of an unchecked surface, and the coverage matrix should say so.

### Passkeys and platform credential flows
Passkeys move the credential into the platform, which removes whole classes of phishing and credential-stuffing risk — and moves the failure modes into association files, relying-party configuration, and account-recovery design. Test the seams, not the cryptography.
| Seam | Failure to look for | Evidence |
|---|---|---|
| App-to-domain association (Android Digital Asset Links `assetlinks.json` with `delegate_permission/common.get_login_creds`; iOS associated domains `webcredentials:` plus the AASA file) | Association lists the wrong signing fingerprint (upload key instead of Play app-signing key), stale bundle IDs, or domains the organisation no longer controls | Fetch both files from the relying-party domain, diff the listed package/bundle and fingerprints against the shipped build, and flag any entry nobody can account for |
| Relying party ID choice | RP ID set to a parent domain broader than intended, so a passkey minted for one property is usable across sibling subdomains and apps | Register a passkey with a test account on one property and attempt authentication on the sibling property; record whether the server accepts the assertion |
| Server-side assertion verification | Challenge not single-use or not bound to the session, origin / `android:apk-key-hash` origin not checked, signature counter ignored where the platform provides one | Replay a captured assertion from the test account; submit an assertion with a mismatched challenge; both must fail server-side, and the failure must be the server's, not the client's |
| Fallback and recovery | Passkey login is strong, but "trouble signing in" falls back to SMS OTP, email link, or a password that was supposed to be retired — the fallback is the real authentication strength | Walk every recovery path with the test account and rate the account's security by the weakest path that reaches a full session |
| Credential lifecycle | Passkey remains valid after password reset, account closure, or device removal; no way for the user to enumerate or revoke registered passkeys | Register, revoke server-side (or close the test account), then attempt authentication; also check the account page lists each credential with creation date and last use |
| Cross-device and sync assumptions | Synced passkeys mean the credential is only as safe as the user's platform account; device-bound keys mean loss handling differs | State in the report which model the product assumes, and whether step-up authentication is required for sensitive actions regardless of passkey freshness |

Two rating rules: a passkey implementation flaw that still requires the victim's unlocked device is not equivalent to one exploitable from the network, and the report must not blur them; and absence of passkeys is not a finding by itself — the finding, if any, is the strength of what exists instead, measured through the fallback row above.

### Nearby and hardware interfaces: NFC, Bluetooth LE, and local-network discovery
Apps that talk to badges, locks, medical devices, payment terminals, vehicles, or peer phones carry an attack surface no proxy will ever show. Scope it explicitly: the peripheral is either in the engagement or it is not, and "the app" alone does not silently include a client's door lock.
| Interface | App-side questions | Test shape (own hardware only) |
|---|---|---|
| NFC (reader and card-emulation modes) | Does the app validate what it reads, or trust tag contents as identity/payment input? Is card emulation gated behind unlock or biometric confirmation? | Write malformed and replayed records to a test tag; present the phone to a test reader while locked and record what the emulation exposes |
| Bluetooth LE | Are characteristics readable/writable without pairing or bonding? Is the pairing method Just Works where the data warrants passkey entry? Does the app verify the peripheral's identity or connect to the first advertiser with the right service UUID? | Stand up a test peripheral advertising the same service and see whether the app connects, what it sends, and whether it warns; enumerate the real peripheral's GATT table with a generic BLE tool and compare against what the app uses |
| Wi-Fi Direct / local-network (mDNS, SSDP, raw LAN sockets) | Does the app trust anything on the LAN that answers discovery? Are local APIs authenticated, or is network adjacency the only control? | Join the test LAN with a second device, answer the app's discovery, and record what it will send to or accept from an unauthenticated peer |
| USB / wired accessories | Does the app auto-trust attached accessories or parse their descriptors/files without validation? | Attach a test device presenting crafted identifiers and malformed payloads within the agreed hardware scope |
| Sensors as input (camera QR, microphone, location) | QR/deep-link payloads parsed without origin checks; location accepted from mocked providers where the product's integrity depends on it | Feed crafted QR payloads through the in-app scanner (not just the OS camera path — they often parse differently) and record which actions a scan can trigger without confirmation |

Evidence and rating: capture the over-the-air exchange or the peripheral-side log, not just the phone screen; state the attacker's required proximity and pairing state in the finding, because "within BLE range, unpaired" and "after bonding with user confirmation" are different risks; and check the permission story — an app holding nearby-devices or location permission for a feature that does not need it is privacy surface the permission matrix should already have flagged, now with a demonstrated data flow behind it.

### Screen capture, overlay, and tapjacking posture
Sensitive screens leak through the display pipeline as well as through storage. Test what the app lets the platform and neighbouring apps do with its pixels, on the stock profile first, because these controls are meant to work without root or jailbreak.
| Surface | Check | Pass condition |
|---|---|---|
| Recents / app-switcher snapshot | Background the app on each sensitive screen and inspect the snapshot; repeat after a cold start straight into that screen | Snapshot is blanked or blurred for screens showing balances, messages, codes, or documents |
| Screenshot and screen recording | Capture each sensitive screen; start a recording and navigate through the flow | Android `FLAG_SECURE` (or the iOS equivalent content-hiding on capture) blocks or blanks the capture where the product claims protection |
| Overlay windows (Android draw-over-other-apps) | With a test overlay app, draw a translucent layer over a confirmation or PIN screen | The app detects obscured touches (`filterTouchesWhenObscured`) or refuses input while obscured on high-value confirmations |
| Tapjacking via toast/accessibility-adjacent tricks | Present a look-alike prompt from a test app timed with a real in-app confirmation | The real confirmation cannot be completed by taps the user believes are aimed elsewhere; amounts and recipients are shown inside the trusted surface |
| Accessibility service exposure | With a test accessibility service enabled, read the view tree of sensitive screens | Password and code fields expose no readable text to accessibility beyond what assistive technology legitimately needs, and custom PIN pads do not leak digits as content descriptions |

Rate by data sensitivity and by whether the product advertises the protection: a banking app whose balance and one-time codes screenshot freely has a finding; a photo app that allows screenshots of the user's own pictures does not. Record the exact screen and OS version for each result, since snapshot and capture behaviour varies across platform releases and OEM skins.

## Tooling
> [!TIP]
> Use tools on your own workstation and test devices. Record name and version for every tool whose output you cite, and never invent local paths: install locations vary, so refer to tools by name and role.

Terminal and device access:
- A POSIX shell with session logging; the transcript anchors dynamic evidence.
- Android platform tools concepts: device bridge for installation, shell access, log reading, file pull from test devices, and component invocation.
- Xcode and command-line concepts on the iOS side: device management, console logs, crash reports, and container access on test devices where the OS permits.
- Emulator and simulator images matched to the OS versions in scope, plus at least one physical test device per platform for controls that behave differently on real hardware, such as biometrics and keystore or keychain behaviour.

Static analysis:
- MobSF concepts: automated static and dynamic analysis framework used for a first pass over permissions, manifests and plists, code findings, and API inventory. Every MobSF result is verified manually before reporting.
- APK unpacking and resource decoding concepts, DEX to Java decompilation concepts, and smali-level inspection for Android.
- Mach-O inspection, class and symbol enumeration, string extraction, and Swift name demangling concepts for iOS.
- A general decompiler for native libraries shared by both platforms, used to review cryptographic and integrity code compiled to native form.
- Secret-scanning concepts applied to the unpacked package, with manual confirmation of each candidate.

Dynamic analysis and instrumentation:
- Frida concepts: the instrumentation toolkit used to attach to the running app, enumerate code, trace calls, and alter verdicts on test devices, in both attach and spawned modes.
- Objection concepts: the interactive layer over Frida used for environment exploration, storage listing, keystore and keychain inspection, and standard pinning, root, and jailbreak bypass toggles during testing.
- Gadget-style embedding concepts for testing on non-rooted or non-jailbroken devices, using a re-signed test build where scope permits.
- A local interception proxy for your own traffic, with its certificate installed only on test profiles, plus a packet capture tool for non-HTTP protocols and for proving what leaves the device when interception is refused.

Backend-facing testing:
- An HTTP client for replaying captured requests with test accounts, modifying one field at a time.
- kubectl is a Kubernetes tool and has no role in mobile testing; keep platform tooling separate so evidence is never attributed to the wrong environment.
- Token and JWT inspection concepts for reading claims, lifetimes, and signing algorithms of tokens issued to test accounts.

Reporting support:
- Screenshot and screen recording on test devices for UI-level evidence such as snapshots, prompts, and bridge-driven behaviour.
- A structured note or spreadsheet template keyed to MASTG test identifiers so coverage is auditable.

Handling rules:
- Keep one clean, unmodified install for comparison against every instrumented result.
- Never install a modified or re-signed build on a device that holds real accounts or data.
- Tool output is a lead. A finding exists only after code reading, a runtime trace, or a controlled request confirms it.

## Evidence & reporting
Structure every result as Evidence -> Finding -> Path.

Evidence:
- Build identity on every artifact: version, build number, package or bundle identifier, device model, OS version, and device state (stock, rooted, or jailbroken).
- Static evidence: the exact file, class, or method, with the relevant code excerpt and how it was located.
- Dynamic evidence: the hook script used, the trace excerpt, and the user action that triggered it.
- Network evidence: the request and response pair from your own test account, with secrets and tokens redacted except where a canary value proves a point.
- Screenshots only where the screen itself is the evidence, such as snapshot leakage or a missing confirmation.

Finding:
- One sentence naming the weakness, the affected feature, and the security property broken, mapped to its MASTG test and MASVS control.
- Severity justified by demonstrated impact on a stated device state. A stock-device failure, a rooted-device failure, and a server-side failure are three different ratings.
- A clear line between what the client does wrong and what the server accepts wrongly. Most serious mobile findings are the pair together.

Path:
- Numbered steps from installation or first launch to the demonstrated result, each tied to an evidence item.
- For client-trust findings, the path must end at the server response that honours the forged state, or state plainly that the impact is local only.
- Name the fix at the right layer: server enforcement, platform keystore or keychain use, storage change, configuration change, or code change, plus the retest that would prove it.

Report contents:
1. Scope and authorization summary: app, build, devices, accounts, backend environment.
2. Coverage matrix against the MASTG areas tested, including areas not tested and why.
3. Findings in Evidence -> Finding -> Path form, ordered by demonstrated impact.
4. Resilience assessment: detections and obfuscation quality, reported separately from vulnerabilities.
5. Negative results: controls that held, such as pinning that resisted standard bypass on a stock profile.
6. Cleanup confirmation: test accounts removed or handed over, modified builds uninstalled, captures and decompiled output destroyed per the data record.
7. Appendix: tool names and versions, hook scripts, and the full request samples for test accounts.

Handling:
- Redact real tokens, keys, and any accidental real user data. Test account material may be shown where it proves a finding and the owner agrees.
- Never attach a complete extracted production key to a report distributed beyond the agreed audience; prove possession by partial display or by a controlled use the owner witnesses.

## Defence notes
For development teams fixing what this testing finds.

Storage and cryptography:
- Keep tokens and sensitive data in the platform keystore on Android and the keychain on iOS, with the strictest access control the product flow allows.
- Encrypt local databases with a key held in that platform store, never with a constant in code or a value stored beside the database.
- Exclude sensitive files from backups, mask sensitive screens in the app switcher, and clear sensitive values from the clipboard and from memory on logout and backgrounding where feasible.
- Use platform cryptography with authenticated modes and secure random generation. Never ship custom ciphers or hard-coded keys.

Authentication and session:
- Enforce authorization on the server for every object and action. Treat every client-supplied identifier, price, role, and entitlement as hostile.
- Bind biometric unlock to a cryptographic key operation, not to a boolean result the client can fake.
- Keep access tokens short-lived, invalidate sessions server-side on logout and password change, and bind refresh tokens to the device or key where the platform supports it.

Network:
- Use current TLS with strict validation everywhere, including webviews, analytics, and support channels, not only the main API.
- Pin the main API channel with backup pins and a tested rotation plan, and monitor for validation failures rather than failing open.
- Send no sensitive data over cleartext for any domain, and remove legacy endpoints that bypass the standard stack.

Platform interaction:
- Export nothing by default. Protect components that must be exported with signature-level or explicit permissions, and validate all deeplink and intent parameters server-side for sensitive actions.
- Expose the smallest possible webview bridge, restrict it to first-party origins, and disable file access and unnecessary JavaScript features.
- Request only permissions the feature in use needs, at the moment it needs them.

Resilience, in proportion:
- Obfuscate and apply integrity, root or jailbreak, and instrumentation detection as delay and signal, not as the defence itself. Telemetry from these checks is worth more than a hard block for most products.
- Design on the assumption the client will be instrumented: any secret the client holds is public, and any check the client performs alone will be bypassed. Put the real control on the server.

### Severity calibration
| Demonstrated result | Typical severity | What lowers it | What raises it |
|---|---|---|---|
| Secret in package that unlocks nothing tested | Low to Medium | Key is scoped, test-only, or already public by design | Same key reaches production data or paid services |
| Sensitive data readable on a rooted test device only | Medium | Data is short-lived and device-bound | Same data is readable on stock devices or via backup |
| Pinning absent on the main API | Medium | Platform defaults still block user CAs and traffic holds no sensitive data | App trusts user CAs and sessions cross the channel |
| Local login or biometric gate bypass | Medium | Nothing sensitive sits behind the gate alone | Offline sensitive data or transactions open with it |
| Server honours forged entitlement or object access | High | Test proves read-only access to low-sensitivity data | Writes, payments, or other users' data are reachable |
| Session survives logout and password change | High | Token is tightly device-bound and short-lived | Token is long-lived, portable, and broadly scoped |

## Common mistakes
- Reporting scanner output as findings without reading the code or running the app.
- Calling a pinning, root, or jailbreak bypass a vulnerability by itself, instead of reporting what it exposed.
- Mixing device states: proving a failure on a rooted device and writing it up as if it happened on a stock phone.
- Extracting a key or token and declaring critical impact without testing what it actually unlocks.
- Testing only the client and never replaying a modified request, so every client-trust issue is rated on a guess.
- Testing only the happy path: skipping logout, password change, offline mode, backgrounding, and account switching, where storage and session flaws live.
- Forgetting webviews, SDK traffic, and fallback channels while focusing on the main API.
- Keeping real user data, production keys, or full captures in the report or in loose working files.
- Installing modified builds on personal devices or leaving test accounts active after the engagement.
- Writing findings with no MASTG mapping, no build identifier, and no retest condition, so the team cannot act on them.
- Ignoring the backend boundary: either refusing to test what the app sends, or roaming into a full API assessment nobody authorized.
- Treating obfuscation weakness as the headline while a server accepts forged entitlements. Priorities follow demonstrated impact.

## Self-check
Before claiming this assessment is complete, confirm each item honestly:
- [ ] Authorization, app identity, build, devices, accounts, and backend scope were recorded before any active step.
- [ ] Every finding names its build, device, OS version, and device state.
- [ ] Static leads were verified in code, at runtime, or by a controlled request before being reported.
- [ ] Client-side bypasses are reported as enablers, with the exposed data or server behaviour as the finding.
- [ ] Stock-device and compromised-device results are separated throughout the report.
- [ ] Storage review covered preferences, databases, caches, logs, backups, snapshots, and clipboard behaviour.
- [ ] Session tests covered expiry, refresh, logout, and password change with test accounts only.
- [ ] No real user data or production secret appears in full anywhere in the evidence or report.
- [ ] Findings map to MASTG tests and MASVS controls and state the retest that proves each fix.
- [ ] Test accounts, modified builds, captures, and decompiled output were cleaned up per the data record.
- [ ] Coverage against MASTG areas is stated, including anything not tested and the reason.
- [ ] The highest-risk path was walked through with the owner, with the server-side fix named.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
- OWASP Mobile Application Security project (mas.owasp.org): MASVS v2.1.0 control groups and IDs, MASTG v2 test catalogue (including MASTG-TEST-0364/0365/0366 exported components, MASTG-TEST-0399 WebView Safe Browsing, MASTG-TEST-0261 debuggable entitlement, MASTG-TEST-0322/0342 ATS), MASWE weakness catalogue (MASWE-0032 insecure intents, MASWE-0033/0034/0035 WebView family, MASWE-0051 root/jailbreak detection), and MASTG knowledge articles on WebViews and Android IPC.
- MITRE ATT&CK for Mobile (attack.mitre.org): TA0035 Collection and the techniques cited in Adversary grounding (T1453, T1517, T1414, T1429, T1533, T1575, T1603, T1636 and sub-techniques, T1658).
- Android Developers documentation: behaviour changes per API level (explicit `android:exported` and PendingIntent mutability at API 31, scoped storage at API 29/30, foreground service types and receiver export flags at API 34, install floors), network security config, App Links and `assetlinks.json`, Play Integrity verdict documentation, and Google Play target API requirements.
- Apple Developer and Apple Platform Security documentation: Keychain accessibility classes and `SecAccessControl`, Data Protection classes, App Transport Security, universal links and the AASA file, App Attest, and required-reason APIs / privacy manifests.
- Practitioner sources used as learning indexes only (checked against the primary sources above, never copied): published Android pentesting checklists derived from the MASTG, WebView hardening write-ups summarising MASWE-0033/0034/0035, and root/jailbreak-detection explainers summarising MASVS-RESILIENCE and server-verified attestation practice.
- Vendor mobile threat reporting (platform security bulletins and mobile malware family write-ups) was used only to corroborate the ATT&CK Mobile behaviour rows; where a vendor claim could not be matched to ATT&CK or a platform document, it was left out.


Primary entry points (verified):

- [OWASP Mobile Application Security (MAS)](https://mas.owasp.org/) — MASVS/MASTG/MASWE project hub.
- [OWASP MASVS](https://mas.owasp.org/MASVS/) — control groups and IDs cited above.
- [OWASP MASTG](https://mas.owasp.org/MASTG/) — test catalogue (MASTG-TEST IDs cited above).
- [OWASP MASWE](https://mas.owasp.org/MASWE/) — weakness catalogue (MASWE IDs cited above).
- [MITRE ATT&CK for Mobile, Matrix](https://attack.mitre.org/matrices/mobile/) — mobile tactics/techniques anchor taxonomy.
- [Android Developers, Network security configuration](https://developer.android.com/privacy-and-security/security-config) — cleartext, trust anchors and pin-set configuration.
- [Android Developers, Play Integrity API](https://developer.android.com/google/play/integrity) — server-verified integrity verdicts.
- [Android Developers, App Links](https://developer.android.com/training/app-links) — verified links and assetlinks.json.
- [Apple Developer, Security](https://developer.apple.com/security/) — ATS, Keychain and App Attest entry point.
- [Apple Developer, Validating apps that connect to your server](https://developer.apple.com/documentation/devicecheck/validating-apps-that-connect-to-your-server) — App Attest server-side validation.
- [Apple Developer, Keychain Services](https://developer.apple.com/documentation/security/keychain-services) — keychain accessibility classes.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-mobile - APK surface analysis and instrumentation bootstrap.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_mobile.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py mobile --help
```

Sinopsis: `usage: offensive_mobile [-h] [--apk APK] [--out OUT] [--frida] [--repack] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py mobile --apk 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py mobile --evidence ./evidence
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
| `--out OUT` | — |
| `--frida` | — |
| `--repack` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
