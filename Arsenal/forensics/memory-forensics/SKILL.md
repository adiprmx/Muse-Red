---
name: memory-forensics
description: Acquire and analyse volatile memory to an evidential standard — RAM capture trade-offs, Volatility-style process, injection, network, and credential-artefact analysis, recovery, and memory timelines — for authorised investigations.
---

# Memory Forensics

Capture RAM once, correctly, before it disappears — then rebuild the running system from the image by listing and scanning, and corroborate every claim across independent memory structures.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Memory forensics is the acquisition and analysis of volatile memory (RAM)
and the state it holds: running and exited processes, loaded modules and
drivers, open handles and files, network connections, registry data as it
existed in memory, injected and fileless code, encryption keys, and
fragments of files, commands, and credentials that may never have been
written to disk.

> **The principle:** It exists because the disk is an incomplete record. A perfectly imaged disk can be an encrypted volume whose key exists only in RAM, an implant that ran entirely in memory and left no file, or a set of logs that stop before the interesting ten minutes. Memory is where the live system told the truth about itself.

The discipline has two halves, and they are not equally forgiving:

| Half | Property |
|---|---|
| Acquisition | Performed once, on a running, changing system, with a tool that itself occupies memory. It cannot be repeated after power-off and cannot be made perfect — only documented, minimised in footprint, and hashed. |
| Analysis | Performed offline, on the image, as many times as needed, with independent plugins cross-checking the same structures. This half is fully repeatable and is where rigour is won. |

Foundational concepts, from the acquisition-soundness research literature
(Vomel and Freiling, 2012, as evaluated in Gruhn and Freiling, DFRWS EU
2016, *Evaluating atomicity and integrity of correct memory acquisition
methods*):

| Term | Meaning |
|---|---|
| Atomicity | How close the image is to a single instant in time. A capture taken over minutes from a running system is a smear across time, not a snapshot (see smear, under Techniques). |
| Integrity (of acquisition) | How little the act of acquiring changed the memory being acquired. Every software acquirer runs in the memory it images; the question is how much it overwrote and whether that is documented. |
| Correctness | Whether the bytes in the image are the bytes that were in RAM at the address claimed — the property broken by rootkits that feed false data to acquisition drivers, and by failing hardware. |

Process anchors: memory work follows the same collection, examination,
analysis, and reporting process as NIST SP 800-86, the same order of
volatility as RFC 3227 (memory sits in the second tier, immediately after
registers and cache), and the same identification/acquisition/preservation
discipline as ISO/IEC 27037. This skill covers only what is specific to
volatile memory; general evidence handling is assumed and restated only
where memory changes it.

What memory forensics is not:

- It is not a substitute for disk forensics. Memory shows a moment;
  disk shows history. Most findings need both.
- It is not live response. Running commands on the suspect host (ps,
  netstat, Task Manager) shows the system's own, possibly subverted,
  view and changes the memory you came for. Live triage has its place —
  recorded, minimal, and before capture only when capture is impossible
  or a decision must be made in seconds.
- It is not credential harvesting. Credential material recovered from an
  image is evidence about the incident. Extracting and reusing it is a
  separate act needing its own authorisation (see Authorization & scope).

## When to use

Use this skill when any of the following is true:

- A system is running and may be compromised, and it will be shut down,
  rebuilt, or returned to service — capture first, because the decision
  to power off is irreversible for RAM.
- Malware is suspected to be fileless, injected, or hollowed, or a
  process visible on disk does not explain observed network activity.
- Full-disk or volume encryption is in play and keys may be resident.
- Network connections, logged-on sessions, or running processes at a
  specific moment are themselves evidence (the disk holds none of these
  completely).
- A rootkit is suspected and the operating system's own process and
  module lists cannot be trusted.
- Deleted-but-running executables, in-memory-only configuration, C2
  addresses, or unpacked/decrypted payloads are sought.
- A crash dump, hibernation file, or virtual-machine memory file already
  exists and must be analysed as memory evidence.

Do not reach for memory capture when:

- The system is already off. Do not power it on to "get the RAM" — that
  RAM is gone, and booting destroys disk evidence. Analyse the disk,
  including pagefile, hibernation file, and crash dumps, which are the
  surviving partial memory records.
- Capture would violate the authorisation or a lawful-surveillance
  constraint, or the tool risk (an unsigned driver on a fragile
  production server) outweighs the evidence value — record the decision
  and its maker instead.
- The question is purely historical ("what happened last month"). Memory
  answers "what was true at capture"; history lives on disk and in logs.

Decision table at the scene:

| Situation | Memory decision |
|---|---|
| Live, compromised, encryption mounted | Capture RAM before any shutdown or dismount; this may be the only route to both the live state and the disk keys. |
| Live, compromised, no encryption | Capture RAM first if authorised and tooling is staged; then image disk. |
| Live but capture tooling unavailable | Record live state minimally with known-good tools (connections, processes, sessions), note the loss, and prioritise getting tooling over improvising with untrusted on-host utilities. |
| Virtual machine | Prefer a hypervisor snapshot/suspend: the resulting memory file is the closest practical capture to atomic and does not run code inside the guest. |
| Already crashed | Preserve the crash dump (MEMORY.DMP / kernel dump) and pagefile with the disk image; do not let a reboot overwrite them. |
| Hibernated or sleeping | Preserve hiberfil.sys with the disk image; a resumed-then-captured RAM is a different, later state — record which you have. |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** The authorisation gate is completed and recorded before any active step.
> Memory capture is an active step: it executes code and loads a driver on
> the target, so it needs explicit cover, not an assumption.

Record before capture:

| Field | Record exactly |
|---|---|
| Authorising person/body | Name, role, and basis of authority over the system and its users' data. |
| Target | Hostname, asset/serial identifier, owner/user, location, and the business or investigative reason this host's memory is in scope. |
| Permitted actions | Live capture (named tool), hypervisor snapshot, crash-dump collection, transport of the image, analysis, and — separately and explicitly — whether credential artefacts may be extracted, and whether they may be tested or used (default: neither). |
| Exclusions | Users, applications, or data classes out of scope; memory inevitably contains unrelated users' data on shared systems (terminal servers, VDI) — record how out-of-scope material will be handled and minimised. |
| Permission evidence | Ticket, signed form, engagement reference, or order; where filed; date/time received. |
| Operational constraints | Change windows, production fragility, vendor/support limits on loading drivers, EDR allow-listing needed for the capture driver. |
| Stop conditions | System instability during capture, evidence of a different in-scope-exceeding matter, or loss of authority — each halts capture and escalates. |

Memory-specific rules:

- Work only on images from systems the authorising body is authorised to
  have examined. An image received from a third party needs its
  provenance and their authority recorded before analysis.
- Chain of custody starts at the capture command: who ran it, from what
  media, at what time (with zone), with what tool version, writing to
  what destination. The image is hashed at capture or immediately after.
- Memory images are among the most sensitive evidence classes: they
  routinely contain passwords, private keys, personal communications,
  and session tokens for uninvolved services. Store them encrypted or in
  access-controlled evidence storage, log access, and never copy them to
  general-purpose shares or analyst laptops outside the case controls.
- Credential artefacts are reported as evidence (existence, location,
  associated account/process, hash values where the report's handling
  rules allow). Plaintext secrets do not go into general reports,
  tickets, or chat. Where a report must carry a secret for a defined
  recipient, it travels by the case's secure channel, not in the body.
- Do not use a recovered credential, key, or token to access any system
  unless that use is separately authorised and recorded. Finding a key
  in RAM authorises examining the already-acquired disk image it belongs
  to only where decryption of that image is within the recorded scope.

## Workflow

```mermaid
flowchart LR
    A["1 · Authorise, stage, prepare"] --> B["2 · Capture"] --> C["3 · Verify and set up analysis"] --> D["4 · Build the system model"] --> E["5 · Hunt"] --> F["6 · Timeline and correlate"] --> G["7 · Report and retain"]
```

### Phase 0 — Authorise, stage, prepare

1. Complete the authorisation gate above.
2. Stage validated tooling on external media: capture tool (tested on
   the same OS build where possible), hashing tool, write-protected
   destination with space for at least the size of physical RAM plus
   pagefile if it will be collected too.
