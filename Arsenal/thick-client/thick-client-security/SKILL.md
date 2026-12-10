---
name: thick-client-security
description: Test desktop thick client applications for local storage, credential, IPC, update channel, and trust boundary flaws, with traffic interception, for authorized security engagements.
---
# Thick Client Security
Systematic testing of desktop client/server applications across their local, IPC, network, and update surfaces.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

A thick client is a desktop application that does substantial work on
the endpoint: it stores data locally, talks to servers over custom or
standard protocols, spawns helper processes, installs services or
drivers, and updates itself.

> **The principle:** Unlike a browser application, its code, configuration, and data sit on a machine the user controls, so every client-side control is a suggestion the server must not rely on.

This skill covers native, managed, and hybrid desktop applications on
Windows, macOS, and Linux: line-of-business clients, trading and
finance terminals, healthcare and engineering front ends, VPN and
security agents, collaboration tools, Electron and similar packaged
web applications, and the local services that accompany them.

The central question throughout: where does the client cross a trust
boundary, and what happens when the person controlling the endpoint
is the attacker?

Trust boundaries to map in every engagement:

- User interface to local data: what a low-privilege user can read,
  change, or delete that the application trusts.
- Client to server: what the server accepts on the client's word.
- Process to process: what other local processes or users can ask
  the application or its services to do.
- Application to operating system: privileges held, services run,
  and scheduled tasks or launch items installed.
- Update channel to endpoint: how code arriving later earns trust.

Method in one line: inventory the installation, observe behaviour,
test each boundary with the least invasive proof that settles the
question, and report with reproducible evidence.

## When to use

Use this skill when the target includes:

| Trigger | Typical focus |
|---|---|
| Desktop client in a product assessment | Full local, IPC, network, update review |
| Client/server line-of-business application | Server trust in client-supplied values |
| Electron or packaged web application | Node integration, local files, update feed |
| Application with a local agent or service | Privilege boundary and IPC authentication |
| VPN, EDR, or management client | High-privilege components, tamper surface |
| Kiosk or shared-workstation application | Session handling, data left behind |
| Pre-release security gate | Installer, signing, and update verification |
| Suspected credential exposure | Local storage, logs, memory, and transit |

Do not use this skill for:

- Pure web applications with no installed component; test those as
  web applications, though bundled updaters and helpers still count.
- Mobile applications, which have their own storage and IPC models.
- Server-only findings with no client involvement, beyond noting how
  the client exposes or amplifies them.
- Malware analysis of an unknown binary that is not the client's own
  product; hand that to a malware workflow with isolated handling.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No installation, interception, or tampering begins until the
> authorization gate is complete and recorded.

Record before any active step:

| Field | Must state |
|---|---|
| Target | Application name, version, build, and installer source |
| Scope | Platforms, editions, and components included (UI, services, drivers) |
| Permission | Written authorization from the application or asset owner |
| Test accounts | Roles provided, including low-privilege and admin test users |
| Environment | Dedicated test machines or VMs, snapshots, and reset method |
| Server side | Test tenant or backend in scope, and any production exclusion |
| Permitted methods | Interception, debugging, patching of test copies, fuzzing limits |
| Prohibited methods | Actions banned, such as testing against production data |
| Data handling | Handling of real credentials or personal data if encountered |
| Disclosure | Where vulnerabilities are reported and embargo expectations |

Authorization rules:

- Test only builds and backends named in scope. A publicly downloadable
  client does not by itself authorize testing its production backend
  beyond normal use; backend probing needs explicit permission.
- Use test accounts and synthetic data. If the client exposes real
  user data during testing, stop, record minimally, and report.
- Local privilege escalation proofs run only on test machines owned
  by the engagement, never on shared or personal workstations.
- Update channel tests use a controlled test feed or a local replica
  where possible; never poison a feed other users consume.
- Third-party components found inside the client (updaters, bundled
  services) are in scope only as installed by the target application.
- Re-confirm scope before testing any companion mobile app, browser
  extension, or cloud console the client connects to.

## Workflow

