---
name: digital-forensics
description: Preserve, image, and analyse digital evidence to an evidential standard — disk, filesystem, Windows and Linux artefacts, logs, PCAP, and timelines — for authorised investigations and incident response.
---

# Digital Forensics

Preserve evidence first, analyse copies second, and build a corroborated, time-ordered account of what happened that another examiner can reproduce.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Digital forensics is the disciplined identification, collection, acquisition,
preservation, examination, analysis, and reporting of digital evidence. The
process model used throughout this skill is the four-phase model in NIST
SP 800-86, *Guide to Integrating Forensic Techniques into Incident Response*
(2006): collection, examination, analysis, reporting. ISO/IEC 27037:2012
covers the front of that chain — identification, collection, acquisition,
and preservation — and names the qualities evidence handling must retain:
auditability, repeatability, reproducibility, and justifiability. NIST
SP 800-61 (Rev. 2, 2012; Rev. 3, 2025, aligned to the NIST Cybersecurity
Framework 2.0) places that forensic work inside the wider incident-response
lifecycle. RFC 3227 (BCP 55, 2002) supplies the order of volatility.

Three ideas govern everything below:

| Principle | Meaning in practice |
|---|---|
| Work on copies | The original medium is never the analysis target; analysis runs on a verified forensic image or a working copy of it. |
| Prove integrity | A cryptographic hash taken at acquisition and re-verified later is how you show the copy is the source, unchanged. |
| Corroborate | No single artefact proves a contested point; two independent sources that agree are the minimum for a strong finding. |

What forensics is not:

- It is not live threat hunting, although the two share artefacts. Hunting
  optimises for speed; forensics optimises for defensibility. When both are
  needed, preserve first, then hunt on the preserved material.
- It is not data recovery alone. Recovering a deleted file is a technique;
  showing when it was created, by which process, and how you know is the
  forensic product.
- It is not a guarantee of attribution. Artefacts show what a system
  recorded. Tying recorded activity to a named person is a separate,
  harder inference and must be labelled as such.

Evidence classes this skill covers:

| Class | Typical sources | Volatility |
|---|---|---|
| Volatile system state | RAM, process table, ARP cache, routing table, logged-on sessions | Seconds to minutes; lost on power-off |
| Temporary storage | Pagefile/swap, hibernation file, temp directories, crash dumps | Minutes to days; overwritten in normal use |
| Disk and filesystem | Physical/logical images, $MFT, journals, unallocated space | Persistent until overwritten |
| Operating-system artefacts | Registry hives, event logs, Prefetch, shell history, journald | Days to months; subject to rotation and purging |
| Network evidence | PCAP/PCAPNG, NetFlow, proxy/DNS/firewall logs | Capture-dependent; often held by a third party |
| Application data | Browser databases, mail stores, chat databases, cloud exports | Varies; often the richest source of user intent |
| Remote and archival | SIEM exports, backups, snapshots, SaaS audit logs | Retention-policy dependent |

A note on currency. SP 800-86 dates from 2006: its process is durable, its
technology detail is not. It predates ubiquitous full-disk encryption,
SSDs with TRIM, cloud workloads, and modern EDR telemetry. This skill
follows its process and ISO/IEC 27037 handling principles, and takes
artefact-level detail from current practitioner sources (SANS DFIR,
tool documentation) rather than from the 2006 text.

## When to use

Use this skill when any of the following is true:

- An incident is suspected or confirmed and the record of it may be relied
  on later — by management, an insurer, a regulator, counsel, or a court.
- A system must be imaged before it is rebuilt, returned to service, or
  handed back to its user.
- A timeline of activity on a host must be reconstructed: what ran, who
  logged on, what was accessed, what left the network.
- Deleted, hidden, or timestomped material is suspected and filesystem
  journals or unallocated space must be examined.
- Network capture exists and must be turned into sessions, transferred
  objects, and indicators rather than left as raw packets.
- Logs from several hosts must be correlated into one account with a
  stated time base.
- A prior examination must be reviewed, repeated, or challenged.

Do not use this skill as the primary method when:

- The task is purely preventive hardening with no evidence to examine.
- The system is a live production service and no preservation decision has
  been made — escalate the preserve-versus-restore decision first; imaging
  a running service without that decision can cause the outage you were
  trying to avoid.
- The material is on media you are not authorised to examine (see the next
  section). Stop and resolve authorisation; do not "take a quick look".

Trigger questions that scope the work:

| Question | Why it changes the method |
|---|---|
| Is the machine on, off, or unknown? | On: volatile capture may come first. Off: leave it off until a live-versus-dead decision is made. |
| Is full-disk encryption present or suspected? | If yes, a dead-box image may be ciphertext; live acquisition or key recovery becomes the priority. |
| Is litigation or discipline realistically possible? | If yes, full chain of custody, hardware write-blocking, and dual hashing are mandatory, not optional. |
| What is the question to be answered? | "Was data taken?" and "who logged on?" need different artefacts, different windows, different tools. |
| What is the time window? | Bounds collection, timeline filtering, and log-retrieval requests to third parties. |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active step — no imaging, no live capture, no log export, no mounting
> of another person's data — happens before the authorisation gate below is
> completed and recorded.

The gate, recorded in the case notes before work starts:

| Field | Record exactly |
|---|---|
| Authorising person/body | Name, role, and the basis of their authority over the systems and data (owner, employer, court order, engagement letter). |
| Target | Hostnames, asset tags, serial numbers, accounts, mailboxes, network segments, and date ranges in scope. |
| Permitted actions | Imaging, live capture, log retrieval, decryption attempts, off-site transfer — list what is allowed, not just what is planned. |
| Exclusions | Systems, users, data classes, and jurisdictions explicitly out of scope, including personal data on shared devices. |
| Permission evidence | Ticket, signed form, email, or order reference; where it is filed; date and time received. |
| Legal/privacy constraints | Legal hold, data-protection limits, privilege, works-council or notification duties, cross-border transfer limits. |
| Stop conditions | What finding or event halts work and escalates (e.g. material suggesting a different crime, or data outside scope). |

Rules that follow from the gate:

- Work only on media, accounts, and captures the owner or authorising body
  is authorised to have examined, and only within the recorded scope.
  Material encountered outside scope is preserved untouched, noted, and
  escalated — not explored.
- Evidence is handled under chain-of-custody discipline from the first
  touch: every acquisition, transfer, and access is logged with who, when
  (with time zone), what, and why.
- Personal data is minimised: collect what the scope requires, record why,
  and do not copy unrelated private material into working notes or reports.
- If authorisation is verbal in an emergency, record who gave it, when,
  and the exact words used, and obtain written confirmation as soon as
  practicable. If confirmation is refused, stop and escalate.
- Credentials found in evidence are evidence, not access tokens. Do not
  use a recovered password, key, or session cookie to enter any system
  unless that use is itself explicitly authorised and recorded.
- When scope and preservation conflict — for example, containing an active
  intrusion would destroy volatile evidence — record the decision, who
  made it, and the reasoning. Either choice can be defensible; an
  unrecorded choice is not.

## Workflow

```mermaid
flowchart LR
    A["1 · Authorise and open the case"] --> B["2 · Identify and triage"] --> C["3 · Preserve and acquire"] --> D["4 · Examine"] --> E["5 · Analyse"] --> F["6 · Report"] --> G["7 · Retain, hand over, close"]
```

> **The principle:** The workflow follows SP 800-86 (collection, examination, analysis, reporting) with an authorisation and a preservation phase made explicit, because in practice those are where cases are lost.

### Phase 0 — Authorise and open the case

1. Complete the authorisation gate above.
2. Assign a case identifier and open the case record: question to be
   answered, scope, time window, examiner, start time and time base.
3. Decide the evidence-handling level (full evidential, internal
   investigation, or triage) and record why. The level drives write-
   blocking, hashing, and custody rigour in later phases.
4. Prepare validated tooling and clean destination media. Record tool
   names and versions now, not from memory later.

### Phase 1 — Identify and triage

1. Inventory candidate evidence sources: hosts, removable media, accounts,
   network captures, remote logs, backups, cloud consoles.
2. Rank them by value, volatility, and effort (the SP 800-86 collection
   decision) and by the RFC 3227 order of volatility.
3. Record the live/dead state of each system and the encryption state if
   known. Photograph screens and physical setup where that is in scope
   and permitted.
4. Note the system clock against a trusted time source and record the
   offset and the configured time zone. Every later timeline depends on
   this note.

### Phase 2 — Preserve and acquire

1. Capture volatile state first where authorised and proportionate:
   memory, network connections, process list, logged-on users.
2. Image storage through a write-blocker (hardware preferred for
   evidential work), or acquire a logical/triage collection where a full
   image is disproportionate — and record why.
3. Hash at acquisition (SHA-256; add MD5 or SHA-1 only for compatibility
   with legacy hash sets and older tooling). Verify the image hash
   against the acquisition hash before analysis.
4. Label, seal, and log every item into custody. Store originals in
   controlled storage; create working copies for examination.
5. Request remote evidence early — SIEM, proxy, DNS, cloud audit logs —
   because retention windows expire while disk analysis is still running.

### Phase 3 — Examine

1. Verify working-copy hashes before each examination session.
2. Mount images read-only, with journal replay suppressed (see Tooling).
   Never let the examination host write to an evidence filesystem.
3. Extract artefacts systematically: filesystem metadata, registry hives,
   event logs, execution artefacts, browser and application data, logs.
4. Recover deleted material from unallocated space, journals, volume
   shadow copies, and recycle bins where present and in scope.
5. Parse network captures into conversations, sessions, and objects.
6. Keep examination notes contemporaneous: tool, version, command or
   settings, input hash, output location, for every extraction.

### Phase 4 — Analyse

1. Normalise all timestamps to a single stated base (UTC by default),
   correcting for recorded clock offset; keep the original value visible.
2. Build the timeline around pivot points (see Techniques), not by
   reading a super-timeline from the top.
3. Correlate across sources: host artefacts against logs, logs against
   network capture, memory findings against disk findings.
4. Test alternative explanations for each key event before settling on
   one, and record the alternatives considered and why they were rejected.
5. Grade each finding by corroboration: single-source, corroborated, or
   contradicted. Contradictions are reported, not smoothed over.

### Phase 5 — Report

1. Write the report in the Evidence → Finding → Path structure (see
   Evidence & reporting).
2. Separate observed fact, inference, and opinion into visibly different
   statements.
3. State limitations: what was not available, not examined, or not
   resolvable, and what that means for the conclusions.
4. Include the method in enough detail for another examiner to repeat it:
   tools, versions, hashes, and the artefact paths relied on.

### Phase 6 — Retain, hand over, close

1. Re-verify hashes of originals and images at handover.
2. Transfer custody with signatures (or the electronic equivalent) and
   update the custody log; there must be no gaps.
3. Retain or dispose of evidence exactly as the authorisation, legal hold,
   and retention policy require. Record destruction when it happens.
4. File lessons learned: what evidence was missing, what logging would
   have answered the question faster, what to change before the next case.

Decision points inside the workflow:

| Decision | Default | When to depart |
|---|---|---|
| Live capture before shutdown | Yes, if authorised and the system is on | If capture would tip off an insider under lawful surveillance, or the tool risk outweighs the evidence value — record the call. |
| Full physical image vs triage collection | Full image for evidential work | Triage when time, storage, or proportionality rules it out; record what was not collected. |
| Pull the network cable vs isolate at switch | Isolate without powering off | Cable pull is acceptable when switch isolation is unavailable; either preserves RAM, shutdown does not. |
| Image SSD immediately vs leave powered | Image promptly | SSD TRIM and garbage collection erase deleted data on powered media; delay destroys evidence. |

## Techniques

### Order of volatility (RFC 3227, section 2.1)

Collect from most to least volatile. RFC 3227's own order, with the modern
reading of each tier:

| Rank | Source | Practical collection note |
|---|---|---|
| 1 | CPU registers, cache | Rarely collectable outside specialised work; crash dumps and hibernation capture part of this state indirectly. |
| 2 | Routing table, ARP cache, process table, kernel statistics, RAM | Capture with live-response tooling and a memory image before anything that reboots or powers off. |
| 3 | Temporary filesystems | /tmp, %TEMP%, pagefile/swap, hibernation file; collected with the disk image, but note they churn while the system runs. |
| 4 | Disk | Forensic image through a write-blocker once volatile capture is done or consciously waived. |
| 5 | Remote logging and monitoring data | Request early despite the low rank: third-party retention, not volatility on the host, is the real deadline. |
| 6 | Physical configuration, network topology | Photographs, asset records, switch/VLAN documentation; needed to interpret network evidence. |
| 7 | Archival media | Backups and snapshots; stale by definition, but often the only pre-incident baseline. |

RFC 3227 also warns, in substance: do not shut the system down before
collection is complete, do not trust programs on a suspect system (bring
known-good tooling), and do not run tools that update access times across
the evidence. All three still hold.

### Imaging and image formats

| Format | Properties | Use when |
|---|---|---|
| Raw (dd/.001) | Bit-for-bit stream, no embedded metadata, no compression, size equals source | Maximum compatibility; every tool reads it; you supply metadata and hashes externally. |
| E01 (Expert Witness / EWF) | Embedded case metadata, compression, per-chunk checksums, stored acquisition hash; open implementation is libewf (ewfacquire, ewfverify, ewfmount) | Default for evidential disk work where the receiving side can read EWF. |
| AFF4 | Container designed for sparse and discontiguous acquisition, supports streaming and cloud-scale images | Very large, partial, or live acquisitions; memory-plus-disk in one container (WinPmem can emit AFF4). |
| Virtual disk (VHD/VHDX, VMDK) | Mountable by hypervisors, limited forensic metadata | Analysis convenience or VM evidence; keep the forensic original in a forensic format. |

Imaging rules:

- Image the physical device, not just the mounted volume, when deleted
  data, partition gaps, or host-protected areas may matter. A logical
  image cannot contain unallocated space.
- Record read errors with their offsets. A completed image with logged
  bad sectors is defensible; a silently partial image is not.
- On SSDs, assume TRIM has already discarded some deleted blocks and that
  powered idle time lets garbage collection discard more. Note the media
  type in the report; absence of deleted data on an SSD proves little.
- Encrypted volumes: image both the ciphertext (physical) and, where
  authorised and possible, the decrypted logical view, and record how the
  key was obtained. Do not record the key itself in the case notes unless
  the handling procedure for key material says to.
- RAID and virtualised storage: image member disks and record controller
  or hypervisor configuration so the array can be reassembled; also take
  the assembled logical view where the tooling supports it.

### NTFS filesystem analysis

Core structures:

| Artefact | Location / form | What it gives you |
|---|---|---|
| $MFT | Root of the NTFS volume | One record (typically 1024 bytes) per file/directory: timestamps, sizes, resident data, allocation flags. Deleted files often persist as inactive records. |
| $STANDARD_INFORMATION ($SI) | Attribute inside each MFT record | The MACB timestamps most tools display; user-mode APIs can alter them (timestomping targets $SI). |
| $FILE_NAME ($FN) | Attribute inside each MFT record | A second MACB set, plus name and parent reference; updated by rename-class operations, not by ordinary time-setting APIs. |
| $UsnJrnl ($J) | $Extend\$UsnJrnl | High-level change log: create, rename, delete, data overwrite, with timestamps; typically days to weeks of history on a busy system. |
| $LogFile | NTFS metadata file | Low-level transaction journal; detailed but short-lived (hours on a busy system); useful for recent operations. |
| $I30 directory indexes | Directory records, including slack | Current and remnant directory entries; index slack can hold names of deleted files after their MFT records are reused. |
| $Bitmap | NTFS metadata file | Allocation map of clusters; distinguishes allocated from unallocated space for carving. |
| Alternate data streams | Named $DATA attributes, e.g. file.txt:stream | Hidden content attached to a file; Zone.Identifier is the familiar benign example (records download origin). |
| Volume Shadow Copies (VSS) | System Volume Information | Point-in-time snapshots of files, hives, and logs; often the only source of pre-incident versions. |
| $Recycle.Bin $I / $R files | Per-user SID folders under $Recycle.Bin | $I holds original path and deletion time (and size); $R holds the deleted content. Pair them by the shared suffix. |

MACB semantics (NTFS stores these in UTC):

| Letter | Meaning | Set/updated when |
|---|---|---|
| M | Content modified | Data in the file was written. |
| A | Accessed | File was read/opened; unreliable on modern Windows, where last-access updates are disabled or deferred by default (NtfsDisableLastAccessUpdate). |
| C | MFT record changed | Metadata changed (rename, attribute change, timestamp change); this is not creation. |
| B | Born (created) | The file record was created on this volume. |

Timestamp interpretation rules, corroborated across SANS DFIR material and
GIAC filesystem research:

- Compare $SI against $FN for any file that matters. Classic timestomping
  rewrites $SI only, so $SI creation earlier than $FN creation, or $SI
  values with suspiciously round precision (zeroed sub-second fields where
  neighbouring files show normal NTFS 100 ns granularity jitter), indicates
  manipulation.
- A copy creates a new file: $FN times all reset to the copy time, while
  the $SI modified time is inherited from the source. Modified earlier
  than created therefore suggests the file arrived by copying — a routine
  event, and also the shape of a file staged in from elsewhere. Context
  decides which.
- A same-volume move changes no timestamps in either attribute set. Do not
  expect the timeline to show it; look to $UsnJrnl and LNK files instead.
- Archive extraction preserves modified times from inside the archive.
  Old modified times on a newly created file are consistent with
  extraction, not only with timestomping.
- FAT32/exFAT differ materially: local time rather than UTC, coarser
  granularity (2 seconds for FAT modified time), no journal. State the
  filesystem before arguing from its timestamps.

Deleted-file recovery:

| Source | Method | Limit |
|---|---|---|
| Inactive MFT record | Parse record, follow runlist to clusters if still unallocated | Content gone once clusters are reallocated or trimmed. |
| $UsnJrnl / $LogFile | Establish that a file existed, its name, path, and change times | Journals prove existence and change, not content. |
| File carving in unallocated space | Signature-based carving (header/footer, e.g. with PhotoRec or scalpel-style tools) | Fragmented files carve incompletely; carved files have no name, path, or timestamps. |
| VSS snapshots | Parse the file from an earlier snapshot | Snapshots are space-limited and are a common attacker deletion target. |
| Application artefacts | Thumbnails, caches, recent-file lists, jump lists referencing the deleted file | Corroboration of existence and use, not the file itself. |

### Windows execution evidence

No single source below proves execution on its own. Several prove
presence, caching, or compatibility shimming instead. The table states
what each actually supports — this distinction is the most commonly
misreported point in Windows forensics, and practitioner sources disagree
in their shorthand: course material sometimes calls ShimCache and Amcache
"execution artefacts" without qualification, while SANS FOR500/FOR508
material and the underlying research are explicit that both are weaker
than that. This skill follows the stricter reading.

| Artefact | Location | Supports | Does not by itself prove |
|---|---|---|---|
| Prefetch | C:\Windows\Prefetch\*.pf | Execution: run count, last 8 run times on Windows 8+, files/directories referenced in the first seconds of execution | Who ran it; anything on systems where Prefetch is disabled (common on Windows Server) or the 1024-file cap has rolled over. |
| Amcache.hve | C:\Windows\AppCompat\Programs\Amcache.hve | Presence: full path, size, SHA-1 of the binary, first-seen/inventory time | Execution — entries also arise from installation and inventory scans. |
| ShimCache (AppCompatCache) | SYSTEM hive, ControlSet00x\Control\Session Manager\AppCompatCache | Presence: the system cached the path and the binary's last-modified time | Execution on Windows 10+; also, entries are flushed on shutdown/reboot, so a live system's newest entries may exist only in memory. |
| BAM / DAM | SYSTEM hive, Services\bam (and dam)\State\UserSettings\<SID> | Execution per user: full path and last execution time, Windows 10 1709+ | Anything older than its short retention (roughly a week); Desktop Activity Moderator (DAM) covers a narrower set. |
| UserAssist | NTUSER.DAT, Explorer\UserAssist\{GUID}\Count | GUI launches via Explorer: ROT13-encoded names, run count, last run, focus time | Console, service, scheduled-task, or remote execution. |
| SRUM | C:\Windows\System32\sru\SRUDB.dat (ESE database) | Per-application, per-user resource use in hourly aggregates over roughly 30–60 days, including network bytes sent/received | A specific run at a specific second; aggregates support volume arguments (e.g. exfiltration) better than event arguments. |
| Jump Lists | %AppData%\Roaming\Microsoft\Windows\Recent\AutomaticDestinations (and CustomDestinations) | An application opened a specific object; first/last access times for that object | That the application itself started at that time. |
| LNK files | %AppData%\Roaming\Microsoft\Windows\Recent and wherever shortcuts live | Target path, target timestamps, volume serial, machine name, and (where present) the target's tracker data | Execution of the target; an LNK records a link/open event. |
| ShellBags | NTUSER.DAT and UsrClass.dat (Explorer shell keys) | A folder was browsed in Explorer, including folders on removable or since-deleted volumes | File-level activity inside the folder. |
| ActivitiesCache.db | %AppData%\Local\ConnectedDevicesPlatform\<user>\ActivitiesCache.db | Windows Timeline activity: applications used, files/URLs, start/end times (Windows 10) | Anything on systems where Activity History was disabled or cleared. |
| PCA (Program Compatibility Assistant) records | Windows 11: files under C:\Windows\appcompat\pca | Recent program launch dictionary entries on Windows 11 | Breadth — this is a recent, still-evolving artefact; corroborate it and check current research before relying on it alone. |
| Sysmon Event ID 1 / Security 4688 | Sysmon and Security event logs | Process creation with command line, parent, hashes (Sysmon), subject to audit policy | Anything before the logging was enabled, or after log clearing. |

Synthesis — the execution stack: for a contested "did X run, and when",
combine Prefetch (run count and times) + BAM (per-user last run) +
Amcache (the exact binary, by SHA-1) + a process-creation log line
(Sysmon 1 / 4688) where logging existed. Each source covers another's
blind spot: Prefetch rolls over, BAM is short-lived, Amcache shows
presence, logs may not have been enabled. A finding stated from all four
is hard to displace; a finding stated from ShimCache alone should be
written as "the binary was present", because that is what the artefact
supports.

### Windows registry artefacts

Hives: SYSTEM, SOFTWARE, SAM, SECURITY under
C:\Windows\System32\config; per-user NTUSER.DAT and UsrClass.dat in each
profile. Always parse the hive together with its transaction logs (.LOG1,
.LOG2) or use a tool that replays them — a hive copied without its logs
can be missing the most recent writes, which are usually the ones that
matter. Deleted keys and values are recoverable from hive slack/unallocated
cells with tools such as Registry Explorer.

| Key / value | Hive and path (abbreviated) | Investigative use |
|---|---|---|
| Run / RunOnce | SOFTWARE\Microsoft\Windows\CurrentVersion\Run (and per-user in NTUSER.DAT) | Classic logon persistence. |
| Services | SYSTEM\ControlSet00x\Services\<name> (ImagePath, Start, Type) | Service persistence and drivers; pair with System log 7045. |
| AppCompatCache | SYSTEM\...\Session Manager\AppCompatCache | See execution table above. |
| BAM | SYSTEM\Services\bam\State\UserSettings | See execution table above. |
| UserAssist | NTUSER.DAT\...\Explorer\UserAssist | See execution table above. |
| TypedURLs, TypedPaths | NTUSER.DAT\...\Internet Explorer\TypedURLs; Explorer\TypedPaths | URLs and paths typed into Explorer/IE-era controls; timestamps from key last-write and value ordering. |
| RecentDocs, OpenSavePidlMRU, LastVisitedPidlMRU | NTUSER.DAT\...\Explorer | Files opened, and which application opened them (LastVisited pairs file with executable). |
| MUICache | NTUSER.DAT / UsrClass.dat (Shell\MUICache) | Display names of executables run via the shell; presence-level evidence. |
| USBSTOR | SYSTEM\ControlSet00x\Enum\USBSTOR | USB storage devices: vendor/product, serial number, first/last connection via related keys and setupapi logs. |
| MountedDevices, MountPoints2 | SYSTEM\MountedDevices; NTUSER.DAT\...\Explorer\MountPoints2 | Drive-letter assignments and per-user mounted volumes; ties a USB serial to a letter and a user. |
| TimeZoneInformation | SYSTEM\ControlSet00x\Control\TimeZoneInformation | The system's configured bias — required before converting any local-time artefact. |
| ComputerName, Tcpip parameters | SYSTEM\ControlSet00x\Control\ComputerName; Services\Tcpip\Parameters | Hostname, domain, IP configuration history, DHCP data. |
| SAM user accounts | SAM\Domains\Account\Users | Account creation data, logon counts, last logon (interpret with event logs; SAM alone is coarse). |
| ProfileList | SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList | SID-to-profile mapping; required to attribute per-user artefacts correctly. |
| Shim/IFEO and accessibility keys | SOFTWARE\...\Image File Execution Options | Debugger/ImagePath hijack persistence (e.g. against accessibility binaries); check on any persistence hunt. |
| WMI persistence artefacts | Objects in the WMI repository (OBJECTS.DATA) rather than a hive | Event-filter/consumer bindings (__EventFilter, __FilterToConsumerBinding, CommandLineEventConsumer) — a fileless persistence home that registry-only checks miss. |

Registry cautions:

- A key's last-write time is the time any value under it last changed, not
  the time a specific value was set. State it that way.
- CurrentControlSet is a link to a numbered ControlSet00x; parse the
  numbered sets and record which one was current (Select\Current).
- Hive timestamps and artefact timestamps inside hives use different
  clocks and bases in places; normalise in the timeline phase, not by
  hand per artefact.

### Windows event logs

Logs live in C:\Windows\System32\winevt\Logs\*.evtx. Parse with a tool
that applies community channel mappings (EvtxECmd maps are the common
open example) and always note the channel, the computer name, and the
event record ID — record IDs expose gaps.

High-value Security log events:

| Event ID | Meaning | Notes |
|---|---|---|
| 4624 | Successful logon | Logon Type matters: 2 interactive, 3 network, 7 unlock, 8 network cleartext, 9 new credentials, 10 RemoteInteractive (RDP), 11 cached interactive. |
| 4625 | Failed logon | Brute-force and password-spray shape; count by source IP and account. |
| 4634 / 4647 | Logoff / user-initiated logoff | Pair with 4624 by Logon ID to bound a session. |
| 4648 | Logon with explicit credentials | RunAs and lateral-movement tooling; shows target server and account. |
| 4672 | Special privileges assigned | Administrative logon marker. |
| 4688 | Process creation | Only with "Audit Process Creation" enabled; command line only if that separate policy was also enabled. |
| 4697 / 7045 | Service installed (Security / System channel) | Persistence and PsExec-style remote execution; 7045 records service name, image path, start type. |
| 4698 | Scheduled task created | Also TaskScheduler/Operational 106; XML in the event holds the action. |
| 4720 / 4726 | User account created / deleted | Backdoor-account detection; pair with 4728/4732/4756 group additions. |
| 4732 / 4728 | Member added to security group | Privilege escalation into Administrators and other local/domain groups. |
| 4768 / 4769 / 4771 | Kerberos TGT / service ticket / pre-auth failure | Domain movement and Kerberoasting shape (4769 with RC4, type 0x17, for a service account is a lead, not a conclusion). |
| 4776 | NTLM credential validation | Workstation field helps trace source of NTLM authentication. |
| 4778 / 4779 | RDP session reconnected / disconnected | Session provenance for RemoteInteractive logons. |
| 1102 | Security audit log cleared | Anti-forensics marker; the clearing account and time are in the event. System log 104 is the equivalent for other channels. |

Other channels that routinely decide cases:

| Channel | Key events / content |
|---|---|
| System | 7045 service install; 6005/6006 event log service start/stop (boot/shutdown proxy); 1074 user-initiated shutdown/restart with reason and account. |
| Sysmon (if deployed) | 1 process create (with hashes, parent, command line), 3 network connection, 7 image loaded, 8 CreateRemoteThread, 10 ProcessAccess (LSASS access is the classic credential-theft lead), 11 file create, 12–14 registry operations, 15 file stream create, 22 DNS query, 23 file delete, 25 process tampering. Sysmon is opt-in — establish whether it was installed before treating absence as meaningful. |
| PowerShell/Operational | 4103 module logging, 4104 script-block logging (de-obfuscated content of executed scripts), 400/403 engine lifecycle in the classic Windows PowerShell log. |
| TerminalServices channels | LocalSessionManager 21 logon, 24 disconnected, 25 reconnected; RemoteConnectionManager 1149 user authentication succeeded (source IP for RDP). |
| TaskScheduler/Operational | 106 task registered, 100/200 task started/action started, 102/201 completed. |
| Defender/Operational | 1116/1117 detection and remediation, 5001/5004 configuration changes (tampering leads). |
| BITS-Client/Operational | Job creation and completion — BITS is a recurring covert transfer channel. |
| WMI-Activity/Operational | Consumer and binding activity that corroborates WMI persistence or remote execution. |

Log analysis discipline:

- A gap is data. Cleared logs (1102/104), missing record-ID ranges, and
  a channel that starts mid-incident each say something; record them as
  findings about the evidence, not as silence.
- Logs roll over. Size and retention settings in the channel configuration
  bound how far back a channel reaches; state the earliest event time per
  channel in the report.
- Hunt tooling built on Sigma rules (Chainsaw, Hayabusa — both open
  source) is an efficient first pass over EVTX collections, but every
  rule hit still needs manual verification in the raw event before it is
  reported.

### Browser and application artefacts

Chromium-family browsers (Chrome, Edge, Brave) store SQLite databases
under each profile; Firefox uses its own SQLite set. Parse the databases
from the image — never from a live profile the browser still has open.

| Artefact | Chromium location | Firefox location | Content |
|---|---|---|---|
| History / visits | History (urls, visits tables) | places.sqlite (moz_places, moz_historyvisits) | URL, title, visit time, referrer chain, visit count. Chromium times are WebKit epoch (microseconds since 1601-01-01); Firefox uses Unix epoch microseconds. |
| Downloads | History (downloads tables) | places.sqlite annotations / downloads state | Source URL, target path, start/end times, bytes, danger type, referrer. |
| Cookies | Network\Cookies | cookies.sqlite | Host, name, creation/access times, expiry; values are DPAPI-encrypted on Windows. |
| Cache | Cache\Cache_Data | cache2 directory | Cached resources with HTTP headers; supports reconstruction of viewed content. |
| Login data | Login Data | logins.json + key4.db | Stored credentials metadata (host, username, creation time); values encrypted. Metadata alone often answers the question. |
| Session / tabs | Sessions, Current Session | sessionstore files | Open and recently closed tabs, including URLs never written to history. |
| Extensions | Extensions folders + Secure Preferences | extensions.json, addons data | Installed extensions and their IDs — a malicious-extension lead and a data-collection channel. |
| Top Sites / shortcuts | Top Sites, Shortcuts | — | Typed and frequent destinations, search terms typed in the omnibox (Shortcuts). |

Application artefacts follow the same pattern — locate the store, parse
offline, respect its epoch:

| Application class | Typical store | Forensic content |
|---|---|---|
| Mail (Outlook) | OST/PST files | Messages with full headers, attachments, deleted items in recoverable folders; parse, do not just open in Outlook (opening alters the store). |
| Mail (Thunderbird) | mbox files + global-messages-db.sqlite | Messages plus a full-text index that can retain content of deleted mail. |
| Chat (desktop) | App-specific SQLite under the profile | Messages, attachments, contact IDs, timestamps; schema is version-specific — validate against the installed version. |
| Cloud sync (OneDrive, Drive, Dropbox) | Client databases and sync logs | Which files synced, when, and to which account; often the decisive exfiltration artefact on the endpoint. |
| Torrent clients | Resume/state files | Torrent hashes, file paths, completion times — establishes possession and transfer windows. |

### Linux artefacts

Linux evidence is mostly text and structured logs, which makes it easy to
read and easy for an intruder with root to alter. Corroboration matters
even more than on Windows. Establish the logging baseline first — which
of journald, rsyslog, and auditd actually existed and where they wrote —
before drawing any conclusion from an absence.