3. Record the pre-capture state: system time versus a trusted source
   (offset and zone), uptime, logged-on users if visible without
   intrusive action, and whether encryption is mounted.
4. Decide the capture method from the trade-off table under Techniques,
   and record why (software capture, hypervisor snapshot, crash dump,
   hibernation/pagefile only).
5. Anticipate defences: EDR may block the capture driver; Secure Boot
   and driver-signature enforcement may refuse unsigned drivers; record
   any allow-listing arranged, and by whom.

### Phase 1 — Capture

1. Minimise footprint: run the capture tool from external media, write
   the image to external or network destination — never to the target's
   own disk if avoidable (writing gigabytes to the evidence disk
   overwrites unallocated space and pagefile content).
2. Capture RAM before other live-response actions. Every command run
   first allocates memory and evicts or overwrites what you came for.
3. Record: tool and version, exact command/options, start and end times
   (with zone), destination path, image size, operator, and any errors
   or warnings the tool emitted.
4. Hash the image immediately (SHA-256) and record the digest in the
   custody record. State honestly what the hash proves: integrity since
   capture — not that the image is an atomic snapshot.
5. Collect the companions in the same visit where in scope: pagefile/
   swap, hibernation file, crash dumps, and the disk image (or its
   triage collection). Paged-out memory is invisible to RAM-only
   analysis; Volatility-style translation fails silently on pages that
   exist only in the pagefile unless the pagefile is supplied.
6. If capture fails or is partial, record exactly that: bytes expected
   versus obtained, the tool's error, and what was done instead. A
   documented partial capture is usable evidence; an undocumented one is
   a future argument.

### Phase 2 — Verify and set up analysis

1. Re-verify the image hash on the analysis workstation before work and
   record the verification. Analyse a working copy where the tooling or
   filesystem requires write access to a container (e.g. AFF4 handling).
2. Identify the image: operating system, version/build, architecture,
   capture format. In Volatility 3 this is the windows.info / banners
   step; the framework's automagic should confirm, not be assumed.
3. Resolve symbols before trusting any structured output:
   - Windows: Volatility 3 builds an Intermediate Symbol File (ISF) from
     Microsoft PDBs, downloading from the Microsoft symbol server when
     online; for offline labs, pre-stage symbol packs or build ISFs with
     the bundled pdbconv tooling and run with --offline.
   - Linux: no symbol server exists. The ISF must match the kernel
     banner in the image exactly — build it with dwarf2json from the
     debug kernel (vmlinux with DWARF) for that exact version, or use a
     community ISF collection (e.g. the volatility3-symbols project) and
     verify the banner match yourself.
   - macOS: ISF from the kernel's debug kit for the exact build, via
     dwarf2json's mac mode.
4. Record framework version, symbol source, and image hash in the
   analysis notes. Plugin names and availability change between
   Volatility releases — check the installed version's --help rather
   than trusting any guide, including this one.

### Phase 3 — Build the system model

Run the orientation set first, in this order, before hunting:

1. Image info and kernel/symbol confirmation.
2. Process listing by traversal (pslist) and by scanning (psscan);
   reconcile the two before anything else.
3. Process tree (pstree) with command lines (cmdline) and per-process
   environment where relevant.
4. Network state: netstat (traversal) and netscan (scan), reconciled
   the same way.
5. Loaded modules/drivers by traversal and scan (modules/modscan on
   Windows; lsmod equivalents on Linux).
6. Registry hives present in memory (hivelist) where Windows registry
   state at capture time matters.

The output of this phase is a baseline model: what was running, owned by
whom, started when, talking to what. Anomalies are defined against this
model, not against intuition.

### Phase 4 — Hunt

1. Injection and hollowing: malfind-class scanning, VAD review,
   ldrmodules cross-view, thread analysis (see Techniques).
2. Hidden artefacts: every list-versus-scan delta (processes, modules,
   connections, files) is a lead to resolve, not a conclusion.
3. Handles and files: open files, mutants/mutexes, registry keys held by
   suspect processes; filescan for file objects including deleted-but-
   open files.
4. Content recovery: strings and YARA over the image and over dumped
   process memory; carve files from process dumps and filescan offsets.
5. Credential and key artefacts: only as authorised in Phase 0, from
   the structures listed under Techniques, recorded as evidence.
6. Kernel tampering: SSDT/IDT/syscall-table and callback checks on the
   platforms that support them; driver anomalies from Phase 3.

### Phase 5 — Timeline and correlate

1. Extract every timestamped structure the image offers (process create/
   exit, connection creation, registry last-write in memory, bash
   history times where present, shimcache-in-memory entries).
2. Normalise to UTC, apply the recorded clock offset, and merge with the
   disk/log timeline as one argument with two source classes.
3. Resolve conflicts explicitly: memory says a process existed that disk
   logs never mention (common — process creation is often unlogged), or
   a connection existed that the firewall denies (check capture vantage
   and NAT before claiming either is wrong).

### Phase 6 — Report and retain

1. Report in Evidence → Finding → Path form (see Evidence & reporting),
   with capture conditions and smear/atomicity limits stated.
2. Retain the image under the case's custody and sensitivity rules;
   record any destruction. Memory images do not get quietly deleted at
   case end and do not get kept "just in case" — the retention decision
   is recorded either way.

## Techniques

### How memory is organised, as much as analysis needs

| Concept | Working meaning |
|---|---|
| Physical vs virtual memory | RAM is physical; each process sees a virtual address space. The CPU translates virtual to physical through page tables rooted at the process's page-table base (DTB, the CR3 value on x86-64). Volatility performs the same translation in software. |
| Pages and paging | Memory moves in pages (typically 4 KiB). Pages not recently used may be evicted to the pagefile/swap. A RAM-only image therefore has holes by design; supplying the pagefile lets the framework resolve those virtual addresses. |
| Kernel structures | The kernel tracks processes, threads, modules, handles, and connections as structured objects in kernel memory (on Windows, _EPROCESS, _ETHREAD, handle tables, and linked lists anchored at symbols such as PsActiveProcessHead). Plugins either walk those lists or scan for the objects directly. |
| Pool tags | Kernel pool allocations carry a four-character tag (e.g. Proc for process objects on Windows). Scanners search physical memory for tag/structure signatures — which is why scanning finds objects that list-walking cannot. |
| User-mode layout (Windows) | Each process's PEB lists its loaded modules in three loader lists (load order, memory order, initialisation order), its environment, and its command line. The VAD tree describes its committed memory regions: base, size, protection, and backing file where any. Injection analysis is mostly the comparison of these views. |
| Symbols / ISF | Structure layouts differ per OS build. Volatility 3 reads layouts from ISF JSON symbol tables (built from Microsoft PDBs for Windows; from DWARF via dwarf2json for Linux/macOS). Wrong symbols produce wrong or empty output that can look plausible — verify the match. |

### Acquisition methods and their trade-offs

Software capture (in-guest, driver-based) — Windows:

| Tool | Documented behaviour | Trade-offs |
|---|---|---|
| WinPmem (Velocidex, open source) | Loads a signed kernel driver and reads physical memory; current builds take the output path as a positional argument; can emit raw or AFF4. Long the reference open-source Windows acquirer. | Runs in the imaged memory (footprint); driver load is logged and may be blocked by EDR or HVCI; acquisition over minutes smears. |
| DumpIt (Comae, now Magnet) | Single executable; one run produces a raw image (and in current versions a combined format). Minimal interaction. | Same in-guest limits; minimal options is the point and the constraint. |
| Magnet RAM Capture | Free GUI capture to raw; small footprint; segmented output options. | GUI-driven, so less scriptable/repeatable in documentation than a command line. |
| FTK Imager (memory capture) | File → Capture Memory captures RAM and can include the pagefile in the same operation. | Heavier footprint than minimal acquirers; convenient when FTK Imager is already the validated imaging tool. |
| Belkasoft RAM Capturer | Free capture tool designed to minimise footprint, including on systems with active anti-forensic protections. | Closed source; validate in the lab like any tool. |
| Process-only capture (ProcDump, Task Manager dump) | Dumps a single process's address space; the process is suspended during capture. | Not a system image — but for that one process it is the most atomic option available (DFRWS EU 2016 evaluation: user-mode process acquisition that suspends the target achieved the strongest atomicity/integrity of the methods tested). The right tool when only LSASS or one suspect process is authorised in scope. |

