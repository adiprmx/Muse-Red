---
name: desktop-app-security
description: Test Electron and native desktop applications for IPC abuse, unsafe loading, update flaws, and local data exposure in authorized assessments.
---
# Desktop App Security

Audit desktop applications as local attack surface, where a low-privilege user, a malicious file, or a hostile web page can reach code running with the signed-in user's full rights.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

A desktop application runs outside the browser sandbox with the
full authority of the signed-in user: it can read the user's files,
reach internal services, use stored credentials, and persist across
reboots. Thick clients are therefore a distinct discipline, with
local and supply-side attacker models, and flaws that appear where
the application meets the operating system.

Two families dominate modern assessments:

- Electron and similar web-shell applications, bundling a Chromium
  renderer and a Node.js main process. The question is whether web
  content, however it arrives, can cross into Node and the OS.
- Native applications in C, C++, .NET, Swift, or similar stacks,
  meeting the OS through library loading, local services, IPC, file
  associations, and protocol handlers. The question is whether that
  OS-facing wiring can be turned against the user who installed it.

Across both families the recurring themes are the same:

- Privilege boundaries inside the app: renderer versus main process,
  user interface versus helper service, standard user versus the
  elevated components some apps install.
- Unsafe loading: libraries, plugins, configuration, and update
  packages loaded from locations a lower-privileged attacker can write.
- Unsafe invocation: URL protocols, file associations, and deep-link
  parameters letting a page or document launch the app with chosen args.
- Local data at rest: tokens, cached credentials, databases, and logs
  stored where other local processes or users can read them.
- Update integrity: the mechanism replacing the application itself,
  the highest-value target in the whole product.

Impact scales with the victim's privileges.

> **The principle:** Code execution inside a desktop app is code execution as that user: documents, SSH and cloud credentials in the home directory, and the internal network the machine can reach all come into scope of a single flaw.

This skill works at proof-of-concept level, on a test machine or VM
with a standard-user account and planted canary files: markers show
a boundary was crossed without touching real data or harming the host.

## When to use

Use this skill when any of the following are in scope:

- An Electron, Tauri, CEF, or other web-shell desktop application
  the client ships or deploys internally.
- A native Windows, macOS, or Linux application installed per user
  or per machine, especially one with helper services, updaters,
  or privileged components.
- An application that registers custom URL protocols, file
  associations, shell extensions, or startup entries.
- An application storing authentication tokens, offline data,
  payment or health information, or enterprise documents locally.
- An internal line-of-business application reachable by standard
  users on shared or managed workstations.
- A pre-release review of an installer, auto-update design, or
  plugin and extension mechanism.

Do not use this skill when:

- The application is a pure web application with no local install;
  test it as a web target instead.
- No disposable test machine or VM is available; privilege and
  library-loading proofs must never run on a machine holding real
  work or real credentials.
- The engagement covers only the vendor's cloud backend; local
  client findings would be out of scope and unfixable by the team
  receiving the report.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following:

- Target: the application name, vendor, exact version and build,
  installer hash, and the operating systems and versions in scope.
- Scope: which components may be tested (main application, helper
  services, updater, installer, plugins), which test accounts
  (standard user, administrator) may be used, and whether web-
  delivered invocation via protocols and file types is included.
- Permission: the written authorization, its owner, its expiry,
  and the permitted testing window. Authorized use only.
- Test environment: a dedicated test machine or VM that can be
  snapshotted and rolled back, with no real credentials, documents,
  or browser profiles present.
- Privilege model: the account level proofs may start from
  (normally an unprivileged standard user) and the level they may
  demonstrate reaching (administrator or SYSTEM) on the test host
  only.
- Data limits: proofs use canary files, test accounts, and marker
  processes only. If testing unexpectedly exposes real data on a
  shared machine, stop and report immediately.
- Stop conditions: host instability, any effect outside the test
  machine, any contact with a live production update feed used by
  real customers, or any persistence mechanism left behind.

