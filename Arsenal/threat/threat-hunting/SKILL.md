---
name: threat-hunting
description: Hypothesis-driven threat hunting: hunt planning, data source requirements, MITRE ATT&CK-mapped hunt catalogues, analytics such as stacking and counting, outcome classification, and converting hunts into detections. Use when planning or running a proactive hunt.
---

# Threat Hunting
Search proactively for adversary behaviour that automated detection missed, using testable hypotheses, adequate data, and a loop that turns findings into durable detections.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Definition | The proactive, iterative, hypothesis-driven search of endpoints, networks, identity stores, and cloud records for malicious activity that has evaded existing controls |
| Starting assumption | The adversary may already be present and undetected; the hunt tests that assumption rather than waiting for an alert |
| Primary method anchor | Sqrrl Threat Hunting Loop: create a hypothesis, investigate via tools and techniques, uncover new patterns and TTPs, inform and enrich automated analytics |
| Programme anchors | PEAK (Splunk SURGe) and TaHiTI (FI-ISAC NL) for hunt process and hunt types |
| Behaviour anchor | MITRE ATT&CK tactics, techniques, and sub-techniques, with ATT&CK data sources and data components |
| Prioritisation anchor | David Bianco's Pyramid of Pain: hunt behaviours and TTPs, not only hashes and addresses |
| Maturity anchor | Hunting Maturity Model (HMM0 to HMM4), also by David Bianco at Sqrrl |
| Analytic anchor | MITRE Cyber Analytics Repository (CAR): analytics with ATT&CK mapping, data requirements, pseudocode, and unit tests |
| Difference from alert triage | Triage starts from something a tool flagged; a hunt starts from a claim about adversary behaviour that the data can prove wrong |
| Difference from incident response | Hunting is proactive and may find nothing; a confirmed compromise hands over to incident response |

### Framework reconciliation (read this first)

| Framework | Origin | Structure | What it is best at |
|---|---|---|---|
| Sqrrl Hunting Loop | Sqrrl Data white paper, 2016 | Four stages in a repeating loop | The core hypothesis-to-analytics cycle |
| TaHiTI | Dutch financial sector, FI-ISAC NL, 2018; revised as TaHiTI 2.0 | Three phases (Initiate, Hunt, Finalize) and six steps | Intelligence-driven hunts, hunt abstracts, backlog management, handover |
| PEAK | Splunk SURGe team, 2023 | Three phases (Prepare, Execute, Act with Knowledge) and three hunt types | Distinguishing hypothesis-driven, baseline, and model-assisted hunts |
| MITRE TTP-Based Hunting | MITRE | Technique-led method using ATT&CK to define data requirements | Choosing what to hunt and what data it needs |
| Hunting Maturity Model | David Bianco, Sqrrl | Five levels, HMM0 to HMM4 | Assessing a programme, not running a hunt |

- Contradiction resolved: sources name different numbers of hunt types. TaHiTI distinguishes structured (hypothesis-based) from unstructured (data-driven) hunting. PEAK names three types: hypothesis-driven, baseline, and model-assisted. These are compatible: PEAK splits the data-driven side into baseline work and model-assisted work. This skill uses the PEAK three-type vocabulary because it is the most operationally distinct.
- Contradiction resolved: some sources present indicator sweeping as threat hunting and others exclude it. In the Hunting Maturity Model, searching collected data for intelligence indicators is HMM1, the lowest level that counts as hunting at all. It is legitimate but weak: it finds known indicators, not unknown behaviour. This skill treats indicator sweeps as an entry-level activity and hypothesis-driven behaviour hunting as the main practice.
- Contradiction resolved: framework step counts differ (four, three, six). They describe the same loop at different granularity. What matters is that every model ends by feeding results back into automated analytics; a hunt that produces no detection, no data fix, and no recorded knowledge has not completed any of them.
- Outdated practice flagged: hunting primarily by matching hash values and IP addresses from a feed is the bottom of the Pyramid of Pain and the HMM1 level. It is not wrong, but presenting it as a mature hunting programme is outdated.

### Hunt types

| Type | Starts from | Example question | Output when nothing malicious is found |
|---|---|---|---|
| Intelligence-driven (hypothesis-driven) | A report, advisory, or actor profile relevant to the sector | Is the technique this actor uses present here? | A disproven hypothesis plus confirmed data coverage |
| Situational (hypothesis-driven) | A change or event in your own environment: a new service, a merger, an incident elsewhere, an exposed system | What would an adversary do with this new exposure? | A documented risk check and new baseline knowledge |
| Domain-expertise (hypothesis-driven) | A hunter's knowledge of how a protocol, operating system, or application can be abused | Where would abuse of this feature appear in our logs? | A new analytic idea and a documented data requirement |
| Baseline | A data source whose normal behaviour is not yet understood | What is normal here, and what deviates meaningfully? | A baseline that future hunts and detections depend on |
| Model-assisted (M-ATH in PEAK) | A statistical or machine learning model that surfaces outliers | Which of these outliers survive human review? | Reviewed outliers, model feedback, and candidate hypotheses |

### The Pyramid of Pain as a hunting priority

| Level (bottom to top) | Adversary cost when denied | Hunting implication |
|---|---|---|
| Hash values | Trivial: change one bit and the hash changes | Use for scoping a known incident, not as a hunting strategy |
| IP addresses | Easy: switch address or infrastructure | Useful context, weak as a standalone hunt |
| Domain names | Modest: register and host a new domain | Better in combination with age, registration, and resolution behaviour |
| Network and host artifacts | Requires the adversary to diagnose the detection and change tooling behaviour | Good hunt material: user agents, URI patterns, mutexes, named pipes, file paths |
| Tools | Significant: find or build a replacement and learn it | Hunt for tool behaviours and artefacts rather than tool names alone |
| TTPs | Highest: learn new behaviours | The goal: hunt techniques in ATT&CK so the adversary must change how they operate |

## When to use

| Situation | Use this skill? | Notes |
|---|---|---|
| Scheduled proactive hunt on a technique or actor relevant to the organisation | Yes | The core use case |
| New threat intelligence describes a technique your detections may not cover | Yes | Intelligence-driven hunt; also raise a detection gap |
| A peer organisation or sector peer reports an intrusion | Yes | Situational hunt against the shared exposure |
| An incident closed with uncertainty about wider compromise | Yes | Hunt the rest of the estate for the same behaviours |
| A new data source becomes available | Yes | Baseline hunt first, then hypothesis hunts on top of it |
| Validating that a new detection actually works | Partially | Use the conversion and testing sections, plus atomic tests in an authorised environment |
| A live confirmed incident needs containment now | No | Hand over to incident response; hunting supports scoping under the Incident Commander |
| Routine alert triage | No | Triage is alert-driven; hunting is hypothesis-driven |
| Vulnerability scanning or penetration testing | No | Different disciplines with different authorisation and outputs |
| Searching one known indicator across logs during an incident | Partially | That is an indicator sweep (HMM1); useful, but record it as such rather than as a behaviour hunt |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No hunt begins until the items below are recorded in the hunt plan.

| Gate item | Must record | Blocks what if missing |
|---|---|---|
| Hunt identifier and owner | Unique ID, named hunt lead, participating analysts | Everything; an unowned hunt produces unowned findings |
| Authorisation | Name and role of the manager or client authorising proactive searching of the named data | Any access to production telemetry |
| Target and scope | Estates, tenants, business units, host groups, and time window in scope, plus explicit exclusions | Querying data outside the named scope |
| Data access basis | Which log platforms, endpoint tools, and identity records may be queried, and under what role | Access to data the team is not entitled to read |
| Permission for active steps | Whether the hunt is read-only, or whether it may isolate hosts, collect artifacts, or run validation tests | Any active or intrusive step |
| Handling of findings | Escalation path to incident response, and who declares an incident | Improvised response by the hunt team |
| Personal data handling | How user activity data encountered during the hunt is minimised, stored, and retained | Review of individual user behaviour beyond the hunt purpose |
| Stop conditions | Findings or impacts that pause the hunt, for example a query that degrades a production platform | Continuing a hunt that harms operations |

Scope rules:

| Rule | Detail |
|---|---|
| Authorised use only | Hunt only in environments and data the authorising organisation owns, operates, or has engaged the team to examine |
| Read-only by default | A hunt observes. Collection, isolation, and testing are separate decisions with separate approval |
| No adversary infrastructure | Do not access or probe attacker systems; record indicators and hand them to the appropriate process |
| Data minimisation | Query the fields and window the hypothesis requires; do not browse unrelated user activity |
| Validation testing | Technique emulation and atomic tests run only in authorised environments with agreed controls, never as a surprise on production |
| Findings are incidents in waiting | A confirmed malicious finding is escalated, not remediated by the hunter acting alone |