Software capture (in-guest) — Linux:

| Tool | Documented behaviour | Trade-offs |
|---|---|---|
| AVML (Microsoft, open source, Rust) | Self-contained static binary; acquires via /proc/kcore or /dev/crash or LiME-style output without building a module and without needing kernel headers on the target. | Still runs on the target and reads a live, changing kernel; the practical default on modern distributions and cloud instances where module building is impossible. |
| LiME (504ensicsLabs, open source) | Loadable kernel module built for the exact running kernel; writes raw, padded, or LiME format (with per-range headers) directly to a file or network socket, bypassing the filesystem cache path that would pollute RAM. | Requires matching kernel headers/build environment and module-loading permission; Secure Boot with module signing can refuse it; loading a module is itself a kernel event and a footprint. |
| /proc/kcore direct read | ELF core view of kernel memory exposed by the kernel itself. | Format and completeness vary; generally a fallback, not a first choice, and requires root and a kernel built with the option. |
| fmem / /dev/mem approaches | Historic character-device access to physical memory. | Outdated: modern kernels restrict /dev/mem (CONFIG_STRICT_DEVMEM) and fmem is unmaintained. Do not present these as current method; AVML and LiME replaced them. |

Out-of-guest and platform methods:

| Method | Atomicity / integrity profile | When it is the right choice |
|---|---|---|
| Hypervisor snapshot / suspend (VMware .vmem with .vmss/.vmsn; Hyper-V checkpoints; VirtualBox snapshots) | The strongest practical full-system option: the guest is paused, so the memory file approximates a single instant, and no code runs inside the guest (DFRWS EU 2016 rated virtualisation snapshots at the top for full-system capture). | Any virtualised target — prefer this over in-guest tools whenever the hypervisor is accessible and in scope. Record hypervisor, snapshot time, and the exact files taken. |
| Cloud instance memory | Most providers do not expose guest RAM from the control plane. In-guest AVML/WinPmem, or a disk snapshot plus in-guest capture, is the realistic route. | Cloud workloads; record the provider constraint in the report rather than implying a hypervisor capture was possible. |
| Crash dump (Windows MEMORY.DMP, kernel/complete dump settings; Linux kdump/vmcore) | Produced by the OS at failure; consistency depends on dump type; a complete dump approximates RAM, a kernel dump omits most user-mode pages. | When the incident includes a crash, or a controlled bugcheck is authorised as the capture mechanism of last resort (it is destructive to the live state — the machine reboots). |
| Hibernation file (hiberfil.sys) | A compressed snapshot of RAM at hibernate time, written by the OS itself. Volatility can consume it (directly or after conversion, depending on version/tooling). | The system hibernated before seizure; also a historical memory state on disks whose machines are now off. |
| Pagefile / swap | Not an image — the overflow of RAM. Contains evicted pages: strings, keys, file fragments, process memory slices, with no reliable structure. | Always collect with the disk; analyse with strings/YARA and by supplying it to the memory framework for address translation. |
| DMA-based capture (e.g. over PCIe/Thunderbolt with tools such as PCILeech) | Hardware-direct reads bypass the OS, but the DFRWS EU 2016 evaluation found DMA the least atomic of the methods tested, and modern IOMMU, Kernel DMA Protection, and Thunderbolt security levels block it on current systems. | Specialist/niche: locked systems in a lab under explicit authorisation. Not a routine field method, and never the first recommendation. |
| Cold boot (DRAM remanence) | Halderman et al. (2008) showed DRAM retains content for seconds after power loss, longer when cooled, enabling reboot-into-acquirer captures and key recovery. Modern mitigations — memory scrambling, soldered LPDDR, DDR5 behaviour, rapid overwrite on boot, TPM-bound encryption — have sharply reduced practicality. | Research and exceptional lab cases on older, removable-DIMM hardware. Flag as largely historical for current hardware; do not promise it in a plan. |

Choosing, in one paragraph: hypervisor snapshot if virtualised; else
in-guest software capture with the smallest validated tool for the OS
(WinPmem-class on Windows, AVML first on Linux, LiME where a module is
buildable and permitted); process-only capture where scope is a single
process; crash/hibernation/pagefile as the record when no live capture
exists. Every choice trades atomicity, footprint, and feasibility
differently — the report names the trade made.

### Smear, partial captures, and other acquisition defects

| Defect | Cause | Analytical consequence and handling |
|---|---|---|
| Smear | The system keeps running during a minutes-long capture; early and late pages come from different instants. Structures that changed mid-capture (process lists, connection tables) can be internally inconsistent. | Expect small list-versus-scan disagreements, torn structures, and timestamps that straddle the capture window. Corroborate across structures; treat a lone inconsistency as smear until a second, independent anomaly supports malice. The busier and larger the system, the worse the smear — note RAM size and capture duration in the report. |
| Tool footprint overwrite | The acquirer, its driver, and the write-out path occupy and allocate RAM, evicting or overwriting some content — including, occasionally, the artefact sought. | Minimise (external media, small tool, capture first). Document tool and version so the footprint is at least knowable. |
| Missing paged-out data | Pages in the pagefile are not in RAM. | Supply the pagefile to the framework; without it, some processes show truncated memory, missing DLLs, or failed dumps — an artefact of paging, not of hiding. |
| Truncated / partial capture | Interrupted write, insufficient destination space, driver failure, anti-tamper kill. | Record obtained versus expected size. Analysis proceeds on what exists, with the truncation stated; scanning plugins degrade more gracefully than list-walkers on partial images. |
| Rootkit interference | A kernel rootkit can hook or filter reads by acquisition drivers, returning falsified pages (a correctness failure). | Prefer hypervisor capture where interference is suspected; cross-check image content against hypervisor-level or disk-level facts. |
| Encrypted or compressed memory features | Some platforms compress memory in RAM (e.g. Windows memory compression, Linux zram/swap compression). | Structures belonging to compression stores need platform-aware handling; a region that reads as garbage may be compressed, not encrypted or corrupt. Check current framework support before concluding. |
| Wrong symbols (analysis-side) | ISF does not match the image's kernel build. | Output ranges from empty to subtly wrong. This is the single most common cause of "Volatility found nothing". Re-verify banner/PDB identity before any negative finding. |

### Process analysis (Volatility 3 style)

Plugin names below are Volatility 3 names as documented by the
Volatility Foundation. Names move between releases — in the 2.26+
series, several malware plugins were regrouped under windows.malware.*
(with the old names retained as deprecated aliases for a time), and
registry plugins sit under windows.registry.*. Verify with --help on
the installed build.

| Plugin (Windows) | Method | What it answers |
|---|---|---|
| windows.info | Metadata | OS version/build, architecture, capture details — run first, always. |
| windows.pslist | Walks the _EPROCESS doubly linked list from PsActiveProcessHead | Which processes the kernel listed as active: PID, PPID, create time, thread/handle counts, session, WoW64. Fast; defeated by unlinking (DKOM). |
| windows.pstree | pslist data as a tree | Parent-child shape: the fastest route to wrong-parent anomalies (e.g. a system binary spawned by an Office application or a browser). |
| windows.psscan | Scans physical memory for process pool tags/structures | Processes unlinked from the list, plus exited processes whose structures have not been reused. The delta against pslist is the hidden-process lead. |
| windows.cmdline | Reads PEB command lines | Exact invocation: encoded payloads, LOLBin arguments, script paths, working switches. |
| windows.envars | Reads PEB environment blocks | Per-process environment: user context, injected variables, staging paths in TEMP overrides. |
| windows.getsids | Token SIDs per process | Which account and integrity context each process actually ran under. |
| windows.privileges | Token privileges | Enabled powerful privileges (e.g. SeDebugPrivilege) in unexpected processes. |
| windows.dlllist | PEB loader lists per process | Loaded DLLs with paths; unsigned, temp-path, or user-writable-path DLLs in system processes are leads. Supports dumping a module by base address. |
| windows.handles | Handle tables | Open files, registry keys, sections, mutants, threads, and process handles — including a suspect process holding a handle to LSASS. Filter by PID and object type. |
| windows.memmap | Page tables for a process | The process's actual mapped pages; with --dump, extracts the process's memory for offline analysis. |
| windows.dumpfiles | File-object extraction | Recovers file content cached in memory by file object, virtual address, or PID — including some deleted-but-open files. |
| windows.filescan | Scans for _FILE_OBJECT structures | Files open or recently open at capture, including files since deleted from disk. |