```mermaid
flowchart LR
    A["1 · Inventory and installation review"] --> B["2 · Behavioural observation"] --> C["3 · Local storage and credential review"] --> D["4 · Client-side logic and trust boundary tests"] --> E["5 · IPC and local service testing"] --> F["6 · Network traffic interception and API review"] --> G["7 · Update channel and code signing review"] --> H["8 · Binary review support and reporting"]
```

### Phase 1 - Inventory and installation review

1. Record the installer: source, hash, signature status, and whether
   the download channel uses TLS.
2. Install in a snapshot-enabled test VM as a standard user; note any
   elevation prompts and what triggers them.
3. Inventory what lands: binaries, services, drivers, scheduled tasks,
   launch items, firewall rules, protocol handlers, and file types.
4. Record versions of bundled runtimes and libraries for later
   vulnerability mapping.
5. Note the uninstall behaviour: what files, data, and credentials
   are left behind after removal.
6. Photograph the privilege picture: which components run as SYSTEM,
   root, administrator, or the interactive user.

Exit criteria: a complete component inventory with privilege levels
and signature states.

### Phase 2 - Behavioural observation

1. Run the client under process and file monitoring; record files
   read and written, registry or preference changes, child processes,
   and network destinations.
2. Exercise every major feature with a low-privilege test account:
   login, offline mode, sync, export, print, search, and settings.
3. Watch first-run behaviour: key generation, device registration,
   token storage, and telemetry opt-outs.
4. Observe idle and background behaviour: polling, local listeners,
   scheduled jobs, and crash reporting uploads.
5. Repeat key flows as a second local user to see what is shared
   between profiles on the same machine.

Exit criteria: a behaviour log tying features to files, processes,
and network flows.

### Phase 3 - Local storage and credential review

1. Locate configuration, databases, caches, logs, and token stores
   created by the application.
2. Check permissions on each artefact: which local users and groups
   can read or modify them.
3. Inspect contents for credentials, session tokens, keys, personal
   data, and server responses cached in clear.
4. Test whether stored secrets are protected with operating system
   facilities, application encryption with a recoverable key, or
   plain encoding that only looks protected.
5. Review logs for passwords, tokens, full request bodies, and
   sensitive values written during errors or debug modes.
6. Check memory handling at proof level: whether secrets remain in
   process memory after logout, using test credentials only.

Exit criteria: every secret-bearing artefact classified by storage
method, protection, and who can reach it.

### Phase 4 - Client-side logic and trust boundary tests

1. Identify controls the client enforces alone: licence checks,
   role-based UI hiding, input limits, workflow approvals, pricing
   or quota displays.
2. For each, test the server position: replay or craft the request
   the UI would never send, and observe whether the server enforces
   the rule itself.
3. Test local data tampering: edit the database, config, or cached
   values the client trusts, and observe resulting behaviour.
4. Check error handling: forced failures, malformed server responses,
   and offline queue manipulation on test data.
5. Review debug features: hidden menus, verbose flags, environment
   variables, and leftover test endpoints in production builds.
6. Keep proofs minimal: one clean demonstration per flaw, on test
   accounts, with before and after evidence.

Exit criteria: each client-enforced control marked as server-enforced,
server-missing, or not security-relevant, with evidence.

### Phase 5 - IPC and local service testing

1. Enumerate local listeners, named pipes, Unix sockets, COM or DCOM
   objects, XPC or D-Bus services, and local web servers.
2. For each channel, identify the peer: which local users or
   processes can connect, and how the service decides to trust them.
3. Connect as an unprivileged test process or second user and attempt
   the operations the channel exposes, starting with read-only ones.
4. Test for missing authentication, predictable tokens, world-writable
   endpoints, and confused-deputy patterns where a privileged service
   acts on unprivileged requests.
5. Review handler input handling at proof level for injection into
   commands, paths, or queries assembled by the privileged side.
6. Record the privilege delta proven: what a low-privilege caller
   gained through the channel, if anything.

Exit criteria: an IPC inventory with peer rules, authentication
state, and proven or disproven privilege impact.

### Phase 6 - Network traffic interception and API review