## Workflow

```mermaid
flowchart LR
    A["1 · Select and prioritise the hunt topic"] --> B["2 · Formulate the hypothesis"] --> C["3 · Plan data and approach"] --> D["4 · Execute the hunt"] --> E["5 · Classify the outcome"] --> F["6 · Act with knowledge"] --> G["7 · Programme review"]
```

### Phase 1: Select and prioritise the hunt topic

1. Gather candidate topics from threat intelligence, recent incidents, red team results, detection coverage gaps, new exposures, and previous hunts.
2. Record each candidate as a short hunt abstract: trigger, initial hypothesis, likely data, and priority. TaHiTI places these abstracts on a hunting backlog.
3. Prioritise by relevance to the organisation's sector and estate, by potential impact, and by whether the required data exists.
4. Consider ATT&CK coverage: prefer techniques that are both plausible here and poorly covered by existing detections.
5. Assign an owner, a time box, and a scheduled slot protected from alert triage work.

Exit criteria: a prioritised backlog exists and the selected hunt has an owner and an abstract.

### Phase 2: Formulate the hypothesis

1. Write one testable, falsifiable statement naming the adversary behaviour, the technique, where it would appear, and the time window.
2. Reject hypotheses that cannot be proven wrong, such as "attackers might be in the network"; narrow them until data can settle them.
3. Map the hypothesis to one or more ATT&CK techniques and sub-techniques.
4. State in advance what a positive result looks like, what a negative result looks like, and what would make the hunt inconclusive.
5. Note the expected benign explanations in advance, so they are tested rather than invented after results arrive.

Exit criteria: the hypothesis is written down, ATT&CK-mapped, and falsifiable.

Hypothesis quality test:

| Test | Good sign | Bad sign |
|---|---|---|
| Specificity | Names a technique, a data source, and a population | Names a vague fear |
| Falsifiability | A defined result would disprove it | Any result can be read as supporting it |
| Grounding | Traces to intelligence, an incident, a gap, or domain knowledge | Traces to a hunch with no source |
| Feasibility | Data exists with adequate retention | Data was never collected |
| Value | A positive or negative result changes a decision | Nothing would change either way |

### Phase 3: Plan data and approach

1. List the data sources and data components the technique requires, using the ATT&CK technique page as the starting reference.
2. Verify each source is actually collected, for which hosts and tenants, with what retention, and with which fields populated.
3. Record coverage gaps as findings in their own right; a hunt that discovers missing telemetry has produced value.
4. Choose the analytic techniques to apply: stacking, grouping, clustering, time-based analysis, or sequence analysis (see Techniques).
5. Define the time window from the intelligence or the exposure, and extend it when dwell time is plausible.
6. Prepare queries in advance and estimate their cost against the platform so the hunt does not degrade production analytics.

Exit criteria: data availability is confirmed or gaps are recorded, and queries are drafted.

### Phase 4: Execute the hunt

1. Run the broadest reasonable query first to see the shape of the data, then narrow deliberately.
2. Apply stacking or counting to find the least frequent occurrences, and review them from rarest upward.
3. Separate legitimate administrative and automated activity from candidate malicious activity using baselines, change records, and asset context.
4. Pivot on anything unexplained: the same account on other hosts, the same host at other times, the same process with other parents or children, the same destination from other sources.
5. Corroborate candidates in a second data source before calling them malicious.
6. Keep a running record of queries, result counts, exclusions and their reasons, and every pivot, so the hunt can be repeated.
7. Escalate immediately if evidence of active compromise appears; do not finish the hunt first.

Exit criteria: every candidate result is dispositioned as malicious, benign with a stated reason, or unresolved with a stated reason.

### Phase 5: Classify the outcome

1. Assign one outcome classification from the table in Techniques.
2. If malicious activity is confirmed, hand over to incident response with the evidence package and stop treating it as a hunt.
3. If the hypothesis is disproven, record the data and reasoning that disprove it, so the hunt is not repeated without new information.
4. If the result is inconclusive because of data gaps, raise the collection or retention fix as a tracked action.
5. Record benign-but-interesting findings: misconfigurations, hygiene issues, and previously unknown legitimate behaviour that future analysts will otherwise chase again.

Exit criteria: the hunt has a classification, a rationale, and a named next step.

### Phase 6: Act with knowledge

1. Write the hunt report using the Evidence -> Finding -> Path structure.
2. Decide which findings become detections, which become data improvements, which become new hunt abstracts, and which are recorded knowledge only.
3. Convert repeatable, low-noise hunt logic into detection content following the conversion steps in Techniques.
4. Update ATT&CK coverage records to show what was hunted, what is detected, and what remains a gap.
5. Share results with intelligence, detection engineering, incident response, and vulnerability management as TaHiTI's handover step directs.
6. Schedule the follow-up: a re-hunt after a detection ships, or a deeper hunt on an adjacent technique.

Exit criteria: the hunt has changed a detection, a data source, a backlog, or a coverage record. If nothing changed, the hunt is not finished.

### Phase 7: Programme review

1. Review hunt metrics over a period rather than per hunt (see Techniques for metrics).
2. Reassess maturity against the Hunting Maturity Model and identify the gate to the next level.
3. Retire hunt topics that have become reliable detections; hunting effort belongs on what automation cannot yet do.
4. Refresh the backlog from new intelligence and from the gaps the last period exposed.

Exit criteria: the programme, not only the individual hunt, has visibly improved.

## Techniques

### Hypothesis sources by hunt driver

| Driver | Source of the claim | Example hypothesis shape |
|---|---|---|
| Intelligence-driven | Advisory, actor profile, campaign reporting, sector information sharing | An actor targeting this sector uses a named technique; evidence of it would appear in a named source |
| Situational | New exposure, infrastructure change, peer incident, merger, major event | Given this change, an adversary would plausibly do X here, which would appear as Y |
| Domain expertise | Knowledge of a protocol, operating system feature, or application behaviour | This legitimate feature can be abused in a specific way that leaves a specific artefact |
| Incident follow-up | A closed or ongoing incident's unresolved questions | The same behaviour exists on hosts outside the known incident scope |
| Coverage gap | ATT&CK coverage review showing an undetected technique | A technique with no detection and no telemetry decision is present or untestable |
| Baseline anomaly | A baseline hunt's unexplained outlier | This rare behaviour is not explained by change records or known administration |

### Data source requirements

| Data source | What it gives the hunter | Key fields or events | Common failure |
|---|---|---|---|
| Endpoint process telemetry | Process creation with command line, parent process, user, hash, signature | Sysmon Event ID 1; Windows Security 4688 with command line auditing; EDR process events | Command line auditing not enabled, so arguments are invisible |
| Process access telemetry | Which process opened a handle to another process | Sysmon Event ID 10, including target image and granted access mask | Not collected because of volume; LSASS access then invisible |
| Network connection telemetry | Process-to-destination mapping from the endpoint | Sysmon Event ID 3; EDR network events | Shows the process but not the content; pair with proxy or DNS |
| DNS query logs | Domain lookups by host and process context where available | Sysmon Event ID 22; DNS server and resolver logs; passive DNS | Resolver logs without the originating host or process |
| Image load telemetry | DLLs and drivers loaded by a process | Sysmon Event ID 7 | High volume; often disabled entirely rather than filtered |
| File creation telemetry | Files written by processes, including dropped tooling and staging archives | Sysmon Event ID 11 | Temp and user directories not monitored |
| Registry telemetry | Persistence and configuration changes | Sysmon Event IDs 12, 13, 14 | Run keys and services not in the collection policy |
| Authentication logs | Logon type, source, account, success and failure patterns | Windows Security 4624, 4625, 4648, 4672; identity provider sign-in logs | Retention shorter than realistic dwell time |
| Privileged and directory events | Group changes, replication rights use, policy change | Windows Security 4728, 4732, 4756, 4662 | Domain controller logs not forwarded centrally |
| PowerShell logging | Script block content and module activity | PowerShell 4103 and 4104; transcription where enabled | Script block logging disabled, leaving only that PowerShell ran |
| Service and task creation | Persistence and remote execution artefacts | Windows Security 4697, 4698; System 7045; Task Scheduler 106 | Service creation events not collected from servers |
| WMI telemetry | WMI execution and permanent event subscriptions | Sysmon Event IDs 19, 20, 21; WMI Activity logs | Rarely collected, so a known persistence path is blind |
| Proxy and web logs | URLs, user agents, bytes, categories, and destinations | Proxy access logs, secure web gateway records | TLS inspection absent, so only domains and volumes are visible |
| Flow records | Who talked to whom, how much, and for how long | NetFlow, cloud flow logs, firewall logs | No process or user attribution |
| Email gateway records | Sender, recipients, attachments, URLs, verdicts | Message trace, gateway and mailbox audit logs | Attachment detonation results not retained |
| Cloud audit logs | API calls, principal, source, resource changes | CloudTrail-style management events, identity and storage logs | Data-plane events not enabled; management events only |
| SaaS audit logs | Sharing, forwarding, consent, and admin actions | Application audit logs, mailbox audit records | Audit tier or retention limited by licence |