Reading process output like an examiner:

- Establish the expected baseline first: System (PID 4), the Session
  Manager (smss.exe), csrss.exe per session, wininit.exe/winlogon.exe,
  services.exe, lsass.exe (single instance, parent wininit.exe on
  modern Windows), svchost.exe instances parented by services.exe,
  explorer.exe parented by userinit.exe. Deviations — a second lsass, a
  misspelled twin (svch0st, lsasss), a system binary running from a user
  path or with the wrong parent — are the classic first leads, proven
  in-the-wild across countless incident write-ups.
- A process in psscan but not pslist has three candidate explanations:
  it exited and its structure is stale, smear tore the list, or it was
  deliberately unlinked (DKOM). Resolve with exit time (psscan reports
  it where available), thread data, and handle/content evidence before
  writing "rootkit". The naive rule "psscan-only equals malicious" is
  the most repeated error in introductory memory-forensics material and
  is contradicted by the framework's own documentation and practitioner
  guidance — exited processes are the everyday cause.
- Command lines outrank process names. Malware named svchost.exe with a
  -encodedcommand child is a different finding from the name alone.

Linux process analysis:

| Plugin (Linux) | Answers |
|---|---|
| banners | Kernel banner strings in the image — the exact version string the ISF must match. Run before symbol work. |
| linux.pslist / linux.pstree | Tasks from the task list: PID, PPID, UID, start time, command name. |
| linux.psaux | Process list with full command lines (the ps aux view). |
| linux.bash | Bash history recovered from shell process memory — including commands from shells that never wrote ~/.bash_history (killed shells, live sessions). A memory-only source with no disk equivalent. |
| linux.lsof | Open files per process from file descriptor tables. |
| linux.envars | Per-process environment. |
| linux.elfs | Memory-mapped ELF files per process — the Linux analogue of dlllist for spotting mapped payloads. |
| linux.library_list | Shared libraries loaded per process. |
| linux.lsmod | Loaded kernel modules as the kernel lists them. |
| linux.proc.Maps | Memory maps per process — region protections and backing files, the Linux VAD analogue used with linux.malfind. |
| linux.kmsg | Kernel log buffer (dmesg content) from memory — module loads, OOM kills, hardware events that may not have reached disk logs. |
| linux.capabilities | Per-process capability sets — unexpected full capabilities in a service process are a privilege lead. |

macOS: mac.pslist, mac.pstree, mac.ifconfig, mac.netstat, mac.lsmod,
mac.bash exist in the framework; the macOS plugin set is smaller and
symbol availability (per-build debug kits) is the usual blocker. State
coverage honestly when reporting macOS memory work.

### Network artefacts in memory

| Plugin | Method | Notes |
|---|---|---|
| windows.netstat | Walks kernel TCP endpoint structures (Vista and later) | Active and recent connections with owning PID and creation time where available. |
| windows.netscan | Scans for connection/endpoint pool structures | Also surfaces closed connections whose structures remain, and endpoints unlinked by tampering. Reconcile against netstat exactly as pslist/psscan. |
| linux: network via lsof/socket structures and framework plugins per version | Socket state per process | Coverage varies more by kernel/ISF than on Windows; corroborate with disk-side logs and any PCAP. |
| mac.netstat | Kernel structures | Connection list with owning process where symbols allow. |

Interpretation rules:

- Memory gives the connection-to-process binding that a PCAP cannot:
  five-tuple plus PID plus process. That binding is the finding; export
  the pair together, never the address alone.
- Creation timestamps on endpoints let you place a connection inside the
  incident window and correlate with the PCAP's first packet for the
  same five-tuple. Disagreement between the two is a clock or NAT
  question first, a contradiction second.
- Closed connections persist unpredictably. Absence of a connection in
  memory is not evidence it never existed; the PCAP and flow records
  outrank memory for historical coverage, and memory outranks them for
  process attribution.

### Injected code, hollowing, and hidden modules