1. Determine how the client connects: system proxy support, hard-coded
   endpoints, custom TLS stacks, or non-HTTP protocols.
2. Route test traffic through an intercepting proxy; install the
   proxy CA only on the test machine.
3. If certificate pinning blocks interception, note it as a control,
   then use an approved method on the test copy (instrumentation or
   a debug build) to observe traffic; never defeat pinning on a
   production user's machine.
4. Map the API surface actually used, including endpoints the UI
   rarely calls, versioning, and undocumented parameters observed.
5. Test server enforcement from the client vantage: authorization
   between test accounts, object ownership, replay of captured test
   requests, and tolerance for tampered values.
6. Review transport security: TLS versions, certificate validation
   behaviour on a deliberately invalid test certificate, and any
   cleartext fallback channels such as update checks or telemetry.

Exit criteria: a traffic-derived API map with transport findings and
server-enforcement results for the tested flows.

### Phase 7 - Update channel and code signing review

1. Identify the update mechanism: vendor framework, custom updater,
   package manager, or manual download.
2. Record how updates are discovered: URL, frequency, user consent,
   and whether the check itself is authenticated or encrypted.
3. Verify signature enforcement: is the package signature checked,
   by whom, against which publisher, and what happens on failure.
4. Test on a local replica or test feed: unsigned package, package
   signed by a wrong key, downgraded older version, and a package
   with a modified payload but original metadata.
5. Review the updater's privileges and write locations: a user-level
   updater writing to privileged locations is a boundary flaw.
6. Check rollback and recovery: failed update behaviour, partial
   writes, and whether a broken update bricks or silently reverts.

Exit criteria: update trust chain documented step by step, with each
tamper case marked accepted, rejected, or untested with reason.

### Phase 8 - Binary review support and reporting

1. Use static review of the test copy to explain behaviours that
   black-box testing found but could not characterize: storage
   encryption routines, pinning logic, IPC peer checks.
2. Search binaries and bundles for embedded credentials, keys,
   internal hostnames, debug strings, and third-party tokens.
3. For Electron and packaged apps, unpack the bundle and review
   web-facing settings such as node integration and context isolation.
4. Confirm each dynamic finding still reproduces after the static
   explanation; prefer dynamic evidence in the report.
5. Compile findings in Evidence -> Finding -> Path form, clean the
   test machines of proxy CAs and test data, and hand over.

## Techniques

### Local storage locations by platform

| Platform | Locations to inspect | Typical artefacts |
|---|---|---|
| Windows | %APPDATA%, %LOCALAPPDATA%, ProgramData, registry HKCU and HKLM | Config, SQLite DBs, DPAPI blobs, logs |
| macOS | ~/Library/Application Support, Preferences, Keychain, /Library | Plists, tokens, keychain items, launch daemons |
| Linux | ~/.config, ~/.local/share, ~/.cache, /etc/<app>, /var/lib | Config files, keyring entries, sockets |
| Electron | User data folder per app, Local Storage, IndexedDB | Chromium stores, session data, cached tokens |
| Java clients | User home config folders, Java preferences | Properties files, serialized state |
| .NET clients | User config under AppData, isolated storage, credential manager | user.config, settings, protected strings |

### Secret protection patterns and how they fail

| Pattern | Strength | Common failure |
|---|---|---|
| OS keychain or credential manager | Good when scoped per user | Over-broad ACL lets other processes query it |
| DPAPI or platform equivalent | Good for per-user secrets | Blob stored beside data any same-user process can decrypt |
| App encryption, key in binary | Weak | Key recovered from the test copy in minutes |
| App encryption, key from server per session | Better | Key or token cached longer than the session |
| Encoding only (Base64, XOR, obfuscation) | None | Mistaken for encryption in vendor claims |
| Plaintext config or database | None | Tokens readable by any local user or backup |
| Hardware-backed storage | Strong where available | Fallback silently drops to file storage |

### IPC mechanisms and peer checks