Coverage check before any hunt:

| Check | Question |
|---|---|
| Presence | Is this source collected at all, and from which hosts, tenants, and regions? |
| Completeness | Which fields are populated, and which are routinely empty? |
| Retention | Does retention cover the hunt window and a plausible dwell period? |
| Timeliness | How long after the event does it become searchable? |
| Integrity | Could an adversary with local administrator rights have stopped or altered it? |
| Clock quality | Are source clocks synchronised so cross-source timelines align? |

### ATT&CK-mapped hunt catalogue

Each row is a starting point, not a finished query. Verify the technique on its ATT&CK page and confirm local data before running it.

| ATT&CK ID | Technique | Hunt focus | Primary data |
|---|---|---|---|
| T1566.001 | Phishing: Spearphishing Attachment | Document and archive attachments reaching endpoints and spawning child processes | Email gateway, endpoint process telemetry |
| T1566.002 | Phishing: Spearphishing Link | Link clicks followed by credential entry or payload download | Email gateway, proxy, identity sign-ins |
| T1190 | Exploit Public-Facing Application | Errors, unusual requests, and new files or processes on edge applications | Web logs, endpoint telemetry, file creation |
| T1133 | External Remote Services | Remote access logons from unusual sources, times, or devices | VPN and gateway logs, authentication logs |
| T1078 | Valid Accounts | Logons that are valid but contextually wrong: new source, new host, impossible travel, dormant account | Authentication logs, identity provider records |
| T1110.001 | Brute Force: Password Guessing | Failure clusters per account and per source, and a success after failures | Authentication logs |
| T1110.003 | Brute Force: Password Spraying | One or few passwords tried across many accounts from one source | Authentication logs |
| T1059.001 | Command and Scripting Interpreter: PowerShell | Encoded commands, download patterns, unusual parents, non-interactive use | Process telemetry, PowerShell 4104 |
| T1059.003 | Command and Scripting Interpreter: Windows Command Shell | Shell spawned by applications that should not spawn shells | Process telemetry |
| T1059.005 | Command and Scripting Interpreter: Visual Basic | Script hosts launched from documents and email clients | Process telemetry, file creation |
| T1218 | System Binary Proxy Execution | Signed system binaries used in unusual ways or with unusual parents, for example mshta or rundll32 with network activity | Process telemetry, network connections |
| T1204.002 | User Execution: Malicious File | Users launching executables from download, temp, or archive extraction locations | Process telemetry, file creation |
| T1055 | Process Injection | Processes accessing other processes with broad access rights, remote thread creation | Sysmon 10 and 8, EDR telemetry |
| T1003.001 | OS Credential Dumping: LSASS Memory | Non-system processes opening LSASS, dump file creation, known dumping patterns | Sysmon 10, file creation, process telemetry |
| T1003.002 | OS Credential Dumping: Security Account Manager | Access to or copying of the SAM hive, shadow copy use for hive extraction | Registry and file telemetry, process telemetry |
| T1003.003 | OS Credential Dumping: NTDS | Access to the domain database outside backup operations | Domain controller file and process telemetry |
| T1003.006 | OS Credential Dumping: DCSync | Replication requests from hosts that are not domain controllers | Directory events 4662, authentication logs |
| T1555 | Credentials from Password Stores | Access to browser credential stores, vaults, and password manager files | File access telemetry, process telemetry |
| T1552.001 | Unsecured Credentials: Credentials in Files | Scripts and configuration files containing credentials being read by unusual processes | File access telemetry, data loss prevention records |
| T1083 | File and Directory Discovery | Bursts of directory enumeration by a single process or account | Endpoint telemetry, file access records |
| T1018 | Remote System Discovery | One host enumerating many others, scanning or querying the directory at volume | Network telemetry, directory query logs |
| T1069 | Permission Groups Discovery | Directory group enumeration by accounts that do not administer them | Directory logs, process telemetry |
| T1016 | System Network Configuration Discovery | Repeated network configuration queries from unusual processes | Process telemetry |
| T1021.001 | Remote Services: Remote Desktop Protocol | RDP logons between workstations, or from unusual sources and accounts | Authentication logs (4624 type 10), network telemetry |
| T1021.002 | Remote Services: SMB / Windows Admin Shares | Administrative share access and remote service creation between workstations | Authentication logs, service creation 7045 |
| T1021.004 | Remote Services: SSH | SSH logons from new sources, key use anomalies, root logons | SSH and authentication logs |
| T1021.006 | Remote Services: Windows Remote Management | WinRM sessions from unusual hosts or accounts | Authentication and WinRM logs |
| T1047 | Windows Management Instrumentation | WMI used to execute processes remotely or enumerate systems | WMI logs, process telemetry showing WmiPrvSE as parent |
| T1547.001 | Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder | New or rare autostart entries across the estate | Registry telemetry, endpoint inventory |
| T1543.003 | Create or Modify System Process: Windows Service | New services, especially with binaries in user-writable paths | Service creation 7045 and 4697, file creation |
| T1053.005 | Scheduled Task/Job: Scheduled Task | New tasks with unusual actions, authors, or execution times | Security 4698, Task Scheduler logs |
| T1505.003 | Server Software Component: Web Shell | New files in web roots, web server processes spawning shells | File creation, process telemetry, web logs |
| T1098 | Account Manipulation | Unexpected group membership, rights, or mailbox permission changes | Directory and application audit logs |
| T1136 | Create Account | New accounts created outside the joiner process, especially privileged ones | Directory logs |
| T1071.001 | Application Layer Protocol: Web Protocols | Beacon-like regular connections, rare user agents, rare destinations per host | Proxy logs, flow records, DNS |
| T1071.004 | Application Layer Protocol: DNS | Long or high-entropy subdomains, high query volume to one domain, unusual record types | DNS logs |
| T1105 | Ingress Tool Transfer | Downloads of executables or archives by scripting and system tools | Proxy logs, process and file telemetry |
| T1572 | Protocol or Service Tunneling | Traffic patterns inconsistent with the nominal protocol or port | Flow records, proxy and firewall logs |
| T1041 | Exfiltration Over C2 Channel | Sustained outbound volume over the same channel used for control | Flow records, proxy logs |
| T1567.002 | Exfiltration Over Web Service: Exfiltration to Cloud Storage | Uploads to consumer or unfamiliar cloud storage, sync tool installation | Proxy logs, process and file telemetry |
| T1560.001 | Archive Collected Data: Archive via Utility | Archive creation in staging locations, especially with password protection | Process and file telemetry |
| T1490 | Inhibit System Recovery | Deletion of shadow copies and backup tampering commands | Process telemetry, backup platform logs |
| T1486 | Data Encrypted for Impact | Mass file modification and renaming, ransom note creation | File telemetry, EDR records |
| T1562.001 | Impair Defenses: Disable or Modify Tools | Security agent stoppage, exclusion additions, logging changes | Endpoint telemetry, agent health records |
| T1070.001 | Indicator Removal: Clear Windows Event Logs | Event log cleared events and unexplained log gaps | Security 1102, System logs, log platform gaps |
| T1027 | Obfuscated Files or Information | Encoded or packed content in command lines and scripts | Process telemetry, PowerShell 4104 |
| T1140 | Deobfuscate / Decode Files or Information | Decoding utilities and patterns following a download | Process telemetry |
| T1558.003 | Steal or Forge Kerberos Tickets: Kerberoasting | Service ticket requests at volume for accounts with service principal names, especially with weak encryption types | Directory authentication events 4769 |
| T1649 | Steal or Forge Authentication Certificates | Certificate enrolment or export outside normal issuance patterns | Certificate authority logs, endpoint telemetry |

### Analytic techniques

