---
name: offensive-mobile
description: Authorized Android and iOS application penetration testing using OWASP MASTG methods, static and dynamic analysis, and runtime instrumentation on owned apps.
---

# Mobile App Pentesting
Android and iOS application testing, structured by OWASP MASTG, for apps you own or are explicitly authorized to assess.

## Overview
A mobile application is not a small web client. It ships its code, its embedded secrets, its API contracts, and often its business logic to a device the tester fully controls. It stores data in platform sandboxes that other apps, backups, and forensic tools may reach. It talks to backends that frequently trust it far more than they should, because the request came from the official app. Mobile pentesting exists to measure the gap between what the app assumes about its environment and what a hostile device, a hostile network, or a hostile user can actually do.

This skill covers Android and iOS together because most products ship both, share a backend, and fail in parallel ways: hard-coded keys, broken certificate validation, sensitive data in logs and backups, weak local authentication, exported or deeplink-reachable functionality, and server-side checks that were implemented only in the client. Platform sections separate where the mechanics differ: APK structure, manifests, intents, and keystore on Android; IPA structure, plists, URL schemes, keychain, and FairPlay encryption on iOS.

The methodology follows the OWASP Mobile Application Security Testing Guide (MASTG) and rates findings against the OWASP MASVS control families: storage, cryptography, authentication, network communication, platform interaction, code quality, resilience, and privacy. Testers should name the MASTG test or MASVS control a finding maps to, so the development team can retest against a public standard rather than a private opinion.

Work proceeds in layers, cheapest and safest first:
- Static analysis of the package as shipped, without running it.
- Dynamic analysis of the running app on a test device or emulator you control.
- Runtime instrumentation to observe and alter behaviour, validate client-side controls, and extract the exact requests the app makes.
- Network analysis between the app and its backend, including certificate pinning behaviour.
- Backend-facing tests driven by what the app reveals, only where the backend is in scope.

Every bypass in this skill, of pinning, root or jailbreak detection, or anti-debugging, exists for one authorized purpose: to let the tester observe the app they are assessing. A bypass is a test enabler, never the finding itself. The finding is what the bypass lets you see: the plaintext traffic, the unprotected storage, the server that accepts a forged request.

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
Record target, scope, and permission BEFORE any active step. No installation, instrumentation, interception, or backend request begins until this section is completed in the engagement notes.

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

## Tooling
Use tools on your own workstation and test devices. Record name and version for every tool whose output you cite, and never invent local paths: install locations vary, so refer to tools by name and role.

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