| Mechanism | Platform | What to test | Edge cases |
|---|---|---|---|
| Named pipes | Windows | Pipe ACL, impersonation, caller verification | Service impersonating caller inverts the risk |
| Local TCP listener | All | Bind address, auth token, origin checks | Binding 0.0.0.0 exposes it to the LAN |
| Unix domain socket | macOS, Linux | File permissions, peer credential checks | Socket in a world-writable directory |
| COM / DCOM | Windows | Launch and access permissions, elevation | Elevated COM object callable by standard users |
| XPC services | macOS | Code signing requirement of callers | Missing audit token validation |
| D-Bus services | Linux | Policy files, method-level authorization | System bus service with permissive policy |
| Local web server | All | Token in URL, Host header checks, CSRF | Any website in a browser can call localhost |
| Shared memory / files | All | ACLs on the shared object, data validation | Privileged reader trusts unprivileged writer |
| URL protocol handlers | All | Argument parsing, quoting, caller expectations | Browser-delivered arguments reach the app unsanitized |
| File watchers and drop folders | All | Who can drop, what the privileged side executes | Update or plugin folders writable by users |

### Client-side control bypass catalogue

| Control | Client-only symptom | Server-side test |
|---|---|---|
| Hidden admin features | UI hides menus by role | Call the function directly with a low-role test account |
| Disabled buttons | Action blocked in UI only | Send the underlying request unchanged |
| Input length and format limits | Fields reject long or odd values | Submit beyond limits through the proxy |
| Price, quota, or balance display | Values computed or cached locally | Tamper locally, then confirm server settlement values |
| Licence and activation | Local file or registry check | Test shared or cloned activation state on a second VM |
| Offline queue | Actions queued locally for later sync | Edit queued items, observe server acceptance on sync |
| Workflow approval steps | Client sequences multi-step approvals | Skip steps at the API and observe enforcement |
| Time-based restrictions | Client clock decides availability | Change test VM clock and compare server behaviour |

### Traffic interception by client type

| Client type | Interception approach | Pinning behaviour |
|---|---|---|
| .NET / WinHTTP | System proxy plus intercepting proxy | Often uses OS store; custom pinning in code |
| Java | JVM proxy flags or proxy with imported CA | Own truststore common; check config |
| Electron / Chromium stack | Proxy flags, CA in OS or app store | Pinning via bundled expectations possible |
| Native with OpenSSL or similar | Proxy if the app honours env or config | Embedded CA bundle defeats OS CA install |
| Custom protocol over TCP | Terminal capture plus protocol decoding | TLS may be absent entirely; record as finding |
| gRPC / HTTP2 | Proxy with HTTP2 support, or instrumentation | Channel credentials and pinning vary |
| WebSocket-heavy | Proxy with WebSocket visibility | Long-lived channels hide periodic auth expiry |

### Update and signing test matrix

| Case | Expected secure result | Flaw indicated if accepted |
|---|---|---|
| Unsigned package | Rejected | No signature enforcement |
| Wrong-publisher signature | Rejected | Publisher not verified |
| Valid signature, modified payload | Rejected | Signature not covering payload |
| Older signed version (downgrade) | Rejected or user-warned | Rollback attack possible |
| Metadata over cleartext | Treated as untrusted hint only | Feed tampering steers installs |
| Package from local path | Same checks as network package | Local user plants privileged code |
| Updater runs elevated, downloads as user | Download cannot alter the elevated step | Writable staging path hijack |

### Local privilege boundary checks

| Check | Proof standard |
|---|---|
| Service binary or config writable by users | Show write access; replacement proof only on the test VM |
| DLL or library search order | Plant a test library in a writable searched path on the test VM |
| Unquoted service path | Demonstrate path resolution to a user-writable location |
| Scheduled task or launch item running user content elevated | Show task definition plus writable target |
| Installer privilege handling | Install as standard user, catalogue every elevation and its target |
| Helper tool setuid or privileged helper (macOS) | Review helper callers and its authorization checks |
| World-writable application directories | Permission listing tied to the privileged component that uses them |

### Hardcoded and embedded material review