> [!WARNING]
> Rules that apply throughout: installer and updater tests run
> against local copies and test feeds, never the live distribution
> channel; privilege proofs use a harmless marker (a file, a benign
> process, a log entry), never credential theft tooling; every planted
> library or service change is recorded so the host can be restored;
> and the installer hash is recorded so findings bind to that build.

## Workflow

1. Phase 1 - Acquire and inventory the installation.
   - Install from the in-scope installer in the test environment;
     record the hash, install location, and install-time prompts.
   - List everything installed: binaries, libraries, services,
     drivers, scheduled tasks, startup entries, protocol and file
     associations, and helper tools.
   - Note which components run elevated, which run at logon, and
     which listen on local ports or named pipes.

2. Phase 2 - Map the architecture and trust boundaries.
   - For Electron: identify the main process entry point, preload
     scripts, renderer content sources, and every IPC channel.
   - For native apps: identify the main executable, its library
     dependencies, its helper processes, and its IPC mechanisms.
   - Draw the boundary map: untrusted inputs (web content, files,
     network, other local users) on one side, privileged code on
     the other, and every crossing named.

3. Phase 3 - Establish baselines.
   - Run the application as the standard test user and record its
     normal file, registry or settings, network, and process
     behaviour.
   - Snapshot the test machine so each proof starts from the same
     clean, working installation.

4. Phase 4 - Test the Electron renderer-to-main boundary.
   - Review the window and webview configuration and every IPC
     handler against the Techniques tables.
   - Exercise each finding candidate with content the tester
     controls: a local page, a test document, or a test workspace,
     never a live third-party site.
   - Record whether the proof reaches Node or OS capability, or
     stops in the renderer sandbox.

5. Phase 5 - Test native loading and local attack surface.
   - Audit library search behaviour, plugin and configuration
     load paths, and the permissions on every install and data
     directory.
   - Test local services, named pipes, and loopback listeners for
     authentication and caller checks.
   - Plant canary libraries or files only in locations the scope
     names, and only on the test machine.

6. Phase 6 - Test invocation surfaces.
   - Enumerate registered protocol handlers and file associations
     and what parameters each one passes to the application.
   - Invoke each handler from a tester page or document with
     canary arguments and observe sanitization, confirmation
     prompts, and argument handling.
   - Test command-line switches reachable through these handlers,
     especially debug, remote-debugging, and script or plugin load
     switches.

7. Phase 7 - Test local data protection.
   - Locate every store the application writes: databases, token
     files, caches, logs, crash dumps, and backups.
   - Check who can read each store (other local users, sandboxed
     apps) and what protection the values carry.
   - Verify what uninstall leaves behind and what a reinstall or
     a second local user inherits.

8. Phase 8 - Test installer and update integrity.
   - Review installer privilege use, install-directory permissions,
     and any code the installer runs from user-writable locations.
   - Test the update flow against a test feed: signature checks,
     downgrade handling, transport security, and the permissions
     of the component that applies the update.
   - Confirm a tampered or stale test package is rejected before
     any of its code executes.

9. Phase 9 - Characterize, report, and retest.
   - Classify each result by starting position (web content,
     local standard user, another local app, malicious file) and
     resulting position (app context, user context, elevated).
   - Write findings in Evidence -> Finding -> Path format.
   - After a fix, retest the same crossing; the correct behaviour
     is rejection or safe handling with the legitimate feature
     intact, verified from the same starting account.

## Techniques

### Electron configuration review

Configuration choices in the main process decide the whole model.
Review every window, view, and webview the app creates.

