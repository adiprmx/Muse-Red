---
name: badge-rfid-access
description: Assess badges, RFID credentials, readers, controllers and door controls for cloning, replay and bypass risk on authorized site engagements.
---

# Badge, RFID & Access Control
Test the full badge-to-door chain, from credential cryptography to reader wiring to panel logic, on sites the owner has authorized for assessment.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

This skill covers physical access control systems (PACS) as an
end-to-end chain. A badge read is not one event; it is five linked
assessments, and a failure at any link defeats the others:

- The credential: what the card, fob or phone actually proves.
- The air interface: what passes between credential and reader.
- The reader-to-controller link: what the reader tells the panel.
- The controller and head end: where the access decision is made,
  stored and administered.
- The door itself: locks, inputs, egress, anti-passback and human
  behaviour such as tailgating.

> **The principle:** The recurring lesson of the published record is that strength at one link is routinely cancelled by weakness at another.

A DESFire EV3
credential read in UID-only mode is no stronger than a 125 kHz prox
card. An OSDP link with Secure Channel does not stop a cloned card,
because cloning happens in front of the reader. A strong credential
and an encrypted reader link still fail if the controller exposes
unauthenticated remote code execution, as in the Nice Linear eMerge
E3 advisories, or if readers remain in a migration mode that accepts
legacy credentials, as in the HID downgrade guidance behind CISA
advisory ICSA-24-037-01.

Standards frame used throughout:

- NIST SP 800-116 Rev. 1: how PIV credentials should be used in PACS,
  with security areas (unrestricted, controlled, limited, exclusion)
  and authentication mechanisms matched to assurance. Its core
  principle generalizes: a credential that presents only a static
  identifier can be copied; challenge-response with a key that never
  leaves the card cannot be cloned the same way.
- FIPS 201-3: the current PIV standard. It removed CHUID as an
  authentication mechanism, because reading a signed identifier is
  identification, not authentication.
- SIA AC-01 (1996): the Wiegand interface specification. It defines
  the frame, not the credential format split, and has never been
  revised.
- SIA OSDP v2, also published as IEC 60839-11-5:2020: the supervised,
  bidirectional reader protocol whose Secure Channel profile adds
  AES-128 encryption and message authentication.

Scope of the discipline:

- Credential technology identification and cloning resistance.
- Card data formats, facility codes and credential numbering.
- Reader configuration, key custody and migration modes.
- Wiegand and OSDP link security, including provisioning.
- Controller, panel and head-end software security.
- Door hardware, input supervision and egress behaviour.
- Anti-passback, occupancy and tailgating controls.
- Enrollment, revocation, visitor and temporary credential handling.
- Logging, alarming and detection of cloned credential use.

Core mental models:

| Model | Statement | Test implication |
|---|---|---|
| Identifier is not authentication | Reading a number proves possession of data, not of a secret | Always determine whether a cryptographic exchange occurs |
| The chain is the system | Card, link, panel and door multiply; the weakest link governs | Assess all five links at the same door, not in isolation |
| Configuration beats datasheet | Secure products are routinely deployed in insecure modes | Verify the installed configuration at the door, not the brochure |
| Migration modes persist | Dual-technology acceptance outlives migrations by years | Test every legacy technology the reader still accepts |
| Keys are the asset | Whoever holds credential or reader keys controls issuance | Audit key generation, custody, diversification and destruction |
| Use of a clone is detectable even when cloning is not | Duplicate presence, impossible travel and first-seen-reader anomalies appear in logs | Pair prevention findings with detection recommendations |

## When to use
Use this skill when any of the following is in scope:

| Trigger | Typical engagement shape |
|---|---|
| Authorized physical penetration test | Full-chain assessment including cloning attempts on test credentials |
| New site or new PACS design review | Credential, protocol and panel specification review before installation |
| Credential migration project | Legacy-to-modern migration plan, reader modes and cutover testing |
| Suspected badge cloning incident | Log analysis, credential audit and reissuance scoping |
| Merger, tenancy change or re-keying | Credential and key custody review when populations or vendors change |
| Compliance review (federal or regulated site) | SP 800-116 / FIPS 201 alignment of authentication by security area |
| Vendor or integrator acceptance testing | Verify installed behaviour matches the specification and invoice |
| Recurring physical security audit | Sampling of doors, credentials, panels and logs across an estate |

Do not use this skill as the primary method when:

| Situation | Better primary approach |
|---|---|
| The question is purely network security of an office LAN | Network assessment methodology; treat panels as one asset class within it |
| The task is lock-picking or destructive entry with no access-control component | Dedicated physical entry methodology under its own authorization |
| The site is not owned by, or explicitly assigned by, the authorizing party | Stop; no authorization exists for testing |
| The user asks how to clone or use another organization's badges without authorization | Refuse that use; this skill is for authorized assessment and defence |

Trigger phrases include "test our badges", "can these cards be
copied", "review our access control", "verify the OSDP install",
"plan our DESFire migration", and "investigate a cloned fob".

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the
> scope and the permission in writing. No active testing begins until
> all three are recorded and confirmed by the authorizing party.

Record, at minimum:

| Field | Required content |
|---|---|
| Target | Sites, buildings, floors, doors and panels in scope, by identifier |
| Scope | Credential types, test credential IDs, readers, links and systems that may be tested |
| Permission | Who authorized the assessment, in what role (owner, occupier, engaged assessor), and on what date |
| Rules of engagement | Permitted hours, escorts, challenged-tester procedure, prohibited doors and areas |
| Test credentials | Which credentials are issued for testing, their access levels and their return or destruction |
| Prohibited actions | For example: no cloning of credentials belonging to named individuals; no entry to occupied secure areas without escort |
| Safety constraints | Life-safety systems (fire alarm interfaces, egress) are never impaired; doors are never left insecure |
| Data handling | Handling of captured credential data, photographs and logs; destruction at engagement end |
| Stop conditions | Events that halt testing, for example an uncontrolled door or a safety-system fault |

Rules that always apply:

- Authorized use only. Physical testing takes place only at sites
  the owner owns or is explicitly engaged to assess, under the rules
  of engagement for on-site work recorded above.
- Clone, emulate or replay only test credentials issued for the
  engagement, or credentials of consenting participants within the
  recorded scope. Never clone a stranger's or an employee's live
  credential to retain or use beyond the authorized test.
- Captured credential data is sensitive. Store it encrypted, report
  it masked where full values are not needed, and destroy captures
  at the end of the engagement per the data-handling record.
- Never defeat or prop a door in a way that leaves an area insecure
  after the test. Restore every door, reader and panel setting
  changed during testing, or hand the change to the site owner as a
  recorded finding.
- Never impair fire detection, fire alarm release or emergency
  egress behaviour. If a test would touch a door interfaced with
  life-safety systems, it proceeds only with the site's fire and
  safety responsible person involved.
- Carry the authorization letter on site. If challenged, stop,
  identify yourself, and follow the recorded challenge procedure.
- Tailgating and social-engineering tests are performed only where
  the rules of engagement explicitly include them, with agreed
  limits (no following into restrooms, medical or similarly
  sensitive areas; no confrontation with staff).
- Panel and network testing is confined to in-scope controllers and
  segments. Do not pivot from a panel into unrelated systems.
- If scope is ambiguous about a door, credential or building, stop
  and clarify. Do not assume inclusion.

## Workflow
> [!WARNING]
> Work in numbered phases. The order matters: identify what a door
> actually is before attempting to defeat it, and establish log
> visibility before active tests so detection can be evaluated.

1. Phase 0 - Authorization and safety setup.
   - Complete the authorization gate above.
   - Obtain test credentials at several access levels.
   - Agree challenge procedure, escorts, hours and stop conditions.
   - Confirm life-safety constraints with the responsible person.
2. Phase 1 - Estate inventory.
   - List doors, readers, panels, head ends and integrations.
   - Record reader models, firmware and configured technologies.
   - Record credential populations by technology and era.
   - Record which doors are perimeter, controlled, limited and
     exclusion equivalents under the SP 800-116 area model.