| Material | Where found | Why it matters |
|---|---|---|
| API keys and shared secrets | Binaries, bundles, config defaults | One copy extracted equals every install compromised |
| Internal hostnames and IPs | Strings, config, certificates | Maps the vendor network for later attacks |
| Debug and test endpoints | Build artefacts, hidden config | Production clients reaching test backends |
| Private keys | Bundles, embedded stores | Catastrophic if a signing or TLS key ships |
| Third-party tokens | Telemetry and crash configs | Access to vendor services under their identity |
| Leftover developer accounts | Seed data, default configs | Silent backdoor if the server accepts them |

## Tooling

| Task | Tooling | Notes |
|---|---|---|
| Process and file monitoring | Sysinternals Process Monitor and Process Explorer on Windows; terminal tracing tools on macOS and Linux | Capture during install, first run, and key features |
| Installation diffing | Snapshot comparison in the test VM, package inspection in the terminal | Lists files, services, tasks, and handlers added |
| Traffic interception | Burp via Burp MCP as the intercepting proxy | Scope to test hosts; CA installed only on test machines |
| Protocol capture | Terminal packet capture for non-HTTP protocols | Decode custom protocols before judging encryption claims |
| Static review | REA for binaries and managed code; bundle unpackers for Electron packages in the terminal | Explains storage, pinning, and IPC checks found dynamically |
| Dynamic instrumentation | Debugger or instrumentation framework attached to the test copy only | Used to observe pinning and crypto calls, not to alter production |
| Filesystem and registry review | Terminal search over install and user data folders | Patterns for tokens, keys, connection strings, passwords |
| Permission auditing | Terminal ACL and permission listings; Sysinternals access checks | Evidence for every local boundary claim |
| Update testing | Local web server in the terminal serving a test feed | Never touches the vendor feed other users consume |
| Browser checks for localhost services | Browser pointed at the local service on the test machine | Tests website-to-localhost calling patterns safely |

Tooling rules:

- All interception, instrumentation, and tampering happens on test
  machines or VMs that can be snapshotted and destroyed.
- Record tool versions and the exact build of the client tested;
  thick client findings are build-specific.
- Keep proxy scope tight: test backends and update hosts only, so
  unrelated traffic from the test VM is not captured.
- Prefer vendor or platform-native inspection tools before heavy
  instrumentation; many answers are in logs and configuration.

## Evidence & reporting

Every finding follows Evidence -> Finding -> Path.

- Evidence: the artefact or observation. File paths as observed on
  the test machine, permission listings, configuration excerpts,
  proxy captures of test-account traffic, screenshots of proofs,
  and hashes of the installer and binaries tested.
- Finding: the security statement proven, naming the boundary crossed
  and the privilege or data gained.
- Path: the step-by-step route from an attacker's starting position
  (standard local user, malicious website, network position, low-role
  account) to the impact, noting every precondition.

Reporting requirements:

| Element | Standard |
|---|---|
| Build identity | Version, build number, installer hash, platform |
| Component inventory | Services, drivers, tasks, listeners, with privileges |
| Boundary map | Diagram or table of the five trust boundaries and results |
| Storage register | Every secret-bearing artefact, protection, and ACL |
| IPC register | Every channel, peer rule, authentication, and result |
| Update verdict | Each tamper case: accepted, rejected, or untested |
| Server enforcement | Controls tested at the server, separated from client bugs |
| Reproduction | Steps a developer can repeat on a clean VM |

Sample finding skeleton:

- Evidence: On the test VM, the session token store at the user data
  folder is readable by all local users; the token inside is Base64
  text that decodes to the live session token for the test account,
  confirmed by replaying it through the proxy from a second profile.
- Finding: Session credentials are stored without operating system
  protection and with permissions allowing any local user to read
  them, so any process or user on a shared machine can impersonate
  the signed-in user.
- Path: A standard user or commodity malware on a shared workstation
  reads the token file, replays the token from another machine, and
  operates the victim's session until expiry, with no password or
  second factor required.

Handling rules:

- Use test credentials in all captures shown; redact any real secret
  that appears unexpectedly and note the redaction.
- Separate client defects from server defects in the report; the fix
  owners differ and conflating them stalls remediation.
- State clearly where a proof stopped short (for example, write access
  shown but code execution not demonstrated) and why.