| Setting | Dangerous value | Consequence |
|---|---|---|
| `nodeIntegration` | `true` | Any page in the window gets full Node access |
| `contextIsolation` | `false` | Preload and page share one world; page can reach preload APIs freely |
| `sandbox` | `false` on windows loading remote content | Renderer escape cost drops sharply |
| `webSecurity` | `false` | Same-origin policy off; local files and remote content mix |
| `allowRunningInsecureContent` | `true` | HTTP content allowed inside HTTPS contexts |
| `enableRemoteModule` (legacy) | Enabled | Renderer can require Node modules directly |
| `webviewTag` | Enabled without guest restrictions | Guests inherit weak settings and navigation freedom |
| `shell.openExternal` on unvalidated input | URLs passed straight from content | Arbitrary protocol invocation on the host |
| Navigation handlers | Missing `will-navigate` and new-window controls | Renderer navigates to attacker content with app privileges |
| Permission handlers | Missing `setPermissionRequestHandler` | Media, geolocation, and notifications granted by default |

Notes: judge settings per window, not per app; a hardened main
window proves nothing about an overlooked help window. Remote
content plus any Node reachability is the critical combination;
local-only content lowers but does not erase the risk, because
local content still parses untrusted files.

### Preload scripts and IPC abuse

The preload script is the intended narrow bridge. Test whether it
is narrow in practice, and whether the main side checks callers.

| Flaw pattern | Where it appears | Bounded proof |
|---|---|---|
| Whole-module exposure | Preload exposes `ipcRenderer` itself or a full library object | From test content, invoke a channel never meant for the page |
| Generic invoke bridge | One exposed function sends any channel with any payload | Call a privileged channel directly with canary arguments |
| No channel allow-list | Main handlers accept channels from any frame | Reach the handler from a subframe or a test webview guest |
| Sender not checked | Handler ignores `event.sender` and frame URL | Drive the handler from the least-trusted content in the app |
| Payload trusted as path | IPC argument used as a filesystem path in main | Canary file read or written outside the intended directory |
| Payload trusted as command | Argument reaches a process spawn or shell open | Benign marker process launched with canary arguments |
| Payload trusted as markup | Renderer data inserted into a privileged window | Canary markup renders in the trusted window |
| Sync IPC overreach | `sendSync` returns objects or handles | Inspect returned values for tokens, paths, or handles |
| Listener leaks | Preload returns raw event emitters to the page | Page registers listeners and harvests main-side events |

Proof standard: the effect must be observable in the main process
or the OS (a file, a process, a log line), not only in DevTools.
A bridge whose handlers all validate sender and payload is
exposure to note, not a confirmed flaw.

### Electron content and navigation attacks

| Vector | Precondition | What to test |
|---|---|---|
| Remote page XSS in app window | App loads web content that has any script flaw | Whether injected script reaches the preload bridge |
| Local file parsing | App opens user files (documents, projects, media) | Script or markup inside a canary file executing in a privileged window |
| Deep link into the app | Protocol handler opens content inside the app | Attacker-chosen URL loaded with app window settings |
| Update or help channel | App renders server-supplied HTML or markdown | Sanitization of a canary payload from the test feed |
| Drag-and-drop | Files dropped onto the window | Dropped canary file treated as trusted local content |
| Clipboard and paste | Rich content pasted into editors | Pasted markup executing beyond the editing surface |

### Native library loading and search order

Library loading is the classic local privilege boundary. The test
shape is constant: can a standard user place code where a more
privileged, or simply another, component will load it?

| Surface | Platform pattern | Test |
|---|---|---|
| Application directory loading | Windows loads DLLs beside the executable early in search order | Canary DLL in a writable app directory, marker on load |
| Current working directory | App launched from a document folder loads from that folder | Launch via a file association from a canary folder |
| PATH-based loading | Helper tools or libraries resolved through PATH | Writable PATH entry ahead of the real location |
| RPATH and framework paths | macOS and Linux builds resolve relative library paths | Canary library at the resolved relative location |
| Plugin and extension folders | Apps load plugins from user-writable directories | Canary plugin; does a privileged component load it too? |
| Configuration-driven loads | Config names a library, driver, or script to load | Can a standard user edit that config value? |
| Delayed and optional loads | Rarely used features load extra libraries | Exercise import, export, print, and update features while watching loads |