3. Phase 2 - Credential identification (bench).
   - Identify each test credential's technology non-destructively.
   - Determine frequency, protocol, format and data layout.
   - Determine whether the system reads a UID, a static block or a
     cryptographically authenticated application.
   - Record facility codes, card numbers and encoding visible.
4. Phase 3 - Cloning and emulation resistance (bench and door).
   - Attempt reads at realistic distances and through common carries.
   - Attempt key recovery only against test credentials.
   - Write clones to appropriate blanks and present them at doors.
   - Emulate credentials with test equipment and present them.
   - Record exactly which doors accept which artefacts.
5. Phase 4 - Reader configuration review.
   - Extract or inspect reader configuration by authorized means.
   - Record accepted technologies, output format and key settings.
   - Check migration and downgrade acceptance explicitly.
   - Check tamper switches, supervision and configuration-card use.
6. Phase 5 - Reader-to-controller link tests.
   - Identify Wiegand, OSDP or other link at each sampled reader.
   - For Wiegand, verify cleartext exposure assumptions by design
     review and, where authorized, instrumented capture on a test
     reader circuit.
   - For OSDP, verify Secure Channel enforcement, key provenance,
     install-mode state and downgrade behaviour.
   - Verify reader removal and line fault alarming.
7. Phase 6 - Controller and head-end review.
   - Inventory firmware, services, accounts and network exposure.
   - Check vendor advisories and CVE status for exact versions.
   - Review default and hard-coded credential exposure.
   - Review cardholder database handling, backups and operator roles.
   - Review time synchronization, log retention and alarm routing.
8. Phase 7 - Door behaviour tests.
   - Test lock release paths: valid read, request-to-exit, intercom
     or operator release, fire release and power loss behaviour.
   - Test door inputs: held-open, forced-door and tamper alarming.
   - Test anti-passback in its configured mode (hard, soft, timed).
   - Test tailgating controls where included in the rules.
9. Phase 8 - Enrollment and lifecycle review.
   - Trace a credential from issuance to revocation.
   - Test lost-card, leaver and visitor expiry handling.
   - Review key custody for encoders and configuration cards.
   - Review temporary and contractor credential controls.
10. Phase 9 - Detection evaluation.
    - Review logs for the engagement's own test events.
    - Check whether clone use, downgrades and faults alarmed.
    - Test impossible-travel and duplicate-presence detection.
11. Phase 10 - Reporting and retest.
    - Write findings in Evidence -> Finding -> Path form.
    - Prioritize by door criticality and exploitability.
    - Retest fixes at the same doors with the same artefacts.

## Techniques
Dense reference tables. Every technique named is real and documented
in the sources listed at the end of this file. Select rows by the
technologies actually present; record observed behaviour per door.

### Credential technology families

| Family | Frequency and standard | What the reader obtains | Cryptography | Cloning resistance (correctly deployed) |
|---|---|---|---|---|
| HID Prox (ProxCard class) | 125 kHz LF, proprietary encoding | Fixed credential number, commonly in a 26-bit Wiegand format | None | None: the number is broadcast to any reader that powers the card |
| EM4100 / EM4200 class | 125 kHz LF | Fixed 64-bit identifier structure | None | None: read-only ID is copyable to a rewritable T5577 blank |
| Indala prox | 125 kHz LF | Fixed credential number in proprietary formats | None | None: same static-identifier model |
| Hitag family | 125 kHz LF | Identifier, with some variants supporting passwords or crypto modes | Varies by variant; often deployed as ID only | Low as deployed; assess the exact variant and mode |
| MIFARE Classic 1K / 4K | 13.56 MHz, ISO/IEC 14443 Type A | Sector data after Crypto1 authentication, or UID only in weak readers | Crypto1, proprietary 48-bit keys, publicly broken since 2008 | Low: keys are recoverable with published attacks; UID-only reading is equivalent to prox |
| MIFARE Ultralight | 13.56 MHz, ISO/IEC 14443 Type A | Pages of memory; Ultralight C adds 3DES authentication, Ultralight EV1 adds limited counters and password features | Minimal in most deployments | Low for access use; rarely appropriate as a sole door credential |
| MIFARE Plus | 13.56 MHz, ISO/IEC 14443 Type A | Sector or AES-authenticated data depending on security level | AES at higher security levels; Classic emulation at lower levels | Depends entirely on configured security level; emulation modes reintroduce Classic risk |
| MIFARE DESFire EV1 | 13.56 MHz, ISO/IEC 14443-4 | Application files after mutual authentication | DES, 2K3DES, 3K3DES and AES-128 options | High when AES with diversified keys is used; low when read UID-only |
| MIFARE DESFire EV2 | 13.56 MHz, ISO/IEC 14443-4 | As EV1, plus transaction MAC features and proximity check support | AES-128 focus | High when correctly configured |
| MIFARE DESFire EV3 | 13.56 MHz, ISO/IEC 14443-4 | As EV2, plus transaction timer features | AES-128 focus | High when correctly configured; timer features help bound relay exposure |
| HID iCLASS (legacy) | 13.56 MHz, ISO/IEC 15693 (PicoPass silicon) | PACS data blocks, optionally encrypted | Proprietary cipher, 64-bit diversified keys from a master key | Low for Standard: the standard master key was extracted and published in the academic record; Elite raises the bar but has its own published attack history |
| HID iCLASS SR | 13.56 MHz | Legacy PACS data plus a Secure Identity Object (SIO) | As legacy, plus SIO | Transitional: readers that fall back to the legacy credential inherit legacy risk |
| HID iCLASS SE | 13.56 MHz | SIO only, read by SE readers with key material in reader or SAM | SIO model with standard or Elite keying | Higher than legacy when keyed and configured correctly; encoder and configuration-card handling become critical (CVE-2024-22388) |
| HID Seos | 13.56 MHz, ISO/IEC 14443 Type A, Java Card platform | SIO via secure messaging with the reader | Modern cryptographic credential model | High when deployed without legacy fallback; practical risk concentrates in reader migration modes |
| PIV / CAC (FIPS 201) | Contact and 13.56 MHz contactless | Certificates and keys; mechanisms include PKI-CAK and PKI-AUTH per SP 800-116 | PKI challenge-response; private key never leaves the card | High: a copied identifier cannot answer the challenge |
| Mobile credentials (BLE / NFC wallet) | 2.4 GHz BLE and 13.56 MHz NFC | Credential presented by a phone under OS and app controls | Platform key storage and per-credential cryptography | Depends on issuance, device posture and reader mode; phone loss and account recovery become part of the system |

### Frequency and interface facts

| Property | 125 kHz LF | 13.56 MHz HF | UHF 860 to 960 MHz |
|---|---|---|---|
| Typical door use | Legacy prox | Smart credentials | Vehicle and long-range asset gates; uncommon for staff doors |
| Typical read range | A few centimetres; longer with large tuned antennas | A few centimetres by design | Metres, which is itself a risk property for doors |
| Power model | Card is passively powered by the reader field | Card is passively powered by the reader field | Passive tags harvest reader energy at range |
| Security implication | Range is short, but the credential has no secrets to protect | Range is short and cryptography is available | Any door use needs explicit relay and presence analysis |

### Wiegand formats and numbering

| Item | Facts | Assessment action |
|---|---|---|
| SIA AC-01 frame | Defines pulse timing on DATA0 and DATA1 lines and a frame with parity; does not define how code bits split into fields | Never infer format from bit length alone; obtain the site's format definition |
| 26-bit H10301 | The common manufacturer format: 2 parity bits around an 8-bit facility code and a 16-bit card number | Only 256 facility codes and 65,536 card numbers exist; collisions across sites are expected |
| Longer formats | 34-bit, 37-bit and proprietary formats expand number space, sometimes including parity or OEM fields | Record exact format per reader; mixed formats on one panel are a common fault source |
| Card numbering | Printed numbers may be decimal, hex, offset or unrelated to the encoded number | Verify encoded versus printed mapping during enrollment tests |
| Facility-code secrecy | Facility codes are sometimes treated as a secret control | They are printed, ordered and shared at scale; do not accept them as an authentication factor |