| Technique (as observed in memory) | Memory signature | Primary plugins / checks |
|---|---|---|
| Classic DLL injection (VirtualAllocEx + WriteProcessMemory + CreateRemoteThread on LoadLibrary) | A DLL in the target's loader lists whose path is temporary, user-writable, or otherwise out of place; or a thread whose start address is in a private region | windows.dlllist, windows.handles, thread analysis, malfind |
| Reflective DLL injection | A PE image in a private, executable region that never went through the loader: present in VAD scans, absent from all three PEB loader lists | windows.malware.malfind (malfind), windows.ldrmodules, windows.vadinfo |
| Shellcode / code injection (no PE) | Private region with PAGE_EXECUTE_READWRITE (or execute-read after protection change), no backing file, content that is not a recognisable image header | malfind (it keys on protection plus content and shows the region's first bytes), vadinfo, dump the region and analyse statically |
| Process hollowing (RunPE) | A legitimate-named process whose image region's in-memory PE does not match the on-disk executable; the PEB path says one thing, the executing code is another; image VAD lacks its expected file backing | malfind plus vadinfo plus dlllist in combination (the dedicated hollowfind plugin was a Volatility 2 community plugin; in Volatility 3 the conclusion is built from the standard plugins — do not cite a Vol3 hollowfind unless the installed build actually provides one) |
| APC / thread-hijack injection | A thread in a legitimate process with a start address or queued APC pointing into private executable memory; the process itself looks clean | Thread enumeration and start-address review, malfind on the owning process |
| Process doppelganging / herpaderping-class tricks | Image/section objects created from transactional or later-modified files: the file on disk and the executing image diverge | filescan/dumpfiles comparison against the disk image; treat as advanced leads requiring structural proof, not name recognition |
| DKOM process hiding | _EPROCESS unlinked from ActiveProcessLinks: invisible to pslist, present to psscan, still scheduled (threads exist) | pslist vs psscan reconciliation (with the exited-process caveat above) |
| Unlinked DLL (manual hide) | Module present in one or two of the three PEB loader lists but not all three, or in VAD but in no list | windows.ldrmodules — it reports per-module presence in each of the three lists precisely for this check |
| Kernel rootkit (driver) | Unlinked driver object; hooked SSDT/IDT entries; tampered syscall table (Linux); hidden module in module scans | windows.modules vs windows.modscan (and drivermodule-style cross-views where available), windows.ssdt where the build provides it, linux.check_modules, linux.check_syscall, linux.check_idt, linux.check_creds, linux.check_afinfo |

VAD reading (windows.vadinfo, windows.vadwalk):

- Each VAD node describes a committed region: start/end, protection,
  type (private, mapped, image), and file path for file-backed regions.
- The injection pattern is the conjunction, not any single trait:
  private + executable (especially PAGE_EXECUTE_READWRITE) + no backing
  file + content beginning with a PE header (MZ) or plausible shellcode.
  Legitimate RWX regions exist (JIT runtimes, some packers, older
  software) — name the process and its software before calling a region
  malicious.
- malfind automates exactly that conjunction and prints the first bytes
  of each candidate region; its hits are candidates for dumping and
  static analysis, not verdicts.

Synthesis — the injection chain: malfind flags the region, vadinfo
confirms it is private and unbacked, ldrmodules confirms no loader
record exists, cmdline and pstree explain how the host process started,
handles shows what the process held (including network and file access),
and netscan ties it to a destination. Assembled, that is a finding. Any
one plugin alone is a lead. This chain is a synthesis across the
framework's documented plugins; no single source lays it out as one
procedure, and assembling it is the analyst's core skill.

### Registry, files, and content in memory

| Source | Plugin / method | Value |
|---|---|---|
| Registry hives in memory | windows.registry.hivelist, then windows.registry.printkey / userassist / printkey-style queries per build | Registry as it was at capture — including the in-memory-only ShimCache entries not yet flushed to disk at shutdown, and keys deleted on disk after capture-time writes. |
| File objects | windows.filescan, windows.dumpfiles | Content of files cached, open, or deleted-but-open; also the route to dumping a suspect executable as the kernel saw it. |
| Strings | strings (Sysinternals Strings or GNU strings) over the image and process dumps | URLs, IPs, file paths, commands, configuration fragments. Attribute a string to a process by working on per-process dumps (memmap --dump), not the raw image, wherever attribution matters. |
| YARA | yara / framework yarascan-style scanning over the image | Rule-based hunting for known families and for structures (e.g. key-schedule patterns). Record rule provenance and version; a YARA hit is a lead requiring the same corroboration as any other. |
| Clipboard, console, and edit controls | Framework and community plugins vary by version | Console command history buffers and clipboard content exist in memory and are high-value when present; verify plugin availability per build instead of assuming Volatility 2-era plugin names survived. |

Version warning, stated plainly: many Volatility 2 plugin names found in
older write-ups (and Volatility 2 itself, with --profile selection) are
historical. Volatility 3 replaced profiles with ISF symbol tables and
renamed or removed plugins across releases — notably, the standalone
windows.hashdump, windows.cachedump, and windows.lsadump plugins present
in earlier Volatility 3 releases were removed in later 2.x releases, with
the documented route becoming: extract the registry hives from the image
and parse SAM/SYSTEM/SECURITY offline with dedicated secrets tooling.
Always confirm a plugin exists in the installed build (--help) before
writing it into a plan or a report.

### Credential and key artefacts (as evidence)

Authorised extraction only (see Authorization & scope). What memory
actually holds, stated at the level a report may use:

| Artefact | Where it lives in memory | Evidential use and limits |
|---|---|---|
| Local account password hashes | SAM and SYSTEM hives resident in memory; bootkey derived from SYSTEM, hashes in SAM | Proves the hash value at capture time for offline, authorised password-strength audit or case-specific comparison. The hive-extraction route (above) is the current method. |
| Cached domain logon verifiers | SECURITY hive (Cache entry), derived from successful domain logons | Shows which domain accounts logged on locally; the verifier is not the password and is not directly reusable as one. |
| LSA secrets | SECURITY hive / LSASS memory: service account passwords, machine account material, and other secrets as stored by LSA | Explains service and machine authentication in the incident window. Extraction tooling outside the framework (e.g. parsing an authorised LSASS process dump with pypykatz-class tooling) is a separate, separately authorised step. |
| Kerberos tickets | LSASS memory: TGTs and service tickets per logon session | Establishes which accounts held which tickets at capture — the memory-side evidence for pass-the-ticket and ticket-forgery analysis. Ticket material itself is a live credential: handle as a secret. |
| Cleartext credentials | LSASS memory only where a legacy authentication package retained them (WDigest stored cleartext on older Windows when enabled; modern Windows disables it by default and Credential Guard isolates LSASS secrets where deployed) | Do not promise cleartext recovery on a modern, Credential-Guard-enabled system; its absence there is the security control working, and older-system findings must be dated to the configuration that allowed them. |
| Full-disk/volume encryption keys | Kernel and encryption-driver memory while volumes are mounted (e.g. BitLocker keys in the FVE driver space; VeraCrypt-class keys in driver memory) | The authorised route from a live, mounted, encrypted system to its disk image. Key material is reported by reference ("key recovered from image, used to decrypt exhibit X, verified by successful mount and hash"), never printed in a report. |
| SSH keys, TLS keys, application secrets | Agent processes (ssh-agent, Pageant), application heaps, browser process memory | Recoverable in principle and in practice from process dumps; each is in scope only if the authorisation covers that application and user. |

### Timeline building from memory

Timestamp-bearing structures in a memory image:

| Structure | Timestamp | Reliability note |
|---|---|---|
| Process create time (_EPROCESS) | Process start | Kernel-recorded; strong. Exit time, where the structure survives, bounds the process's life. |
| Thread create times | Thread start | Supports injection timing (a late thread in an old process). |
| TCP endpoint create time (netstat) | Connection establishment (where the build exposes it) | Correlates memory to PCAP/flow records. |
| Registry key last-write (in-memory hives) | Last change before capture | Includes writes not yet flushed to the on-disk hive — memory can be ahead of disk here. |
| ShimCache in memory | Binary last-modified time as cached, plus cache insertion context | Presence-level evidence (see the disk-forensics reading); in memory it also covers the current, unflushed session. |
| Bash history in shell memory (linux.bash) | Commands with timestamps only where the shell recorded them in memory structures | Content is the value; ordering within a session is usually recoverable, absolute times less often. |
| Kernel log buffer (linux.kmsg, Windows event data resident in memory) | Boot-relative or event times | Convert carefully against boot time and the recorded clock offset. |

Method: extract, normalise to UTC with the Phase 1 clock note, and merge
into the case timeline as a distinct source class labelled "memory, at
capture". A memory image is a vertical slice at one moment with a smear
window (capture start to end), not a history: its timestamps describe
the state at that slice, and events are ordered against disk/log
evidence, not against the capture time itself.

### Pool scanning, unallocated objects, and cross-view reconciliation

List-walking plugins answer "what does the kernel currently link
together". Pool scanning answers the harder question: "what objects
exist or recently existed in kernel pool memory, linked or not".
Windows kernel objects (`_EPROCESS`, `_FILE_OBJECT`, driver objects,
network endpoints, registry keys) are allocated from tagged pools;
scanning plugins search for the pool tag and validate the candidate
structure, which is how `windows.psscan`, `windows.filescan`,
`windows.driverscan`, and `windows.netscan` find hidden and exited
objects. `windows.poolscanner` is the generic form of the same
mechanism, and `windows.bigpools` lists large pool allocations —
useful when hunting a driver or implant that allocated a big
non-paged buffer no process owns.

Reading scan output with discipline:

| Observation | Innocent explanation to eliminate first | What makes it a finding |
|---|---|---|
| Process in psscan, absent from pslist | It exited and its `_EPROCESS` has not been reused yet; check exit time and thread count | No exit time, live threads, and open handles/network endpoints: the DKOM signature |
| File object in filescan with no matching disk file | Deleted-but-open file, or a file on a since-unmounted volume | Path, timestamps, and a dumping result (`windows.dumpfiles`) whose content is executable or configuration for a suspect process |
| Driver object in driverscan absent from `windows.modules` | Unloaded driver whose object lingers in pool | Load-time evidence plus callback/SSDT references pointing into its address range |
| Duplicate objects for one PID/address | Pool reuse left a stale copy beside the live one; smear during capture duplicated a page | Field-level comparison (create time, handle table pointer, thread list) showing which copy is internally consistent; report the inconsistency, do not average the two |
| Scan finds nothing where a list walk finds objects | Wrong symbols/ISF, or the image is a partial/kernel-only dump | This is a tooling failure, not a clean system: stop and fix symbols before reporting absence |

Cross-view reconciliation is the general method, and it extends
beyond processes. For each object class, obtain at least two views
built on different mechanisms and explain every delta:

| Object class | View A (walk/list) | View B (scan/alternate) |
|---|---|---|
| Processes | windows.pslist / pstree | windows.psscan |
| Modules/drivers | windows.modules | windows.driverscan, windows.modscan-style scans where the build provides them |
| Network endpoints | windows.netstat | windows.netscan |
| Services | Registry service keys in memory | windows.svcscan (service records scanned from memory) |
| Kernel callbacks | — | windows.callbacks (registered notify routines: process/thread/image-load callbacks pointing outside known drivers are a rootkit/EDR-tampering lead) |
| Privileges | Token contents per process | windows.privileges (enabled privileges such as SeDebugPrivilege in processes that should not hold them) |

A delta with no innocent explanation is a lead; a delta plus
corroborating content (dumped code, a network endpoint, a handle) is
a finding. Record both views' raw outputs in the evidence set —
"psscan showed a hidden process" is not reproducible evidence without
the pslist it was compared against.

### Anti-forensics, wiping, and absence analysis

Sophisticated implants and hands-on-keyboard intruders clean up:
zeroing injected regions after use, unlinking objects, clearing
event-log buffers in memory, timestomping structures, or running
entirely from a region that is freed before capture. Memory
forensics must therefore analyse absence as carefully as presence,
without over-claiming:

| Absence pattern | Possible causes | Discriminating check |
|---|---|---|
| Process with network endpoints but no executable region found | Paged out; region freed after injection; capture smear; wrong symbols | Supply pagefile, re-run malfind/VAD walk for the PID, check endpoint create times against process create time |
| No LSASS-access artefacts on a host with confirmed credential theft | Credential Guard/RunAsPPL blocked it; theft used another route (DCSync, ticket theft, keylogging); artefacts aged out | Check the protective configuration itself and report it; absence plus a control that explains it is a positive finding about the control |
| Registry hive in memory missing keys present on disk (or the reverse) | Unflushed writes, deleted keys, hive was loaded after the disk state was written | Compare last-write times; memory ahead of disk is expected, memory behind disk needs an explanation |
| Strings/YARA find nothing in a suspect process dump | Packed/encrypted payload, payload already wiped, dump truncated by paging | Check dump completeness (VAD coverage vs dumped bytes) before concluding; entropy-scan the regions that are present |
| Kernel structures internally inconsistent (lists loop, pointers into freed pool) | Smear on a busy system; rootkit DKOM; wrong ISF | Reproduce with a second tool/lens (e.g. MemProcFS) and check whether inconsistencies cluster on one object class (tampering) or scatter randomly (smear) |

Rules for absence claims in reports:

1. Never write "no evidence of X" without naming the artefact class
   searched, the plugin/method, and the capture's known holes
   (pagefile missing, kernel-only dump, smear window).
2. Distinguish "searched and absent", "not searchable in this
   image", and "searched with a method this implant class is known
   to defeat". Only the first supports a negative conclusion.
3. Treat a too-clean image as data: a long-uptime server whose
   memory shows no exited processes, no stale pool objects, and no
   unflushed registry state has been cleaned, rebooted, or captured
   wrong — each explanation is reportable.

### Baseline diffing and application/container memory

Single-image analysis finds anomalies against the analyst's mental
model. Baseline diffing replaces the mental model with a measured
one: capture a known-good image of the same build/role (golden VM,
sibling server, pre-incident snapshot) and diff the artefact sets.

| Diff target | Method | Signal |
|---|---|---|
| Process/service/driver sets | Same plugin set on both images, set difference on (name, path, parent, signer where available) | Anything present only on the suspect host is a triage queue, ordered by the injection/rootkit signatures above |
| Loaded modules per system process | windows.dlllist per PID, both images | A DLL in `lsass.exe`/`svchost.exe` on one host only outranks almost any other lead |
| Kernel callbacks and SSDT/IDT state | windows.callbacks and equivalents, both images | Callback targets outside the baseline driver set |
| Network listening endpoints | netscan both images | New listeners with owning-process attribution |
| Registry autostart surface | In-memory hives, both images | Persistence that exists in memory before it is flushed to disk |

Baseline caveats, stated in the report: build/patch drift between
images manufactures false deltas, so record exact builds; a baseline
captured after compromise poisons every diff; and diffing finds
*difference*, not malice — each delta still needs the corroboration
chain before it is a finding.

Application and container memory, where the OS-level view is not the
whole story:

- **Browsers and Electron apps** hold decrypted content, session
  tokens, and downloaded payloads in process heaps long after files
  are deleted. Per-process dumps plus strings/YARA, attributed to the
  tab/profile only where structures support it; do not attribute a
  heap string to a user action without a structure that ties them.
- **Containers** share the host kernel: a host memory image contains
  container processes as ordinary processes, distinguishable by
  namespace/cgroup context rather than by a separate image. Capture
  the host, then attribute processes to containers from the runtime's
  records correlated by PID and create time; a container that was
  deleted before capture may survive only as exited-process pool
  objects and pagefile content — say so explicitly.
- **Databases and in-memory caches** (Redis-class, JVM heaps) keep
  the data itself in RAM: the memory image may be the only copy of
  records that were never written to disk. This raises the image's
  sensitivity classification and the authorisation question (data
  content vs system artefacts) before analysis, not after.
- **JVM/.NET runtimes** legitimately hold large RWX or executable
  regions (JIT) and reflective-loading artefacts. Name the runtime
  and its expected regions in the baseline before calling a region
  injected; the malfind conjunction (private + executable + unbacked
  + PE/shellcode content) still applies, but JIT code fails the
  content leg of it.


## Tooling

Acquisition tooling (documented behaviour summarised under Techniques;
selection rules live there too):

| Tool | Platform | Licence / provenance |
|---|---|---|
| WinPmem | Windows | Open source, Velocidex (GitHub: Velocidex/WinPmem) |
| DumpIt | Windows | Free, Comae/Magnet |
| Magnet RAM Capture | Windows | Free, Magnet Forensics |
| FTK Imager (capture memory) | Windows | Free, closed source (Exterro) |
| Belkasoft RAM Capturer | Windows | Free, Belkasoft |
| AVML | Linux | Open source (MIT), Microsoft (GitHub: microsoft/avml) |
| LiME | Linux/Android | Open source (GPLv2), 504ensicsLabs (GitHub: 504ensicsLabs/LiME) |
| ProcDump (Sysinternals) | Windows | Free; single-process dumps (including LSASS) where that narrower scope is what is authorised |
| Hypervisor tooling (VMware, Hyper-V, VirtualBox) | Virtualised targets | Snapshot/suspend file sets (.vmem/.vmss/.vmsn and equivalents) taken from the platform console |

Analysis framework:

| Tool | Documented behaviour |
|---|---|
| Volatility 3 | The current framework (Volatility Foundation; Volatility Software License). Python 3; ISF symbol tables instead of Volatility 2 profiles; plugin namespaces per OS (windows.*, linux.*, mac.*); vol and volshell entry points — volshell gives interactive object-level access for custom checks beyond plugin output. |
| Volatility 2 | Historical. Python 2, --profile-based, with community plugins (e.g. hollowfind) that were never all ported. Encountered in old reports and old images; do not start new work on it, and translate its plugin names before comparing results. |
| dwarf2json | Volatility Foundation tool (Go) that converts DWARF debug information from a Linux/macOS kernel into an ISF JSON symbol table. The banner in the generated table must match the image's banner exactly. |
| pdbconv (bundled with Volatility 3) | Converts Microsoft PDBs into ISF tables for offline Windows symbol preparation. |
| MemProcFS (Ulf Frisk) | Mounts a memory image as a virtual filesystem (processes as directories, with derived views). A productive second lens on the same image — useful as the independent cross-check on a Volatility finding. |
| Bulk strings/YARA tooling (GNU strings, Sysinternals Strings, yara) | Content scanning over images and process dumps; YARA rules from maintained public rule sets, with provenance recorded. |
| pypykatz-class LSASS parsers | Parse an authorised LSASS minidump for credential material offline. Separate tooling, separate authorisation, never run against a live third-party system as part of "analysis". |

Symbol sources:

| Source | Note |
|---|---|
| Microsoft symbol server (via Volatility 3 automagic) | Authoritative for Windows PDBs; requires network access at analysis time unless pre-staged. |
| Pre-staged ISF packs / pdbconv output | The offline-lab route; record pack provenance and the builds covered. |
| Distribution debug packages (e.g. linux-image-*-dbgsym) + dwarf2json | The authoritative Linux route: the debug kernel for the exact version in the image. |
| Community ISF collections (e.g. volatility3-symbols, GitHub) | Independent project, broad coverage, no completeness guarantee; verify the banner match and, for load-bearing findings, prefer a self-built table from the distribution's debug package. |

Lab discipline:

- Pin the framework version per case and record it; plugin output for
  the same image can differ across releases.
- Keep a known-good test image set (per OS family) and re-run the
  orientation plugin set after any framework or symbol update; a silent
  symbol failure looks exactly like a clean system.
- Analyse on a workstation without the evidence network segment, with
  the image mounted read-only or copied to a working file per the
  container's needs; recovered executables are live samples and are
  handled in an isolated analysis environment.

## Evidence & reporting

### Capture record (the memory equivalent of an imaging record)

| Field | Content |
|---|---|
| Item identity | Case ID, host identity, image filename, format (raw, LiME, AFF4, crash dump, hypervisor files), size in bytes |
| Capture provenance | Method and tool with version; exact command/options or hypervisor action; operator; authorisation reference |
| Times | Capture start and end, time zone, host clock offset against a trusted source recorded before capture |
| Destination and handling | Where the image was written, how transported, storage location |
| Hash | SHA-256 computed at/immediately after capture; verification events thereafter |
| Quality statement | Expected versus obtained size; errors/warnings; smear note (RAM size, capture duration, system load if known); companions collected (pagefile, hibernation, crash dumps) or explicitly not collected |

What the hash does and does not prove must be stated in the report:
it proves the image has not changed since hashing. It does not prove
the image is an atomic snapshot of one instant — no software capture of
a running system is — and claiming otherwise is a factual error a
competent reviewer will find.

### Report structure: Evidence → Finding → Path

| Element | Memory-specific content |
|---|---|
| Evidence | Image item ID and hash; plugin name and framework version; the structure relied on (e.g. _EPROCESS at a stated offset, a VAD range, an endpoint object); the raw values observed. |
| Finding | What the structure supports, at corroboration strength: single-structure, cross-view corroborated (list and scan, or two independent views), or cross-source corroborated (memory plus disk/PCAP/log). |
| Path | The reconciliation steps: which views were compared, which alternative explanations (exit, smear, paging, legitimate software behaviour) were tested and how they were excluded or retained. |

Reporting rules specific to memory:

- Name the capture method and its known limits in every report that
  relies on the image (software in-guest, hypervisor, crash-derived).
- Report list-versus-scan deltas with their resolution. An unresolved
  delta is reported as unresolved, with the candidate explanations.
- Distinguish "not present in the image" from "did not exist": paging,
  smear, truncation, and symbol mismatch all manufacture absences.
  Negative findings state which of these were ruled out and how.
- Credential findings are reported by artefact class, account, and
  process association. Hash values appear only where the report's
  classification allows; plaintext secrets and live ticket/key material
  never appear in the report body.
- Offsets, PIDs, and addresses are capture-relative facts: quote them as
  observed in this image, and do not present them as stable identifiers
  beyond it.
- Timestamps are quoted in UTC with the recorded clock offset and the
  capture window, so a reader can see which memory times are inside the
  smear window.

## Defence notes

The defensive value of memory forensics is mostly created before the
incident, in whether a defensible capture is possible at all:

| Preparation | Why it decides cases |
|---|---|
| Pre-stage and pre-test capture tooling per OS build; allow-list the capture driver with the EDR in advance | The middle of an incident is the wrong time to discover Secure Boot, HVCI, or the EDR refuses the driver. |
| Prefer virtualisation snapshots in runbooks for virtual estates | The most atomic, least intrusive capture is a platform feature — but only if responders are authorised and trained to take it before rebooting. |
| Keep pagefile and crash dumps in collection scope; set crash-dump policy deliberately | Kernel-only dump settings silently discard user-mode memory; pagefile retention decides whether paged-out evidence exists. |
| Protect LSASS: Credential Guard where supported, WDigest cleartext storage disabled, LSASS as protected process (RunAsPPL), restrict SeDebugPrivilege | These controls are why modern LSASS extraction so often fails; their presence/absence is itself a reportable configuration finding. |
| Kernel DMA Protection and Thunderbolt security levels enabled; IOMMU on | Closes the DMA capture path for attackers and examiners alike — a deliberate trade to record in estate policy. |
| Memory compression and encryption features understood per platform | Prevents misreading compressed regions as corruption, and sets honest expectations for key recovery. |
| Endpoint telemetry that records process, thread, and image-load events (e.g. Sysmon 1/7/8/10, auditd) | Gives memory findings a disk-side corroborator; memory alone is a moment, telemetry supplies the surrounding minutes. |
| Rehearse the preserve-versus-restore decision | The commonest real-world loss is a well-meaning reboot before anyone with capture authority is consulted. The runbook, not the tool, fixes that. |

Examiner-side defences: treat every dumped executable and every file
recovered from memory as a live sample (isolated analysis environment,
no execution on the examination host outside a sandbox), and treat the
image itself as sensitive data at rest (encryption, access logging) for
its whole retained life.

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Rebooting or shutting down before deciding on capture | RAM, connections, and deleted-but-running binaries are gone permanently | Capture first where authorised, or record the decision and its maker. |
| Running a live-response command sweep before capture | Each command allocates memory, loads DLLs, and may page out or overwrite the target artefacts | Capture first; triage the image, not the host. |
| Writing the image to the target's own disk | Overwrites unallocated space and pagefile content — disk evidence destroyed to save memory evidence | Write to external or network destination. |
| Claiming the image is an exact snapshot | Software capture of a running system smears by construction | State method, duration, and smear limits; let the hash claim only integrity since capture. |
| Trusting pslist alone | DKOM unlinking defeats list-walking by design | Always reconcile pslist with psscan, modules with modscan, netstat with netscan. |
| Calling every psscan-only process a rootkit | Exited processes and smear produce the same delta routinely | Check exit times, threads, and handles; resolve the delta before naming a cause. |
| Analysing without the pagefile, then reporting missing content | Paged-out pages are absent from RAM by design | Collect and supply the pagefile; note where it was unavailable. |
| Starting analysis before symbol verification | Wrong ISF output ranges from empty to plausibly wrong; "nothing found" is the classic false result | Confirm image identity (windows.info / banners) and symbol match first; sanity-check against a known process. |
| Citing Volatility 2 plugin names, profiles, or removed plugins in a Volatility 3 case | Names, the profile system, and the plugin set changed; hashdump-class plugins were removed from later Vol3 releases | Verify every plugin against the installed build's --help; use the hive-extraction route for SAM/SECURITY material. |
| Treating a malfind hit as proof of malware | JIT engines and other legitimate software create private executable regions | Apply the full conjunction (private + executable + unbacked + content) and identify the owning software first. |
| Extracting credentials beyond the authorisation, or pasting secrets into tickets/reports | Scope breach and a new exposure of the very material the case is about | Extract only as authorised; report by class and association; secrets travel by the secure channel only. |
| Using recovered keys/tokens to access systems "to check" | A new, unauthorised access attributed to the investigation | Any use needs its own recorded authorisation. |
| Ignoring EDR/Secure Boot/HVCI until capture day | The driver is refused and the live window closes while approvals are chased | Pre-test and pre-allow-list tooling per build (see Defence notes). |
| Reporting an address/PID as if it were a durable identifier | Both are per-boot, per-capture values | Quote them as observed in the named image only. |
| Promising cold-boot or DMA recovery on modern hardware | Memory scrambling, soldered RAM, IOMMU and DMA protection have largely closed both paths | Describe them as specialist/historical options with their mitigations, never as the plan. |

## Worked walkthrough

Scenario: a tester-owned Windows lab VM is snapshotted
while a benign marker process (`lab-marker.exe`, a signed
in-house test binary that sleeps and holds one TCP
connection to a lab server) is running. The task: prove
from the memory image alone that the marker ran, what
started it, and where it connected.

**Step 1 — capture record and hash.** The hypervisor
snapshot files are copied to evidence storage and hashed
before analysis; the hash proves integrity since capture,
not atomicity.

```bash
sha256sum lab-vm-memory.vmem | tee capture-record.txt
ls -l lab-vm-memory.vmem >> capture-record.txt
vol --help | head -5        # record framework version in notes
```

**Step 2 — identify the image, then build the model.**
Plugin names are verified against the installed build
(`vol --help`); in current Volatility 3 releases the
injection scanner sits under `windows.malware.malfind`.

```bash
vol -f lab-vm-memory.vmem windows.info
vol -f lab-vm-memory.vmem windows.pslist  > pslist.txt
vol -f lab-vm-memory.vmem windows.psscan  > psscan.txt
vol -f lab-vm-memory.vmem windows.pstree  > pstree.txt
vol -f lab-vm-memory.vmem windows.cmdline > cmdline.txt
grep -i lab-marker pslist.txt psscan.txt pstree.txt cmdline.txt
```

Expected: the marker appears in both list and scan views
with the same PID, its parent is the lab launcher, and the
command line matches the test plan. A process in scan but
not list would be resolved as exited, smear, or unlinked —
in that order — before any rootkit language is used.

**Step 3 — network binding.** The connection-to-process
pair is the finding, exported together:

```bash
vol -f lab-vm-memory.vmem windows.netstat > netstat.txt
vol -f lab-vm-memory.vmem windows.netscan > netscan.txt
grep -i lab-marker netstat.txt netscan.txt
```

**Step 4 — injection cross-check.** The marker is benign,
so the expected result is a clean scan; the step exists to
prove the negative was actually checked:

```bash
vol -f lab-vm-memory.vmem windows.malware.malfind > malfind.txt
grep -ci lab-marker malfind.txt || echo "no malfind hit for marker (expected)"
```

**Step 5 — reconcile programmatically.** List-versus-scan
PID sets are compared by script so the delta is a number
in the notes, not an impression:

```python
#!/usr/bin/env python3
"""Compare PID sets from pslist/psscan text output (lab images)."""
import re, sys

def pids(path: str) -> set[int]:
    found = set()
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.search(r"\b(\d{2,6})\b", line)
        if m and ("lab-marker" in line or ".exe" in line.lower()):
            found.add(int(m.group(1)))
    return found

listed, scanned = pids(sys.argv[1]), pids(sys.argv[2])
print("listed:", sorted(listed))
print("scan-only (resolve: exited / smear / unlinked):",
      sorted(scanned - listed))
```

**Step 6 — report.** Evidence: image hash, plugin names
and framework version, the `_EPROCESS` row, endpoint row.
Finding: marker process ran under the lab launcher and
held the expected lab connection at capture time. Path:
list/scan reconciliation, parent and command-line check,
netstat/netscan agreement, malfind negative — with capture
method and smear limits stated.

## Self-check

- [ ] Authorisation gate recorded before capture: target, permitted actions, credential-extraction scope, exclusions, permission evidence.
- [ ] Capture method chosen from the trade-off table and the reasoning recorded (software, hypervisor, process-only, crash/hibernation/pagefile).
- [ ] Pre-capture clock offset, time zone, and encryption state recorded.
- [ ] Image written off the target disk, from external tooling, with tool name, version, and exact command/options logged.
- [ ] SHA-256 recorded at capture and re-verified on the analysis workstation; expected versus obtained size compared.
- [ ] Pagefile/swap, hibernation file, and crash dumps collected or their absence explicitly recorded.
- [ ] Partial or failed capture documented with the tool's errors, not silently retried into a different evidence state.
- [ ] Image treated as sensitive evidence: controlled storage, access logged, no copies outside case controls.
- [ ] Framework version recorded; image identity confirmed (windows.info / banners) and symbol table match verified before any finding, positive or negative.
- [ ] Process, module, and network views each reconciled list-versus-scan; every delta resolved or reported as unresolved with candidate explanations.
- [ ] Injection claims built from the full chain (malfind + VAD + loader lists + process context + handles/network), not a single plugin.
- [ ] Credential/key material handled as evidence: extraction within authorisation, no secrets in the report body, no use of recovered material without separate authorisation.
- [ ] Memory timeline normalised to UTC with clock offset and capture window stated, and merged with disk/log evidence as a labelled source class.
- [ ] Report states capture method, smear/atomicity limits, and what the hash does and does not prove.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Standards and process anchors (primary):

- NIST SP 800-86, *Guide to Integrating Forensic Techniques into Incident Response*, NIST, 2006 — forensic process (collection, examination, analysis, reporting) applied here to volatile data.
- RFC 3227, Brezinski and Killalea, *Guidelines for Evidence Collection and Archiving*, IETF BCP 55, 2002 — order of volatility placing routing/ARP/process/kernel state and memory immediately after registers and cache.
- ISO/IEC 27037:2012, *Guidelines for identification, collection, acquisition and preservation of digital evidence* — acquisition and preservation discipline, auditability/repeatability/reproducibility/justifiability.
- NIST SP 800-61 Rev. 2 (2012) and Rev. 3 (2025) — incident-response context for live capture decisions.

Acquisition-soundness research (peer-reviewed / conference):

- Vomel and Freiling, *A survey of main memory acquisition and analysis techniques for the Windows operating system* and the atomicity/integrity framework (2012) — definitions used in the Overview.
- Gruhn and Freiling, *Evaluating atomicity, and integrity of correct memory acquisition methods*, Digital Investigation 16 / DFRWS EU 2016 proceedings — black-box evaluation of 12 acquisition tools/methods on Windows 7: user-mode process capture with suspension and virtualisation/emulation snapshots rated most atomic; kernel-level software tools (FTK Imager, DumpIt, WinPmem-class) showed smear; DMA (IEEE 1394) rated least atomic.
- Halderman et al., *Lest We Remember: Cold-Boot Attacks on Encryption Keys*, USENIX Security 2008 — DRAM remanence measurements and key reconstruction; the basis for the (now heavily mitigated) cold-boot entry.
- Subsequent hardware research and vendor documentation on memory scrambling, soldered LPDDR, Kernel DMA Protection, and IOMMU — the mitigations that relegate cold-boot and DMA capture to specialist status on modern systems.

Framework and tool documentation (behaviour cited from the projects):

- Volatility Foundation, *Volatility 3 documentation* (volatility3.readthedocs.io, 2.x) — ISF symbol tables replacing profiles, PDB automagic and pdbconv for Windows, dwarf2json workflow for Linux/macOS, plugin references for windows.pslist/psscan/pstree/cmdline/dlllist/handles/netscan/netstat/vadinfo/ldrmodules and the windows.malware.* grouping, linux.pslist/pstree/bash/lsmod/check_* plugins, volshell. Volatility Software License (VSL 1.0).
- Volatility Foundation, *dwarf2json* repository — DWARF-to-ISF conversion; exact banner matching requirement.
- Velocidex, *WinPmem* repository — driver-based Windows acquisition, raw and AFF4 output, current positional-argument invocation.
- Microsoft, *AVML* repository (MIT) — self-contained Linux acquisition without on-target module builds.
- 504ensicsLabs, *LiME* repository (GPLv2) — loadable-kernel-module acquisition for Linux/Android, raw/padded/LiME formats, direct-to-file/socket output.
- Ulf Frisk, *MemProcFS* documentation — memory image as a virtual filesystem, used here as an independent analysis lens.
- Community ISF collection: volatility3-symbols project (GitHub) — pre-built Linux symbol tables, used with independent banner verification.
- SANS DFIR FOR508 memory-forensics material and GCFA study literature — pslist-versus-psscan reconciliation, DKOM, LSASS artefact classes, and the exited-process caveat on scan-only processes, as reflected in SANS course posters and practitioner write-ups.
- Michael Hale Ligh, Andrew Case, Jamie Levy, AAron Walters, *The Art of Memory Forensics*, Wiley, 2014 — the foundational text for _EPROCESS/VAD/pool-tag analysis and injection/hollowing detection underlying the Volatility plugin model.


Verified primary links for the sources above:

- Kent, K., Chevalier, S., Grance, T., and Dang, H.,
  *Guide to Integrating Forensic Techniques into Incident
  Response*, NIST SP 800-86, 2006.
  https://doi.org/10.6028/NIST.SP.800-86
- Brezinski, D., and Killalea, T., "Guidelines for Evidence
  Collection and Archiving", RFC 3227, IETF BCP 55, 2002 —
  order of volatility. https://www.rfc-editor.org/info/rfc3227
- Volatility Foundation, *Volatility 3 documentation* —
  plugin reference, ISF symbol tables, windows.malware.*
  grouping. https://volatility3.readthedocs.io/
- Volatility Foundation, *dwarf2json* repository —
  DWARF-to-ISF conversion for Linux/macOS.
  https://github.com/volatilityfoundation/dwarf2json
- Velocidex, *WinPmem* repository — Windows acquisition,
  raw and AFF4 output. https://github.com/Velocidex/WinPmem
- Microsoft, *AVML* repository — Linux acquisition without
  on-target module builds. https://github.com/microsoft/avml
- 504ensicsLabs, *LiME* repository — loadable-kernel-module
  acquisition for Linux/Android.
  https://github.com/504ensicsLabs/LiME
- Halderman, J. A., et al., "Lest We Remember: Cold-Boot
  Attacks on Encryption Keys", USENIX Security, 2008.
  https://www.usenix.org/conference/usenix-security-08

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

memory-forensics - carve a memory image without Volatility.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/memory_forensics.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py memory-forensics --help
```

Sinopsis: `usage: memory_forensics [-h] [--limit LIMIT] [--max-per-kind MAX_PER_KIND] [--show SHOW] [--evidence EVIDENCE] image`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py memory-forensics memory.raw
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py memory-forensics --evidence ./evidence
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
| `--max-per-kind MAX_PER_KIND` | — |
| `--show SHOW` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