Discipline: canary libraries do one thing only, write a marker
naming the loading process and its account. Record that identity
for every hit; a user-context hit and an elevated-service hit are
different findings with different severity.

### Local services, pipes, and loopback listeners

| Surface | Flaw to test | Signal |
|---|---|---|
| Windows service binary path | Unquoted path or writable service binary directory | Standard user can replace or shadow the binary |
| Service configuration | Weak service ACL allows reconfiguration | Standard user can change the binary path or start the service |
| Named pipes | Pipe ACL allows any local user; no caller impersonation check | Test client issues a privileged command through the pipe |
| Loopback HTTP or RPC listener | No authentication; binds beyond loopback; trusts origin headers | Test request from a browser page or another local account succeeds |
| Unix domain sockets | Socket file in a world-accessible directory without peer checks | Second test account connects and issues commands |
| D-Bus, XPC, and COM helpers | Privileged helper exposes broad methods | Unprivileged caller invokes a file or process operation |
| Shared memory and temp files | Predictable names in shared temp locations | Symlink or pre-creation attack redirects a privileged write |

For every local interface, answer three questions: who can connect,
does the server verify who connected, and what can a connected
caller make it do? A privileged helper performing file operations
for any local caller is privilege escalation by design.

### Protocol handlers and file associations

| Vector | Risk | Test focus |
|---|---|---|
| Custom URL protocol | Web page launches the app with attacker arguments | Argument injection, quoting, and extra switches reaching the app |
| Dangerous parameters | Handler accepts file paths, URLs, workspace or script parameters | Canary values; does the app open them without confirmation? |
| File association | Double-clicking a crafted file runs app parsing code | Canary document with parser edge cases and embedded references |
| Argument splitting | Spaces or quotes in a URL become separate arguments | Whether a debug or load switch can be smuggled in |
| Remote debugging switches | Handler or CLI enables a debugging port | Whether web content can turn the app into a debuggable target |
| Second-instance forwarding | New invocations forward arguments to a running instance | Whether a later, hostile invocation affects the trusted session |
| Shell integration | Context menus, preview handlers, thumbnail providers | Code running inside the shell process on mere folder browsing |

Confirmation prompts matter: a handler that always asks, showing
the full target, is a weaker finding than one acting silently.
Record exactly what the prompt shows; prompts hiding the effective
path or command mislead the user they rely on.

### Installer and auto-update integrity

| Stage | Flaw | Consequence |
|---|---|---|
| Installer execution | Installer runs helpers or scripts from a user-writable folder | Code execution during an elevated install |
| Install directory ACL | Standard users can write the installed program directory | Any later run, including elevated ones, loads attacker code |
| Update transport | Update fetched over plain HTTP or without certificate checks | Network attacker substitutes the package |
| Update signature | Package or manifest not signed, or signature not verified before use | Any substituted package is accepted |
| Downgrade handling | Older signed versions accepted without limit | A known-vulnerable version is reinstalled by an attacker |
| Update staging | Downloaded update written to a user-writable path before an elevated apply step | Local user swaps the staged package before it runs |
| Delta and archive handling | Archive extraction without path validation | Update writes files outside the install directory |
| Rollback | Failed update leaves mixed or unsigned state | App runs partially updated code of mixed provenance |

Test updates only against a local test feed or staged copy. The
proof is rejection: a tampered, mis-signed, or downgraded package
must be refused before execution, visibly in logs the report cites.

### Local data protection