### MIFARE Classic attack surface (test credentials only)

| Technique | Published basis | Preconditions | What it proves |
|---|---|---|---|
| Default-key check | Cards ship and are often left with well-known transport and default keys such as all-FF and sector-specific published defaults | Reader or test tool tries known keys | Enrollment never changed keys |
| Darkside attack | Published key-recovery attack recovering a key from card-only interaction by exploiting Crypto1 weaknesses and nonce behaviour | A card and interaction time; no valid key needed | Classic cryptography cannot protect the credential |
| Nested attack | Recovers further sector keys once one key is known, exploiting reused nonce structure | One known key for any sector | One weak sector compromises the card |
| Hardnested attack | Extension handling hardened card variants with improved nonce collection | More traces and computation than nested | Newer Classic variants remain recoverable |
| MFOC and MFCUK | Long-standing open tools implementing card-only and related key recovery | Test credential and a suitable reader | Tool availability makes the attack routine, not exotic |
| UID-only bypass | Many readers never authenticate sectors at all | A blank with a writable UID ("magic" card class) | The deployment, not the card, is the defect |
| Full dump and clone | After key recovery, all sectors are copied to a blank | Recovered keys | End-to-end clonability of that credential population |

### DESFire assessment checks

| Check | Pass condition | Fail signal |
|---|---|---|
| Authentication in use | Reader performs mutual authentication to the application with AES keys | Reader reads UID or a static file without authentication |
| Key diversification | Each card's keys are diversified from a master using card-specific data | One shared key across the population, extractable value if one card falls |
| Key ownership | Site owns its keys, documented and escrowed under control | Integrator or vendor retains sole custody; site cannot reissue independently |
| File access rights | Files require authentication and, where supported, secure messaging | Free-read files carrying the access payload |
| Legacy DES or 3DES settings | AES selected for new deployments | Weak algorithm options retained for compatibility without a plan |
| Random UID handling | System does not rely on a fixed UID the card no longer presents consistently | Enrollment breaks or, worse, falls back to a static identifier |

### iCLASS and Seos assessment checks

| Check | Facts and basis | Fail signal |
|---|---|---|
| Standard versus Elite keying | Garcia, de Koning Gans and Verdult reverse-engineered the iCLASS cipher and key diversification; the Standard master key is shared across all Standard cards and was recovered from reader memory | Site cannot state which keying it uses |
| Elite attack history | The same academic work recovered the Elite system master key from a small number of authentication attempts with a legitimate reader; later loclass work derives Elite keys from emulated-UID interactions in the Proxmark ecosystem | Assumption that Elite alone closes the issue, without compensating controls |
| Block copy without decryption | With the leaked Standard read key, encrypted PACS blocks can be copied card-to-card without understanding plaintext | Legacy population accepted at any door |
| SE and Seos downgrade | CISA ICSA-24-037-01 and HID guidance: data read from a secure credential can be written to a legacy credential the same readers still accept, including Prox or Classic formats | Readers still accept legacy technologies after migration |
| Encoder exposure (CVE-2024-22388) | HID and CISA disclosed that encoder-configured devices, including the CP1000 encoder and listed readers, could expose credential and device administration keys from reader configuration cards | Configuration cards unaccounted for, not destroyed, or encoder mode left enabled |
| Reader configuration lock | HID guidance supports locking reader configuration and destroying configuration cards after use | Any configuration card still grants changes |

### Reader-to-controller protocols

| Property | Wiegand | OSDP (no Secure Channel) | OSDP with Secure Channel enforced |
|---|---|---|---|
| Direction | One-way, reader to controller for credential data | Bidirectional, addressed, supervised polling over RS-485 | Bidirectional, supervised |
| Confidentiality | None: credential number in cleartext pulses | None by default | AES-128 encryption of protected message data |
| Link authentication | None: a recorded bitstream is indistinguishable from a card | Limited | Mutual, based on the Secure Channel Base Key (SCBK) |
| Supervision | No protocol detection of tap, removal or substitution | Polling detects absent devices | Polling plus cryptographic failure signals |
| Tamper value | Reader can be removed silently in many installs | Faults are visible if alarming is configured | Faults and Secure Channel loss can be alarmed as security events |
| Distance and topology | Short, single-ended runs | RS-485 multi-drop, long runs (specification supports up to about 1,200 m) | Same physical layer |
| Standard | SIA AC-01-1996, never revised | SIA OSDP v2 / IEC 60839-11-5:2020 | Secure Channel profile of the same standard |

### Wiegand link attacks (authorized test circuits and design review)

| Technique | Published basis | Mechanism | Control |
|---|---|---|---|
| Passive tap and logging | Public since at least Zac Franken's 2008 Black Hat DC work on Wiegand tapping | Clip onto DATA0 and DATA1 behind the reader; every presented number is recorded | OSDP Secure Channel; conduit and reader mounting that deny wire access |
| Replay and injection | Inherent to an unauthenticated one-way link | A device on the wires emits a recorded number; the panel cannot distinguish it | As above; panel-side anomaly detection as a partial measure |
| BLEKey-class implant | Baseggio and Evenchick, Black Hat USA 2015: a small board on the data wires logging and relaying numbers over Bluetooth | Implant harvests credentials remotely after one brief reader access | Tamper switches wired and alarmed; reader inspection regime |
| ESPKey-class implant | Commercially documented Wiegand logging and replay device class | Logs, replays and can exfiltrate over Wi-Fi depending on model | As above |
| Reader substitution | No link authentication exists to refuse a rogue reader | Replace or parallel a reader with an attacker device | Supervision (OSDP), tamper alarming, physical inspection |

### OSDP deployment weaknesses (Bishop Fox, Black Hat USA 2023)

Dan Petro and David Vargas of Bishop Fox presented "Badge of Shame"
at Black Hat USA 2023 and DEF CON 31 and released the Mellon tool.
None of the five findings breaks AES; all five are deployment and
provisioning failures. Assess each one explicitly.

| # | Weakness | Mechanism | Verification on site |
|---|---|---|---|
| 1 | Encryption optional | OSDP supports Secure Channel but does not require it; some controllers advertising OSDP lacked Secure Channel support entirely | Confirm Secure Channel is negotiated and enforced per reader, not merely supported |
| 2 | Capability downgrade | A reader's capability report, including encryption support, is sent before encryption exists and can be altered by a device on the wire | Confirm the controller refuses readers that do not establish Secure Channel |
| 3 | Install mode left on | In install mode a reader can obtain the SCBK; many controllers were found configured to remain in install mode persistently | Confirm install mode is off on every controller after commissioning |
| 4 | Weak or known keys | Sample and open-source code circulated with hard-coded keys; patterned keys (repeated or sequential bytes) form a small searchable space (the researchers generated hundreds of candidates) | Confirm keys are unique, random and not the published default SCBK-D or sample values |
| 5 | Key capture during provisioning | The new SCBK is delivered under a session built from the known default key, so recording the bus during commissioning reveals it; forcing a reader replacement can recreate the moment | Confirm provisioning happens on a bench or trusted wiring, unobserved, with install mode closed afterwards |

Supporting protocol facts for the assessment:

| Fact | Detail |
|---|---|
| SCBK-D | The specification's published default base key, used only for install mode; a reader still using it has encryption without secrecy |
| Session keys | A Secure Channel session derives separate keys for encryption and message authentication (S-ENC, S-MAC1, S-MAC2 in common implementations such as LibOSDP) |
| Partial encryption scope | Even in Secure Channel, only the data field of encrypting message types is encrypted; headers and some messages remain visible |
| Verified products | SIA's OSDP Verified programme lists products tested for conformance; Bishop Fox still recommends checking configuration, since verification does not fix downgrade or install-mode settings |

### Cloning and emulation test matrix