| Technique | How it works | Strength | Weakness |
|---|---|---|---|
| Stacking / stack counting | Group events by a field or field combination, count each group, and review the least frequent first (least frequency of occurrence) | Simple, explainable, and finds rare behaviour in any data set | Rare is not the same as malicious; needs baselining and patience |
| Grouping | Aggregate by categorical dimensions such as parent process plus child process plus user | Reveals structural combinations that never normally occur | Combination explosion if too many fields are used |
| Clustering | Group by several numeric or behavioural attributes and inspect outlier clusters | Finds odd traffic shapes that single-field stacking misses | Harder to explain; sensitive to attribute choice |
| Baselining | Establish what normal looks like for a source, host, or population, then examine deviations | Turns future hunts into comparisons instead of guesses | Baselines built on already-compromised data encode the adversary as normal |
| Frequency analysis over time | Look for periodicity, bursts, and off-hours concentration | Surfaces beaconing and scheduled exfiltration | Legitimate software also beacons and runs on schedules |
| Sequence analysis | Look for an ordered chain of behaviours rather than a single event | Raises fidelity sharply; matches how intrusions actually unfold | Needs multiple data sources with aligned clocks |
| Rare-parent analysis | Stack child processes by parent and review unusual parents | Catches document-to-shell and server-to-shell patterns | Software updaters and installers create odd parents legitimately |
| Peer group comparison | Compare a host or user with similar peers rather than with the whole estate | Reduces noise from genuinely different roles | Requires sensible peer groups; bad grouping hides real outliers |
| Long-tail review | Work the tail of a distribution systematically instead of sampling the top | Where novel behaviour lives | Time-consuming; must be time-boxed |
| Indicator enrichment | Add context to results: asset criticality, owner, change records, vulnerability state | Converts raw hits into decisions | Enrichment sources are often stale |
| Model-assisted outlier scoring (M-ATH) | A model ranks events or entities by deviation, and analysts review the top of the ranking | Scales human attention across large data | Model output is a lead, never a verdict; unexplained scores are hard to defend |

Stacking worked pattern:

| Step | Action |
|---|---|
| 1 | Choose one data set and one behaviour, for example all process creations of a single binary |
| 2 | Stack by the discriminating field: command line, parent process, user, or destination |
| 3 | Sort ascending by count and start at the bottom |
| 4 | For each rare stack, decide: known legitimate, known administrative, misconfiguration, or unexplained |
| 5 | Record legitimate stacks and the evidence for them, so the next hunt starts further down the tail |
| 6 | Pivot on unexplained stacks into other data sources before concluding |

### Hunt outcome classification

TaHiTI describes a hunt hypothesis as proven, disproven, or inconclusive, and treats a hunt blocked by missing data as failed but still instructive. PEAK's Act phase adds the operational outcomes. Use one primary classification:

| Classification | Meaning | Required follow-up |
|---|---|---|
| Confirmed malicious | Evidence supports adversary activity | Immediate handover to incident response with the evidence package |
| Confirmed benign | The behaviour is explained by legitimate, verified activity | Record the explanation and the evidence so it is not re-hunted blindly |
| Suspicious, unresolved | Anomalous and unexplained, but not proven malicious | Deeper investigation, targeted collection, or a follow-up hunt with an owner and date |
| Hypothesis disproven | Data of adequate quality shows the behaviour is absent in scope and window | Record coverage and reasoning; retire or re-scope the hypothesis |
| Inconclusive: data gap | The required data does not exist, is incomplete, or retention is too short | Raise a collection or retention action; do not report as "no threat found" |
| Inconclusive: ambiguous | Data exists but cannot distinguish benign from malicious | Add context sources or a sequence analytic; note the limitation |
| Hygiene finding | No adversary, but a misconfiguration, unsupported system, or risky practice was found | Route to the owning remediation process with evidence |
| Detection opportunity | Behaviour is detectable and repeatable with acceptable noise | Convert to detection content using the steps below |

Reporting rule: "no results" is not an outcome. State which classification applies and what the data quality was. Absence of evidence in data you do not collect is not evidence of absence.

### Converting hunts into detections

| Step | Action | Quality gate |
|---|---|---|
| 1 | Restate the hunt as a one-sentence detection hypothesis naming the behaviour, not the specific incident's indicators | Another analyst can understand what it detects without the hunt report |
| 2 | Generalise from the instance to the behaviour: replace a specific file name, address, or account with the behavioural pattern, unless the indicator itself is the point | The detection survives the adversary changing trivial indicators |
| 3 | Confirm the log source and required fields, and document them in the rule | The rule names its data dependencies |
| 4 | Check existing coverage in ATT&CK terms and in the local rule set to avoid duplication | Overlap is intentional and documented, or the new rule replaces the old |
| 5 | Author the rule in a portable format such as Sigma, with ATT&CK tags, level, status, and known false positives recorded | Metadata complete, including false positive examples |
| 6 | Convert with sigma-cli / pySigma to the target platform and review the generated query | Field mapping to the local schema verified, not assumed |
| 7 | Test against historical data: replay the hunt window and a wider benign window | True positive on the hunt evidence and an acceptable benign hit rate |
| 8 | Validate with an atomic test for the technique in an authorised environment where that is appropriate | Telemetry and alert both observed |
| 9 | Deploy in a monitoring or test status first, measure alert volume and analyst disposition | Volume and precision are known before it pages anyone |
| 10 | Promote to production, link the rule to its response guidance, and record the hunt it came from | An analyst receiving the alert knows what to do next |
| 11 | Tune on a schedule using disposition data; narrow with allow-lists of verified benign patterns rather than broad exclusions | Tuning does not silently remove true positive coverage |
| 12 | Retire or merge rules that no longer earn their noise | The rule set stays reviewable |

Detection quality considerations:

| Consideration | Practice |
|---|---|
| Durability | Prefer behaviour and TTP-level logic (top of the Pyramid of Pain) over indicator matching |
| Fidelity | Add context: user role, host role, parent process, time, and change records |
| Noise budget | Agree an expected alert volume before deployment and measure against it |
| Test evidence | Keep positive and negative test cases with the rule so changes can be regression-tested |
| Version control | Treat detections as code: review, version, and change-log them |
| Analytic provenance | MITRE CAR analytics provide a reference pattern, pseudocode, and unit tests to compare a local rule against |
| Community content | SigmaHQ hunting rules are broad starting points by design; they need local tuning before they become detections |

### Programme metrics

| Metric | What it shows | Misuse to avoid |
|---|---|---|
| Hunts completed per period | Throughput of the programme | Counting trivial indicator sweeps as equivalent to behaviour hunts |
| Hypotheses proven, disproven, inconclusive | Whether hunts are producing verdicts | Treating disproven as failure; a disproven hypothesis with good data is a success |
| Detections created or improved | Conversion of hunting into durable coverage | Counting rules shipped without measuring their noise |
| Data gaps found and closed | Whether hunting is improving visibility | Logging gaps with no owner or fix date |
| ATT&CK coverage change | Which techniques moved from unexamined to hunted or detected | Claiming coverage from a rule that has never fired or been tested |
| Mean time from hunt finding to incident declaration | Escalation speed | Punishing hunters for escalating uncertain findings |
| Repeat findings | Whether the same benign behaviour is chased repeatedly | A sign that knowledge is not being recorded |

### Hunting Maturity Model

| Level | Description | Gate to the next level |
|---|---|---|
| HMM0 Initial | Relies on automated alerting; little routine data collection; no hunting | Query access to collected data |
| HMM1 Minimal | Searches collected data for indicators from intelligence reports | Documented, repeatable procedures |
| HMM2 Procedural | Follows hunting procedures created by others against good data collection | Original hypothesis generation |
| HMM3 Innovative | Creates its own hunting procedures and hypotheses | Institutionalised feedback into detection |
| HMM4 Leading | Automates the majority of successful hunts, freeing analysts to create new ones | Sustained improvement; no further level defined |

Synthesis (cross-source): chain stacking with sequence analysis and the Pyramid of Pain. Stacking alone produces rare events, most of them benign. Stack first to find the rare instance of a technique, then require a second behaviour in sequence (for example a rare LSASS access followed within a short window by an archive creation or an outbound transfer), then express the pair as a TTP-level detection. No single source prescribes that exact chain: stacking comes from SANS practitioner material, sequence logic from analytic practice in MITRE CAR, and the durability argument from the Pyramid of Pain. The combination is what makes a hunt finding convertible into a detection that an adversary cannot evade by renaming a file.

Synthesis (cross-source): combine TaHiTI's backlog with PEAK's hunt types. Keep one backlog, but tag every abstract with its PEAK type. Backlogs drift toward intelligence-driven hunts because they arrive with a trigger and a deadline; baseline hunts, which make all later hunts cheaper, get starved. A type tag makes the imbalance visible and lets a programme deliberately reserve capacity for baseline and model-assisted work.

### Hypothesis template