| Artefact | Location | Content and caveats |
|---|---|---|
| Authentication log | /var/log/auth.log (Debian family), /var/log/secure (RHEL family) | SSH successes/failures, sudo commands, PAM events, account changes (useradd lines). Rotated copies (.1, .gz) often hold the incident window. |
| System log | /var/log/syslog (Debian), /var/log/messages (RHEL) | Service starts/stops, cron execution (CRON lines), kernel messages via kern.log on Debian. Exists only where rsyslog (or equivalent) is installed and configured. |
| systemd journal | /var/log/journal/<machine-id>/*.journal (persistent) or /run/log/journal (volatile) | Binary, indexed; read with journalctl --file/--directory on collected copies. Filter by _COMM, _SYSTEMD_UNIT, _UID. Volatile journals die at reboot. |
| Login records | /var/log/wtmp, /var/log/btmp, /var/log/lastlog, /var/run/utmp | wtmp: sessions and reboots (read with last). btmp: failed logins (lastb). utmp: current sessions — must be collected live. Binary utmp records; parse, do not grep. |
| auditd | /var/log/audit/audit.log | Where enabled: EXECVE (full command lines), USER_LOGIN, file watches, config changes. The strongest Linux execution source when present; often absent on default installs. |
| Shell history | ~/.bash_history, ~/.zsh_history, ~/.python_history | Written when the shell exits, not per command; bash history has no timestamps unless HISTTIMEFORMAT was set (then epoch values precede entries). Trivially suppressed (unset HISTFILE, HISTFILE=/dev/null, kill -9 on the shell) — absence proves nothing. |
| Cron | /etc/crontab, /etc/cron.d/, /etc/cron.{daily,hourly,weekly,monthly}, /var/spool/cron/crontabs/<user> (Debian) or /var/spool/cron/<user> (RHEL), at jobs in /var/spool/cron/atjobs | Scheduled persistence. Compare file mtimes against the timeline; a spool crontab edited without the crontab command is a lead. |
| systemd units and timers | /etc/systemd/system/, /lib/systemd/system/, ~/.config/systemd/user/, *.timer units | Service persistence: ExecStart path, User, enablement symlinks under *.wants directories. A unit file without an enablement link may never have run. |
| Accounts | /etc/passwd, /etc/shadow, /etc/group, /etc/sudoers and /etc/sudoers.d/ | Backdoor accounts (unexpected UID 0, shells on system accounts), password hashes and aging in shadow, sudo grants. File mtimes and auth.log useradd records corroborate. |
| SSH | ~/.ssh/authorized_keys, /etc/ssh/sshd_config, host keys | Added keys are durable persistence that survives password changes. Record key fingerprints, not just presence. |
| Shell startup and preload | ~/.bashrc, ~/.profile, /etc/profile.d/, /etc/ld.so.preload | User- and system-level execution hooks; ld.so.preload entries load a library into every dynamically linked process — a high-severity persistence/privesc location. |
| Package history | /var/log/apt/history.log, /var/log/dpkg.log; /var/log/dnf.log (RHEL) | Installed/removed tooling (netcat, compilers, sniffers) with times. |
| Kernel modules | lsmod output (live), /lib/modules, journal/kern.log module lines | Unexpected or unsigned modules; rootkit territory. Compare against the distribution's module set. |
| Staging locations | /tmp, /var/tmp, /dev/shm | World-writable, often noexec in theory and executable in practice; dropped tools and payloads live here. Deleted-but-running binaries show as (deleted) in /proc/<pid>/exe — collect live. |
| Process accounting | /var/account/pacct (where enabled) | Per-process execution records independent of shell history; rarely enabled by default. |

Live Linux state to capture before shutdown (authorised live response):
/proc process entries, ss/netstat socket state, logged-on users, mounted
filesystems, loaded modules, and memory (see the memory-forensics skill
for acquisition method). Deleted-but-open files are recoverable from
/proc/<pid>/fd and /proc/<pid>/exe only while the process lives.

Filesystem notes: ext4 timestamps (atime, mtime, ctime, crtime/birth) are
stored in the inode; ctime is metadata-change time and cannot be set
directly by user APIs, which makes an mtime older than ctime pattern
worth the same suspicion as the NTFS $SI/$FN split. XFS and btrfs also
carry birth time; statx is the reliable way to read it. Timestomping on
Linux (touch -d/-t, utimensat) sets atime/mtime but not ctime.

### Other filesystems and media

| Filesystem / medium | Forensic properties that change the work |
|---|---|
| APFS (macOS) | Snapshots are first-class; birth time in stat; unified log (log show / log collect) replaces flat log files for much system activity; TCC databases govern and record data-access permissions. |
| HFS+ | Legacy macOS; journal and B-tree catalog; birth time present. |
| FAT32 / exFAT (removable media) | Local-time stamps, no journal, no ownership; deleted entries flagged with 0xE5 in the directory entry, content recoverable until overwritten. |
| Optical / ISO 9660, UDF | Read-only by nature; image at sector level and record the imaging tool and hash as for any medium. |
| Mobile extractions | Logical, filesystem, and physical extractions are different evidence classes; record which level was obtained and the tool's method, and treat app data epochs/schemas as version-specific. |

### Network evidence and PCAP analysis

A capture is evidence: hash the PCAP/PCAPNG on receipt, record its
provenance (capture point, tool, filters applied at capture, time base),
and analyse a copy. A capture filter applied at collection time is an
irreversible scope decision — record what it excluded.

Triage order with tshark/Wireshark (documented behaviour):

| Step | Command pattern | What it establishes |
|---|---|---|
| Validate and describe | capinfos <file> | Format, packet count, duration, capture interfaces, earliest/latest packet times, whether the file is truncated. |
| Protocol overview | tshark -r <file> -q -z io,phs | Protocol hierarchy: what protocols are actually present, in what proportion. |
| Conversations | tshark -r <file> -q -z conv,tcp and conv,udp | Top talkers, long-lived sessions, one-host-to-many (scan/beacon shape) versus one-to-one. |
| Endpoints | tshark -r <file> -q -z endpoints,ip | Volume by address; exfiltration candidates are high-byte flows to rare destinations. |
| Stream follow | tshark -r <file> -q -z follow,tcp,ascii,<n> | Reassembled application conversation for stream n (tcp.stream index identifies a connection's four-tuple). |
| Object export | tshark --export-objects http,<dir> (also smb, imf, dicom, tftp per dissector support) | Files transferred in cleartext protocols, ready to hash and examine as files in their own right. |
| Field extraction | tshark -T fields -e <field> with a display filter | Scriptable extraction: DNS queries, TLS SNI, HTTP hosts/URIs, JA3/JA3S fingerprints where the build exposes them. |

Protocol-specific reading:

| Protocol | Artefacts to extract | Investigative value |
|---|---|---|
| DNS | Query names/types, response codes, answer records, query volume per name | Tunnelling shows as long/high-entropy subdomains, TXT/NULL volume, and one name with outsized query counts; NXDOMAIN bursts suggest DGA. |
| TLS | SNI, certificate subject/issuer/validity, negotiated version/cipher, JA3/JA3S | Destination identity without decryption; self-signed or freshly issued certificates to rare hosts are leads. Encrypted ClientHello (ECH) removes SNI on some modern traffic — note when it applies rather than assuming a gap in the capture. |
| HTTP | Method, host, URI, user agent, status, object bodies | Cleartext C2, downloads, and exfiltration are directly readable; export and hash objects. |
| SMB | Session setup, tree connects, file names in create requests | Lateral movement and file access across hosts; pairs with host-side 5140/5145 share-access events where logged. |
| Kerberos (port 88) | AS-REQ/TGS-REQ, ticket encryption types | RC4 service-ticket requests at volume corroborate a Kerberoasting lead from the domain side. |
| SMTP/IMF | Envelope, headers, exported messages | Phishing provenance; Received chains and authentication results (SPF/DKIM/DMARC) as recorded by the receiving server. |
| ICMP / DNS / HTTP as carriers | Payload sizes, periodicity, entropy | Covert channels are argued from pattern (regular beacon intervals, fixed small payloads, jitter) plus payload analysis — pattern alone is a lead. |

Correlating PCAP with host evidence:

- Anchor on the five-tuple plus time: a netscan/netstat row from a memory
  image, or a Sysmon Event 3 record, ties a connection to a process; the
  PCAP alone ties it only to a host.
- Watch capture vantage: NAT rewrites addresses, asymmetric routing shows
  one direction only, and SPAN/TAP drops under load lose packets silently.
  State the vantage point in the report and what it cannot see.
- NetFlow/IPFIX and proxy logs trade payload for coverage and retention.
  Use flow records to find the sessions worth packet-level work and to
  cover periods the PCAP does not.
- Zeek logs (conn, dns, http, ssl, files) are a defensible middle layer:
  connection-level summaries with protocol metadata and extracted-file
  hashes, generated from the same capture, reviewable without re-reading
  every packet.

### Log correlation across hosts

| Problem | Handling |
|---|---|
| Different time zones | Convert everything to UTC at ingestion; keep the source offset recorded per host. Never correlate local-time logs by eye. |
| Clock skew | Measure and record each host's offset (Phase 1). Skew of seconds decides event order in fast intrusions; state the uncertainty window in the timeline. |
| Different epochs/formats | Normalise at parse time (Unix epoch, Windows FILETIME 1601 epoch, WebKit 1601 epoch, syslog's year-less local timestamps). A parser that silently assumes an epoch manufactures false events. |
| Missing year in syslog | Infer from file context and rotation order, and mark inferred years as inferred. |
| Logon ID / session keys | Join on Logon ID (Windows), source IP + port (network), PID + host (process), and transaction IDs — time alone is the weakest join. |
| Volume | Correlate in a SIEM or with structured queries over parsed output (CSV/SQL), not by reading raw logs serially. Hayabusa and Chainsaw produce Sigma-driven timelines from EVTX; journalctl and grep pipelines do the same job less completely on Linux text logs. |

### Timeline construction

A timeline is an argument, not a dump. Two established forms:

| Form | Built from | Strength | Cost |
|---|---|---|---|
| Filesystem timeline | $MFT/inode data via MFTECmd or Sleuth Kit (fls + mactime) into a bodyfile | Fast, precise on file activity | Sees only what filesystem metadata records. |
| Super-timeline | Plaso (log2timeline.py extracts into a .plaso store; pinfo.py inspects it; psort.py filters and exports; psteal.py does both steps) across filesystem, registry, EVTX, browser, Prefetch, LNK, $UsnJrnl, syslog and more | Hundreds of artefact types in one normalised, UTC-based stream; reviewable collaboratively in Timesketch | Slow and huge on full images ("kitchen sink"); targeted parser sets or a KAPE/Velociraptor triage collection cut this to minutes at the price of breadth. |

Method (after the SANS FOR508 five-step shape):

1. Determine scope: the questions and the time window. A timeline without
   a window is unreviewable.
2. Fix pivot points: known-bad times, the alert, a suspect account,
   process, file, hash, or destination. Pivots come from the case, not
   from the timeline itself.
3. Choose filesystem or super-timeline per the table, and record why.
4. Filter hard to the pivots and the window. Millions of rows is a
   storage fact, not an analysis.
5. Analyse around each pivot: read context before and after, across
   sources, and write the narrative from the pivots outward.

Timeline traps, all observed failure modes in practitioner literature:

- Timestomped rows sort obediently to the false time. Cross-check any
  load-bearing timestamp against $FN, $UsnJrnl, or an independent log.
- Plaso and every other normaliser inherit source errors: a host with a
  wrong clock produces a confidently wrong super-timeline. The Phase 1
  clock note is the correction.
- Duplicate events from overlapping sources (the same action in EVTX,
  Sysmon, and SRUM) inflate apparent activity. Deduplicate by meaning,
  not by deleting rows blindly.
- Timestamp description matters: "last written", "executed", "accessed",
  and "event logged" are different claims. Plaso preserves the
  description; reports must too.
- Cross-host synthesis: add a host column and never drop it, and join
  rows across hosts on account, Logon ID, source address, and hash —
  time only orders the joined rows. Two hosts' timelines merely
  interleaved by time will manufacture false causality.

### Anti-forensics: recognition, not despair

| Technique | Signature | Counter-source |
|---|---|---|
| Timestomping | $SI/$FN mismatch; implausible precision; mtime without ctime change on Linux | $UsnJrnl, $LogFile, VSS copies, application logs |
| Log clearing | Event 1102/104; record-ID gaps; channel start mid-incident | Forwarded/SIEM copies, VSS copies of EVTX, memory-resident log buffers |
| Secure deletion / wiping tools | Execution artefacts for the tool itself; runs of zeroed unallocated space | The wiping tool's own Prefetch/Amcache/SRUM footprint; journal remnants |
| File deletion | Inactive MFT records, $I/$R pairs, carving | See deleted-file table above |
| History clearing (Linux) | Empty/truncated ~/.bash_history, HISTFILE tricks | auditd EXECVE, process accounting, journal sudo lines, file timestamps |
| VSS deletion | vssadmin/WMI execution artefacts, 1102-adjacent activity, missing snapshots | Treat the deletion itself as a timeline pivot; seek forwarded logs and backups |
| Encrypted containers | Container file artefacts, mount tool execution, decrypted data only in RAM | Memory capture; pagefile/hibernation remnants; cloud-sync metadata |

Proven-in-the-wild versus lab-only: timestomping, log clearing, VSS
deletion, and history clearing are routine in real intrusions and are
documented across incident post-mortems and SANS case write-ups. Exotic
NTFS manipulation (hand-crafted $LogFile forgery, MFT record surgery) is
demonstrated in research but rare in casework — report it only with
direct structural evidence, never as a default explanation for a gap.

## Tooling

> [!TIP]
> Tooling is chosen for documented behaviour and independent verifiability,
> not familiarity. Prefer tools whose output another examiner can reproduce
> with a different tool (ISO/IEC 27037 reproducibility). Record name,
> version, and source for every tool used; validate tools on known test
> images before casework (the NIST Computer Forensics Tool Testing
> programme, CFTT, publishes test results for write-blockers and imaging
> tools).

Acquisition and imaging:

| Tool | Platform | Documented behaviour |
|---|---|---|
| Hardware write-blockers (e.g. Tableau forensic bridges, CRU WiebeTech docks) | Bench | Sit between host and evidence device and block write commands at the interface; CFTT-tested models are the evidential default. |
| FTK Imager | Windows | Images physical/logical drives to E01 or raw with MD5/SHA-1 verification; also captures RAM and mounts images read-only. Free, closed source. |
| Guymager | Linux | Multithreaded imaging to EWF or raw with hash verification and detailed logging. Open source. |
| ewfacquire / ewfverify / ewfmount (libewf) | Linux/macOS | Acquires, verifies, and mounts E01 images with open tooling — the independent check on a commercial imager's output. |
| dc3dd / dcfldd | Linux | dd derivatives with on-the-fly dual hashing, window hashes, and error logging for scripted/headless acquisition. |
| dd | Any | The universal baseline; conv=noerror,sync is the classic damaged-media pattern. No forensic metadata — you supply it. |
| KAPE (Kroll) | Windows | Target/module-based triage collection and processing; community KapeFiles repository (Apache-2.0 target/module definitions) defines what gets collected. Free download, not open source; check Kroll terms for commercial use. |
| Velociraptor | Windows/Linux/macOS | Open-source (AGPLv3) endpoint platform: VQL artefacts collect files, registry, event logs, and live state from one host or a fleet; also builds offline collectors. |
| UAC (Unix-like Artifacts Collector) | Linux/macOS and other Unix | Open-source triage collector for Unix artefacts, including live state and memory where configured. |

Filesystem and disk analysis:

| Tool | Use |
|---|---|
| The Sleuth Kit (fls, icat, istat, mmls, blkcat, mactime) | Open-source (public-domain/BSD-style licences per component) filesystem layer analysis: partition tables, file listing including deleted entries, content extraction, bodyfile timelines. |
| Autopsy | Open-source (Apache-2.0) graphical platform on Sleuth Kit: ingest modules, keyword index, hash-set filtering (including NSRL known-good sets), timeline and reporting. |
| MFTECmd (Eric Zimmerman) | Parses $MFT, $J ($UsnJrnl), $LogFile, $Boot, $I30, $SDS to CSV for Timeline Explorer. |
| PhotoRec / testdisk family | Signature carving and partition recovery from unallocated space and damaged media. |
| Bulk extractor | Extracts features (emails, URLs, card-shaped strings, and more) from images without filesystem parsing — useful on corrupt or partial images. |

Windows artefact parsing (Eric Zimmerman suite, free; shared conventions,
UTC CSV output, designed to feed Timeline Explorer):

| Tool | Artefact |
|---|---|
| EvtxECmd | .evtx with community maps |
| PECmd | Prefetch |
| AmcacheParser | Amcache.hve (use -i to include uninstalled-program entries, where attacker tooling usually sits) |
| AppCompatCacheParser | ShimCache from a SYSTEM hive |
| RECmd | Registry batch processing with community batch files |
| Registry Explorer | Interactive registry, deleted key/value recovery, transaction-log replay (rla replays logs into a clean hive) |
| LECmd | LNK files |
| JLECmd | Jump Lists |
| SBECmd | ShellBags |
| SrumECmd | SRUM database |
| WxTCmd | ActivitiesCache.db |
| Timeline Explorer | Review front end for the CSVs: filtering, grouping, tagging across millions of rows |

RegRipper is the long-standing open-source alternative for registry
rip-style reporting; Chainsaw (WithSecure, GPLv3) and Hayabusa (Yamato
Security, GPLv3) hunt EVTX with Sigma rules and emit timelines.

Timeline and case platforms:

| Tool | Licence / note |
|---|---|
| Plaso (log2timeline.py, pinfo.py, psort.py, psteal.py) | Apache-2.0; the super-timeline engine described under Techniques. |
| Timesketch (Google) | Apache-2.0; collaborative review of Plaso/CSV/JSONL timelines in shared sketches with tagging and analysers. |
| DFIR-IRIS | Open-source case management: cases, assets, evidence register with SHA-256 recorded per item. |
| OpenRelik | Apache-2.0 collaborative forensic processing platform; newer, verify maturity against your lab's needs before relying on it in casework. |

Network analysis:

| Tool | Documented behaviour |
|---|---|
| Wireshark | Graphical dissector for hundreds of protocols; Follow TCP Stream reassembles a connection's payload in sequence order; export-objects recovers transferred files for supported protocols. |
| tshark | The same dissectors on the command line: statistics (-z), field extraction (-T fields), scriptable and repeatable — the evidential preference for bulk work. |
| capinfos / editcap / mergecap | Describe, slice, and merge captures without opening a GUI; slicing by time range is how large captures become reviewable. |
| tcpdump | Capture and BPF capture-filtering; the capture filter is part of the evidence record. |
| Zeek | Turns a capture or live feed into structured logs (conn, dns, http, ssl, files) with extracted-file hashes. |
| NetworkMiner | Reassembles sessions and extracts files, credentials (cleartext), and host inventory from PCAP; useful cross-check on tshark exports. |

Linux examination from the shell (on collected copies, not the live
evidence): journalctl --file/--directory for collected journals, last and
lastb for wtmp/btmp, ausearch/aureport for auditd, stat/statx for inode
times, grep/zgrep over rotated text logs. Every command, its target file,
and its hash belong in the examination notes.

A defensible stack, synthesised across the sources above: acquire with a
CFTT-tested blocker into E01 (verify with libewf tooling), collect triage
in parallel with KAPE targets or a Velociraptor offline collector,
parse Windows artefacts with the Zimmerman suite, hunt EVTX with Sigma
tooling, build the super-timeline with Plaso, review it in Timesketch or
Timeline Explorer, and manage the case in DFIR-IRIS. No element depends
on another's vendor, and every stage can be re-run by a second examiner.

## Evidence & reporting

### Custody and integrity discipline

- Every evidence item gets a unique identifier, a description, source,
  acquisition date/time (with zone), acquirer, tool and version, and its
  acquisition hash, recorded at acquisition — not reconstructed later.
- Hashing: SHA-256 is the working standard. Compute it during or
  immediately after acquisition, verify it on receipt of any transfer,
  before every analysis session, and at handover. MD5/SHA-1 may be added
  for compatibility with legacy hash sets; they are not the integrity
  argument on their own (both have known collision research; SHA-256 is
  the digest ISO/IEC 27037-era guidance points to as the stronger choice).
- Write-blocking: hardware blocker for physical media in evidential work;
  software blocking (Linux blockdev --setro plus read-only mounts with
  journal-replay suppression, e.g. ext filesystems with ro,noload, NTFS
  with ro,norecover equivalents in the mounting tool) is a documented
  supplement, not an unexamined substitute. Mounting a journalled
  filesystem read-write "just to look" replays its journal onto the
  evidence — that write is exactly what the discipline exists to prevent.
- Storage: originals in controlled, access-logged storage; tamper-evident
  packaging and seals for physical media; working copies on separate
  media. Access to originals is itself a custody event.
- The hash proves the bits; the custody log proves the people. A report
  needs both. "If it is not documented, it did not happen" is the working
  rule for every transfer and access.

### Report structure: Evidence → Finding → Path

Every substantive statement in the report resolves to this triple:

| Element | Content |
|---|---|
| Evidence | The item identifier and its hash; the artefact in it (full path, hive/key, log channel and record ID, packet/stream number); the tool and version that parsed it; the raw value observed. |
| Finding | What the evidence supports, stated at the strength the corroboration allows, with the alternative explanations considered. |
| Path | How a reviewer gets from the evidence to the finding: the timeline position (UTC, with source offset), the corroborating artefacts, and the reasoning steps. |

Report skeleton:

1. Summary: the questions asked, the answers at headline strength, and
   the confidence attached to each.
2. Authority and scope: who authorised what, and what was excluded.
3. Evidence register: every item, its hash, and its custody summary.
4. Method: tools, versions, validation status, and the workflow followed,
   including departures and why.
5. Findings: numbered, each in Evidence → Finding → Path form, each with
   its corroboration grade.
6. Timeline: the pivot-anchored narrative with the stated time base and
   clock-offset corrections.
7. Limitations: missing evidence, retention gaps, encryption, anti-
   forensic damage, and what each limitation does to the conclusions.
8. Recommendations: containment/eradication support, logging and
   retention improvements, preservation holds.
9. Appendices: indicator list (hashes, addresses, names) as data, tool
   output references, custody log.

Language discipline:

- "The artefact records X" (observation) is a different sentence from
  "the user did X" (attribution) and from "in my opinion X means Y"
  (opinion). Use all three forms where each is earned, and never let one
  masquerade as another.
- Times are given in UTC with the source's local time and offset where
  the source is local. Dates are unambiguous (ISO 8601).
- Indicators are reported as observed data with context (first/last
  seen, source artefact), not as verdicts about third parties.
- Uncertainty is quantified where it can be (clock offset ±, retention
  window, aggregate granularity) and named where it cannot.

## Defence notes

Forensic work is also how an organisation learns what would have made
the incident visible sooner. Record these as recommendations, grounded
in the gaps the case actually hit:

| Gap found in cases | Defensive change |
|---|---|
| Process creation without command lines | Enable Audit Process Creation with command-line inclusion (4688), or deploy Sysmon with a maintained configuration (process, network, DNS, LSASS-access rules at minimum). |
| No central log copy | Forward event logs, journals, and auditd off-host in near-real time; a forwarded copy survives log clearing and VSS deletion on the endpoint. |
| Short log retention | Size EVTX channels and journal storage to the organisation's investigation window; align SIEM retention with the legal-hold period. |
| Prefetch/SRUM disabled or purged too fast | Leave execution artefacts enabled on workstations; they are low-cost and repeatedly decisive. |
| No EDR or memory capability | The disk-only investigation of a fileless intrusion is structurally blind; endpoint telemetry and a rehearsed memory-capture route close that gap. |
| USB history scattered | Centralise device-control logging; USBSTOR/setupapi correlation is possible but slow without it. |
| Clocks drifting | Enforce NTP discipline and monitor offset; timeline credibility is a clock problem before it is an analysis problem. |
| Backups untested as evidence | Snapshots and backups double as pre-incident baselines only if their integrity and timestamps are themselves trustworthy; verify restores. |

Handling-side defences for the examiner: validate tools before casework,
keep the lab off the evidence network segment, treat recovered malware
artefacts as live samples (isolated analysis environment, no execution on
the examination host outside a sandbox), and apply the same malware-
handling rules to files exported from PCAP as to files carved from disk.

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Analysing the original media | Any write — including an OS mount — can alter evidence and ends the argument about integrity | Image through a blocker; analyse verified copies. |
| Booting the suspect system "to have a look" | Boot writes logs, updates timestamps, may trigger wipers and destroys RAM | Keep it off; image dead, or capture live with known-good external tooling under authorisation. |
| Shutting down before volatile capture without recording the decision | RAM, connections, and deleted-but-running binaries are unrecoverable | Capture first, or record who decided not to and why. |
| Hashing only at the end | Proves nothing about the interval that matters | Hash at acquisition, verify at every transfer and session. |
| Calling ShimCache or Amcache proof of execution | Both record presence/caching; the claim collapses under competent challenge | Use the execution stack (Prefetch + BAM + Amcache + process-creation logging) and word presence as presence. |
| Trusting $SI timestamps alone | $SI is the timestomping target | Compare $SI with $FN, $UsnJrnl, and independent logs for load-bearing files. |
| Ignoring clock offset and time zones | Manufactures false sequences and false alibis | Record offset in Phase 1; normalise to UTC; state uncertainty. |
| Reading a super-timeline from the top | Millions of unfiltered rows bury the case | Scope, pivots, filter, then read around pivots. |
| Parsing a live browser profile or opening an OST in Outlook | The application writes to its own store | Parse offline copies from the image. |
| Copying a registry hive without its transaction logs | The newest writes — usually the relevant ones — are missing | Acquire hive + .LOG files, or use tooling that replays them. |
| Treating absence of logs as absence of activity | Logging may never have existed (Sysmon, auditd, rsyslog are all optional) | Establish the logging baseline before arguing from silence. |
| Reporting carved files with invented names/times | Carving recovers content only | Report carved material as content with location, no metadata claims. |
| Using credentials recovered from evidence | Exceeds scope and contaminates the investigation | Treat them as evidence; any use needs its own authorisation. |
| One-tool findings | A parser bug becomes a case fact | Reproduce load-bearing results with a second tool or a manual structure check. |
| Mixing observation, inference, and opinion | The report reads as stronger than the evidence | Label each statement's kind; grade corroboration per finding. |

## Deep-dive: NTFS internals

The summary table under Techniques names the NTFS artefacts. This section
goes one level down, to the structures an examiner actually parses when a
tool result is challenged or when a tool does not exist for the question.

### The $MFT record

Every file and directory on an NTFS volume has at least one record in the
Master File Table. A record is normally 1024 bytes on volumes with
512-byte or 4 KiB sectors (the size is stored in the boot sector; do not
assume it).

| Offset region | Content | Forensic use |
|---|---|---|
| Header (0x00–0x2F) | Signature `FILE` (or `BAAD`/`CHKD` on damaged records), update-sequence (fixup) array offset and count, $LogFile sequence number, sequence number, hard-link count, offset to first attribute, flags | `BAAD`/`CHKD` signatures mark records touched by chkdsk; a record with the in-use flag clear is a deleted file whose content pointers may still be intact. |
| Flags field (0x16) | Bit 0: record in use. Bit 1: record is a directory | The in-use bit is the first deleted-file test; clearing it is all a basic delete does. |
| Sequence number (0x10) | Incremented each time the record is reused | A high sequence number on a young file suggests record reuse; the sequence number is also embedded in the file reference stored in directory indexes and $FILE_NAME, so a mismatch exposes stale references. |
| Attribute list | Sequence of typed attributes, each with header, resident/non-resident flag, name (for named $DATA / ADS), and content or runlist | The attribute type codes are the vocabulary of NTFS analysis: 0x10 $STANDARD_INFORMATION, 0x20 $ATTRIBUTE_LIST, 0x30 $FILE_NAME, 0x40 $OBJECT_ID, 0x50 $SECURITY_DESCRIPTOR, 0x60 $VOLUME_NAME, 0x70 $VOLUME_INFORMATION, 0x80 $DATA, 0x90 $INDEX_ROOT, 0xA0 $INDEX_ALLOCATION, 0xB0 $BITMAP, 0xC0 $REPARSE_POINT, 0x100 $LOGGED_UTILITY_STREAM. |
| Fixup (update sequence) | Last two bytes of every sector in the record are replaced by the update sequence number; the displaced bytes are stored in the array | A record whose fixup does not validate is torn or corrupt — common on records recovered from unallocated space or from $LogFile pages. Validate before trusting parsed timestamps. |
| End marker | 0xFFFFFFFF at the end of the attribute list | Absence of the marker in a carved record means the record is truncated. |

Resident versus non-resident data:

| Property | Resident $DATA | Non-resident $DATA |
|---|---|---|
| Where the bytes live | Inside the MFT record itself (small files, roughly under ~700 bytes depending on record occupancy) | In clusters described by the runlist (data runs: LCN + length pairs) |
| Recovery implication | Deleting the file does not move the content; it survives in the record until the record is reused | Content survives only while the clusters stay unallocated and untrimmed |
| Timeline implication | The whole file, including content, can be recovered from a carved MFT record | Runlist must be followed; fragmentation means multiple runs, and a partially overwritten run gives a partially recovered file |
| ADS note | A named stream can be resident while the default stream is not, and vice versa | Check every $DATA attribute, not only the unnamed one |

Parsing checks that catch examiner error:

- Apply the fixup before parsing attributes; a parser that skips it
  misreads the last two bytes of every sector.
- A file larger than one record uses an $ATTRIBUTE_LIST (0x20) and
  extension records; the base record's record number is stored in every
  file reference. Tools that read only the base record miss attributes
  held in extension records (common for heavily fragmented or
  many-stream files).
- The $MFT's own growth is recorded in $MFTMirr (a mirror of the first
  few critical records) and in the $MFT's runlist; on a damaged volume
  $MFTMirr is the fallback for records 0–3 at least.
- Slack inside a record, after the end marker, can hold remnants of a
  previous, smaller attribute set — a source of earlier timestamps and
  earlier file names for the same record.

### $STANDARD_INFORMATION and $FILE_NAME in depth

| Field | $STANDARD_INFORMATION (0x10) | $FILE_NAME (0x30) |
|---|---|---|
| Timestamps | Creation, modification, MFT-change, access (MACB), stored as FILETIME (100 ns intervals since 1601-01-01 UTC) | The same four timestamps, duplicated |
| Other content | File attributes (DOS permissions), security ID, quota, USN | Parent directory file reference, real and allocated size, name in a chosen namespace (POSIX, WIN32, DOS, WIN32&DOS), name length |
| Who can write it | User-mode time-setting APIs (SetFileTime) write here — this is the timestomp target | Updated by the filesystem on create/rename-class operations; not writable through SetFileTime |
| Namespace clue | — | A file with only a DOS-namespace $FILE_NAME has an 8.3-style name history; a WIN32&DOS pair shows the long name plus its generated short name. A second $FILE_NAME can survive a rename and preserve the old name. |

Reading rules that follow from the structure:

- Two $FILE_NAME attributes in one record usually mean a rename happened
  and the old name attribute was not yet overwritten — recover both names
  and report both, with the rename inferred, not assumed.
- $FILE_NAME allocated/real size fields are set at the time the attribute
  was last updated; they can disagree with the current $DATA sizes after
  the file grows. A size mismatch is normal, not evidence of tampering.
- Timestomp detection is strongest as a triple comparison: $SI versus
  $FN versus the $UsnJrnl entry for the same change. Any two agreeing
  against the third localises which value was manipulated.

### The USN change journal ($UsnJrnl)

The journal lives in the $Extend\$UsnJrnl metafile; the live data is the
sparse $J stream (the $Max stream holds journal configuration: maximum
size, allocation delta, journal ID, and the lowest valid USN).

| Record field | Meaning |
|---|---|
| USN | Monotonically increasing offset into the journal stream; ordering by USN orders changes on the volume |
| File reference (MFT record + sequence) | Which file changed; join to $MFT on this, not on name alone |
| Parent reference | The directory the file was in at the time of the change |
| Timestamp | When the change was recorded (FILETIME, UTC) |
| Reason mask | Bit flags for what changed: data overwrite (0x00008000 area), data extend, data truncation, file create, file delete, rename old name, rename new name, security change, basic-info change (timestamp/attribute writes — the timestomp footprint), stream change, and close |
| Source info / file attributes | Whether the change came from a user application, replication, or the system; attributes after the change |

Operational facts:

- A rename produces two records: RENAME_OLD_NAME and RENAME_NEW_NAME,
  sharing a timestamp neighbourhood. Pair them to reconstruct the old
  and new paths.
- A BASIC_INFO_CHANGE record with no accompanying data-change record, at
  a time when the file's $SI values jump backwards, is the journal-level
  signature of timestomping.
- The journal wraps. Default sizing scales with volume size and is
  commonly tens to hundreds of megabytes; on a busy workstation that is
  days to a few weeks. State the earliest journal timestamp in the
  report exactly as you state the earliest EVTX timestamp.
- Journal records survive file deletion — the journal is frequently the
  only proof a short-lived dropped file ever existed, with its name,
  parent folder, and create/delete times.
- Parsing: MFTECmd parses $J to CSV; the `fsutil usn readjournal`
  command exists on live systems but running it against evidence is a
  live-system action — parse the extracted file offline instead.

### $LogFile

$LogFile is NTFS's write-ahead transaction journal: redo/undo records
that let the filesystem replay or roll back incomplete metadata
operations after a crash.

| Property | Value in casework |
|---|---|
| Retention | Short — the file is typically 64 MB and circular; on an active system it covers minutes to hours, occasionally a day |
| Content | Low-level operations: record initialisation, attribute creation, timestamp updates, index entries, with before/after data for some operations |
| Value | The most granular surviving record of very recent file operations, including operations on files whose MFT records have since been reused; a primary source when the USN journal has wrapped past the event |
| Cost | Records are complex (LSN chains, restart areas, log records with undo/redo payloads); use a parser such as MFTECmd or NTFS Log Tracker rather than hex reading |
| Caveat | Because it is circular and checkpointed, absence here means only "older than the retained window" — never "did not happen" |

### $I30 index records and slack

Directories on NTFS are B-tree indexes ($INDEX_ROOT in the directory's
MFT record, $INDEX_ALLOCATION for overflow nodes). Each index entry
embeds a copy of the file's $FILE_NAME attribute.

- When a file is deleted, its index entry is removed from the live tree,
  but copies persist in index slack — unallocated space inside index
  buffers — until the buffer is reused.
- Carving $I30 slack recovers name, parent, sizes, and the $FILE_NAME
  timestamp set of deleted files whose MFT records are already gone.
- An $I30 entry whose file reference points to a reused MFT record
  (sequence-number mismatch) is a remnant entry, not a live file; report
  it as a remnant.
- Tools: MFTECmd parses $I30; the older INDXExt/INDXParse line of tools
  established the technique. Cross-check carved entries against the USN
  journal where both survive.

### Other NTFS structures with case value

| Structure | What it yields |
|---|---|
| $Boot | Bytes per sector, sectors per cluster, $MFT and $MFTMirr starting clusters, volume serial — required to parse anything else and to detect a volume copied onto different geometry |
| $Secure / $SDS | Security-descriptor store; maps security IDs in $SI to ACLs — identifies which SID owned a file's protection, occasionally the only SID-to-file link left |
| $ObjectId | Object IDs, birth volume/object IDs — corroborates file identity across moves on a volume |
| $ReparsePoint | Symlinks, junctions, mount points, and cloud-file placeholders (OneDrive Files On-Demand): a placeholder's local file may be a stub whose content lives only in the cloud — record reparse tags before claiming a file was "present" |
| $EA / $EA_INFORMATION | Extended attributes; rare, but OS/2-era and some application data hides here |
| TxF / $Tops, $TxfLog | Transactional NTFS remnants on older systems; occasionally hold rolled-back file states |
| $Volume / dirty flag | Whether the volume was cleanly dismounted; a dirty volume plus a crash window explains torn records |

## Deep-dive: ext4 and Linux filesystems

### ext4 inode anatomy

Each file is an inode (128 or 256 bytes depending on the filesystem's
inode size, set at mkfs time and stored in the superblock).

| Inode field | Forensic meaning |
|---|---|
| i_mode, i_uid, i_gid | Type/permissions and ownership at last write of the inode |
| i_size + i_block / extent tree | Size and block mapping; ext4 defaults to extents (a small extent tree rooted in the inode), older files may use direct/indirect block maps |
| i_atime, i_mtime, i_ctime | Access, content-modification, and inode-change times; stored as seconds plus nanosecond fields in the extra inode space (i_extra_isize) |
| i_crtime | Birth/creation time, present when the inode is 256 bytes; read with statx or debugfs stat — plain stat on older tools omits it |
| i_dtime | Deletion time, set when the inode is deleted; a non-zero dtime on an unallocated inode dates the deletion |
| i_links_count | Hard-link count; deletion drops it to 0 — the trigger for dtime being written |
| i_flags | Flags including immutable, append-only, and the extents flag; an unexpected immutable flag on a log file is itself a finding |

Timestamp rules on ext4:

- ctime cannot be set by utimensat; it updates whenever inode metadata
  changes, including when atime/mtime are deliberately set. An mtime far
  older than ctime, on a file with no archive-extraction explanation, is
  the ext4 analogue of the $SI/$FN split.
- relatime is the default mount option on most distributions: atime
  updates are deferred (at most daily, or when atime is older than
  mtime/ctime). Argue from atime on Linux only with the mount options in
  evidence.
- Deleted inodes: ext4 zeroes the block pointers on deletion (unlike
  ext2), so inode-to-content recovery usually fails; recovery works at
  the block level by carving, or through the journal (below).

### The ext4 journal (JBD2)

- The journal is inode 8, visible with debugfs; it holds copies of
  metadata blocks (and data blocks in journal=data mode; the default
  data=ordered mode journals metadata only).
- Journal blocks contain earlier versions of inode tables and directory
  blocks: a deleted file's inode — with timestamps and dtime — often
  survives in a journal copy after the live inode is reused.
- Extraction route: use extundelete/ext4magic-class tools, or dump the
  journal with debugfs (logdump) and parse the copies. State which route
  was used; journal recovery is probabilistic and must be reported as
  such.
- Directory blocks in the journal preserve deleted directory entries
  (name + inode number) after the live directory has compacted them away.

### Deleted-file recovery on ext-family filesystems

| Source | Recovers | Limit |
|---|---|---|
| Unallocated inode with dtime | Metadata and timestamps of the deleted file | Block pointers are zeroed; content not reachable from the inode |
| Journal copies of inode tables | Earlier inode states, including pre-reuse timestamps | Only as far back as the journal retains (size and activity dependent) |
| Directory-block remnants | Name-to-inode mapping for deleted files | Entries are overwritten by later creates in the same directory |
| Block carving (PhotoRec, scalpel, bulk_extractor) | Content by signature | No name, path, or timestamps; fragmentation breaks naive carving |
| debugfs lsdel / extundelete | Classic ext2-style recovery; partial on ext3/ext4 | Success drops sharply on ext4 for the reason above |

### XFS, btrfs, and tmpfs notes

| Filesystem | Points that change the examination |
|---|---|
| XFS | Birth time in the inode core (statx reads it); no undelete tradition — recovery is carving plus application artefacts; allocation-group layout matters for imaging order on very large volumes |
| btrfs | Copy-on-write: overwritten data may survive in older tree roots and snapshots; subvolumes and snapshots are separate evidence sources and must each be inventoried; deleted data can persist far longer than on ext4 because blocks are not overwritten in place |
| tmpfs / ramfs | Memory-resident; content exists only in RAM and swap — a disk image of the host contains nothing of a tmpfs mount except what reached swap |
| Overlayfs (containers) | Upper/lower layer split: the forensic unit is the layer directories plus the merged view; see the container section below |

## Deep-dive: APFS and macOS artefacts

APFS replaced HFS+ as the default macOS filesystem from macOS 10.13
(High Sierra) and is the only filesystem on modern iOS devices.

| APFS feature | Forensic consequence |
|---|---|
| Container and volumes | One container holds several volumes sharing a space pool; imaging must capture the container (or every volume) — a single-volume image misses sibling volumes such as Preboot, Recovery, VM, and Data |
| Snapshots | APFS snapshots are cheap and common (local Time Machine snapshots, update snapshots); a snapshot is a full earlier state of a volume and a primary source of pre-incident files — enumerate snapshots before concluding a file is unrecoverable |
| Clones | Cloned files share extents; two "copies" may be one body of data with two names — deduplication by content hash, not by counting files |
| Copy-on-write + encryption | Deleted blocks persist until reused and trimmed; per-file/per-volume keys mean a container image without keys is ciphertext for the encrypted volumes |
| Birth time | APFS stores creation time; stat/statx equivalents on macOS expose it; Finder-era HFS+ habits (arguing only from mtime) underuse the filesystem |

macOS artefact set beyond the filesystem:

| Artefact | Location | Content |
|---|---|---|
| Unified log | /var/db/diagnostics (log archive) | The system log since roughly 10.12; collected with `log collect` on a live authorised system or parsed from the image's diagnostics store; subsystem/category filtering is essential — volume is enormous |
| FSEvents | /.fseventsd on each volume | File-system event stream: paths created/modified/deleted with event IDs; survives deletion of the files themselves; the macOS counterpart to the USN journal for path history |
| KnowledgeC database | ~/Library/Application Support/Knowledge/knowledgeC.db | App usage, focus, and activity aggregates (CoreDuet) — the macOS analogue of SRUM/Timeline |
| TCC database | /Library/Application Support/com.apple.TCC/TCC.db and per-user copy | Which apps were granted access to camera, microphone, contacts, Full Disk Access and more — decisive in spyware and over-collection questions |
| Quarantine database | ~/Library/Preferences/com.apple.LaunchServices.QuarantineEventsV2 | Download provenance: file, source URL, agent, timestamp — the Zone.Identifier counterpart |
| Spotlight store | /.Spotlight-V100 | Rich metadata index; can retain metadata (and some content snippets) of deleted files |
| Launch persistence | /Library/LaunchAgents, /Library/LaunchDaemons, ~/Library/LaunchAgents, login items, cron | Persistence inventory; pair plist contents (ProgramArguments, RunAtLoad, KeepAlive) with unified-log launch records |
| .plist files generally | Throughout the system and profiles | Binary plists need conversion (plutil) before reading; timestamps inside plists are typically Mac absolute time (seconds since 2001-01-01) — epoch errors here are a classic macOS timeline trap |
| Extended attributes | com.apple.quarantine, com.apple.metadata:kMDItemWhereFroms, com.apple.lastuseddate#PS | Download origin, browser that supplied the file, last-opened hints; preserved or stripped depending on how the file was copied — record presence/absence per file |

## Deep-dive: Windows execution artefacts

The execution table under Techniques states what each artefact supports.
This section records the internals an examiner needs when the artefact
itself is disputed: file formats, version differences, retention limits,
and the exact joins that turn presence into a corroborated execution
finding.

### Prefetch internals

Prefetch files live in C:\Windows\Prefetch, named
`<EXECUTABLE>-<hash>.pf`, where the hash is derived from the executable's
path (the algorithm differs between Windows versions — the same binary
at a different path produces a different suffix, and a renamed copy
produces a different file).

| Version | Windows release | Format notes |
|---|---|---|
| 17 | Windows XP | Single last-run time, run count at a fixed offset; no directory strings block of the later form |
| 23 | Vista / Windows 7 | Run count and one last-run time; metrics and file-reference blocks expanded |
| 26 | Windows 8.x | Up to 8 last-run times stored in the file; run count retained |
| 30 | Windows 10 | Same layout family as 26 but the file body is compressed with Xpress Huffman (MAM signature wrapper); parsers must decompress before reading — a raw hex view of a Windows 10 .pf shows the MAM header, not the classic structure |
| 31 | Windows 11 | Follows the Windows 10 compressed form; validate parser support for the exact build before relying on output |

What a Prefetch file actually contains:

- Header: executable name (UTF-16, truncated), Prefetch hash, format
  version, file size.
- File information block: metrics count, trace chains, filename strings
  offset and count, volumes offset and count, last-run times (one on
  XP–7, up to eight on 8+), run count, and on newer versions a bootfs-
  related field.
- Filename strings: the paths of files and directories the process
  touched in roughly the first ten seconds of execution — DLLs loaded,
  data files opened, the executable's own path. This list is why
  Prefetch corroborates more than execution: it shows what the run
  touched.
- Volume information: volume path, creation time, and serial number of
  each volume referenced — ties an execution to a specific device when
  the binary ran from removable media.

Limits to state in any Prefetch-based finding:

- Maximum files: 128 on XP, 1024 on Windows 7 and later. On a busy
  system the cap rolls over and old entries vanish.
- Prefetch is enabled by default on workstations; on Windows Server it
  is typically disabled (EnablePrefetcher under
  Memory Management\PrefetchParameters governs it; values 0–3 select
  off, application, boot, both).
- The file's own filesystem timestamps are not the run times; the run
  times are inside the file. A common error is reporting the .pf file's
  modification time as "last run" — on Windows 8+ the internal array is
  the evidence.
- SysMain (formerly SuperFetch) maintains the store; deleting .pf files
  is a known anti-forensic step and the deletion itself lands in the USN
  journal and $MFT.

### ShimCache (AppCompatCache) internals

- Stored in the SYSTEM hive at
  ControlSet00x\Control\Session Manager\AppCompatCache, as a single
  binary value.
- Each entry carries: the full path, the file's last-modified time as
  recorded when cached, and (on older formats) a file size and an
  execution flag.
- Format history matters: Windows XP entries carried an explicit
  last-executed time and flag; Vista–Windows 7 formats differ again;
  Windows 8+ changed the structure (ts01/ts02-style signatures in
  research write-ups); Windows 10 entries reliably support path +
  last-modified only.
- The cache is held in memory and flushed to the hive on shutdown or
  reboot. A live-extracted hive from a running machine can therefore be
  missing the most recent entries; memory contains the current cache.
- Interpretation rule (repeated because it decides cases): on modern
  Windows, an entry proves the file was present and was interacted with
  by the application-compatibility machinery — typically execution or
  installer/inventory activity — and does not by itself prove execution.
  Word it as presence.

### Amcache internals

Amcache.hve is a registry-format hive at
C:\Windows\AppCompat\Programs\Amcache.hve, written by the application-
experience inventory (historically tied to the Microsoft Compatibility
Appraiser and scheduled inventory tasks).

Key families an examiner meets (names vary slightly by Windows build):

| Key family | Content |
|---|---|
| Root\File | Per-file entries keyed by volume GUID + disk file ID: full path, size, product/version strings, binary type, SHA-1 (stored with a 0000 prefix in the field), and the file's link/last-write timestamps |
| Root\Programs | Installed-program entries: name, publisher, version, install/uninstall data, the MSI product code where present |
| InventoryApplication / InventoryApplicationFile and related Inventory* keys (newer builds) | Appraiser inventory: applications, files, drivers, devices seen by the compatibility scans |
| Root\Device, Root\Driver* families | Device and driver inventory, useful when the question is about attached hardware or a loaded driver rather than a program |

Reading rules:

- The SHA-1 in Amcache is the strongest single-field value in the
  artefact: it identifies the exact binary even after the file itself is
  deleted, and it joins directly to hash-intelligence lookups and to
  other hosts' Amcache/Prefetch records.
- Amcache timestamps mix semantics: the key last-write time is when the
  entry was written; file timestamps inside the entry describe the file.
  Keep them distinct in the timeline.
- Entries arise without execution (inventory of a directory can record a
  never-run binary). Presence wording again.
- AmcacheParser's inventory mode (-i) surfaces entries for uninstalled
  programs — frequently where attacker tooling sits, because the tool
  ran from a staging folder and was never "installed".

### SRUM internals

SRUM (System Resource Usage Monitor) records into an ESE database,
C:\Windows\System32\sru\SRUDB.dat, maintained by the Diagnostic Policy
Service. The database is usually locked on a live system; acquire it
with its transaction logs or via a volume-shadow copy.

Principal tables and what they answer:

| Table | Content | Question it answers |
|---|---|---|
| SruDbIdMapTable | Maps numeric IDs to application paths, user SIDs, and interfaces | The dictionary every other table joins through |
| Network data usage (per-application network usage table) | Hourly rows: application, user, interface, bytes sent, bytes received | "How much data did this process move, in which hour, for which user" — the endpoint-side exfiltration volume argument |
| Application resource usage | Hourly rows: CPU time, foreground/background cycle counts, read/write bytes and counts per application and user | "Was this application actually active, and how hard did it work" |
| Network connectivity / energy / other provider tables | Connection intervals, energy estimates, push-notification and other provider data depending on build | Corroboration of network presence windows |

Reading rules:

- Granularity is hourly aggregation, retention commonly 30–60 days.
  SRUM supports volume and activity claims inside an hour; it does not
  support "at 14:03:22 the process sent the file".
- A process with high bytes-sent in SRUM, a Prefetch run in the same
  hour, and a matching firewall/proxy flow is a three-source
  corroborated transfer finding; SRUM alone is a lead.
- SrumECmd parses the ESE database offline; the checkpoint/log files
  beside SRUDB.dat must accompany it or the newest rows may be missing —
  the same transaction-log discipline as registry hives.

### BAM and DAM internals

- Background Activity Moderator state lives in the SYSTEM hive under
  Services\bam\State\UserSettings\<SID> (Windows 10 1709+); the Desktop
  Activity Moderator equivalent sits under Services\dam\State.
- Each value name is a full executable path; the value data begins with
  a FILETIME: the last time that executable ran under that user. A
  sequence number and (on some builds) further fields follow.
- Because the key is per-SID, BAM is one of the few artefacts that
  attributes execution to a specific user profile directly.
- Retention is short (commonly about a week of entries) and entries are
  pruned; absence after that window is expected, not suspicious.
- BAM is flushed at shutdown like ShimCache; a hive taken from a live
  system by simple file copy may miss the latest state — prefer VSS or
  shutdown-state hives and note the acquisition route.

### LNK file internals

An LNK (Shell Link) is a structured binary. The fields that carry
forensic weight:

| Component | Forensic content |
|---|---|
| Header + LinkInfo | Target volume type, volume serial number, volume label, local base path, network share path where relevant |
| Link target IDList | The target's path as shell items — preserves names of items that may since be renamed or deleted |
| String data | Description, relative path, working directory, command-line arguments, icon location |
| TrackerDataBlock (distributed link tracking) | Machine identifier (the NetBIOS name of the machine where the target originated), volume and object identifiers (GUIDs embedding creation time and a MAC-derived node value in version-1 UUIDs) |
| Timestamps inside the LNK | The LNK file's own $SI times record when the link was created/modified; embedded target timestamps (carried in some blocks) record the target's state when the link was made |

Reading rules:

- An LNK proves a link was created — usually because a user or an
  application opened the target — not that the target executed.
- The volume serial + label + machine name triplet is the standard way
  to tie an LNK to a specific removable device and source machine.
- LNKs are created in many places besides Recent: Desktop, Start Menu,
  application folders, inside archives' extraction targets, and by
  installers. Record where each relied-upon LNK was found.
- LECmd parses the structure; hand-verification of a load-bearing LNK
  means checking the tracker block and LinkInfo against the parser's
  output.

### Jump Lists internals

| List type | Location and format | Content |
|---|---|---|
| AutomaticDestinations | %AppData%\Roaming\Microsoft\Windows\Recent\AutomaticDestinations\<AppID>.automaticDestinations-ms — an OLE compound file | Streams named by DestList position; each stream is an embedded LNK for an object the application opened; the DestList stream itself holds entries with the target name, access count, and last-access times |
| CustomDestinations | %AppData%\Roaming\Microsoft\Windows\Recent\CustomDestinations\<AppID>.customDestinations-ms | Application-pinned or app-managed lists; concatenated LNK structures |

- The AppID is a hash of the application's path/identity; published
  AppID lists map common applications, but an unknown AppID can be
  resolved by matching the embedded LNKs' content.
- DestList entries give first/last interaction times per object inside
  the application — the per-object chronology JLECmd exposes.
- Jump lists are per-user; they attribute object access to a profile,
  which is their strength and their limit.

### Shellbags internals

Shellbags are the Explorer view-state records stored in
NTUSER.DAT (Software\Microsoft\Windows\Shell\BagMRU and \Shell\Bags)
and UsrClass.dat (Local Settings\Software\Microsoft\Windows\Shell),
as a tree of numbered nodes whose binary values encode shell item lists.

- Each node's shell item chain reconstructs a folder path — including
  folders on removable volumes, network shares, and inside ZIP files
  (Explorer browses archives as folders), and folders that no longer
  exist anywhere on disk.
- Node timestamps come from the shell items themselves (the target
  folder's timestamps at browse time) plus key last-write times; SBECmd
  reports both — keep them distinct.
- Shellbags prove a folder was displayed in an Explorer window under
  that profile. They say nothing about files inside being opened.
- Deleted-folder shellbags are often the only surviving record that a
  staging folder existed at a given path.

### Registry timeline technique

Beyond single keys, the registry supports a timeline method:

1. Extract every key's last-write time across the hives (RECmd with a
   batch file, or Registry Explorer export) into one table.
2. Filter to the incident window and to keys whose semantics you can
   state (service installs, Run keys, USBSTOR arrivals, profile loads).
3. Join with the matching event channels (7045 beside a Services key
   write; 4624 beside ProfileList activity) — a key write and its event
   are two sources for one act.
4. Treat clusters of simultaneous last-writes with suspicion in both
   directions: a hive restore or an offline hive edit rewrites many
   keys at once, and so does a first boot after imaging errors. State
   the cluster and its likely mechanism.

Deleted registry data: hives are cell-based; deleted keys/values leave
their cells in unallocated hive space until reused. Registry Explorer
recovers them and replays .LOG1/.LOG2 transaction logs. A value deleted
minutes before acquisition is very often recoverable; a value deleted
before several hive-heavy boots usually is not.

## Deep-dive: Windows event log (EVTX) analysis

### EVTX file structure essentials

| Element | What the examiner needs from it |
|---|---|
| File format | Chunked: 64 KB chunks, each with its own header, CRCs, and a set of event records in a binary XML (BinXML) encoding; the file header records the oldest chunk and flags (including a "dirty" flag when the file was not closed cleanly) |
| Event record | Record ID (monotonic per channel), timestamp written, event ID, provider, channel, computer, user SID where present, and the event data payload |
| Record IDs | Sequential per channel file. A gap in IDs inside one file means records were removed or the file was spliced; IDs restart when a channel file is recreated — a channel whose IDs restart mid-incident is a finding |
| Chunk CRCs | A hand-edited EVTX usually fails chunk or record CRC validation; parsers that report CRC errors are telling you the file was tampered with or torn — record which |
| Cleared-channel artefact | When a log is cleared, Windows writes the 1102 (Security) or 104 (other channels) event into the fresh file — the new file's earliest record is frequently the clearing event itself |

### Analysis workflow for a channel set

1. Inventory: list every .evtx collected, its channel, size, earliest
   and latest event times, and record-ID range. The inventory table is
   a report artefact in its own right.
2. Verify: parse with EvtxECmd (or equivalent) and note parse errors,
   CRC failures, and recovered-carved records separately from clean
   records.
3. Baseline the logging: confirm which audit policies were in force
   (from registry/policy artefacts and from the presence/absence of
   event classes) before interpreting silence.
4. Hunt: run Sigma-based tooling (Hayabusa, Chainsaw) for a first pass;
   then hand-verify every relied-upon hit in the raw event XML.
5. Pivot: from each confirmed event, pivot on Logon ID, source IP,
   process GUID (Sysmon), and account — not on time alone.
6. Gap analysis: plot record-ID continuity and event density per hour;
   clearing, rollover, and service stops each have a distinct shape.

### Session reconstruction from Security events

| Step | Events | Join key |
|---|---|---|
| Logon established | 4624 with Logon ID, type, source address, workstation | Logon ID |
| Privilege marker | 4672 with the same Logon ID | Logon ID |
| Explicit-credential use inside the session | 4648 (target server, account used) | Subject Logon ID |
| Process activity | 4688 (subject Logon ID in the event) | Logon ID |
| Session end | 4634/4647 with the same Logon ID | Logon ID |
| RDP layering | 4778/4779 reconnect/disconnect; TerminalServices 21/24/25 | Session ID + account |

A session table built this way — one row per Logon ID with start, end,
type, source, and privilege — is one of the highest-value exhibits in a
Windows intrusion report, and every row is reproducible from named
record IDs.

### Log-forwarding and shadow copies of logs

- When the local channel was cleared, look in order: SIEM/forwarded
  copies (Windows Event Forwarding, agent pipelines), VSS snapshots of
  the winevt\Logs directory, memory (the event log service's buffers and
  in-memory records can survive in a RAM image), and backups.
- Carving EVTX records from unallocated space and from memory works
  because records are self-describing; carved records lose channel-file
  context, so report them as carved records with their internal
  timestamps and IDs, not as a reconstructed channel.

## Deep-dive: browser forensics

### Chromium internals that matter

| Database / file | Tables or content to query | Notes |
|---|---|---|
| History | urls (url, title, visit_count, last_visit_time), visits (visit_time, from_visit, transition), downloads and downloads_url_chains, keyword_search_terms | WebKit epoch: microseconds since 1601-01-01; convert with the offset 11644473600 seconds to Unix time. The visits.from_visit chain reconstructs the redirect/referrer path to a page — how the user got there, not just that they were there |
| Web Data | autofill, credit_cards (metadata), keywords (search engines) | Autofill entries carry creation and last-used times — typed data with a chronology |
| Login Data | logins (origin_url, username_value, date_created, times_used) | Password values are encrypted (DPAPI, with an app-bound key in Local State on current builds); metadata alone usually answers attribution questions |
| Network\Cookies | cookies (host_key, name, creation_utc, last_access_utc, expires_utc) | Values encrypted like Login Data; host/name/time fields are plaintext |
| Sessions / Tabs files | SNAPPY-compressed (older: SNSS) session records | Open and recently-closed tabs and windows, including back/forward stacks — pages visited in a session that history may have lost |
| Cache_Data | Blockfile (older) or Simple Cache (current) entries with HTTP headers | Reconstructs served content: response bodies, headers, and the cache entry's key (URL); cache timestamps are server/cache times, handle with care |
| Favicons | icon_mapping, favicons | Ties a page URL to a fetched icon — corroborates a visit even where the history row was deleted |
| Bookmarks / Shortcuts / Top Sites | JSON and SQLite respectively | User intent: saved destinations, typed omnibox terms (Shortcuts records the typed text and the chosen destination) |

Deleted-row recovery in SQLite: Chromium and Firefox stores are SQLite;
deleted rows persist in freelist pages and in the -wal/-shm write-ahead
log until vacuum/checkpoint. Parse the database plus its WAL together,
and run a freelist-aware recovery pass for deleted history/cookie rows —
but report recovered rows as recovered, with the caveat that their
context (which profile action deleted them) is usually unknowable.

### Firefox internals

| Store | Content |
|---|---|
| places.sqlite | moz_places (url, title, visit_count, last_visit_date), moz_historyvisits (visit_date, from_visit, visit_type), moz_annos (annotations including download metadata in older builds) |
| cookies.sqlite | moz_cookies with creationTime/lastAccessed (Unix microseconds) |
| logins.json + key4.db | Saved logins; key4.db holds the key material protecting values |
| sessionstore.jsonlz4 / sessionstore-backups | LZ4-compressed session state: windows, tabs, and their histories |
| cache2 | Cache entries with metadata headers |
| formhistory.sqlite, favicons.sqlite | Typed form values with first/last-used times; favicon mappings |

### Cross-browser examination rules

- Parse from the image or an exported copy, with the browser closed;
  a running browser holds locks and its own writes contaminate the copy.
- Record the browser version: schemas and cache formats change between
  releases; a parser's silent column mismatch manufactures nulls that
  look like absence.
- Private/incognito sessions write little by design; what survives is
  in memory, pagefile, DNS cache artefacts, and network logs — say so
  rather than reporting "no browsing".
- Extensions are applications: inventory extension IDs, map them to
  their store listings where possible, and examine extension storage
  (Local Extension Settings / Sync Extension Settings LevelDB stores)
  for exfiltration-capable extensions.
- Downloads join three sources: the browser's downloads table, the
  file on disk ($MFT/$UsnJrnl), and the origin marker (Zone.Identifier
  ADS on Windows, quarantine data on macOS). All three agreeing is the
  court-grade download finding.

## Deep-dive: email forensics

| Layer | Artefacts and method |
|---|---|
| Message headers | Read the Received chain bottom-up for the submission path and top-down as received at your server; each hop adds its own Received with its own clock — state whose clock each timestamp is. Authentication-Results records SPF/DKIM/DMARC outcomes as evaluated by the receiving server at receipt time |
| Header anomalies | Missing or out-of-order Received hops, Message-ID domain mismatched to the claimed sender, Date header inconsistent with the first Received timestamp, and X-Mailer/charset inconsistencies are leads for forgery — each is also producible by legitimate gateways, so corroborate against server logs |
| Server-side records | Mail server logs (submission, delivery, mailbox access), gateway logs, and the provider's audit log are the authoritative layer; a message file alone proves little about delivery |
| PST/OST structure | Parse offline (libpst/readpst, or forensic suites); deleted messages persist in PST free space and in OST sync remnants; folder structure, read/unread state, and the message's PR_* properties (including submit and delivery times as recorded by the store) are all examinable |
| mbox / Thunderbird | mbox is plain text with From_ separators — trivially editable, so treat content claims from an mbox as weak without server corroboration; the global-messages-db.sqlite index can retain text of messages deleted from the mbox |
| Webmail | Evidence lives provider-side (audit logs, mailbox exports under legal process) and endpoint-side in browser cache/history; an endpoint-only webmail examination must state that the mailbox itself was not examined |
| Attachments | Extract, hash, and examine as files in their own right; the attachment's internal metadata (Office document properties, PDF producer fields, EXIF) is a separate provenance source from the message |
| Mail-flow question shapes | "Did it arrive" = gateway + mailbox logs. "Who sent it" = submission logs + authenticated account records, not the From header. "Was it read" = mailbox access/read-state artefacts, which are client- and server-dependent and often unprovable — say so when they are |

## Deep-dive: cloud forensics

Cloud evidence is mostly logs and snapshots held by a provider, reached
through APIs and consoles rather than write-blockers. The discipline
transfers — authorisation, preservation, hashing, custody — but the
acquisition mechanics and the clocks are the provider's, and retention
windows are short and contractual. Request preservation early; several
sources below expire in days to weeks by default.

### Cross-cloud principles

| Principle | Practice |
|---|---|
| Identity is the perimeter | The decisive artefacts are identity events: who authenticated, from where, with what factor, and what the session then called. Start every cloud examination from the identity/audit log, not from the resource |
| Control plane vs data plane | Control-plane logs (management API calls) are usually complete and retained; data-plane logs (object reads, query contents) are often opt-in, sampled, or short-lived. Establish which planes were logged before arguing from silence — the cloud version of the logging-baseline rule |
| Snapshots are the disk image | A disk/volume snapshot, preserved and shared into an analysis account/project under authorisation, is the closest analogue of a forensic image; hash on export and record the snapshot ID, source volume ID, and creation time as the acquisition record |
| Provider time is the time base | Cloud logs are UTC from the provider's clocks; record that, and still record the endpoint clock offsets for correlation |
| Preservation is a request, not a state | Legal hold, log-export, and snapshot-retention steps must be actively taken; default retention silently deletes. Log the preservation request and its confirmation as custody events |

### AWS

| Source | Content | Retention / access notes |
|---|---|---|
| CloudTrail | Management API calls: event time, event name, user identity (type, ARN, account), source IP, user agent, request parameters, error codes; data events (S3 object-level, Lambda invoke and others) only when configured on the trail | Event history in the console/API covers 90 days; a trail delivering to S3 is the durable copy — if no trail existed, the 90-day event history is the ceiling. Read with Athena over the S3 JSON or by downloading the gzipped log files; each file carries a digest chain when log-file validation was enabled |
| CloudTrail Lake / CloudWatch Logs exports | Queryable stores where configured | Record the query and its parameters as method, exactly like a tool invocation |
| VPC Flow Logs | Per-ENI flow records: addresses, ports, protocol, packets/bytes, accept/reject, time window | No payload; the coverage layer for periods without packet capture |
| Route 53 resolver query logs / CloudFront logs / ALB access logs | DNS queries from VPCs; CDN requests; load-balancer requests with target and timings | Each is opt-in per resource; check configuration state as part of the baseline |
| S3 server access logs and object versioning | Bucket-level request logs; version history and delete markers on versioned buckets | A deleted object on a versioned bucket is a delete marker over surviving versions — recover the version, record its version ID |
| EBS snapshots | Point-in-time volume copies; share to an analysis account, create a volume, attach to an analysis instance (never boot the original) | Snapshot ID + source volume + creation timestamp is the acquisition record; hash the exported/attached volume's image after acquisition |
| EC2 instance artefacts | Console output, instance metadata (IMDS access is itself an event to hunt in application logs), CloudWatch agent logs where installed | An SSRF-to-IMDS credential theft leaves its clearest trace in CloudTrail: the stolen role's API calls from an unexpected source |
| GuardDuty / Security Hub / Detective | Curated findings and graphs | Findings are leads with provider-side reasoning attached; verify against the underlying CloudTrail/flow records before reporting |
| IAM artefacts | Credential reports, Access Analyzer findings, policy versions, last-accessed data | Answers "what could this identity do" and "when were these keys last used" — pair with CloudTrail for "what did it do" |

High-value CloudTrail event names in intrusion work (verify semantics
against current AWS documentation at examination time): ConsoleLogin,
AssumeRole, CreateAccessKey, CreateUser, AttachUserPolicy /
PutUserPolicy, RunInstances, AuthorizeSecurityGroupIngress,
CreateSnapshot / ShareSnapshotAttribute (snapshot sharing to an external
account is a recognised exfiltration route), GetObject on data-event
trails, StopLogging / DeleteTrail / UpdateTrail (logging tampering),
and kms:Decrypt / GenerateDataKey bursts from unexpected principals.

### Microsoft Azure and Microsoft 365

| Source | Content | Notes |
|---|---|---|
| Azure Activity Log | Subscription/management operations: caller, operation, status, time, resource | Retained 90 days in the portal; durable copy requires diagnostic settings exporting to Log Analytics, storage, or Event Hubs — check whether export existed |
| Azure AD / Entra ID sign-in logs | Interactive and non-interactive sign-ins, service-principal sign-ins, MFA results, conditional-access outcomes, source IP and location estimates | Retention depends on licence tier (commonly 7–30 days in-portal); export early. Risky sign-ins and Identity Protection events corroborate account-takeover claims |
| Azure AD audit logs | Directory changes: role assignments, application/consent grants, user and group changes | Consent grants to malicious applications are a primary M365 intrusion artefact and live here |
| Microsoft 365 Unified Audit Log | Exchange, SharePoint/OneDrive, Teams, and general workload audit events (FileDownloaded, FileAccessed, MailItemsAccessed, SearchQueryInitiated and many more) | Retention commonly 180 days for many events under current defaults (longer for some licence/event classes) — verify at examination time; search/export via the compliance portal or the Management Activity API, and record the search parameters as method |
| Resource logs via diagnostic settings | Per-resource data-plane logs where configured | Absence of diagnostic settings means absence of the log, not of the activity |
| VM disks and snapshots | Managed-disk snapshots exported as SAS-secured downloads or copied into an analysis subscription | Record snapshot resource IDs and export hashes; a SAS URL is a credential — handle it under the credential rules |
| Key Vault logs | Key/secret access where diagnostic logging was enabled | Secret-access chronology for credential-theft questions |

Microsoft 365 question shapes that recur: MailItemsAccessed bursts plus
inbox-rule creation (New-InboxRule in the audit log) for mailbox
compromise; FileSyncDownloadedFull / FileDownloaded volumes from
OneDrive/SharePoint for exfiltration sizing; AddedOAuth2PermissionGrant
/ Consent to application events for illicit-consent intrusions.

### Google Cloud and Google Workspace

| Source | Content | Notes |
|---|---|---|
| Cloud Audit Logs | Admin Activity (always on: resource management), Data Access (must be configured for most services), System Event, Policy Denied | Admin Activity is the CloudTrail analogue; Data Access gaps are the usual silence trap |
| VPC Flow Logs | Per-subnet sampled flow records | Sampling is configurable; state the sampling rate when sizing transfers from flow data |
| Log Explorer / log sinks and exports | The durable copy is whatever the sinks exported (Cloud Storage, BigQuery, Pub/Sub) | A BigQuery export is queryable evidence: record queries as method |
| Compute Engine persistent-disk snapshots | Snapshot → create disk in an analysis project → attach to analysis instance | Same acquisition-record discipline as EBS |
| Workspace Admin audit logs | Admin console, login, Drive, Gmail and other app audit reports in the Admin console / Reports API | Drive audit (downloads, shares, external sharing changes) and login audit are the workhorses; retention in the console is limited (commonly months) — export early |
| Google Vault | Holds, searches, and exports of Gmail/Drive data under Workspace governance | A Vault export is a produced evidence set: record the matter, search terms, and export hashes in the custody log |

### Cloud acquisition workflow

1. Confirm the authorisation covers the tenant/account/subscription and
   the provider-side actions (log export, snapshot sharing, Vault
   export) — cloud consoles make out-of-scope browsing one click away.
2. Preserve first: enable or confirm legal hold, snapshot the volumes,
   start log exports to controlled storage, screenshot/record console
   state that exports cannot capture.
3. Record identifiers: account/project/subscription IDs, region, log
   destination URIs, snapshot IDs, export job IDs, and the provider
   timestamps of each action.
4. Hash every exported artefact on receipt and enter it in the evidence
   register like a disk image.
5. Analyse in the analysis account/project, not the production tenant,
   wherever the evidence type allows.
6. State the logging baseline per plane (control/data) in the report.

## Deep-dive: container and Kubernetes forensics

| Layer | Artefacts | Notes |
|---|---|---|
| Image | Image layers (tar archives in the registry and in the local image store), image config JSON (history, entrypoint, environment), image digest | The digest is the identity: two tags can point to one digest, one tag can be repointed. Record digests, not tags. Layer tarballs preserve file timestamps and deleted-in-layer files (a file added in one layer and removed in a later one is still in the earlier layer tar) |
| Container filesystem | Overlayfs: lowerdir chain (image layers), upperdir (the container's writable layer), merged view | The upperdir is the per-container evidence: files the process wrote, modified, or deleted (deletions appear as whiteout character devices). Acquire the upperdir and the layer list, not only the merged view |
| Container runtime state | Container config and log path under the runtime's state directory (Docker: /var/lib/docker/containers/<id>/ holds config.v2.json, hostconfig.json, and the -json.log stdout/stderr log) | config records the exact image digest, command, mounts, environment (which may contain secrets — handle as evidence, not as access), and network mode |
| Orchestrator audit | Kubernetes audit logs (API server), events, and the control-plane logs | API audit is the control-plane record: exec into pods (pods/exec), secret reads, role bindings, and pod creations with privileged/hostPath settings are the decisive events; default audit policy may log little — baseline first |
| Node level | kubelet logs, journald on the node, the container runtime's own logs | The node is a Linux host: the Linux artefacts section applies in full |
| Registry | Push/pull records, tag history, vulnerability-scan results | Answers "when did this image content enter the environment and who pulled it where" |

Container examination rules:

- Containers are ephemeral by design: preserve by exporting the image
  digest, the upperdir, the runtime logs, and the orchestrator audit
  slice before the platform garbage-collects them; record how long the
  platform retains each (often hours to days for logs and events —
  Kubernetes events are typically retained about an hour by default).
- A "deleted" file inside an image layer stack is recoverable from the
  layer tar even when the merged view shows a whiteout; report layer
  provenance for any such recovery.
- Host compromise versus container escape is decided at the join:
  container-side artefacts (upperdir, runtime config showing privileged
  mode or host mounts) plus node-side artefacts (journal, auditd) plus
  API audit. Do not conclude escape from container artefacts alone.

## Deep-dive: mobile forensics

Mobile work differs from disk work in kind: the device is usually live,
encrypted, and locked to a passcode/biometric state, and the extraction
level determines what exists to analyse. Record the level obtained —
it bounds every conclusion.

| Extraction level | What it yields | Typical route |
|---|---|---|
| Manual / logical (device UI, backup) | Visible data, and on iOS an iTunes/Finder-style backup (encrypted backup yields far more: keychain-class and health/app data that a plain backup omits) | Device interaction under authorisation; a backup is a produced artefact — hash the backup set and record whether it was encrypted |
| Filesystem extraction | The app-data filesystems: SQLite databases, plists, shared preferences, caches | Tool-driven extraction (commercial mobile platforms or open tooling against backups/extractions); the artefact level most examinations actually reach |
| Physical / full-filesystem with keys | Unallocated space, deleted records, system partitions | Requires the deepest access; availability depends on device, OS version, and lock state — record the method and its limits rather than promising parity with disk imaging |

Artefact patterns (both major platforms store most app data as SQLite
plus property lists / XML preferences):

| Question | Where it is answered |
|---|---|
| What did the user do, in order | iOS: knowledgeC.db (app usage and activity), the unified log where retained; Android: usage stats artefacts and app-specific databases — build the timeline from app databases, not from a single system source |
| Messages | Per-app databases (the app's own SQLite store), plus notification artefacts and keyboard caches in some extractions; schemas are app-version specific — validate against the installed app version |
| Location | Per-app stores, photo EXIF, fitness/maps app data, cell/wifi artefacts (e.g. consolidated location caches on older iOS; on current systems, significant-locations data is among the most protected stores and may be unavailable — state availability, do not promise it) |
| Deleted messages/records | SQLite freelist and WAL recovery inside each app database — the same SQLite recovery discipline as browser stores |
| Accounts and tokens | Keychain (iOS) / AccountManager and app stores (Android): record presence and metadata; values are credentials and are handled as evidence, never used |

Mobile-specific handling rules:

- Isolate the device from networks at seizure (airplane mode where the
  state allows, or a Faraday enclosure) and record the exact state
  found: locked/unlocked, lock type, battery, network state. A remote
  wipe can arrive over any live connection.
- Keep the device powered and, where lawful and authorised, in its
  unlocked-after-first-unlock state: modern mobile encryption makes the
  after-first-unlock state materially richer than the before-first-
  unlock state, and a reboot can move the device to the poorer state.
  Record which state the extraction was taken in (BFU/AFU terminology
  is standard in practitioner reporting).
- Every interaction with a live device changes it; log interactions as
  custody events with times, and prefer tool routes whose changes are
  documented by the vendor.

## Deep-dive: email and message-store recovery patterns

Covered structurally under browser and application artefacts and the
email section above; the recovery-specific points that decide cases:

| Store | Deleted-content behaviour |
|---|---|
| PST | Deleted items persist in the file's free space until compaction; a PST that was never compacted can hold years of deleted mail. Compaction is the point of no return — note file size history where VSS copies exist |
| OST | A synchronised cache: the server mailbox is the authority. Examine both where authorised; OST-only findings about "deletion" often mean "sync state", not destruction |
| SQLite app stores (chat/desktop mail) | Freelist + WAL recovery as for browsers; message-edit and message-delete features in modern chat apps write tombstone rows — a tombstone proves a message existed and was deleted/edited, with times, even when content is gone |
| Exchange / M365 mailboxes | Recoverable Items (deletions, purges) and litigation hold change what "deleted" means server-side; the audit log records the admin and user actions. Single-item recovery and eDiscovery exports are produced evidence — record the search and hold parameters |

## Deep-dive: acquisition workflows

### Order of volatility, operationalised

RFC 3227 gives the order; this table gives the working sequence at a
live Windows or Linux host, with the tool classes used at each step.
Every step is optional only by recorded decision.

| Step | Capture | Tool class / route | Why here |
|---|---|---|---|
| 1 | Photograph screen and connections; note clock vs trusted time | Camera, case notes | Costs nothing, lost the moment anything changes |
| 2 | Memory image | WinPmem / FTK Imager (Windows), LiME or AVML (Linux) — AVML is Microsoft's open-source Linux memory acquisition tool; LiME is a loadable kernel module | RAM holds process state, network state, in-memory-only artefacts, encryption keys in some cases, and the live ShimCache/BAM state |
| 3 | Live response set | Velociraptor live artefacts or a scripted collection from known-good media: process list with command lines and hashes, network connections with owning PIDs, logged-on sessions, ARP/routing/DNS cache, mounted volumes, logged-on user hives' volatile data | Minutes of work; answers most triage questions even if the disk image later proves encrypted |
| 4 | Pagefile, hibernation file, crash dumps | Collected with the disk image; note hiberfil.sys presence and size now | These are on disk but churn; the image preserves them |
| 5 | Triage collection | KAPE targets or Velociraptor offline collector onto external media | A defensible artefact set in tens of minutes when a full image must wait (encryption, size, business pressure) |
| 6 | Full disk image | Write-blocker for removed media; live imaging only with the recorded caveat that a live image is a smear of a changing filesystem | The complete record; last because it is slowest and because steps 2–5 are destroyed by the shutdown a dead-box image implies |
| 7 | Remote evidence requests | SIEM, IdP, cloud audit, proxy/DNS, MDM — submitted in parallel from step 1 onward | Retention clocks run regardless of local progress |

Dead-box variant: if the system is found off, the workflow is: do not
power it on; record state; remove media where the design allows;
image through a write-blocker; only then consider a controlled boot of
a clone for questions a static image cannot answer (and record that the
boot is of a copy).

### Encryption decision tree

| Situation | Route |
|---|---|
| BitLocker/LUKS/FileVault volume, system live and unlocked | Capture memory and a decrypted logical image now; image the ciphertext too if the case may outlive key availability |
| System live but locked | Memory capture may still be possible depending on platform and state; escalate the lock decision (wait for unlock vs seize ciphertext) to the authorising body and record it |
| System off, key available (escrow, recovery key, keyfile) | Image ciphertext, then decrypt a working copy with the key under custody; record the key's source, never the key value in general notes |
| System off, no key | Preserve the ciphertext image and the hardware (TPM state can be part of the key path); record that content examination is blocked and what would unblock it |
| Self-encrypting / OPAL drives and hardware RAID | Image through the original controller where the encryption is controller-bound; record controller model and configuration |

### Triage versus full image: the recorded trade

| Factor | Triage collection (KAPE/Velociraptor/UAC) | Full physical image |
|---|---|---|
| Time | Minutes to ~an hour | Hours on large media |
| Captures | The artefact set the targets name: hives, logs, execution artefacts, browser stores, $MFT, journals | Everything, including unallocated space, slack, and artefacts nobody listed |
| Misses | Unallocated content, carving targets, unknown-unknowns | Nothing on the media (within read errors) |
| Court posture | Defensible for the questions the targets cover; the target list is part of the method record | The default for contested matters |
| Rule | Acceptable when the question is bounded and the record says why | Required when deletion, carving, or unknown scope is in play |

## Deep-dive: super-timeline construction

The Techniques section gives the five-step method. This is the working
detail for a Plaso-based super-timeline, the form most large cases use.

### Pipeline

| Stage | Tool | Record in the notes |
|---|---|---|
| Collect | The forensic image, or a triage collection directory | Input item IDs and hashes |
| Extract | log2timeline.py <storage.plaso> <source> with an explicit parser selection | Parser list used (the default set, a preset such as win7, or a named list), Plaso version, any parser errors from the log |
| Inspect | pinfo.py <storage.plaso> | Event counts per parser and per source — the sanity check that the expected sources actually contributed |
| Filter/export | psort.py -o l2t_csv (or dynamic/jsonl) with a time window and filter expressions | The exact filter expression and window; filtering is an analytical act and belongs in the method |
| Review | Timesketch (shared, tagged) or Timeline Explorer / spreadsheet for small exports | Tagging vocabulary used (e.g. pivot, corroborated, explained) |

### Parser-selection judgement

- A kitchen-sink run over a full image can take many hours and produce
  tens of millions of events; on a triage collection the same parsers
  finish in minutes. Choose the input to fit the question.
- Name parsers explicitly when the default set omits a source the case
  needs (for example specific application or cloud-log parsers) and
  record additions.
- Plaso parser errors are not noise: a parser that failed on the EVTX
  set or the browser store is a limitation entry, with the fallback
  tool named (EvtxECmd, a dedicated SQLite parse).

### Working the timeline

1. Load only the window (alert time ± the case's justified margin).
2. Sort and group by pivot: account, host, process name, hash, file
   path, destination. Work one pivot to exhaustion before opening the
   next.
3. For each pivot, write the micro-narrative: first seen, the action
   chain, last seen, and the artefacts that carry each step — with the
   timestamp description preserved ("executed", "last written",
   "visited") rather than flattened to "happened".
4. Mark contradictions in place (tag, do not delete): a file executed
   before its recorded creation is a finding about timestomping or
   clock error, and the tag is how the next examiner finds it.
5. Export the relied-upon rows as the report's timeline appendix: the
   finding cites rows, the rows cite artefacts, the artefacts cite
   evidence items. That chain is the Path in Evidence → Finding → Path.

### Timestamp normalisation checklist

| Source | Native base | Conversion trap |
|---|---|---|
| NTFS / EVTX / registry FILETIME | 100 ns ticks since 1601-01-01 UTC | None if the parser is correct; hand-rolled conversions that drop the 11644473600-second offset are the classic failure |
| Chromium stores | Microseconds since 1601-01-01 | Same epoch family as FILETIME but microsecond units — a factor-of-ten error hides here |
| Unix / Linux logs, Firefox | Seconds or microseconds since 1970-01-01 UTC | Millisecond/microsecond unit confusion shifts events by orders of magnitude |
| macOS plist / Cocoa | Seconds since 2001-01-01 | 31-year error when read as Unix time |
| FAT32/exFAT | Local time, 2-second granularity (FAT write time), 10 ms creation field on exFAT | No timezone stored: the examiner supplies it from the device context and must say so |
| Syslog (traditional) | Local time, no year | Year inferred from file/rotation context; mark inferred |

## Deep-dive: anti-forensics detection

Recognition table first (under Techniques); this section is the
detection workflow: how the suspicion is tested rather than asserted.

### Detection workflow

1. Establish the expected-artefact baseline for the host class: which
   channels, journals, and execution artefacts a comparable healthy
   host of the same build holds, and their typical retention spans.
2. Measure the actual spans: earliest/latest per channel, USN journal
   earliest entry, $MFT record range, Prefetch file count and date
   range, SRUM span, VSS snapshot inventory.
3. Diff expectation against measurement. Every shortfall is a candidate
   finding with three standing explanations — never configured,
   retention/rollover, deliberate destruction — and the work is to
   separate them with evidence (policy artefacts for the first,
   size/rotation mathematics for the second, tool-execution artefacts
   and journal records for the third).
4. Hunt the destruction tooling itself: clearing and wiping leave
   execution evidence (Prefetch, Amcache, BAM, Sysmon, PowerShell
   logs) and journal evidence (the deletion of the .pf files, the
   vssadmin execution, the wevtutil invocation in command lines).
5. Recover around the damage: forwarded logs, VSS copies, memory,
   journals, and application-level logs (an AV/EDR console often holds
   the endpoint's process history independently of the endpoint).
6. Report the anti-forensic act as its own finding, with its own
   Evidence → Finding → Path triple, and state precisely which
   conclusions the damage weakens.

### Technique-specific tests

| Technique | Confirmatory tests |
|---|---|
| Timestomping | $SI vs $FN vs USN BASIC_INFO_CHANGE triple comparison; sub-second precision analysis ($SI values rounded to a clean second or to a copied donor file's exact value where neighbours show natural jitter); $LogFile residue of the original times |
| Log clearing | 1102/104 events; record-ID restart; channel file creation time after the incident start; SIEM copy continuity across the local gap |
| Secure wiping | Zero/random-filled unallocated runs inconsistent with TRIM behaviour for the media type; the wiper's execution stack; free-space size anomalies in $Bitmap vs expectations |
| Artefact deletion (Prefetch/.pf, SRUM, hives) | USN FILE_DELETE records for the artefact paths; $MFT inactive records for the artefact files; the deletion time clustering with other anti-forensic acts |
| Timestamp forgery in documents | Internal metadata vs filesystem times vs application logs; a document whose internal creation time postdates its claimed filesystem creation is internally inconsistent regardless of either clock |
| Alternate-stream and slack hiding | Enumerate all $DATA attributes per record; scan slack and ADS inventories against a same-build baseline; Zone.Identifier absence on a file the browser downloads table records is an inconsistency to explain |
| Encrypted-container concealment | Container-file artefacts (headers, recent-file references, mount-tool execution), pagefile/hibernation remnants of plaintext, cloud-sync metadata for the container's content names |

### What anti-forensics cannot erase

- Other hosts: authentication servers, proxies, IdPs, and peers hold
  their own records of the same acts.
- Forwarded telemetry: anything shipped off-host before the clearing
  survives the clearing.
- The act itself: destruction at scale is itself voluminous activity,
  and it timestamps itself in the journals it cannot reach without
  destroying the filesystem's consistency.
- Provider-side records in cloud cases: tenant-side deletion does not
  reach the provider's retained audit copies within their windows.

State these as recovery routes in the report, with what was actually
obtained — not as a general claim that "everything is recoverable".

## Deep-dive: chain of custody and court-grade documentation

### The custody record, field by field

| Field | Standard |
|---|---|
| Item ID | Unique, case-prefixed, never reused; sub-items (images, exports, carved files promoted to evidence) get their own IDs linked to the parent |
| Description | What the item is in physical/logical terms: make, model, serial for media; filename, format, source path for files |
| Source | Where it came from: seized from, exported by, provided by — with the providing party named |
| Acquired by / at | Person, date, time with time zone, location |
| Method | Tool and version, write-blocking used, format produced |
| Hash | SHA-256 at acquisition; the verification history (each re-verification with date and result) is part of the record |
| Seal / storage | Seal number for physical items; storage location and access conditions for all items |
| Transfers | Every movement: released by, received by, date/time, purpose, condition on receipt, hash verified on receipt (yes/no + value match) |
| Access log | Every examination access to an original (working copies are the norm; original access is exceptional and justified) |
| Disposition | Return, retention, or destruction, with authority and date |

### Documentation habits that survive cross-examination

- Contemporaneous notes: written during the work, timestamped, and
  preserved unedited; corrections are additions, not rewrites.
- Negative results are recorded: "parser X run against item Y produced
  no records for Z" is a fact a reviewer needs and a memory the examiner
  will lose.
- Every tool claim is reproducible: name, version, source, settings,
  and the validation basis (CFTT result, known-image test, or second-
  tool agreement) are on record.
- Photographs of physical state (connections, screens, seals, serial
  plates) are evidence items with hashes, not illustrations.
- The report distinguishes the examiner's observations from information
  provided by others, and names the provider of any fact not personally
  observed.
- Retention and disclosure duties are calendared at case opening:
  legal hold expiry, retention-policy destruction dates, and any duty
  to disclose method material to an opposing party.
- Where the jurisdiction applies a reliability standard to expert
  method (testability, known error rates, peer review, standards
  compliance — the Daubert factors in US federal practice, and
  analogous duties of the expert to the court in many other systems),
  the method section of the report is written to answer those factors
  explicitly: validated tools, stated error sources, standard process
  (SP 800-86 / ISO 27037), and reproducible paths.

### Common custody failures

| Failure | Consequence |
|---|---|
| Hash taken days after acquisition | The interval is unprovable; every later verification inherits the gap |
| Working from the only copy | Analysis risk becomes evidence risk; a tool fault can destroy the record |
| Unlogged "quick look" at original media | A custody gap that opposing review will find and weight |
| Custody form reconstructed at the end | Times and sequences will be wrong in detail; contemporaneous logs are the only cure |
| Commingled cases on one destination drive | Cross-case contamination claims; use per-case media or per-case encrypted containers with separate registers |

## Deep-dive: triage tooling in practice

### KAPE

KAPE (Kroll Artifact Parser and Extractor) separates collection from
processing:

| Concept | Meaning |
|---|---|
| Target | A definition of what to collect: file paths (with wildcards), registry keys, and artefacts, grouped by category in the community KapeFiles repository (for example filesystem, registry, EVTX, browser, and application target groups) |
| Module | A processing definition: a program to run over collected files, with its command line — the Zimmerman tools and other parsers ship as modules |
| Compound target/module | Named sets run together (for example a standard triage target set) — the compound definition used is part of the method record |
| Output discipline | KAPE copies with metadata preserved and can hash on collection; the target list is the collection's scope statement |

Working rules:

- Record the exact targets and KapeFiles version/commit used; "ran
  KAPE" is not a method.
- KAPE runs on a live system or against a mounted image; the route
  changes what is reachable (live: locked files need VSS handling —
  KAPE can leverage shadow copies; mounted image: no live state).
- A KAPE collection is a triage product: it does not contain
  unallocated space. Findings that need carving need the image.

### Velociraptor

Velociraptor's model is VQL (Velociraptor Query Language) artefacts
run by an agent, or packaged into an offline collector for a single
host.

| Artefact family (examples) | Use |
|---|---|
| Windows.System.Pslist / process and service artefacts | Live process/service state with hashes and command lines |
| Windows.EventLogs.* and Sigma-driven event artefacts | Targeted EVTX collection and hunting |
| Windows.Forensics.* family (Prefetch, Amcache, SRUM, USN, $MFT-oriented and timeline artefacts) | Parsed artefact collection at fleet scale |
| Windows.Registry.* and NTFS artefacts | Keyed registry and filesystem collection, including from offline images via accessor configuration |
| Generic.File / glob-based collection | Named-file acquisition with hashes |
| Server-side hunts and flows | The same artefacts across a fleet, with results centralised — the hunt output is itself an evidence set: record the hunt definition and its parameters |

Working rules:

- An offline collector is a self-contained binary plus a configuration
  naming the artefacts and parameters; archive the collector and its
  config hash with the case — they are the method.
- Fleet hunts widen scope fast; confirm the hunt's target set matches
  the authorised scope before launch, and record it.
- VQL is readable method: export the artefact definitions used into
  the case notes rather than paraphrasing them.

### Autopsy and Sleuth Kit workflow

| Stage | Practice |
|---|---|
| Case and data source | Add the image as a data source; record the image hash Autopsy computes and compare it to the acquisition hash |
| Ingest modules | Select deliberately: file-type identification, hash lookup (known-good NSRL-style sets and case hash sets), keyword search, EXIF, embedded-file extraction, and the artefact modules relevant to the case. Record the module list — ingest selection is method |
| Review | Timeline view for orientation, keyword/artefact results for pivots; tag items of interest — tags and comments are part of the working record and exportable |
| Reporting | Autopsy's report is a working product; the evidential report still follows Evidence → Finding → Path and cites Autopsy item identifiers |
| Sleuth Kit underneath | fls/icat/istat/blkcat remain the manual check: when Autopsy and a finding disagree, drop to the TSK layer and read the structures directly |

### Memory as a disk-adjacent source (boundary with the memory skill)

This skill treats memory images as evidence items (acquired in the
volatility workflow, hashed, registered). Analysis method belongs to
the companion memory-forensics skill; the disk-side duties here are:

- Acquire before shutdown whenever the live/dead decision allows.
- Register the memory image with its own item ID and hash, and record
  the acquisition tool and the system's running state.
- Mine the memory result back into the host timeline: process creation
  times, network connections with owning processes, and in-memory log
  or cache state are timeline rows with the memory item as their
  evidence source.

## Worked case: workstation intrusion, end to end

A synthetic but structurally faithful walkthrough. Every artefact,
event ID, and tool behaviour named is real; the names, times, and
hashes are illustrative placeholders, marked as such, and no real
person or organisation is described.

Scenario: at 09:12 UTC on a Tuesday, the organisation's mail gateway
flags an outbound message pattern from workstation WS-4471. The user
reports having opened an invoice attachment the previous afternoon.
Authorisation: the employer's incident-response engagement covers the
workstation, the user's mailbox, proxy and IdP logs, and the M365
tenant audit log for a 14-day window. Litigation is possible; handling
level is set to full evidential.

### Phase 0–1: authorise, triage

| Time (UTC) | Action | Record produced |
|---|---|---|
| 09:20 | Authorisation gate completed; case ID assigned; scope and exclusions written | Case record v1 |
| 09:26 | WS-4471 found powered on, at the Windows lock screen, network-connected | Photographs; live/dead state note |
| 09:27 | Clock check: workstation clock +3 s against the reference time source; time zone UTC+1 (DST in force) | Clock-offset note: +3 s, offset recorded for timeline correction |
| 09:28 | Preservation requests sent: IdP sign-in logs, proxy logs (14 days), M365 unified audit export, mail-gateway logs | Request log with ticket references |

### Phase 2: acquire

| Step | Action | Result |
|---|---|---|
| 1 | Memory image with WinPmem to external media | Item EV-02, SHA-256 recorded at acquisition |
| 2 | Velociraptor offline collector (process, network, event-log, and forensics artefact sets) run from known-good media | Item EV-03 (collector output), collector config archived |
| 3 | Shutdown, SSD removed, imaged through a hardware write-blocker to E01 with Guymager-equivalent verification on the bench station | Item EV-01 (source SSD, sealed), EV-04 (E01 image, acquisition hash verified with ewfverify) |
| 4 | Working copy created; hash re-verified before examination | Custody entries for each step |

Note recorded at the time: the SSD's powered idle window between
seizure and imaging was 41 minutes; deleted-data expectations were set
accordingly (TRIM), and this is stated later in Limitations.

### Phase 3: examine — artefact pulls

Triage collection parsed with KAPE modules (Zimmerman suite), EVTX
hunted with Hayabusa and hand-verified, $MFT/$J parsed with MFTECmd,
browser stores parsed offline, SRUM with SrumECmd.

Key raw observations (illustrative values):

| # | Artefact | Observation |
|---|---|---|
| O1 | Outlook/attachment trail + $UsnJrnl | `Invoice_Q3.pdf.exe` created in Downloads at 15:42:07 the prior day (FILE_CREATE record), deleted at 15:47:52 (FILE_DELETE record) |
| O2 | Prefetch | INVOICE_Q3.PDF.EXE-<hash>.pf: run count 1, last run 15:42:11; filename strings reference a DLL in %TEMP% and the eventual payload path |
| O3 | Amcache | Entry for the same path with SHA-1 (illustrative) matching the payload hash later carved from unallocated space |
| O4 | BAM | The payload path recorded under the user's SID, last-run FILETIME 15:43:02 |
| O5 | Sysmon (deployed on this fleet) | Event 1 at 15:42:11: the dropper spawns a scripting host; Event 3 at 15:43:05: outbound connection to a rare external address; Event 11: payload file created in a %APPDATA% subfolder |
| O6 | Security EVTX | 4624 Type 10 (RDP) at 02:14 the following night from an internal jump host, Logon ID recorded; 4672 for the same Logon ID; 4634 at 02:51 |
| O7 | System EVTX | 7045 at 02:19: a service installed whose ImagePath points to a PsExec-style binary in the staging folder |
| O8 | SRUM | The payload process shows ~480 MB sent in the 02:00–03:00 hour for the interactive user (illustrative figure) |
| O9 | Proxy logs | HTTPS sessions from WS-4471 to the same rare address across 02:05–02:47, total bytes consistent with O8's magnitude |
| O10 | $MFT / $I30 | A staging folder (created 15:44, deleted 03:02) recovered from $I30 slack; its name appears in shellbags under the user's profile |
| O11 | Shellbags | The staging folder was browsed in Explorer under the user's profile at 15:45 |
| O12 | VSS | No snapshots present; System EVTX shows snapshot deletion activity at 03:01, and the USN journal records the vssadmin execution window; Prefetch holds a VSSADMIN.EXE entry with a matching run time |
| O13 | Security EVTX gap | Record IDs restart at 03:03; the new file's first record is a 1102 naming the RDP session's account |
| O14 | M365 audit log | MailItemsAccessed burst from the user's mailbox at 02:31–02:44 from an IP consistent with the organisation's VPN egress; a new inbox rule created at 02:36 forwarding messages matching finance terms to an external address |
| O15 | Browser stores | The invoice message was opened in webmail; the downloads table records the attachment download (source URL, target path, times) agreeing with O1 within the clock offset |
| O16 | $SI/$FN comparison | The payload file's $SI creation time reads three weeks before the incident; its $FN creation time is 15:43:01, and the USN journal holds a BASIC_INFO_CHANGE for it at 15:43:04 |

### Phase 4: analyse — findings as Evidence → Finding → Path

| Finding | Grade | Path (compressed) |
|---|---|---|
| F1: The infection vector was the emailed attachment, executed by the user at 15:42 | Corroborated | O15 (download) + O1 (file create) + O2 (Prefetch run) + O5 (Sysmon process tree) agree within the +3 s clock correction |
| F2: The payload executed and persisted in %APPDATA% under the user's context | Corroborated | O2 filename strings + O4 (BAM, per-SID) + O5 Event 11 + O3 (Amcache SHA-1 joins the carved payload) |
| F3: An operator returned over RDP at 02:14–02:51 and installed a remote-execution service | Corroborated | O6 session table (Logon ID joins 4624/4672/4634) + O7 (7045 ImagePath) + O10 (staging folder lifetime) |
| F4: Roughly half a gigabyte left the workstation in the 02:00 hour toward one rare destination | Corroborated | O8 (SRUM hourly aggregate) + O9 (proxy byte counts) + O5 Event 3 (process-to-connection join) — the finding is stated at hourly granularity because that is what SRUM supports |
| F5: The user's mailbox was accessed and a forwarding rule created during the same window | Corroborated | O14 audit events; the rule creation and the access burst share the session window; stated as mailbox-level facts, with the operator-attribution labelled inference |
| F6: Anti-forensic cleanup occurred at 03:01–03:03: snapshots deleted and the Security log cleared | Corroborated | O12 (VSS deletion trail + VSSADMIN Prefetch) + O13 (1102 + record-ID restart) |
| F7: The payload's $SI timestamps were forged to appear three weeks old | Single-source class, structurally strong | O16 triple comparison ($SI vs $FN vs USN BASIC_INFO_CHANGE); worded as timestamp manipulation of that file, with the tool unnamed — no artefact identifies which timestomping tool ran |
| F8 (rejected): "The user staged the data themselves during the day" | Contradicted | The transfer window (F4) sits inside the RDP session (F3), not the user's daytime session; shellbag browsing (O11) shows the folder was opened in Explorer at 15:45 — recorded as user curiosity after the drop, an alternative considered and weighed, not hidden |

Attribution language in the report: the artefacts establish machine,
account, and session facts. The sentence "the attacker" is used only as
"the operator of the RDP session"; tying that session to a named person
is stated as outside what this evidence establishes.

### Phase 5: report and limitations

Limitations written into the report:

- The Security log before 03:03 survives only in part (forwarded copy
  retrieved from the SIEM covered 15:00 onward; the 00:00–15:00 span of
  that channel is unavailable, and the gap is stated).
- Deleted-file content recovery from the SSD was partial (TRIM; 41-minute
  powered window) — the payload was recovered from unallocated space and
  matched by Amcache SHA-1, but two staging-folder files were recovered
  as journal records only (existence proven, content not).
- SRUM granularity bounds F4 to the hour; the proxy provides the finer
  timing, and the finding cites both rather than overstating SRUM.
- The mailbox finding relies on the tenant audit log as produced by the
  provider; the export parameters are recorded in the method section.

### Phase 6: close

Originals re-hashed at handover (EV-01, EV-02, EV-04 verified), custody
transferred with signatures, retention set per the legal hold, and the
lessons-learned entry written: Sysmon coverage and log forwarding were
what made F3–F6 provable; the workstation's VSS and channel sizes were
irrelevant once forwarding existed — the defensive change that mattered
was already half-deployed, and the case is the argument for finishing it.

### What the walkthrough demonstrates

| Habit | Where it appears |
|---|---|
| Preserve before analysing | Memory and triage before the disk image; remote logs requested in the first hour |
| Presence worded as presence | Amcache used as a hash join (O3), never as the execution claim |
| Execution stack | Prefetch + BAM + Sysmon + Amcache for F1/F2 |
| Sessions joined on IDs, not times | F3 built on Logon ID |
| Volume claims at the granularity the source supports | F4 |
| Anti-forensics as its own finding | F6, with recovery routes (SIEM copy) named |
| Alternatives recorded, including a rejected one | F8 |
| Limitations that change conclusions are stated | Phase 5 list |

## Self-check

- [ ] Authorisation gate completed and recorded before any active step: target, scope, permission evidence, exclusions, stop conditions.
- [ ] Case record states the question, the time window, the time base, and the evidence-handling level.
- [ ] Clock offset and time zone recorded for every source system.
- [ ] Volatile evidence captured first, or the decision not to is recorded with its maker and reasoning.
- [ ] All imaging done through write-blocking appropriate to the handling level, with read errors logged by offset.
- [ ] SHA-256 recorded at acquisition for every item and re-verified at transfer, per session, and at handover.
- [ ] Custody log has no gaps: every acquisition, transfer, and access is attributable.
- [ ] Analysis performed only on verified working copies; originals untouched since acquisition.
- [ ] Execution claims use corroborated sources, and presence-level artefacts (ShimCache, Amcache) are worded as presence.
- [ ] Load-bearing timestamps cross-checked ($SI vs $FN, journals, independent logs) and normalised to UTC with offsets stated.
- [ ] PCAP provenance, capture point, and capture filters recorded; objects exported from captures are hashed as evidence items.
- [ ] Logging baseline established before any argument from missing logs.
- [ ] Every finding is written as Evidence → Finding → Path with a corroboration grade and alternatives considered.
- [ ] Limitations section names missing evidence and its effect on conclusions.
- [ ] Load-bearing tool results reproduced with a second tool or manual check.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Standards and official guidance (primary sources, highest weight):

- NIST SP 800-86, Kent, Chevalier, Grance, Dang, *Guide to Integrating Forensic Techniques into Incident Response*, NIST, 2006 — four-phase forensic process (collection, examination, analysis, reporting); data sources: files, operating systems, network traffic, applications.
- NIST SP 800-61 Rev. 2, Cichonski et al., *Computer Security Incident Handling Guide*, NIST, 2012; and SP 800-61 Rev. 3, NIST, 2025 (CSF 2.0 Community Profile) — incident-response lifecycle, evidence handling and chain-of-custody expectations (RS.AN-06/RS.AN-07 in Rev. 3).
- RFC 3227, Brezinski and Killalea, *Guidelines for Evidence Collection and Archiving*, IETF BCP 55, 2002 — order of volatility (section 2.1), collection transparency, chain of custody (section 4.1).
- ISO/IEC 27037:2012, *Guidelines for identification, collection, acquisition and preservation of digital evidence* — DEFR/DES roles; auditability, repeatability, reproducibility, justifiability. Companion standards: ISO/IEC 27041 (method assurance), 27042 (analysis and interpretation), 27043 (investigation principles and processes).
- SWGDE, *Best Practices for Computer Forensic Acquisitions* and related best-practice documents (swgde.org) — write-blocking, bit-stream imaging to raw/E01/AFF formats, hashing and documentation.
- NIST Computer Forensics Tool Testing (CFTT) programme reports — federated test results for write-blockers and imaging tools.
- Brian Carrier, *File System Forensic Analysis*, Addison-Wesley, 2005, and The Sleuth Kit documentation — filesystem-layer model underlying $MFT, journal, and bodyfile analysis.

Practitioner knowledge bases and course research:

- SANS DFIR — FOR500 (Windows forensic analysis) artefact and timestamp poster material; FOR508 (advanced incident response) timeline method, $UsnJrnl/$LogFile retention behaviour, and "Hunt Evil" execution-evidence guidance, as reflected in SANS DFIR blog case write-ups (including the SANS DFIR blog on detecting timestamp manipulation via $FILE_NAME versus $STANDARD_INFORMATION).
- Eric Zimmerman tool documentation and KapeFiles repository (GitHub, Apache-2.0 for the community target/module files) — per-artefact parser behaviour for MFTECmd, EvtxECmd, PECmd, AmcacheParser, AppCompatCacheParser, RECmd, LECmd, JLECmd, SBECmd, SrumECmd, WxTCmd, and Timeline Explorer.
- GIAC GCFA research, e.g. Knutson, *Filesystem Timestamps: What Makes Them Tick?* — NTFS/FAT timestamp behaviour across operations (copy, move, rename).
- Windows DFIR field references maintained by practitioners (2025–2026 updates covering BAM/DAM retention, SRUM aggregation, Windows 11 PCA records, and the stricter presence-versus-execution reading of ShimCache) — used as indexes to artefact behaviour and cross-checked against the tool documentation above.

Tool documentation (behaviour cited from the projects themselves):

- Volatility Foundation, Volatility 3 documentation (volatility3.readthedocs.io) — referenced here for memory as an evidence source; method is in the companion memory skill.
- log2timeline/Plaso documentation and repository (Apache-2.0) — log2timeline.py, pinfo.py, psort.py, psteal.py and the .plaso storage model.
- Google Timesketch documentation and repository (Apache-2.0).
- Velocidex, Velociraptor documentation and repository (AGPLv3), and WinPmem repository — VQL artefact collection and offline collectors.
- Wireshark/tshark documentation — capinfos, -z statistics (io,phs; conv; endpoints; follow), display filters, and --export-objects behaviour.
- libewf documentation — EWF/E01 acquisition, verification, and mounting.
- Yamato Security, Hayabusa (GPLv3), and WithSecure Labs, Chainsaw (GPLv3) — Sigma-based EVTX hunting and timeline output.
- DFIR-IRIS documentation — case and evidence management with per-item SHA-256.
- Bruce Nikkel, *Practical Forensic Imaging*, No Starch Press — open-tool imaging, write-blocking, and verification practice.


Verified entry points for the primary sources named above
(added so every load-bearing claim can be traced to its publisher):

- NIST — SP 800-86, Guide to Integrating Forensic Techniques into Incident Response. Four-phase forensic process and data-source guidance. https://csrc.nist.gov/pubs/sp/800/86/final
- NIST — SP 800-61 Rev. 3, Incident Response Recommendations and Considerations. CSF 2.0-aligned IR lifecycle and evidence handling. https://csrc.nist.gov/pubs/sp/800/61/r3/final
- IETF — RFC 3227: Guidelines for Evidence Collection and Archiving. Order of volatility and chain of custody (BCP 55). https://www.rfc-editor.org/rfc/rfc3227
- NIST — Computer Forensics Tool Testing Program (CFTT). Federated test results for imaging and write-blocking tools. https://www.nist.gov/itl/ssd/software-quality-group/computer-forensics-tool-testing-program-cftt
- The Sleuth Kit — Documents. Filesystem-layer analysis tools and bodyfile format. https://www.sleuthkit.org/sleuthkit/docs.php
- Volatility Foundation — Volatility 3 documentation. Memory-forensics framework and plugin reference. https://volatility3.readthedocs.io/
- Eric Zimmerman — Tools documentation (KapeFiles). Per-artefact parser behaviour for the EZ tool suite. https://github.com/EricZimmerman/KapeFiles
- SWGDE — Documents. Computer forensic acquisition best practices. https://www.swgde.org/documents
- Plaso — log2timeline documentation. Timeline extraction and storage format. https://plaso.readthedocs.io/
- MITRE ATT&CK — Matrix: Enterprise. Technique framing for artefact-to-behaviour mapping. https://attack.mitre.org/matrices/enterprise/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

digital-forensics - disk image triage without specialist suites.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/digital_forensics.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py digital-forensics --help
```

Sinopsis: `usage: digital_forensics [-h] [--limit LIMIT] [--max-per-type MAX_PER_TYPE] [--show SHOW] [--extract EXTRACT] [--out OUT] [--evidence EVIDENCE] image`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py digital-forensics memory.raw
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py digital-forensics --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--limit LIMIT` | — |
| `--max-per-type MAX_PER_TYPE` | — |
| `--show SHOW` | — |
| `--extract EXTRACT` | folder untuk menyimpan hasil carve |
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