| Method | Applies to | Equipment class | Expected result on a sound deployment |
|---|---|---|---|
| Direct read and write to T5577 blank | 125 kHz Prox, EM4100 class | Proxmark3, Flipper Zero, handheld copiers | Clone accepted: finding by design; migration required |
| Emulation from test equipment | LF and supported HF formats | Proxmark3 emulation, Flipper Zero emulation | Same acceptance analysis as a written clone |
| Proximity read through wallet or clothing | All contactless | Standard and long-range antennas | Reads succeed at a few centimetres; treat any credential readable at distance as harvestable if it is static |
| Long-range LF harvesting | 125 kHz with large tuned antennas | Purpose-built antenna rigs documented in practitioner literature | Static IDs can be harvested beyond tap distance; another reason static IDs fail |
| Relay of a live credential | Contactless credentials generally | Two-device relay rigs in research literature | Mutual-authentication credentials can still be relayed in real time; DESFire EV3 transaction timer and proximity features are partial mitigations, distance and presence controls complete the answer |
| Magic UID card write | UID-only HF systems | Writable-UID blanks | Acceptance proves UID-only reading |
| Downgrade write | SE, Seos or DESFire populations with legacy-accepting readers | Legacy blank plus data read from the secure credential | Acceptance proves migration mode, per CISA ICSA-24-037-01 pattern |
| PIN and biometric bypass observation | Doors combining badge with PIN or biometric per SP 800-116 factor model | Test credentials and observation | Verify factors are actually required at that area level, not configured away |

### Controller and head-end flaw classes

| Flaw class | Documented example | Assessment action |
|---|---|---|
| Unauthenticated OS command injection | Nice Linear eMerge E3, CVE-2019-7256 (CVSS 9.8 per NVD; CISA KEV listed, exploited in the wild) via card_scan endpoints | Match exact firmware to advisories; test exposure only within scope |
| Later unauthenticated command injection | Nice Linear eMerge E3, CVE-2024-9441 via the forgot_password login_id parameter (CISA ICSA-25-114-04); vendor had not indicated a patch at advisory time | Isolate from untrusted networks regardless of patch status |
| Hard-coded SSH credentials | Nice Linear eMerge E3 family, including CVE-2019-7261 and CVE-2019-7265 in the ICSA-24-065-01 bundle | Credential review and network isolation; assume published values are known |
| Default credentials and privilege issues | Multiple entries in the eMerge E3 advisory bundle (CVE-2019-7252 family) | Account inventory on every panel and head end |
| Unrestricted file upload and path traversal | eMerge E3 bundle entries CVE-2019-7257 and CVE-2019-7253 | Web-interface review on in-scope panels |
| Unauthenticated remote code execution on mainstream panels | Trellix research and advisories on HID and Mercury-class controllers reported unauthenticated RCE paths; certification listing did not imply rigorous security testing | Do not treat GSA or vendor listing as a security verdict; verify versions |
| Encoder key exposure | HID iCLASS SE, CVE-2024-22388 (CISA ICSA-24-037-01) | Configuration-card and encoder-mode audit |
| Flat network exposure | Panels reachable from office LAN or the internet in site surveys | Segmentation, firewall and VPN review |
| Unpatched and end-of-life firmware | Panels run for a decade or more without updates | Firmware inventory against vendor support status |
| Weak operator role design | One shared admin login for the head end | Named accounts, least privilege and joiner-leaver review |

### Door, input and egress behaviour

| Element | Secure behaviour | Test |
|---|---|---|
| Request-to-exit (REX) | Motion or button release is logged; REX does not mask forced-door alarms incorrectly | Trigger REX without a badge and observe logs and alarms |
| Door position switch | Held-open and forced-door conditions alarm within configured times | Hold and force (within rules) a test door and time the alarms |
| Input supervision | End-of-line resistors or supervised circuits detect cut and shorted inputs | Review supervision type per input; a fault test on a test circuit where authorized |
| Lock type on power loss | Fail-safe versus fail-secure matches the fire strategy for that door | Verify by design record and controlled power test only with the responsible person |
| Fire alarm interface | Designated doors release on alarm as the fire strategy requires | Witness during scheduled fire tests; never trigger ad hoc |
| Intercom and operator release | Release is authenticated, logged and attributable | Place a test release and confirm the log record |
| Turnstiles and mantraps | Single-person passage enforced by sensors or interlocks where specified | Observe with consenting test subjects under the rules of engagement |
| Elevator and destination control | Floor authorization enforced per credential | Test a test credential against unauthorized floors |

### Anti-passback and tailgating controls

| Control | How it works | Known limits and test points |
|---|---|---|
| Hard anti-passback | A credential that entered must exit before it can enter again; violations are denied | Breaks down with shared credentials and tailgated exits; test denial and alarm on a test credential |
| Soft anti-passback | Violations are logged or alarmed but access is granted | Detection value only; verify anyone reviews the alarms |
| Timed anti-passback | Re-entry is blocked for a set interval at the same reader | Test interval enforcement; note it does not stop cross-door misuse |
| Zoned or nested anti-passback | Movement is tracked across nested areas | Configuration complexity causes silent disablement; verify per zone |
| Global anti-passback | State is shared across panels and sites | Network or panel outages can fail open or corrupt state; test outage behaviour by record review |
| Occupancy limits | Area counts cap entries for safety or security | Verify counting survives tailgating assumptions honestly in reporting |
| Tailgating detection (sensor or video analytics) | Counts persons per valid read and alarms on mismatch | False-alarm tuning often leads to disablement; check alarm history, not just configuration |
| Piggybacking versus tailgating | Piggybacking implies the holder's cooperation; tailgating implies no cooperation | Report which behaviour was tested; controls and policy differ |
| Human layer | Staff challenge culture, visitor escort rules, door propping discipline | Observe only within rules; report propped doors with times and photographs where permitted |

### PIV and SP 800-116 authentication mechanisms

| Mechanism | What happens | Assurance position per SP 800-116 Rev. 1 and FIPS 201-3 |
|---|---|---|
| VIS | A person visually inspects the card | Lowest; suitable only as a supplement |
| CHUID | Reader reads the signed unique identifier | No longer an authentication mechanism under FIPS 201-3; a copied identifier passes |
| SYM-CAK | Symmetric Card Authentication Key challenge-response | Deprecated in the FIPS 201-3 era guidance; know it to recognize legacy installs |
| PKI-CAK | Asymmetric challenge-response with the Card Authentication key, usable without a PIN and over contactless | One-factor baseline proving the card is genuine and uncloned |
| PKI-AUTH | PIV Authentication key used after PIN verification | Two factors: card plus PIN |
| BIO | On-card or system biometric comparison, unsupervised | Adds a factor for higher areas when implemented per standard |
| BIO-A | Biometric comparison attended by a person | Highest-area use, attended |
| Area mapping | Controlled areas: one factor; Limited: two factors; Exclusion: three factors (SP 800-116 Rev. 1 model) | Test installed doors against the area they actually protect |
| Validation rule | Certificate path and revocation status are checked; revoked status always denies; cached status refreshed at least every 24 hours per the guidance | Test with a revoked or expired test credential where the site can issue one |

### Enrollment and lifecycle weaknesses

| Weakness | Mechanism | Test or record |
|---|---|---|
| Encoder left in encoder mode | Readers capable of acting as encoders retain that capability (CVE-2024-22388 context) | Configuration audit |
| Configuration cards retained | Cards carrying credential and administration keys remain in drawers | Physical inventory; require destruction records |
| Unreturned visitor badges | Visitor credentials stay active after the visit | Sample visitor records against active credential lists |
| Leaver lag | Access persists days after departure | Sample recent leavers against active lists |
| Shared and generic credentials | Cleaner, contractor or "test" cards with broad access circulate | Credential population review for unnamed holders |
| No reissuance after suspected cloning | Population stays valid after an incident | Incident record review |
| Photograph and identity binding absent | Any person can use any found badge | Combine with PIN or biometric at higher areas; test lost-badge scenario by policy review |
| Master and emergency credentials unmanaged | Fire or master credentials exist outside the system | Inventory and custody review |

### Contradictions in sources, resolved

