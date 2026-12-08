---
name: digital-forensics
description: Preserve, image, and analyse digital evidence to an evidential standard — disk, filesystem, Windows and Linux artefacts, logs, PCAP, and timelines — for authorised investigations and incident response.
---

# Digital Forensics

Preserve evidence first, analyse copies second, and build a corroborated, time-ordered account of what happened that another examiner can reproduce.

## Overview
Level: Operator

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

No active step — no imaging, no live capture, no log export, no mounting
of another person's data — happens before the authorisation gate below is
completed and recorded.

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

The workflow follows SP 800-86 (collection, examination, analysis,
reporting) with an authorisation and a preservation phase made explicit,
because in practice those are where cases are lost.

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

Tooling is chosen for documented behaviour and independent verifiability,
not familiarity. Prefer tools whose output another examiner can reproduce
with a different tool (ISO/IEC 27037 reproducibility). Record name,
version, and source for every tool used; validate tools on known test
images before casework (the NIST Computer Forensics Tool Testing
programme, CFTT, publishes test results for write-blockers and imaging
tools).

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

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