| Field | Content |
|---|---|
| Hunt ID and title | Unique identifier and a short behaviour-based title |
| Trigger | Intelligence report, incident, change, gap, or prior hunt, with a reference |
| Hypothesis statement | One falsifiable sentence naming behaviour, technique, population, and window |
| ATT&CK mapping | Tactic, technique, and sub-technique IDs |
| Rationale | Why this is plausible and important in this estate |
| Data required | Sources, fields, coverage, and retention, with gaps noted |
| Method | Analytic techniques and the order they will be applied |
| Positive result | What evidence would confirm the hypothesis |
| Negative result | What evidence would disprove it |
| Benign explanations | Expected legitimate causes to test explicitly |
| Time box and owner | Who runs it and when it stops or escalates |
| Outcome and actions | Classification, detections, data fixes, and follow-up hunts |

### Worked hypothesis examples (structure only, adapt to local data)

| Hypothesis | ATT&CK | First data to check |
|---|---|---|
| A non-administrative account is requesting service tickets at a volume and encryption pattern consistent with Kerberoasting | T1558.003 | Directory events for service ticket requests, account roles |
| An unsigned or unexpected process is opening the LSASS process with broad access rights on user endpoints | T1003.001 | Process access telemetry, then file creation for dump output |
| A workstation is making regular, evenly spaced outbound web connections to a destination no peer workstation uses | T1071.001 | Proxy and flow records stacked by destination and interval |
| New scheduled tasks are being created with actions pointing into user-writable directories | T1053.005 | Task creation events joined to file creation |
| Data is being staged into archives and then uploaded to consumer cloud storage from a small set of hosts | T1560.001, T1567.002 | Archive creation telemetry joined to proxy uploads |
| A dormant account has authenticated from a new source and then enumerated directory groups | T1078, T1069 | Authentication logs joined to directory query records |

### Identity and cloud hunt additions

| ATT&CK ID | Technique | Hunt focus | Primary data |
|---|---|---|---|
| T1098.001 | Account Manipulation: Additional Cloud Credentials | New access keys, certificates, or credentials added to an identity outside a change window | Cloud audit logs |
| T1098.003 | Account Manipulation: Additional Cloud Roles | Role or policy attachments that raise privilege unexpectedly | Cloud audit logs, identity policy records |
| T1137 | Office Application Startup | Add-ins and startup artefacts used for persistence in office applications | Endpoint file and registry telemetry |
| T1114.003 | Email Collection: Email Forwarding Rule | New forwarding or redirect rules, especially to external addresses | Mailbox audit logs |
| T1606.001 | Forge Web Credentials: Web Cookies | Session cookie reuse from a different device or location than the original sign-in | Identity provider sign-in records |
| T1530 | Data from Cloud Storage | Bulk or unusual reads and downloads from cloud storage by a single principal | Cloud storage access logs |
| T1567.001 | Exfiltration Over Web Service: Exfiltration to Code Repository | Sensitive content pushed to external or personal repositories | Proxy logs, repository audit records |
| T1496 | Resource Hijacking | Unexpected compute creation consistent with cryptomining, including new regions and instance types | Cloud audit and billing records |
| T1526 | Cloud Service Discovery | Bursts of enumeration calls by a principal that does not administer the tenant | Cloud audit logs |
| T1580 | Cloud Infrastructure Discovery | Enumeration of storage, network, and identity resources after a new sign-in context | Cloud audit logs |

### Hunt cadence and backlog management

| Practice | Detail |
|---|---|
| Fixed cadence | Reserve recurring hunt time, commonly weekly or fortnightly, and protect it from triage |
| Backlog review | Re-prioritise abstracts as intelligence, incidents, and estate changes arrive |
| Time boxing | Every hunt has a stop point; an unfinished hunt becomes a scoped follow-up, not an open-ended search |
| Rotation | Rotate analysts through hunt types so baseline knowledge is shared, not held by one person |
| Pairing | Pair a hunter with a detection engineer when a hunt is likely to produce a detection |
| Re-hunting | Re-run a hunt after its detection ships, to confirm the detection catches what the hunt found |
| Retirement | Retire topics that are now reliably detected; hunting effort moves to the next gap |

### What a hunter must know about their own estate

| Knowledge area | Why it decides hunt quality |
|---|---|
| Administrative tooling in use | Most false leads are legitimate administration; knowing the real toolset ends them quickly |
| Service account behaviour | Service accounts have predictable sources, destinations, and schedules; deviation is high-value signal |
| Build and deployment pipelines | Pipelines legitimately download, execute, and modify at scale and mimic several techniques |
| Approved remote access paths | Lateral movement hunts are meaningless without knowing the sanctioned paths |
| Asset criticality and ownership | A finding's urgency depends on what the host does and who owns it |
| Change calendar | Peaks in tasks, services, and logons often map to planned change |
| Known blind spots | Hunts must state which hosts and tenants they could not examine |

## Tooling

> [!TIP]
> Tooling is described by function and documented behaviour. Tool access never substitutes for a hypothesis.

| Function | Tool class | Documented behaviour relied on | Cautions |
|---|---|---|---|
| Log analytics platform | SIEM / data platform | Indexes and searches large log volumes, supports aggregation, grouping, and counting used for stacking | Query cost and retention limits shape what can be hunted |
| Endpoint telemetry | EDR platform with historical search | Records process, network, file, and registry events and supports searching them across the estate and over time | Coverage and retention vary by agent deployment and licence |
| Endpoint hunting and collection | Velociraptor | VQL artifacts and hunts run across many endpoints from one server; results return centrally for analysis | Running a hunt is an active action on endpoints; authorise and scope it |
| Endpoint state queries | osquery | Exposes processes, users, listening ports, startup items, and other state as SQL tables, including on a schedule via osqueryd | Table availability differs by operating system |
| Structured telemetry on Windows | Sysmon | Logs process creation (1), network connections (3), process access (10), file creation (11), registry events (12 to 14), DNS queries (22), and other event types under a configurable policy | Configuration decides everything; a default or absent configuration leaves blind spots |
| Event log hunting | Hayabusa | Applies Sigma-compatible rules to Windows event logs and builds timelines | Works on collected logs; collection completeness is the limit |
| Event log search | Chainsaw | Hunts and searches Windows event logs using Sigma rules and custom logic | As above |
| Detection format | Sigma with sigma-cli / pySigma | Vendor-neutral YAML detection format; sigma-cli converts rules to many SIEM query languages through backends and pipelines | Conversion output must be checked against local field names |
| Analytic reference | MITRE Cyber Analytics Repository (CAR) | Publishes analytics with ATT&CK coverage, data requirements, pseudocode, implementations, and unit tests | Reference patterns need local data validation |
| Coverage visualisation | MITRE ATT&CK Navigator | Layers techniques on the ATT&CK matrix to show coverage, gaps, and hunt history | A coloured cell is a claim; back it with evidence |
| Detection testing | Atomic Red Team | Library of small ATT&CK-mapped tests, each describing the procedure and the telemetry a defender should see | Authorised environments only, with agreed safeguards |
| Adversary emulation | MITRE Caldera | Builds adversary profiles from ATT&CK techniques and runs automated emulation operations | Emulation is an active exercise, not a hunt; plan and authorise separately |
| File and memory matching | YARA | Pattern matching over files and memory using strings and conditions | Matches patterns, not intent; hits need analyst review |
| Network analysis | Zeek | Produces structured network logs such as connection, DNS, and HTTP records suitable for hunting | Sensor placement decides what traffic is visible |
| Threat intelligence | Intelligence platform or feeds | Supplies actor, campaign, and technique context for hypothesis generation | Intelligence describes what was seen elsewhere; local verification is still required |

Terminal and shell use during a hunt:

| Task | Realistic shell work | Note |
|---|---|---|
| Prepare log exports | Sort, deduplicate, and count field values in exported logs to perform a manual stack count | Record the exact commands so the analysis is repeatable |
| Convert a rule | Run sigma-cli to convert a Sigma rule to the target platform language | Review the output before using it in production |
| Validate a rule | Run the Sigma toolchain's check function to validate rule syntax and metadata | A valid rule is not necessarily a good detection |
| Test a file pattern | Run YARA against a defined sample set with both malicious and benign examples | Test sets need benign examples or every rule looks perfect |
| Summarise results | Aggregate hunt output into counts by host, user, and classification for the report | Keep the underlying detail linked to the summary |

## Evidence & reporting

Use one structure throughout: Evidence -> Finding -> Path.

| Element | Content required |
|---|---|
| Evidence | The query, the data source and window, the result set or representative records, and the counts before and after each filter |
| Finding | The classification of the hunt outcome and what the evidence establishes, at the confidence the data supports |
| Path | How the hunter got from hypothesis to finding: pivots taken, exclusions applied and why, corroborating sources, and what follows from the finding |

### Hunt report contents