| Contradiction | Resolution applied in this skill |
|---|---|
| "13.56 MHz means secure" versus Classic and UID-only deployments | Frequency is not security. The skill always asks which protocol, which keys and which data the reader actually uses |
| "OSDP means encrypted" versus Bishop Fox findings | OSDP makes Secure Channel available, not mandatory. The skill verifies enforcement, keys and install mode at the installed door |
| "Seos or DESFire cannot be cloned, therefore the site is safe" versus CISA downgrade guidance | The credential resists cloning; the system may still accept a legacy copy. Both statements are retained, scoped to credential versus system |
| "Certified or listed product means tested security" versus Trellix's Mercury observation | Listings attest conformance processes, not adversarial testing. The skill verifies versions against advisories directly |
| Vendor range claims versus field read distances | Report measured distances on site with named equipment; do not copy datasheet ranges into findings |

### Cross-source syntheses (combinations, not new primitives)

| Synthesis | Combined sources | Why the combination matters |
|---|---|---|
| Five-link door verdict | SP 800-116 factor model plus Wiegand and OSDP link research plus panel CVE record | Rating a door requires one verdict per link and a governing weakest link; single-link audits systematically overstate security |
| Migration completion test | HID downgrade guidance plus Bishop Fox configuration findings plus Classic attack literature | A migration is complete only when legacy acceptance is disabled, Secure Channel is enforced and old populations are revoked; each source supplies one leg of that test |
| Clone-use detection pack | Practitioner log-analysis guidance plus anti-passback mechanics | Where prevention lags (legacy estates), duplicate-presence, impossible-travel and first-seen-reader analytics over anti-passback data give detection that prevention cannot |

## Tooling
> [!TIP]
> Use test equipment with documented behaviour. Record model, firmware
> or software version and settings for every measurement.

| Tool or class | Real documented behaviour | Use in this skill | Limits |
|---|---|---|---|
| Proxmark3 (RDV4 class) | Open research platform for 125 kHz and 13.56 MHz: reads, analyses, emulates and writes common credential formats; implements Classic attacks including nested and hardnested, and iCLASS attacks including loclass in its ecosystem | Credential identification, key-recovery tests on test credentials, emulation tests | Capability exceeds Flipper-class tools on hardened HF targets; results still depend on card variant and configuration |
| Flipper Zero | Pocket multi-tool: reads and emulates many 125 kHz formats and performs basic NFC and MIFARE Classic operations with default keys | Rapid triage and demonstration on legacy credentials | Cannot match Proxmark3 depth on non-default Classic keys or protocol analysis; a Flipper failure is not proof of security |
| ACR122U with libnfc ecosystem | USB NFC reader long used with MFOC and MFCUK for Classic key recovery | Bench Classic work | Older toolchain; confirm versions and card compatibility |
| MFOC and MFCUK | Open implementations of card-only Classic key recovery | Test-credential key recovery | Classic only; times vary by card and key configuration |
| Chameleon-class emulators | Dedicated credential emulation devices in the research ecosystem | Emulation where Proxmark emulation is impractical | Format support varies; verify against the target technology |
| T5577 and writable-UID blanks | Rewritable LF blanks and HF blanks with changeable UID | Clone targets for authorized tests | A blank accepting a write proves nothing until a door accepts it; always test at the door |
| ESPKey and BLEKey-class loggers | Documented Wiegand logging and replay implants (BLEKey: Baseggio and Evenchick, Black Hat USA 2015) | Design-review exemplars and, where explicitly authorized, test-circuit demonstration | Never implant a device on a live reader outside the recorded rules of engagement |
| Mellon (Bishop Fox) | OSDP attack and analysis tool released with the Badge of Shame research | OSDP downgrade, install-mode and key analysis on test buses | Lab and test-bus use; live-bus use only within explicit scope |
| LibOSDP-based tooling | Open OSDP implementation documenting Secure Channel session construction and install mode | Bench verification of Secure Channel behaviour | Implementation behaviour is not specification proof for a vendor product |
| Vendor reader managers (for example HID Reader Manager) | Official applications and tools to inspect and lock reader configuration | Configuration extraction and lock verification | Access to these tools is itself a key-custody question |
| Terminal and shell | Scripting log analysis, inventory reconciliation and evidence handling | Duplicate-presence and impossible-travel analysis over exported logs | Exported logs must be integrity-checked; note gaps and clock skew |
| Multimeter and basic electrical test gear | Verify line states, supervision resistors and power behaviour with qualified personnel | Input supervision and lock-power verification | Electrical work follows site safety rules and qualified-person requirements |

Tooling rules:

- Maintain test equipment firmware; an outdated Proxmark build can
  misidentify newer card variants.
- Calibrate claims: state the distance, antenna and environment for
  every read-range statement.
- Keep test blanks and captured dumps in the engagement evidence set,
  labelled by test credential ID, and destroy them at close.
- Never use assessment tooling on credentials or readers outside the
  recorded scope, including "quick checks" in other buildings.

## Evidence & reporting
Use the Evidence -> Finding -> Path structure for every finding.

Evidence: preserve raw artefacts before interpreting them.

| Artefact | Capture method | Notes |
|---|---|---|
| Credential identification | Tool output naming technology, format, UID structure and data layout | Mask live credential values; test credentials may be shown in full if the owner agrees |
| Key-recovery record | Tool, attack name, duration and result for test credentials | State that production credentials were not attacked, if that is the case |
| Clone acceptance record | Door-by-door matrix: artefact presented, door, result, timestamp | The matrix is the core evidence of most engagements |
| Reader configuration | Exported or photographed configuration per sampled reader | Include accepted technologies and output format |
| Link evidence | Protocol identification, Secure Channel state, install-mode state, key provenance statement | Distinguish observed state from vendor assertion |
| Panel record | Model, firmware, services, accounts and advisory match | CVE claims must cite the exact version observed |
| Log extracts | Head-end logs covering all test events, with clock source | Note retention, skew and missing events explicitly |
| Photographs | Doors, readers, wiring and propped-door observations where permitted | Follow the rules of engagement on photography |

Finding: state the defect with severity inputs.

| Field | Content |
|---|---|
| Title | Names the mechanism, for example "Perimeter readers accept cloned 125 kHz credentials" |
| Affected scope | Doors, readers, panels and credential populations, counted |
| Preconditions | Proximity, brief reader access, network reachability, as applicable |
| Observed behaviour | What the test artefacts did, tied to evidence |
| Expected behaviour | What the specification or design required |
| Severity rationale | Door criticality (perimeter versus internal), population size, detectability and compensating controls |

Path: show the step sequence from attacker position to effect.

- Write the path as numbered steps an independent operator can
  replay with test credentials at the same doors.
- Mark executed steps versus reasoned steps explicitly.
- Include the point at which each recommended control breaks the path.
- For social or tailgating paths, describe the tested behaviour
  without naming uninvolved staff members.

Reporting rules:

- Rate doors individually where behaviour differs; estate averages
  hide the one weak perimeter door that matters.
- Separate credential clonability (a property) from clone acceptance
  (a door result). Report both.
- Quote CVE and advisory facts only for the exact product and
  version observed.
- State what was not tested: untested doors and technologies are
  gaps, not passes.

## Defence notes
Controls grouped by link. Recommend in combination and in migration
order: stop accepting the weak, then issue the strong, then remove
the weak population.

Credential layer:

| Control | Effect |
|---|---|
| Migrate 125 kHz and Classic populations to DESFire EV2 or EV3 with AES, or to iCLASS SE or Seos with site keying | Removes publicly broken and static credential classes |
| Diversify keys per credential from a protected master | One extracted card key does not compromise the population |
| Own your keys: generation, escrow and destruction under site control | Prevents vendor lock-in and silent third-party issuance capability |
| Authenticate the application, never the UID alone | Makes the cryptography the system actually uses real |
| Disable legacy acceptance at readers at cutover, and verify at the door | Closes downgrade paths (CISA ICSA-24-037-01 pattern) |
| Destroy configuration cards and lock reader configuration after commissioning | Closes encoder and reconfiguration paths (CVE-2024-22388 pattern) |
| Bind higher areas with a second factor (PIN or biometric) per the SP 800-116 area model | A found or cloned badge alone no longer suffices |

Link layer:

| Control | Effect |
|---|---|
| Replace Wiegand with OSDP and enforce Secure Channel at the controller | Removes cleartext capture, replay and silent substitution |
| Unique random SCBK per reader where supported; never the published default or sample keys | A captured key compromises one reader, not the estate |
| Provision keys on a bench or trusted wiring; close install mode and verify it is closed | Protects the one moment the key crosses the wire |
| Refuse downgrade: controller rejects readers that do not establish Secure Channel | Closes the capability-downgrade path |
| Alarm Secure Channel loss, reader offline and tamper events as security events | Converts silent faults into response |
| Protect reader wiring: conduit, mounting and tamper switches on the secure side where design allows | Raises the cost of tap and implant attacks |

Panel and door layer:

| Control | Effect |
|---|---|
| Isolate panels and head ends on a dedicated segment; no direct internet exposure; VPN for remote access | Removes the remote exploitation class shown by the eMerge advisories |
| Patch or replace controllers against their exact advisory list; remove end-of-life units | Closes known unauthenticated RCE and hard-coded credential paths |
| Named operator accounts, least privilege, and leaver removal on the head end | Makes administration attributable |
| Supervise door inputs and alarm held, forced and tamper conditions with tuned thresholds | Converts door abuse into events someone sees |
| Enable anti-passback at least in soft (alarming) mode, hard mode where operations allow | Deters and detects credential sharing and clone use |
| Log analytics: duplicate presence, impossible travel, first-seen-reader and out-of-hours rules | Detects clone use that prevention missed |
| Time synchronization across panels and head ends | Makes cross-door analytics and evidence reliable |

Process layer:

| Control | Cadence or trigger |
|---|---|
| Credential population audit by technology | Quarterly, and at every tenancy or vendor change |
| Leaver and visitor expiry reconciliation | Weekly sampling |
| Reader configuration sampling at doors | After every integrator visit, and annually |
| Fire-interface and egress verification with the responsible person | On the site's statutory test schedule |
| Incident playbook for suspected cloning: scope, revoke, reissue, review logs | Written before it is needed |

## Common mistakes
Operator and site mistakes that recur in assessments and incidents:

| Mistake | Why it fails | Correct behaviour |
|---|---|---|
| Calling a 13.56 MHz deployment secure by frequency | Classic is broken and UID-only reading ignores cryptography entirely | Name the protocol, keys and data actually used |
| Testing only whether a card can be read, not whether a clone is accepted | Clonability and acceptance are different results | Always complete the test at the door |
| Declaring a Flipper failure as proof of security | Flipper-class tools are shallower than Proxmark-class tools on HF targets | Test with the deeper tool before concluding |
| Leaving readers in migration mode for years | Downgrade writes to legacy formats keep working (CISA pattern) | Set a cutover date, disable legacy, verify at doors |
| Leaving OSDP install mode on | Any device on the wire can request the base key (Bishop Fox) | Close install mode at commissioning and audit it |
| Using the default SCBK-D or sample keys in production | The values are published; encryption has no secrecy | Unique random keys per reader |
| Treating the facility code as a secret | Codes are shared, printed and collide across sites by design | Treat the credential secret as the only secret |
| Keeping configuration cards in a drawer | They carry credential and administration keys (CVE-2024-22388) | Lock configuration, then destroy the cards |
| Assuming a certified panel is a secure panel | Listings attest conformance, not adversarial resistance | Match exact firmware to advisories |
| Exposing panel web interfaces to office LAN or internet | The eMerge RCE record shows the consequence class | Segment, firewall and patch |
| Disabling anti-passback after false alarms | The control silently stops detecting sharing and clones | Tune zones and thresholds; keep at least alarming mode |
| Ignoring held-open alarms until staff stop responding | Alarm fatigue converts a control into noise | Tune times per door and review response metrics |
| Testing only staffed hours | Night and weekend states differ (locked modes, guard response) | Sample across the site's operating states within the rules |
| Reporting estate averages | One weak perimeter door defines the real risk | Report per door, worst first |

## Deep dive: sampling an estate honestly

A badge assessment samples; it rarely tests every door. The finding
is only as strong as the sampling logic, and "we tested some doors"
is not a logic. Design the sample before arriving on site.

### Stratify before you sample

Group doors into strata that plausibly share configuration, then
sample inside every stratum. A weakness found in one stratum is
reported for that stratum, not averaged across the estate.

| Stratum dimension | Example values | Why it matters |
|---|---|---|
| Reader technology accepted | Prox only; Classic; DESFire; Seos with legacy fallback | Determines which clone artefacts are even relevant |
| Reader-to-controller link | Wiegand; OSDP plaintext; OSDP Secure Channel enforced | Link findings do not transfer across link types |
| Panel / head end | Panel model and firmware family | CVE and configuration findings are per-panel |
| Door criticality | Perimeter; controlled; limited; exclusion equivalent | Severity is set by the most critical door in the stratum |
| Installation era / integrator | Original build; extension; recent refit | Configuration drift follows projects, not buildings |
| Population served | Staff; contractors; visitors; cleaners | Lifecycle findings attach to populations |

### Sample size reasoning

- Test every perimeter door that can be tested safely; perimeter
  strata are small and decisive.
- Inside large homogeneous strata, test enough doors to catch
  configuration drift: if the first several doors in a stratum
  disagree with each other, the stratum was not homogeneous —
  split it and keep testing.
- Always include the doors the site believes are its strongest.
  A finding there recalibrates the whole report; a pass there is
  the control that makes other findings credible.
- Record doors not tested, by stratum, as explicit gaps. An
  untested stratum is an unknown, never a pass.

> [!NOTE]
> The most common sampling failure is convenience sampling: doors
> near the escort's office, tested repeatedly, while the loading
> dock reader that still accepts 125 kHz prox goes unvisited.

## Deep dive: bench measurement protocol

Clone and read-range claims are measurements. Make them repeatable:
another assessor with the same test credential and equipment class
should reach the same result.

### Controls for every bench test

| Control | Practice |
|---|---|
| Known-good control | A genuine test credential is presented first; the door or reader must accept it before any clone result means anything |
| Known-bad control | A blank or unrelated credential is presented; acceptance of anything invalidates the test setup |
| One variable at a time | Distance, orientation, carry (wallet, lanyard, phone case), and artefact type change one at a time |
| Repetition | Each condition is tried at least three times; intermittent reads are reported as intermittent, with counts |
| Environment note | Metal door frames, reader mounting, and nearby readers affect range; record them |
| Equipment record | Tool, antenna, firmware or software version, and settings for every measurement |

### Read-range measurement

1. Fix the reader; move the credential along a measured line toward
   the reader face, in the orientation a user would present it.
2. Record the distance at which reads become reliable (for example
   three consecutive successful reads), not the single luckiest read.
3. Repeat through common carries: wallet, badge holder with other
   cards, phone case. Stacked credentials detune each other; a
   result that only works with a bare card is a weaker finding and
   must say so.
4. Report range as a measured interval with equipment named, never
   as a datasheet figure.

### Artefact labelling

Every clone, blank, and emulation profile gets an identifier tied to
the test credential it derives from. The door matrix then reads as
artefact × door × result × timestamp, and closeout destruction can
be verified artefact by artefact. Unlabelled blanks in a kit bag
are how test credentials escape into the wild.

## Deep dive: log analytics for clone use

Where prevention lags — legacy estates mid-migration — detection
over head-end logs is the compensating control. Three analytic
shapes cover most clone-use signals. All three need synchronized
clocks across panels; check clock skew before trusting any result.

| Analytic | Logic | False-positive sources |
|---|---|---|
| Duplicate presence | Same credential accepted in two areas whose anti-passback state should be mutually exclusive, without an intervening exit | Shared credentials, tailgated exits, soft anti-passback sites |
| Impossible travel | Two accepted reads for one credential at doors whose minimum transit time exceeds the interval between reads | Clock skew, door-location data errors, credential sharing |
| First-seen reader | A credential appears at a reader it has never used in the baseline window, especially outside its population's pattern | Role changes, new starters, event days |