| Store | Typical location pattern | What to check |
|---|---|---|
| Token and session files | App data folder, often JSON or plain text | Plaintext tokens; ACLs; lifetime after logout |
| Embedded databases | SQLite or similar files in the profile folder | Encryption at rest; key location; other-user readability |
| OS credential stores | Keychain, Credential Manager, secret service | Whether the app uses them, or bypasses them with its own files |
| Cache and offline copies | Cached documents, messages, media | Retention beyond need; readability by other local users |
| Logs | App and updater logs | Tokens, URLs, personal data, or file contents written to logs |
| Crash dumps | Dump folders and OS crash reporting | Memory contents including credentials captured in dumps |
| Backups and exports | App-created backup archives | Weaker protection on the copy than on the live store |
| Uninstall residue | Data folders left after uninstall | Secrets surviving removal of the application |

Key management decides encrypted stores: a key in the same folder,
beside the data, or derivable from machine constants the same
attacker can read is obfuscation. A key in the OS credential store,
bound to the user and unlocked by the OS, is protection. The report
must say which pattern the app actually implements.

## Tooling

> [!TIP]
> Use ordinary, realistic tooling on the test machine; no
> specialized local setup is assumed.

- Terminal and shell: inventory installs, inspect permissions on
  files, services, and directories, compute hashes, and watch
  process, file, and network activity while the app runs.
- Process and load monitors: the platform's standard tools for
  observing which libraries a process loads, which files it opens,
  and which local ports and pipes it creates, filtered to the app
  under test.
- Browser: a tester page that invokes protocol handlers and deep
  links exactly as a hostile site would, and Burp Suite via Burp
  MCP for the app's web traffic, update checks, and any loopback
  listener that speaks HTTP.
- REA: static triage of the main binary and bundled application
  archives to recover IPC channel names, handler logic, update
  verification code, and load paths before dynamic testing.
- Debuggers and DevTools: Chromium DevTools attached to Electron
  renderers where the build allows it, and a native debugger for
  tracing load and spawn calls in native builds.
- Tester artefacts you build: canary libraries that only write a
  marker, canary documents and packages, a local test update feed,
  and a second standard-user account for cross-user proofs.

Tooling rules: snapshot before dynamic proofs and roll back between
test families; canaries carry markers only, never real payloads;
and every observation is tied to the account signed in at the time.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format.

Evidence (raw, attributable):

- The installer hash, version, and the boundary map for the build
  tested, naming the components and accounts involved.
- Configuration excerpts: window settings, preload exposures,
  service definitions, directory permissions, handler registrations.
- Monitor captures showing the load, spawn, connection, or file
  access that crossed the boundary, with the process identity and
  account recorded.
- The canary artefact used, its location, and the marker it
  produced; for updates, the test package and the log of its
  acceptance or rejection.
- Baseline captures of the same feature used normally, so the
  proof is distinguishable from expected behaviour.

Finding (interpretation):

- The starting position and the resulting position: web content to
  Node, standard user to elevated service, malicious file to code
  execution, network position to update substitution.
- Which check was missing: sender validation, signature
  verification, an ACL, a confirmation, or a load-path restriction.
- The preconditions stated honestly: local access, a second local
  user, a user opening a file, or a page visiting a link.
- The data or capability reached, at the level demonstrated.

Path (how the result was reached and what follows):

- The sequence from inventory to working proof, step by step,
  naming the handler, service, or load path responsible.
- Impact stated at the level proven: a marker written by an
  elevated process proves the escalation class; wider impact is
  reasoned from install base and default permissions.
- The remediation pointer (see Defence notes) and the retest:
  the same artefact, account, and invocation must fail after the
  fix while the legitimate feature still works.

Severity guidance:

- Web content reaching Node or OS execution in an Electron app is
  typically critical.
- Standard-user modification of code an elevated service or
  installer runs is typically high to critical.
- Unsigned or downgradeable updates are typically high; transport
  issues alone, with signatures verified correctly, are lower and
  stated as such.
- Cross-user reading of stored tokens or databases is typically
  high when the tokens are live, medium when values are expired
  or strongly protected and only metadata leaks.
- Protocol handlers that act silently on dangerous parameters
  are typically medium to high depending on the parameter's reach.