## Defence notes

| Weakness | Defence |
|---|---|
| Plaintext or encoded secrets at rest | OS keychain or credential manager, per-user scope |
| Over-permissive file ACLs | Least-privilege ACLs set explicitly by the installer |
| Client-enforced authorization | Server enforces every rule; client checks are UX only |
| Unauthenticated IPC | Peer verification, per-install random tokens, ACLs |
| Localhost web service exposure | Bind loopback, require a secret header, validate Host and Origin |
| Service running with excess privilege | Split UI and privileged helper; broker narrow operations |
| Writable service binaries or search paths | Privileged locations writable only by administrators |
| Weak update verification | Publisher signature over the full package, downgrade protection |
| Cleartext update or telemetry channels | TLS everywhere, with validation failures treated as fatal |
| Certificate validation flaws | Platform TLS defaults; pinning as an addition, never a replacement |
| Sensitive data in logs | Log hygiene rules, redaction, and debug logging off by default |
| Leftover data after uninstall | Uninstaller removes credentials and user data, or warns clearly |

Defensive guidance for the report:

- Frame client hardening as defence in depth; the server-side fix is
  primary wherever a boundary involves server trust.
- Recommend telemetry the vendor can actually collect: update failure
  rates, signature rejection counts, and IPC authentication failures.
- For shared-workstation products, recommend short session lifetimes
  and re-authentication for sensitive actions, not longer tokens.

## Common mistakes

| Mistake | Why it hurts | Do instead |
|---|---|---|
| Reporting hidden UI as a vulnerability alone | Hiding is not a control, but impact needs proof | Prove server acceptance of the hidden action |
| Calling Base64 a broken encryption finding without context | Misses the real question of who can read it | Tie decoding to ACLs and token lifetime |
| Testing only as administrator | Hides the standard-user boundary entirely | Run the matrix as a standard user first |
| Ignoring companion services and updaters | The highest privilege code gets no review | Inventory every installed component |
| Interception on a daily-use machine | Proxy CA and tampering pollute a real profile | Dedicated snapshot VMs only |
| Defeating pinning and reporting it as a flaw | Pinning bypass on an owned device is expected | Report missing pinning factually; bypass is a method, not a finding |
| Skipping offline and sync behaviour | Queues and caches hold the sensitive data | Exercise offline mode and forced sync conflicts |
| Assuming uninstall removes data | Tokens often survive removal | Check and report leftovers explicitly |
| Fuzzing IPC or APIs without limits | Crashes the client's own backend session | Agree limits; proof-level inputs first |
| One-platform testing for a cross-platform claim | Storage and IPC differ per OS | Test each platform or scope the claim |
| Publishing real tokens in evidence | Report becomes the leak | Test accounts, redaction, and minimal excerpts |
| Treating client findings as low by default | Local flaws chain into server and fleet impact | Write the full path, including shared-machine context |

## Self-check

- [ ] Authorization record complete: target build, scope, permission,
      test accounts, environment, and prohibited methods filed.
- [ ] Installer hash, signature state, and component inventory with
      privilege levels recorded.
- [ ] Behaviour observed under monitoring for install, first run,
      major features, and a second local user.
- [ ] Every secret-bearing artefact located, classified by protection
      method, and checked for who can read it.
- [ ] Client-enforced controls each tested for server enforcement,
      with results separated into client and server defects.
- [ ] IPC inventory complete: listeners, pipes, sockets, handlers,
      and local web services, each with peer and authentication state.
- [ ] Traffic intercepted on a test machine only; transport security
      and invalid-certificate behaviour tested and recorded.
- [ ] Update chain tested for unsigned, wrong-publisher, modified,
      and downgrade cases, or each gap explained.
- [ ] Local privilege boundaries checked: service paths, search order,
      writable privileged locations, tasks, and helpers.
- [ ] Every finding follows Evidence -> Finding -> Path, with build
      identity and reproduction steps a developer can repeat.
- [ ] Test machines cleaned: proxy CAs removed, test data wiped,
      snapshots and captures handled per the data record.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