### A worked log check with exported CSV

Export accepted-read events with columns
`timestamp,credential_id,door_id,result` from the head end, under
the data-handling record. The script below flags impossible-travel
candidates using a minimum-transit table the assessor supplies for
door pairs. It is read-only and runs locally on the export.

```python
#!/usr/bin/env python3
"""Flag impossible-travel candidates in an exported access log.

Input CSV columns: timestamp (ISO 8601), credential_id, door_id, result
Only rows with result == "granted" are considered. Minimum transit
seconds between door pairs are supplied in TRANSIT below; pairs not
listed are ignored, so the table must cover the doors under review.
"""
import csv
import sys
from collections import defaultdict
from datetime import datetime

# Example minimum transit times in seconds, keyed by frozenset of doors.
TRANSIT = {
    frozenset({"LOBBY-A", "LAB-3"}): 240,
    frozenset({"LOBBY-A", "DOCK-1"}): 420,
    frozenset({"LAB-3", "DOCK-1"}): 600,
}

def main(path):
    events = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["result"].strip().lower() != "granted":
                continue
            ts = datetime.fromisoformat(row["timestamp"].strip())
            events[row["credential_id"].strip()].append(
                (ts, row["door_id"].strip()))
    flags = 0
    for cred, reads in sorted(events.items()):
        reads.sort()
        for (t1, d1), (t2, d2) in zip(reads, reads[1:]):
            if d1 == d2:
                continue
            minimum = TRANSIT.get(frozenset({d1, d2}))
            if minimum is None:
                continue
            gap = (t2 - t1).total_seconds()
            if gap < minimum:
                flags += 1
                print(f"{cred}: {d1} {t1.isoformat()} -> {d2} "
                      f"{t2.isoformat()} gap {gap:.0f}s < {minimum}s")
    print(f"{flags} candidate(s); verify clock skew and sharing "
          f"before calling any of them a clone.")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "access-log.csv")
```

Interpretation discipline:

- A flag is a candidate, not a conclusion. Credential sharing is
  usually more common than cloning, and the report must separate
  the two.
- Baseline first: run the analytic over a pre-engagement window to
  learn the site's normal flag rate before judging engagement-week
  events.
- The engagement's own test events are the positive control. If
  clone presentations during testing produced no flags and no
  alarms, that absence is itself a detection finding.

## Deep dive: migration cutover runbook

Migrations fail by lingering. The runbook below is the sequence
that ends with legacy acceptance actually off, verified at doors.

| Phase | Actions | Exit criterion |
|---|---|---|
| 1. Inventory | Credential populations by technology; reader accepted-technology audit; panel capability check | Every reader's accepted set is known, not assumed |
| 2. Key ceremony | Site keys generated, diversified, escrowed; encoder custody assigned | Site can issue without the integrator present |
| 3. Reader readiness | Readers configured for the new technology; legacy still on; Secure Channel enforced where OSDP | New test credential accepted at sampled doors in every stratum |
| 4. Population issue | New credentials issued; old credentials collected or revoked in step | Active-population report shows legacy count falling to a named remainder |
| 5. Cutover | Legacy acceptance disabled per reader group; configuration locked; configuration cards destroyed | Legacy clone artefact refused at sampled doors in every stratum |
| 6. Verification | Downgrade-write test, UID-only test, and clone matrix re-run; log analytics watched for legacy attempts | Matrix shows refusal; attempts alarm |
| 7. Closeout | Remainder legacy population revoked; exceptions listed with owners and expiry dates | No silent exceptions; every exception has a name and a date |

Rollback honesty: if cutover must roll back, legacy acceptance
returns with a recorded expiry and a named owner. An open-ended
rollback is how "migration mode" reaches its fifth year.

### Key ceremony and custody

Keys are the asset; treat their birth accordingly.

- Generate site keys in a controlled session with named witnesses;
  record who was present, what equipment was used, and where the
  escrow copy lives.
- Diversify per credential from the master; a single shared
  application key across the population turns one extracted card
  into a population compromise.
- Separate duties: the person who can encode credentials is not
  the only person who can audit issuance.
- Plan key compromise before it happens: re-keying means new keys,
  reissued credentials, and reader reconfiguration — costed in the
  design, not discovered during an incident.
- Destroy configuration cards after locking reader configuration,
  and keep the destruction record. The CVE-2024-22388 pattern is
  precisely a custody failure, not a cryptography failure.

## Deep dive: severity rubric for door findings

Rate the door, then the estate. Inputs, in order:

| Input | Question |
|---|---|
| Door criticality | What does this door protect: perimeter, controlled, limited, or exclusion equivalent? |
| Artefact cost | What did the successful artefact require: a pocket tool and seconds of proximity, or bench key recovery and a blank? |
| Population exposed | How many live credentials share the weakness? |
| Detectability | Would clone use alarm, flag in analytics, or pass silently? |
| Compensating controls | PIN, biometric, guard, anti-passback, camera coverage — present and actually enforced? |
| Link and panel state | Does the same door also fail at the link or panel layer, compounding the path? |

A perimeter door accepting a pocket-tool clone of a population-wide
credential, silently, is the top of the scale. An internal
controlled door with the same credential weakness but enforced PIN
and alarming anti-passback is a materially lower finding — and the
report should show the arithmetic, not just the label.

> **The principle:** Severity lives at a specific door with a
> specific artefact. Estate-wide adjectives hide the one door that
> matters and inflate the ninety that do not.

## Worked walkthrough

One door, five links. A composite bench-and-door exercise on tester-owned equipment and
test credentials, showing the full chain verdict for a single
perimeter door.

1. Credential. The test credential identifies as MIFARE Classic 1K.
   Default keys open two sectors; the nested attack recovers the
   rest on the bench. Verdict: credential link fails — keys are
   recoverable with published tooling.
2. Artefact. A full dump is written to a blank and labelled
   ART-01, tied to the test credential ID in the evidence set.
3. Door test. Known-good control accepted; known-bad control
   refused; ART-01 accepted three of three presentations, including
   through a wallet. Verdict: acceptance proven, not merely
   clonability.
4. Link. The reader is Wiegand; design review confirms cleartext
   credential numbers on DATA0/DATA1 with no supervision. Verdict:
   link fails by design; tap and replay need only brief
   reader access.
5. Panel and door behaviour. Panel firmware matches no current
   advisory; held-open alarms at 30 seconds; anti-passback is soft
   and its alarms are unreviewed. Verdict: panel passes on
   advisories, detection fails on alarm handling.
6. Log check. The ART-01 presentations appear as ordinary granted
   reads for the test credential. No duplicate-presence flag fires
   because the genuine credential was on the bench, not in use —
   recorded honestly as a limit of the detection test, with a
   follow-up test scheduled where both artefacts are used at
   distant doors inside the transit window.
7. Finding. One finding, five link verdicts, governing weakness:
   credential. Recommendation order follows the migration runbook:
   issue DESFire EV3 with site keys, enforce OSDP Secure Channel
   when the reader is replaced, disable Classic acceptance at
   cutover, and review anti-passback alarms weekly until then.

Bench commands behind steps 1-4, on the tester-owned credential
only. Identification first, then the Wiegand value the panel
actually sees, decoded and re-encoded to prove the format split:

```bash
# Identify the credential technology on the bench (read-only):
proxmark3 /dev/ttyACM0 -c "hf search"
proxmark3 /dev/ttyACM0 -c "lf search"
```

```python
# wiegand26.py - H10301 26-bit: even parity, 8-bit facility,
# 16-bit card number, odd parity. Tester-owned values only.
def encode(facility: int, card: int) -> int:
    body = (facility << 16) | card          # 24 data bits
    even = bin(body >> 12).count("1") % 2   # parity over top 12
    odd = 1 - (bin(body & 0xFFF).count("1") % 2)  # over low 12
    return (even << 25) | (body << 1) | odd

def decode(frame: int) -> tuple[int, int]:
    assert bin(frame >> 13).count("1") % 2 == 0, "even parity"
    assert bin(frame & 0x1FFF).count("1") % 2 == 1, "odd parity"
    body = (frame >> 1) & 0xFFFFFF
    return body >> 16, body & 0xFFFF

frame = encode(facility=42, card=1337)      # the lab test card
print(f"frame=0x{frame:07X} ({frame:026b})")
assert decode(frame) == (42, 1337)
print("round-trip ok: facility=42 card=1337")
```