Never include real credentials, real user documents, or weaponized
payloads in a report; canary markers prove every point needed.

## Defence notes

For the report's remediation section and for retest criteria:

- Electron: enable contextIsolation and sandbox, keep
  nodeIntegration off for any window touching untrusted content,
  validate navigation and new windows, deny permissions by
  default, and never pass unvalidated content to shell execution.
- Keep the preload bridge minimal and explicit: expose named,
  single-purpose functions, validate every argument, and on the
  main side check the sender frame for every privileged channel.
- Treat all IPC payloads, deep-link parameters, and file contents
  as untrusted input in the privileged process, with allow-lists
  for paths, commands, and URL schemes.
- Native loading: install to administrator-writable locations,
  use safe library search settings, sign binaries and libraries,
  load plugins only from protected directories, and never load
  code from the current working directory or user-writable paths
  in a privileged component.
- Local interfaces: authenticate local callers with OS identity
  checks, apply least-privilege ACLs to services, pipes, and
  sockets, and give privileged helpers the narrowest operation
  set that supports the feature.
- Invocation: quote and validate protocol and file-association
  arguments, refuse debug and load switches arriving through
  handlers, and confirm consequential actions with prompts that
  show the real target.
- Updates: fetch over authenticated transport, verify signatures
  before staging or execution, refuse downgrades below a floor
  version, stage packages in protected locations, and make the
  applying component verify again at apply time.
- Data: store secrets in the OS credential store, encrypt local
  databases with OS-bound keys, minimize retention in caches and
  logs, scrub dumps, and clear all local data on logout and
  uninstall where the product promises it.
- Retest must re-run the original crossing from the original
  account plus a regression pass on the legitimate feature; a fix
  that only renames a channel, moves a file, or hides a prompt
  is not a fix.

## Common mistakes

- Reviewing Electron settings for the main window only and
  missing help, settings, or webview windows with weaker settings.
- Calling an exposed preload bridge a flaw without showing a
  handler that fails to validate sender or payload.
- Testing library loading only in the install folder and missing
  working-directory, PATH, and plugin-folder loads.
- Planting canaries while signed in as administrator, which hides
  the ACL question the test exists to answer.
- Forgetting helper services, updaters, and uninstallers, which
  often hold more privilege than the main application.
- Testing a protocol handler from a shell instead of a browser page,
  or approving an update design for using HTTPS without checking
  signature verification and downgrade handling.
- Reading a local database and reporting token theft without
  checking whether values are live, expired, or OS-protected.
- Leaving canary libraries, test feeds, or second accounts behind,
  or letting any artefact reach a real machine.
- Reporting local findings without preconditions, so a flaw needing
  a second local user reads like a remote exploit.

## Self-check

- [ ] Target, version, installer hash, scope, permission, test
      environment, privilege model, data limits, and stop
      conditions were recorded before any active step.
- [ ] The installation was fully inventoried: binaries, services,
      tasks, handlers, associations, listeners, and load paths.
- [ ] A boundary map names every crossing between untrusted
      input and privileged code that was tested.
- [ ] Electron windows were reviewed per window for isolation,
      sandbox, navigation, and permission settings.
- [ ] Every preload exposure and IPC handler was tested for
      sender and payload validation.
- [ ] Library loading was tested across application, working
      directory, PATH, and plugin locations with canary markers.
- [ ] Local services, pipes, sockets, and loopback listeners were
      tested for caller authentication from a second account.
- [ ] Protocol handlers and file associations were invoked from
      a browser page or document, not only from a shell.
- [ ] Local stores were inventoried and key management judged;
      logout and uninstall residue were checked.
- [ ] Installer and update tests ran only against local copies
      and a test feed, with tamper and downgrade cases rejected.
- [ ] Findings are written as Evidence -> Finding -> Path, with
      starting and resulting positions stated for each.
- [ ] The test machine was rolled back or cleaned, and no canary or test artefact remains in place at close.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