| Section | Contents |
|---|---|
| Hunt identity | Hunt ID, owner, analysts, dates, authorisation reference |
| Trigger and abstract | Why this hunt, and the backlog entry it came from |
| Hypothesis | The exact statement tested, with ATT&CK techniques and sub-techniques |
| Data | Sources used, coverage, retention, and known gaps |
| Method | Queries and analytic techniques, in enough detail to repeat the hunt |
| Results | Counts at each stage, candidates examined, and how each was dispositioned |
| Classification | One outcome classification with its rationale |
| Findings | Malicious, benign, hygiene, and data findings, each as Evidence -> Finding -> Path |
| Actions | Detections to create, data to fix, follow-up hunts, and escalations, each with an owner |
| Coverage update | What changed in ATT&CK coverage records as a result |

### Evidence handling for hunt findings

| Rule | Detail |
|---|---|
| Preserve before you pivot away | Save the result set and query text; platform retention may delete the underlying events |
| Record the query exactly | A paraphrased query cannot be re-run to verify a finding |
| Keep counts honest | Report the raw count, the count after each exclusion, and the reason for each exclusion |
| Separate observation from interpretation | Record what the data shows, then what the hunter concludes from it |
| Package escalations completely | Incident responders need the hypothesis, the evidence, the affected hosts and accounts, and the time window, not a screenshot |
| Retain negative hunts | A disproven hypothesis with its data coverage recorded prevents duplicated effort |
| Mind personal data | Hunt records contain user behaviour; store and share them under the authorisation's handling rules |

## Defence notes

| Hunt lesson | Defensive change it implies |
|---|---|
| Valid accounts defeat perimeter controls (T1078) | Phishing-resistant authentication, conditional access, and anomaly review of logon context |
| Credential dumping is the pivot from one host to many (T1003) | Protect LSASS, tier administration, eliminate shared local credentials, monitor process access to LSASS |
| Living-off-the-land execution blends with administration (T1218, T1059) | Application control, script logging, and baselines of administrative tooling per role |
| Persistence is cheap and varied (T1547, T1543, T1053, T1505.003) | Alert on new services, tasks, autostarts, and web root files; baseline them continuously |
| Exfiltration prefers ordinary cloud services (T1567.002) | Egress policy, cloud storage governance, and outbound volume baselining |
| Defence impairment is an early move (T1562.001) | Tamper protection and alerting on agent or logging stoppage |
| Log clearing and gaps hide everything else (T1070.001) | Forward logs off the host promptly and alert on log source silence |
| Discovery bursts precede lateral movement (T1083, T1018, T1069) | Monitor enumeration volume per account and per host |
| Kerberoasting abuses legitimate ticket requests (T1558.003) | Long, managed service account passwords, and monitoring of service ticket request patterns |
| Data gaps are the most common hunt blocker | Collect process command lines, process access, DNS, and authentication centrally with retention matched to dwell time |

Outdated or weak practice to flag, not to copy:

| Practice | Status |
|---|---|
| Hunting only by hash and IP matching from feeds | HMM1-level indicator sweeping; finds known items only and misses behaviour |
| Ad hoc, undocumented searching presented as a hunting programme | Surveys of practice repeatedly find ad hoc hunting common; without hypotheses and records it cannot be repeated, measured, or converted into detections |
| Treating a model or anomaly score as a verdict | Model-assisted hunting surfaces candidates; a human must establish what they are |
| Building baselines once and never refreshing them | Estates change; stale baselines generate noise and hide new legitimate behaviour |
| Reporting "nothing found" without stating data coverage | Misleading; an unexamined data source is an unknown, not a negative |

## Common mistakes

| Mistake | Consequence | Correct approach |
|---|---|---|
| Hunting without a written hypothesis | Aimless searching that cannot be proven or disproven | Write a falsifiable, ATT&CK-mapped hypothesis first |
| Choosing a topic with no data to test it | An inconclusive hunt reported as reassurance | Verify data presence, fields, and retention during planning |
| Reporting no results as "no threat" | False assurance to leadership | Classify the outcome and state the data quality behind it |
| Stacking and stopping at the first rare item | Rare benign behaviour consumes the hunt | Work the tail systematically and record legitimate explanations |
| Assuming rare means malicious | Administrators and installers generate constant false leads | Corroborate in a second source and check change records |
| Building a baseline on compromised data | The adversary becomes part of "normal" | Validate baseline windows against known incident timelines |
| Never converting hunts into detections | The same hunt is repeated forever at analyst cost | Run the conversion workflow for repeatable, low-noise findings |
| Converting a hunt query directly into an alert | An exploratory search becomes a noisy production rule | Generalise, test historically, deploy in test status, and measure |
| Hunting only where tooling is convenient | Blind spots stay blind and are never documented | Let the hypothesis choose the data, and record the gaps it exposes |
| Escalating late because the hunt is not finished | An active compromise continues while the report is polished | Escalate on confirmation, immediately |
| Acting alone on a finding | Unauthorised remediation, destroyed evidence | Hand over to incident response |
| Losing the hunt record | Knowledge evaporates and the hunt is repeated | File the report, the queries, and the coverage update |
| Measuring success only by intrusions found | Programmes look worthless in quiet periods and get cut | Measure verdicts, detections, and data gaps closed as well |
| Copying community hunting rules into production unchanged | Noise, missed local context, and false confidence | Treat them as starting points and tune them locally |

## Deep dive: telemetry engineering for hunts

A hunt is bounded by telemetry that was decided months earlier,
usually by someone optimising for cost. Treating telemetry as a
hunt deliverable -- not a precondition someone else owns -- is
what separates a programme from a series of clever queries.

For each data source the programme depends on, maintain a
telemetry record:

| Field | Why it decides hunt quality |
|---|---|
| Collection mechanism | Agent, forwarder, API poll, or passive sensor; each fails differently |
| Population covered | Hosts, tenants, regions actually reporting, not licensed |
| Field completeness | Which fields are populated in practice, sampled, not documented |
| Retention in hot storage | The real hunt window, whatever the contract says |
| Ingest latency | Whether "not seen yet" can mean "not arrived yet" |
| Clock discipline | Whether cross-source sequencing is evidence or fiction |
| Tamper resistance | What a local administrator adversary can stop or alter |
| Cost driver | Volume, cardinality, or query compute; what will be cut first |
| Owner | Who can change collection, and how changes are requested |

Verify coverage empirically before trusting it. Pick a known
event -- a controlled logon, a scheduled task creation on a test
host, a DNS query for a unique name -- and find it in the
platform with the fields the hunt needs. A source that cannot
produce a known event on demand cannot support a disproven
hypothesis, and hunts planned on it should be reclassified as
telemetry projects until it can.

Silence is a signal class of its own. A host, tenant, or sensor
that stops reporting is either broken, decommissioned, or being
blinded, and the hunt programme should know which within a day.
Build the heartbeat check before building exotic analytics:
count distinct reporting hosts per source per day, alert on
drops against a rolling baseline, and record explained drops so
the check stays trusted.

Field-level decay is quieter than source loss. A platform upgrade
renames a field, an agent update stops populating command lines,
a parser change empties the parent-process column. Hunts keep
running and keep returning "nothing", and the nothing is
meaningless. Guard with canary queries: a small set of saved
searches with known non-zero results, run on a schedule, whose
failure pages the telemetry owner rather than the hunter.

> [!IMPORTANT]
> Every disproven hypothesis silently asserts "our telemetry
> would have shown it". That assertion needs its own evidence:
> coverage numbers, a canary result, and a retention check for
> the hunt window. Without them, the honest classification is
> inconclusive.

Retention deserves arithmetic, not adjectives. If realistic
dwell time is measured in weeks and hot retention is measured in
days, the programme can only hunt the recent past, and every
report should state the window it actually searched. Where
retention is short, hunt design changes: prioritise behaviours
that leave durable artefacts (accounts created, tasks scheduled,
rules added) over transient ones (a single process execution),
because durable artefacts remain visible after the logs rotate.

## Deep dive: statistical reasoning and base rates

Most hunt analytics are counting exercises, and counting has
failure modes that intuition handles badly.

The base-rate problem governs every rare-event hunt. In a large
estate, a behaviour that is 99.9 percent benign still produces a
steady stream of benign instances, and the one malicious instance
hides among them looking identical. Rarity is a triage ordering,
not a verdict. The hunter's job is to add the discriminating
context -- account role, host role, change record, sequence --
that moves a candidate from "rare" to "explained" or
"unexplained", and to record how many candidates were examined
to find the one that mattered.

Stacking has its own traps:

| Trap | Mechanism | Counter |
|---|---|---|
| Cardinality explosion | Stacking by a near-unique field makes everything rare | Stack by behaviour fields, not identifiers |
| Volume skew | One noisy host dominates every count | Normalise per host or per peer group first |
| Time-window artefacts | Maintenance windows and patch days look anomalous | Annotate known operational rhythms |
| Survivorship in baselines | Baseline built after compromise encodes the adversary | Validate baseline windows against incident history |
| Feedback loops | Allow-listing rare-but-benign stacks hides the next malicious one | Allow-list with reasons and review dates |
| Multiple comparisons | Testing enough slices guarantees an outlier somewhere | Decide slices from the hypothesis, not from the data |

Periodicity analysis needs the same discipline. Beacon-like
regularity is produced by update checks, telemetry agents,
licence renewals, and monitoring probes across every estate.
Regularity plus rarity plus a destination no peer uses is a
candidate; regularity alone is a description of software.
Measure interval variance rather than eyeballing timestamps, and
compare against the peer group before escalating.

Model-assisted hunting inherits all of this and adds opacity.
An outlier score is a ranking of unusualness under the model's
features, nothing more. Require the model to expose which
features drove each candidate, review the top of the ranking
with the same disposition discipline as a stack, and feed
dispositions back as labels. A model whose candidates are never
dispositioned is not assisting a hunt; it is generating
unreviewed suspicion at scale.

## Deep dive: identity-first hunting

Modern intrusions increasingly arrive as valid authentication
rather than as malware. Identity telemetry is therefore hunt
material of the first rank, and it has structure endpoint data
lacks: every event names a principal, a resource, an
authentication method, and a result.

Hunt shapes that identity data supports well:

| Shape | Signal | Benign explanations to test |
|---|---|---|
| Dormant account revival | First logon after long inactivity | Return from leave, reactivated service |
| New authentication method | First use of a factor, key, or certificate | Enrolment campaigns, device refresh |
| Consent and grant changes | New OAuth grants, added credentials, role elevation | Approved application rollouts |
| Session-context shift | Same session, new device, network, or geography | Travel, VPN egress changes, mobile networks |
| Privilege without process | Rights exercised with no matching change record | Emergency administration, undocumented process |
| Service principal drift | Machine identity touching new resources or regions | Deployment changes, autoscaling |
| Mailbox rule creation | Forwarding, deletion, or filing rules, especially external | Legitimate delegation, migration tooling |
| Token lifetime abuse | Refresh patterns inconsistent with client behaviour | Long-lived mobile sessions, offline clients |

Two joins make identity hunts decisive. Join authentication to
authorisation change: a logon is ordinary, a logon followed by a
grant, a rule, or a credential addition is a story. Join identity
to endpoint or cloud action: the same principal creating
infrastructure, reading storage in bulk, or enumerating directory
objects minutes after an unusual logon converts suspicion into a
path.

Service and machine identities need baselines of their own.
They are predictable by design -- fixed sources, fixed
destinations, fixed schedules -- so deviation is high-value
signal, but only if the programme has recorded what each machine
identity is for. An inventory of service principals with owners
and expected behaviour is hunt infrastructure; without it, every
machine-identity hunt starts by reverse-engineering legitimacy.

## Deep dive: cloud control-plane hunting

Cloud audit logs record the control plane: who asked the
provider to create, change, share, or delete resources. That
record is unusually complete and unusually literal, which makes
it strong hunt material and also easy to misread.

Principles that keep cloud hunts honest:

- Hunt the principal, not the resource. Resources are created
  and destroyed by automation constantly; a principal doing a
  new class of action is the signal.
- Separate human, workload, and provider-initiated activity
  before counting anything. Automation volume will otherwise
  bury the human-scale behaviour hunts usually seek.
- Treat policy and identity changes as the highest-value
  events: new credentials, attached policies, sharing changes,
  logging changes. They are the cloud equivalent of account
  manipulation and defence impairment combined.
- Watch logging itself. A principal that stops, narrows, or
  reroutes audit logging is either administering or blinding,
  and the hunt must determine which before anything else.
- Mind regions and accounts as peer groups. Activity in a
  region or account the organisation does not use is rare by
  construction and deserves review regardless of action type.
- Remember data-plane gaps. Management events show that a
  bucket policy changed; they may not show object reads.
  State which plane the hunt searched.

Cloud hunts also expose the cost dimension of telemetry:
data-plane logging is often disabled for volume reasons, so the
absence of read events is a configuration fact, not evidence
that nothing was read. Record that distinction in every cloud
hunt report.

## Deep dive: hunt-to-detection testing pipeline

Converting a hunt into a detection is an engineering change and
deserves engineering discipline. The pipeline that keeps
detections trustworthy:

| Stage | Practice | Failure it prevents |
|---|---|---|
| Specification | One-sentence behaviour statement, ATT&CK mapping, data dependencies | Rules nobody can explain or maintain |
| Positive test | The hunt evidence itself, replayed | Detections that never fire on the real thing |
| Negative test | Benign windows and known-legitimate examples | Detections that fire on administration |
| Atomic validation | Controlled technique execution in an authorised environment | Assuming telemetry exists because it should |
| Shadow deployment | Run in monitor mode, measure volume and dispositions | Paging analysts with an unmeasured rule |
| Promotion | Named owner, response guidance, review date | Orphaned rules that decay silently |
| Regression | Re-run positive and negative tests on every rule or schema change | Silent breakage from field renames |
| Retirement | Merge or delete rules that no longer earn their noise | Rule sets too large to review |

Detection-as-code is the organisational form of this pipeline:
rules in version control, reviewed like code, tested in
continuous integration against stored positive and negative
events, and deployed by automation rather than by console
edits. The hunt programme's contribution is the test material:
every hunt that produces a detection should also produce the
events that prove it, preserved with the rule.

Measure detections after promotion with the same honesty as
hunts: alert volume, disposition breakdown, time to triage,
and confirmed true positives. A detection that fires weekly
and is always benign is not coverage; it is a recurring cost
wearing coverage's clothing. Tune it, narrow it with verified
benign patterns, or retire it -- and record which.

> **The principle:** A hunt that ends in a tested detection has
> changed the estate's future. A hunt that ends in a report has
> changed only its past. Both are legitimate; only the first
> compounds.

## Deep dive: programme operating model

Programmes fail organisationally more often than analytically.
The operating choices that decide whether hunting survives
contact with a busy security team:

| Choice | Working pattern | Failure pattern |
|---|---|---|
| Time protection | Recurring hunt slots defended from triage | Hunting happens when the queue is quiet, i.e. never |
| Backlog ownership | One prioritised backlog, reviewed on cadence | Topics chosen by whoever shouts loudest |
| Skill rotation | Analysts rotate through hunt types and data sources | One hunter knows one source; absence ends the programme |
| Pairing | Hunter paired with detection engineering on likely conversions | Detections written later, from memory, without test data |
| Escalation clarity | Named incident-declaration path, rehearsed | Hunters improvising response or sitting on findings |
| Stakeholder rhythm | Regular reporting of verdicts, gaps closed, coverage change | Reporting only intrusions found, so quiet periods look like waste |
| Knowledge capture | Hunt records searchable by technique and data source | The same benign behaviour re-investigated every quarter |

Metrics should reward the behaviours the programme wants.
Counting hunts rewards trivial hunts. Counting intrusions
rewards luck. Counting verdicts reached, detections shipped
and measured, telemetry gaps closed, and repeat findings
eliminated rewards the loop itself. Publish the metrics with
their definitions, because a metric whose definition drifts
is a story, not a measurement.

Privacy and proportionality are operating constraints, not
afterthoughts. Hunt data is employee behaviour data. The
authorisation record names the purpose, the minimisation
applied, who may see candidate-level detail, and how long hunt
records are kept. A programme that cannot explain its handling
of personal data will lose access to the telemetry it needs,
and will deserve to.

## Worked walkthrough

One complete hunt on synthetic, tester-owned telemetry: hypothesis,
stacking, tail review, classification, and the conversion decision.
The data is generated in the script, so the loop runs anywhere with
Python 3; on a real estate the same shape runs as a SIEM/EDR query
over process-creation telemetry (Sysmon Event ID 1 or equivalent).

**Hypothesis (falsifiable, ATT&CK-mapped).** A document application
is spawning a command interpreter on user endpoints (T1204.002 User
Execution: Malicious File, leading to T1059.001 PowerShell). Positive
result: a parent->child stack of document-to-shell that change
records and software inventory cannot explain. Negative result: all
document child processes are the known rendering helpers. Inconclusive:
process telemetry missing parent fields or covering only part of the
fleet.

Save as `hunt_lab.py` and run `python3 hunt_lab.py`:

```python
#!/usr/bin/env python3
"""Synthetic hunt: stack process creations by parent->child, review tail."""
import collections, json
events = []
# Benign baseline: office and browser spawning their usual children
for i in range(400):
    events.append({"host": f"ws-{i%40:02d}", "parent": "WINWORD.EXE",
                   "child": "conhost.exe", "user": "alice"})
for i in range(300):
    events.append({"host": f"ws-{i%40:02d}", "parent": "chrome.exe",
                   "child": "chrome.exe", "user": "bob"})
for i in range(120):
    events.append({"host": f"ws-{i%40:02d}", "parent": "svchost.exe",
                   "child": "RuntimeBroker.exe", "user": "SYSTEM"})
# Planted marker behaviour: document spawning a shell, one host, one user
events.append({"host": "ws-17", "parent": "WINWORD.EXE",
               "child": "powershell.exe", "user": "alice",
               "marker": "LAB-HUNT-001"})
stack = collections.Counter((e["parent"], e["child"]) for e in events)
print("stacks rarest-first:")
for (parent, child), n in sorted(stack.items(), key=lambda kv: kv[1]):
    print(f"  {n:4d}  {parent} -> {child}")
rare = [e for e in events if stack[(e["parent"], e["child"])] <= 2]
print("tail candidates:", json.dumps(rare))
assert rare and rare[0]["marker"] == "LAB-HUNT-001"
print("classification: suspicious, unresolved -> corroborate in a "
      "second source, then escalate or convert")
```

Expected output:

```text
stacks rarest-first:
     1  WINWORD.EXE -> powershell.exe
   120  svchost.exe -> RuntimeBroker.exe
   300  chrome.exe -> chrome.exe
   400  WINWORD.EXE -> conhost.exe
tail candidates: [{"host": "ws-17", "parent": "WINWORD.EXE", "child": "powershell.exe", "user": "alice", "marker": "LAB-HUNT-001"}]
classification: suspicious, unresolved -> corroborate in a second source, then escalate or convert
```

> [!NOTE]
> Rarity ordered the review; it did not decide the verdict. The
> candidate is *suspicious, unresolved* until a second source
> speaks: PowerShell script-block logging (4104) for what ran,
> file creation for the document's origin, proxy/DNS for what it
> fetched. Only corroboration promotes it to confirmed malicious
> (escalate to incident response) or confirmed benign (record the
> explanation so the stack is allow-listed with a reason).

Conversion decision, following the pipeline in the deep dive: the
behaviour -- document application spawning a shell -- generalises
cleanly, so it becomes a detection candidate. Restate it without
the marker, keep the synthetic events as the positive test and the
820 benign events as the negative test, deploy in monitor mode,
and measure. The hunt record closes with the hypothesis, the query
shape, counts at each stage (821 events, 4 stacks, 1 candidate),
the classification, and the detection it produced. That record is
what makes the next hunt start further down the tail instead of
re-discovering this one.

## Self-check

- [ ] Authorization gate completed: target, scope, and permission recorded before any active step
- [ ] Hunt selected from a prioritised backlog with a recorded trigger and abstract
- [ ] Hypothesis written, falsifiable, and mapped to MITRE ATT&CK techniques
- [ ] Positive, negative, and inconclusive results defined before execution
- [ ] Data sources verified for presence, fields, coverage, and retention, with gaps recorded
- [ ] Analytic techniques chosen deliberately, with stacking or counting applied where they fit
- [ ] Candidates corroborated in a second source and checked against baselines and change records
- [ ] Confirmed malicious activity escalated to incident response immediately
- [ ] Outcome classified explicitly, never reported as a bare "nothing found"
- [ ] Hunt report written as Evidence -> Finding -> Path, with queries and counts preserved
- [ ] Repeatable findings converted into tested detections with recorded false positives
- [ ] ATT&CK coverage records and the hunt backlog updated from the results
- [ ] Data gaps raised as owned actions rather than noted and forgotten
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- Sqrrl Data, A Framework for Cyber Threat Hunting (2016): the Threat Hunting Loop (create hypothesis, investigate via tools and techniques, uncover new patterns and TTPs, inform and enrich automated analytics) and the Hunting Maturity Model.
- David J. Bianco, The Pyramid of Pain (2013, hash level added 2014): hash values, IP addresses, domain names, network and host artifacts, tools, and TTPs ranked by adversary cost.
- Splunk SURGe, PEAK Threat Hunting Framework (2023): Prepare, Execute, and Act with Knowledge; hypothesis-driven, baseline, and model-assisted (M-ATH) hunt types.
- FI-ISAC NL, TaHiTI: Targeted Hunting integrating Threat Intelligence (2018; TaHiTI 2.0 revision): Initiate, Hunt, and Finalize phases; hunt abstracts and backlog; outcomes of proven, disproven, and inconclusive.
- MITRE ATT&CK, Enterprise matrix and data sources: technique and sub-technique IDs, data sources, and data components used throughout the hunt catalogue.
- MITRE, Cyber Analytics Repository (CAR): analytics with ATT&CK coverage, data model, pseudocode, implementations, and unit tests.
- MITRE, ATT&CK Navigator: layer-based visualisation of technique coverage.
- SANS Institute practitioner material, including How to Build a Threat Hunting Capability (Shaun McCullough, SANS white paper) and the SANS Threat Hunting Survey series: hunt process, data requirements, stacking and least frequency of occurrence, and the prevalence of ad hoc hunting.
- Microsoft Sysmon documentation and the Sysmon configuration community: event IDs for process creation, network connection, process access, file creation, registry, DNS query, and WMI activity.
- Microsoft Windows Security auditing documentation: event IDs 4624, 4625, 4648, 4662, 4672, 4697, 4698, 4769, and 1102.
- SigmaHQ, Sigma specification and rule repository, including the rules-threat-hunting category (rules under Detection Rule License 1.1; sigma-cli and pySigma under LGPL-2.1): portable detection format and hunting rule starting points.
- Elastic, detection-rules repository: production detection rule structure, metadata, and testing practice used as a reference for hunt-to-detection conversion.
- Red Canary, Atomic Red Team (MIT License): ATT&CK-mapped atomic tests describing procedure and expected telemetry.
- MITRE, Caldera: ATT&CK-based adversary emulation used to validate hunt and detection assumptions.
- Velociraptor documentation (Velocidex): VQL artifacts and hunts for endpoint visibility and collection.
- osquery documentation: SQL-queryable operating system state tables.
- Yamato Security, Hayabusa, and WithSecure, Chainsaw documentation: Sigma-based Windows event log hunting.
- Zeek documentation: structured network logs for connection, DNS, and protocol activity.
- CERT.LV and Canadian Armed Forces Cyber Command, Threat Hunt Playbook: practitioner hunt methodology and Velociraptor-based hunt examples.
- awesome-threat-detection and awesome-incident-response curated lists: used only as discovery maps to the primary repositories above.

Verified locators for the entries above (checked against the
publishers' own pages; framework PDFs move, so re-verify at each
revision):

- Splunk SURGe, "Introducing the PEAK Threat Hunting Framework":
  https://www.splunk.com/en-us/blog/security/peak-threat-hunting-framework.html
- FI-ISAC NL, TaHiTI Threat Hunting Methodology v1.0 (2018):
  https://www.nvb.nl/media/wuyjffk0/def-tahiti-threat-hunting-methodology-1.pdf
- MITRE ATT&CK (Enterprise matrix, techniques, data sources):
  https://attack.mitre.org/ and https://attack.mitre.org/datasources/
- MITRE Cyber Analytics Repository (CAR): https://car.mitre.org/
- MITRE ATT&CK Navigator:
  https://github.com/mitre-attack/attack-navigator
- Microsoft Sysmon (Sysinternals) documentation:
  https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon
- SigmaHQ Sigma specification and rules:
  https://github.com/SigmaHQ/sigma
- Elastic detection-rules: https://github.com/elastic/detection-rules
- Red Canary Atomic Red Team:
  https://github.com/redcanaryco/atomic-red-team
- MITRE Caldera: https://github.com/mitre/caldera
- Velociraptor: https://github.com/Velocidex/velociraptor
- osquery: https://osquery.io
- Yamato Security Hayabusa: https://github.com/Yamato-Security/hayabusa
- WithSecure Chainsaw: https://github.com/WithSecureLabs/chainsaw
- Zeek documentation: https://docs.zeek.org/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

threat-hunting - IOC sweep across a filesystem or log set.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/threat_hunting.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py threat-hunting --help
```

Sinopsis: `usage: threat_hunting [-h] [--ioc [IOC ...]] [--iocs [IOCS ...]] [--max-size MAX_SIZE] [--max-hits MAX_HITS] [--evidence EVIDENCE] [root]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py threat-hunting --max-size 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py threat-hunting --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--max-size MAX_SIZE` | — |
| `--max-hits MAX_HITS` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