Expected output: the Proxmark3 identification names the
credential family before any attack is attempted, and the Python
check prints the 26-bit frame with `round-trip ok`. If parity
assertions fail on a captured frame, the format is not H10301 —
record the real format instead of forcing the split.

## Self-check
Complete this checklist before delivering any assessment under this
skill. Every item must be answered from evidence, not intention.

- [ ] Authorization gate completed: target, scope and permission recorded before any active step, with rules of engagement for on-site work.
- [ ] Only test credentials were cloned, emulated or replayed, within the recorded scope.
- [ ] Every sampled door was assessed across all five links: credential, air interface, reader link, controller and door behaviour.
- [ ] Credential technologies were identified by tool output, not by card printing or vendor assertion.
- [ ] Clone and emulation results are reported as a door-by-door acceptance matrix.
- [ ] Reader accepted-technology and migration modes were verified at the door, including legacy downgrade acceptance.
- [ ] Wiegand exposure was assessed, and OSDP Secure Channel enforcement, key provenance and install-mode state were verified where OSDP exists.
- [ ] Panel models and firmware were matched to exact advisories and CVEs; no CVE was claimed for an unobserved version.
- [ ] Anti-passback mode, door input alarming and egress behaviour were tested or explicitly listed as untested.
- [ ] Life-safety interfaces were never impaired, and every changed setting was restored or handed over as a recorded finding.
- [ ] Captured credential data was handled and destroyed per the data-handling record.
- [ ] Findings follow Evidence -> Finding -> Path, with per-door scope and counts.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] Untested doors, technologies and operating states are listed as gaps, not passes.

## Sources & references
Standards and official guidance:

- NIST SP 800-116 Rev. 1 (2018): A Recommendation for the Use of PIV Credentials in Physical Access Control Systems; security areas, authentication mechanisms (VIS, CHUID, PKI-CAK, PKI-AUTH, BIO, BIO-A) and validation rules.
- FIPS 201-3 (2022): Personal Identity Verification standard; removes CHUID as an authentication mechanism and makes the asymmetric Card Authentication key mandatory.
- NIST SP 800-73 and SP 800-78: PIV card data model and algorithms (referenced for credential structure).
- SIA AC-01-1996: Wiegand interface specification (frame and timing; credential format splits are manufacturer-defined, for example H10301).
- SIA OSDP v2 (v2.2.2, 2024) and IEC 60839-11-5:2020: Open Supervised Device Protocol, including the Secure Channel profile, SCBK and SCBK-D, and install mode.
- CISA ICS advisory ICSA-24-037-01 (2024): HID iCLASS SE reader and encoder vulnerability CVE-2024-22388 and downgrade context.
- CISA ICS advisory ICSA-24-065-01 (2024): Nice Linear eMerge E3 vulnerability bundle, including CVE-2019-7256 and hard-coded credential entries.
- CISA ICS advisory ICSA-25-114-04 (2025): Nice Linear eMerge E3 CVE-2024-9441, unauthenticated OS command injection.
- NVD records for CVE-2019-7256 (CVSS 9.8) and the CISA Known Exploited Vulnerabilities listing for the same CVE.

Academic and conference research:

- Garcia, de Koning Gans, Verdult et al., "Dismantling MIFARE Classic" (2008): cryptanalysis of Crypto1 enabling practical key recovery.
- Garcia, de Koning Gans and Verdult, "Wirelessly Lockpicking a Smart Card Reader": reverse engineering of HID iCLASS cipher and key diversification, with attacks on Standard and Elite keying.
- Nohl et al. and related Radboud work on Crypto1 reverse engineering (2008 era) as the foundation of the Classic attack family implemented by MFOC, MFCUK and Proxmark nested, darkside and hardnested attacks.
- Petro and Vargas (Bishop Fox), "Badge of Shame: Breaking into Secure Facilities with OSDP", Black Hat USA 2023 and DEF CON 31, with the Mellon tool: optional encryption, capability downgrade, persistent install mode, weak keys and provisioning key capture.
- Baseggio and Evenchick, BLEKey, Black Hat USA 2015: Wiegand data-wire implant logging and relaying credential numbers over Bluetooth.
- Zac Franken, Black Hat DC 2008: early public Wiegand tapping work.
- Trellix research and resulting advisories on unauthenticated remote code execution in mainstream access controllers, including Mercury-class panels.

Vendor and practitioner documentation:

- NXP product documentation for MIFARE Classic EV1 (not recommended for new designs), DESFire EV1, EV2 and EV3 (AES-128 mutual authentication, diversified keys, EV2 transaction features, EV3 transaction timer).
- HID Global PACS security guidance: Secure Identity Object model for iCLASS SE and Seos, Elite keying, reader configuration locking and legacy downgrade warnings.
- Proxmark3 (RFID Research Group / Iceman ecosystem) documentation: LF and HF identification, Classic nested and hardnested attacks, iCLASS loclass, emulation and blank writing.
- Flipper Zero documentation: 125 kHz read, write and emulate, and NFC / MIFARE Classic basic operations and their stated limits.
- LibOSDP documentation: Secure Channel session construction (SCBK, S-ENC, S-MAC1, S-MAC2) and install-mode behaviour.
- Mercury Security controller documentation (for example the LP1502 class): local decision-making, reader port options and offline operation, used to model the controller link in the chain.

Source classes swept for this skill: official standards and
government advisories (NIST, FIPS, SIA, IEC, CISA, NVD), peer-reviewed
and conference research (Radboud and related Crypto1 and iCLASS work,
Black Hat and DEF CON primary talks), vendor documentation (NXP, HID,
Mercury), and open tool documentation (Proxmark3, Flipper Zero,
LibOSDP, MFOC and MFCUK). Public repositories were used as learning
indexes for tool behaviour and protocol detail, never as copied text
and never as dependencies. Where vendor marketing conflicted with
advisories or primary research, advisories and research governed;
where datasheet values conflicted with field measurement practice,
this skill requires on-site measurement.

### Verified primary links

> [!TIP]
> Start from the standard or advisory, not from a summary of it.
> The links below are the primary records behind the claims above.

- NIST SP 800-116 Rev. 1, *Guidelines for the Use of PIV Credentials
  in Facility Access* — area model and authentication mechanisms.
  https://doi.org/10.6028/NIST.SP.800-116r1
- CISA ICSA-24-037-01, *HID Global Encoders* — CVE-2024-22388,
  encoder/configuration-card key exposure and downgrade context.
  https://www.cisa.gov/news-events/ics-advisories/icsa-24-037-01
- NVD record for CVE-2024-22388 — affected HID products and weakness
  classification. https://nvd.nist.gov/vuln/detail/cve-2024-22388
- Bishop Fox, *Badge of Shame: Breaking into Secure Facilities with
  OSDP* (Black Hat USA 2023) — the five OSDP deployment weaknesses.
  https://bishopfox.com/events/black-hat-usa-2023-event
- Security Industry Association — publisher of the Wiegand
  (AC-01) and OSDP standards and the OSDP Verified programme.
  https://www.securityindustry.org
- HID Global — iCLASS SE / Seos credential and reader guidance,
  including legacy-downgrade warnings. https://www.hidglobal.com
- NXP Semiconductors — MIFARE Classic, DESFire EV1/EV2/EV3 product
  documentation. https://www.nxp.com
- Proxmark3 (RFID Research Group) — LF/HF identification, Classic
  and iCLASS attack implementations. https://github.com/RfidResearchGroup/proxmark3
- Flipper Zero documentation — 125 kHz and NFC/MIFARE capabilities
  and their stated limits. https://docs.flipper.net
- LibOSDP — open OSDP implementation documenting Secure Channel
  session construction and install mode. https://github.com/goToMain/libosdp

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
