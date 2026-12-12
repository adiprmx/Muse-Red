---
name: incident-response
description: Structured incident response from preparation through lessons learned: triage, scoping, containment, eradication, recovery, evidence preservation, and communications. Use when handling, planning, or reviewing a security incident.
---

# Incident Response
Run a security incident as a disciplined, evidence-preserving operation from first alert to lessons learned, anchored to NIST SP 800-61 and SANS PICERL.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Limit damage, remove the adversary, restore service, and learn, without destroying the evidence needed to do any of those well |
| Primary anchor | NIST SP 800-61, Computer Security Incident Handling Guide |
| Operational anchor | SANS PICERL: Preparation, Identification, Containment, Eradication, Recovery, Lessons Learned |
| Forensic anchor | NIST SP 800-86, Guide to Integrating Forensic Techniques into Incident Response |
| Ransomware anchor | Joint CISA / FBI / NSA / MS-ISAC #StopRansomware Guide response checklist |
| Behaviour anchor | MITRE ATT&CK technique IDs used to name adversary behaviour consistently |
| Core tension | Speed of containment versus completeness of scoping and evidence preservation |
| Core discipline | Decide, act, and record at the same time; an undocumented action is an action you cannot defend later |

### Framework reconciliation (read this first)

| Question | NIST SP 800-61 Rev. 2 | NIST SP 800-61 Rev. 3 (April 2025) | SANS PICERL |
|---|---|---|---|
| Structure | Four phases | Incident response mapped onto NIST Cybersecurity Framework 2.0 functions | Six sequential steps |
| Phase names | Preparation; Detection and Analysis; Containment, Eradication and Recovery; Post-incident Activity | Govern, Identify, Protect, Detect, Respond, Recover | Preparation, Identification, Containment, Eradication, Recovery, Lessons Learned |
| Status | Withdrawn 3 April 2025, superseded by Rev. 3 | Current NIST guidance | Practitioner model, still widely taught and used |
| Best use | Historical plans, audits, and older playbooks that still cite it | Governance, programme design, and CSF-aligned reporting | Live operational sequencing during an incident |
| How this skill uses it | Cited where its detailed handling guidance (prioritisation factors, containment criteria) remains the clearest published statement | Cited for current status and CSF alignment | Used as the operational spine because it separates containment, eradication, and recovery into distinct decisions |

- Contradiction resolved: sources disagree on whether the lifecycle has four phases or six steps. Both describe the same work. Rev. 2 groups containment, eradication, and recovery into one phase; PICERL splits them. Splitting them is operationally safer, because each has a different entry condition and a different failure mode.
- Contradiction resolved: some secondary sources still present Rev. 2 as current. It is not. Rev. 3 superseded it in April 2025. Plans should be migrated, but Rev. 2 detail (for example its prioritisation tables) is not wrong, only superseded as a structure.
- Incidents do not move in a straight line. New footholds found during eradication send the team back to identification and containment. Treat the phases as a loop with entry and exit criteria, not a conveyor belt.

### Definitions that must not be blurred

| Term | Meaning | Why the distinction matters |
|---|---|---|
| Event | An observable occurrence in a system or network | Most events are not incidents; treating every event as an incident exhausts the team |
| Adverse event | An event with a negative consequence | A filter between raw telemetry and investigation |
| Incident | A violation or imminent threat of violation of security policies, acceptable use policies, or standard security practices (NIST SP 800-61 wording) | Triggers the plan, the severity scheme, and notification clocks |
| Precursor | A sign that an incident may occur in the future, such as a vulnerability scan or a published exploit for a system you run | Feeds preparation and hunting, not emergency response |
| Indicator | A sign that an incident may have occurred or is occurring now, such as an alert for a buffer overflow or unexpected outbound traffic | Feeds detection and analysis |
| Breach | An incident in which data was accessed, disclosed, or lost without authorisation | A legal determination with notification consequences; do not declare it before the facts support it |
| Containment | Limiting the scope and magnitude of an incident | Buys time; does not remove the adversary |
| Eradication | Eliminating the components of the incident and the root cause | Removing malware without closing the entry vector is not eradication |
| Recovery | Restoring affected systems to normal operation and confirming they function normally | Includes a monitoring period, not just a restore |
| Dwell time | Time between initial adversary access and detection | Drives how far back scoping and backup trust must reach |

### Incident categories (NIST SP 800-61 attack-vector framing)

| Category | Typical examples | First scoping question |
|---|---|---|
| External / removable media | Malicious code from an infected USB device, infected peripheral | Which hosts has the media touched? |
| Web | Attack delivered through a web application or browser | Which application, which input path, which sessions? |
| Email | Malicious attachment, malicious link, mailbox compromise | Who received it, who opened it, what rules were created? |
| Impersonation | Spoofing, rogue access point, adversary-in-the-middle, injection presented as legitimate traffic | What was impersonated, and who trusted it? |
| Improper usage | A violation of acceptable use by an authorised user | Is this malicious, negligent, or a policy matter for HR and legal? |
| Loss or theft of equipment | Stolen laptop, lost phone, missing media | Was it encrypted, what data was on it, can it be wiped? |
| Attrition | Brute force, denial of service, resource exhaustion | Is the service degraded, and is attrition masking a second attack? |
| Other | Anything that does not fit the above | Record why it does not fit; new categories emerge from real incidents |

## When to use

| Situation | Use this skill? | Notes |
|---|---|---|
| Confirmed or strongly suspected compromise of a host, account, mailbox, or service | Yes | Start at triage; open the incident record immediately |
| Ransomware detonation or credible pre-encryption activity | Yes | Also apply the ransomware process considerations in Techniques |
| A single low-confidence alert with no corroboration | Partially | Use the triage and validation steps only; do not declare an incident prematurely |
| Planning, writing, or revising an incident response plan or playbook | Yes | Preparation sections and the self-check are the working material |
| Tabletop exercise design or facilitation | Yes | Use the workflow as the scenario spine and the common mistakes as injects |
| Post-incident review after closure | Yes | Lessons learned workflow and reporting structure |
| Routine vulnerability patching with no evidence of exploitation | No | That is vulnerability management; escalate here only if exploitation is found |
| A proactive search for unknown compromise with no triggering incident | No | That is threat hunting; if a hunt confirms compromise, hand over to this process |
| Legal advice on notification, ransom payment, or privilege | No | This skill structures the technical response; counsel decides legal questions |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active response step beyond passive log review begins until the items below are recorded in the incident record.

| Gate item | Must record | Blocks what if missing |
|---|---|---|
| Incident identifier | A unique ID, opening date and time, and the time zone used for all timestamps | Everything; untracked work cannot be reconstructed |
| Declaring authority | Name and role of the person who declared the incident | Escalation, external notification, destructive containment |
| Incident Commander | Named individual with authority to make containment and recovery decisions | Any decision that trades business availability for security |
| Target and scope | Systems, accounts, networks, tenants, and data in scope, plus what is explicitly out of scope | Collection or isolation outside the named scope |
| Permission basis | Employment role, engagement letter, retainer, or client authorisation covering response actions | Any action on systems the organisation does not own or operate |
| Legal involvement | Whether counsel is engaged, and whether the investigation is being run to preserve privilege | External statements, evidence handling decisions, ransom discussion |
| Insurer notification | Whether a cyber policy exists and whether notice has been given | Actions that could breach policy conditions |
| Evidence requirement | Whether evidence may be needed for legal, regulatory, disciplinary, or insurance purposes | Reimaging, rebuilding, or discarding affected media |
| Communications channel | The approved internal channel and the out-of-band fallback | Coordination if primary email or chat is compromised |
| Stop conditions | Actions that require fresh approval, for example taking a safety-critical or revenue-critical system offline | Automated or improvised destructive action |

Scope rules:

| Rule | Detail |
|---|---|
| Authorised use only | Response actions are taken only on systems and accounts the authorising organisation owns, operates, or has engaged the responder to handle |
| Third-party systems | Do not access, scan, or test an adversary system, a personal device outside policy, or another organisation's infrastructure; record indicators and refer them to counsel or law enforcement |
| Scope expansion | New systems enter scope only by a recorded decision of the Incident Commander, with the reason noted |
| Data minimisation | Collect what the incident requires; do not browse unrelated personal or business content found during collection |
| Time discipline | All timestamps recorded in one agreed zone (UTC is the usual choice) with the local zone noted where it matters |
| Change freeze awareness | Response changes are logged as incident actions, separate from normal change management, so they can be reversed or audited |

## Workflow

```mermaid
flowchart LR
    A["1 · Preparation (before any incident)"] --> B["2 · Declaration and activation"] --> C["3 · Detection, analysis, and triage"] --> D["4 · Scoping and investigation"] --> E["5 · Containment"] --> F["6 · Eradication"] --> G["7 · Recovery"] --> H["8 · Closure and post-incident activity"]
```

### Phase 0: Preparation (before any incident)

1. Establish an incident response policy that defines what an incident is, who declares one, and how severity is estimated.
2. Write an incident response plan that names roles, contact paths, escalation thresholds, and decision rights.
3. Build playbooks for the incident types the organisation actually faces: ransomware, mailbox compromise, credential theft, web compromise, lost device, insider misuse, third-party compromise.
4. Stand up centralised logging with retention long enough to investigate historical compromise, and confirm clocks are synchronised.
5. Deploy and test endpoint detection and response coverage; record known blind spots explicitly rather than assuming coverage.
6. Prepare an out-of-band communication channel and an offline copy of the plan, contact list, and playbooks.
7. Pre-arrange external help: legal counsel, forensic or incident response retainer, insurer contact, and law enforcement points of contact.
8. Verify backups exist, are isolated or immutable, and have been restore-tested; an untested backup is an assumption, not a control.
9. Run tabletop exercises that include executives, legal, and communications, not only technical staff.
10. Maintain an asset inventory and a ranked list of critical systems so triage and recovery order are decided in advance.

Exit criteria: the plan is approved, the team is named and reachable, tooling is tested, and at least one exercise has been run.

### Phase 1: Declaration and activation

1. Receive the report or alert and record the source, time, and exact wording of the initial report.
2. Open the incident record and start the timeline and decision log from the first minute.
3. Assign the Incident Commander, the technical lead, the scribe, the communications lead, and the legal contact.
4. Move coordination to the out-of-band channel if there is any reason to believe email or chat is compromised.
5. Set the update cadence for leadership and the working cadence for responders; publish both.
6. Issue an evidence preservation instruction: nothing in scope is to be deleted, rebuilt, or wiped without approval.

Exit criteria: roles are filled, the record exists, and preservation is in force.

### Phase 2: Detection, analysis, and triage

1. Validate that an incident has actually occurred; separate a true incident from a false positive, a test, or an authorised change.
2. Identify precursors and indicators and record which are confirmed, which are suspected, and which are ruled out.
3. Classify the incident by category and by affected business function.
4. Estimate severity and priority using the prioritisation factors in Techniques; do not handle incidents first-come, first-served.
5. Identify the affected systems, accounts, and data classes, and mark confidence for each.
6. Establish the earliest known adversary activity; this date bounds scoping, log review, and backup trust.
7. Determine whether data was accessed or exfiltrated, and state the evidence for and against.
8. Decide whether external notification clocks have started, and hand that question to counsel immediately.

Exit criteria: the incident is validated, classified, prioritised, and scoped well enough to choose a containment strategy.

### Phase 3: Scoping and investigation

1. Build a working timeline from logs, endpoint telemetry, identity records, and witness accounts.
2. Map observed behaviour to MITRE ATT&CK techniques so the team shares one vocabulary for what the adversary did.
3. Identify initial access, privilege escalation, persistence, lateral movement, command and control, and any exfiltration path.
4. Sweep for the same indicators and behaviours across the wider estate, not only on the first host found.
5. Identify every compromised account, including service accounts and dormant accounts, and every persistence mechanism.
6. Record what is not yet known as explicit open questions with owners, rather than leaving gaps implicit.
7. Re-estimate severity and scope as facts change; update the record, do not rewrite history.

Exit criteria: the team can state, with confidence levels, how the adversary got in, where they went, what they hold, and what they took.

### Phase 4: Containment

1. Choose a containment strategy using the criteria in Techniques and record the business trade-off accepted.
2. Apply short-term containment to stop immediate spread while preserving evidence.
3. Capture volatile evidence from priority hosts before isolation or shutdown changes state, where the evidence requirement demands it.
4. Block command-and-control destinations and malicious infrastructure at the network edge.
5. Disable or constrain compromised accounts, revoke active sessions and tokens, and force credential resets in a planned order.
6. Apply long-term containment so the business can operate while eradication is prepared, for example a rebuilt clean segment with tight monitoring.
7. Watch for adversary reaction; an adversary who notices containment may accelerate encryption, destruction, or exfiltration.
8. Decide explicitly whether to contain visibly now or observe briefly to complete scoping, and record who accepted that risk.

Exit criteria: spread has stopped or is controlled, evidence is preserved, and the adversary's known paths are closed or monitored.

### Phase 5: Eradication

1. Confirm the root cause and the initial access vector; eradication without root cause invites reinfection.
2. Remove malware, webshells, rogue accounts, malicious mailbox rules, scheduled tasks, services, and other persistence.
3. Close the entry vector: patch, reconfigure, remove exposed access, or retire the affected service.
4. Reset credentials in dependency order, including privileged, service, and shared accounts; for a domain compromise, plan the double reset of the Kerberos ticket-granting account described in Techniques.
5. Rebuild systems that cannot be confidently cleaned, from known-good media, rather than cleaning them in place.
6. Sweep the estate again for the same persistence and indicators after removal, and record the negative result as evidence.
7. Increase monitoring sensitivity on the affected segment before recovery begins.

Exit criteria: the adversary's access, persistence, and entry vector are removed, and a repeat sweep finds nothing.

### Phase 6: Recovery

1. Restore in dependency order: identity and authentication first, then core network services, then applications, then user endpoints.
2. Restore data only from backups verified to predate initial access and scanned in an isolated environment.
3. Validate that restored systems function normally from the business user's perspective, not only that they boot.
4. Return systems to production in stages, with enhanced monitoring and a named owner watching each stage.
5. Keep the incident open through an agreed monitoring period proportionate to dwell time and adversary sophistication.
6. Communicate restoration status in business terms: which services are back, which are degraded, and what remains.

Exit criteria: services are restored, validated, and monitored, and the business owner accepts the return to normal operation.

### Phase 7: Closure and post-incident activity

1. Confirm closure criteria with the Incident Commander, the business owner, legal, and the insurer where relevant.
2. Hold the lessons learned review while memory is fresh, typically within two weeks of closure.
3. Produce the final incident report using the Evidence to Finding to Path structure.
4. Convert findings into owned, dated corrective actions covering detection, prevention, response, and communications.
5. Update playbooks, the plan, and the asset and criticality lists with what the incident proved wrong.
6. Feed new indicators and behaviours into detection content and into the threat hunting backlog.
7. Close or formally transfer long-running actions; do not let them die silently in a document.
8. Archive the incident record and evidence according to the retention decision recorded at declaration.

Exit criteria: the report is issued, actions have owners and dates, and the preparation phase has absorbed the lessons.

## Techniques

### Prioritisation: NIST SP 800-61 factors

NIST SP 800-61 Rev. 2 prioritised incidents on functional impact, information impact, and recoverability. Rev. 3 broadens the example factor set. Both reject first-come, first-served handling.

| Factor | None / low end | Middle | High end |
|---|---|---|---|
| Functional impact | No effect on the ability to provide services | Critical service lost to a subset of users, or efficiency lost across all users | One or more critical services unavailable to all users |
| Information / data impact | No information exfiltrated, changed, deleted, or otherwise compromised | Proprietary or internal information compromised | Privacy breach involving personal or health data, or integrity loss in critical data |
| Recoverability | Predictable recovery with existing resources | Predictable recovery requiring additional resources, or extended recovery with existing resources | Recovery not possible, or unpredictable and requiring outside help |
| Asset criticality (Rev. 3 example factor) | Non-critical workstation or test system | Business-important server or shared service | Identity infrastructure, safety-related system, or primary revenue system |
| Stage of observed activity (Rev. 3 example factor) | Reconnaissance or a single blocked attempt | Execution, persistence, or privilege escalation established | Lateral movement, exfiltration, or impact in progress |
| Threat actor characterisation (Rev. 3 example factor) | Automated commodity malware, no human operator | Targeted intrusion, hands-on-keyboard activity | Actor known for extortion, destruction, or repeated return |

| Practice | Detail |
|---|---|
| Score each factor separately | A single blended number hides the reason for the priority; record the deciding factors |
| Re-score on change | Severity is a living estimate; a contained incident and an expanding one are not the same priority |
| Separate severity from priority | Severity describes impact; priority describes order of work given resources and time sensitivity |
| Record the rationale | The prioritisation decision is part of the incident record and is reviewed afterwards |

### Containment strategies and business trade-offs

| Strategy | What it does | Business cost | Evidence effect | Best when |
|---|---|---|---|---|
| Host isolation via endpoint tooling | Removes the host from the network while keeping it powered and manageable by the response platform | One host or a group unavailable | Preserves memory and disk state; remote collection remains possible | Default first move for a compromised endpoint |
| Network segment isolation at the switch or firewall | Cuts a whole segment off from the rest of the estate | Every service in the segment is affected | Preserves host state across the segment | Ransomware spread or unknown scope inside one segment |
| Account disablement | Stops a compromised identity authenticating | Legitimate user or service using that account stops working | Preserves the account for review; logon evidence remains | Credential compromise with a named account |
| Session and token revocation | Invalidates active sessions, refresh tokens, and remembered devices | Users are forced to re-authenticate | Closes access that a password reset alone leaves open | Cloud and SaaS account takeover |
| Edge blocking of command-and-control | Blocks known malicious domains, addresses, and URLs at proxy, DNS, or firewall | Occasional false blocking of a shared service | Leaves host evidence untouched | Confirmed indicators with low collateral risk |
| Service shutdown | Stops the affected application or service entirely | Full outage of that service | May destroy volatile data if done by powering off | Active destruction or uncontrollable spread |
| Powering off a host | Halts all activity immediately | Host unavailable; restart may trigger further damage | Destroys memory, network connections, and other volatile evidence | Last resort when a host cannot be disconnected, as the #StopRansomware checklist directs |
| Sinkholing or redirecting traffic | Routes malicious traffic to a controlled destination | Low if scoped to malicious destinations only | Generates observation data | When observation value outweighs immediate blocking, under legal advice |
| Delayed containment with monitoring | Leaves access in place briefly under intensified observation | Continued exposure during the delay | Improves scoping and identifies further footholds | Rarely, and only with a recorded executive risk acceptance |
| Clean-segment rebuild | Stands up a parallel clean environment and migrates services | Cost and effort of parallel running | Original environment stays intact for investigation | Long eradication timelines where the business cannot wait |

Containment decision criteria (after NIST SP 800-61):

| Criterion | Question to answer before acting |
|---|---|
| Potential damage and theft | What happens in the next hour if we do nothing? |
| Evidence preservation need | Will this action destroy evidence we are required or likely to need? |
| Service availability | Which business services does this action interrupt, and who accepts that? |
| Time and resources | Can we implement it fully, or only partially, with the people available now? |
| Effectiveness | Does it actually stop the adversary, or only the symptom we can see? |
| Partial versus total containment | Can a narrower action achieve the same effect? |
| Duration | Is this a short-term holding action or a long-term operating posture, and when is it reviewed? |

### Evidence preservation during response

Anchored to NIST SP 800-86 (forensic process: collection, examination, analysis, reporting) and RFC 3227 (evidence collection and order of volatility).

Order of volatility (collect most volatile first, after RFC 3227):

| Order | Source | Why it goes first | Typical loss trigger |
|---|---|---|---|
| 1 | Registers and cache | Nanoseconds of lifetime | Any continued execution |
| 2 | Routing table, ARP cache, process table, kernel statistics, memory | Exists only while the system runs | Shutdown, reboot, process exit |
| 3 | Temporary file systems | Overwritten quickly by normal activity | Continued operation |
| 4 | Disk | Persistent but changeable | Writes, cleanup tools, encryption |
| 5 | Remote logging and monitoring data | Persistent but subject to retention and rotation | Log rollover, adversary deletion |
| 6 | Physical configuration and network topology | Changes rarely | Reconfiguration |
| 7 | Archival media | Most stable | Media destruction or loss |

Operating-system volatile data order (NIST SP 800-86):

| Order | Item | Note |
|---|---|---|
| 1 | Network connections | They time out or disconnect on their own |
| 2 | Login sessions | Who is connected changes minute to minute |
| 3 | Contents of memory | Running code, in-memory credentials, command history, encryption keys |
| 4 | Running processes | Including processes that should not exist |
| 5 | Open files | And which user or process holds them |
| 6 | Network configuration | Interfaces, routes, VPN state |
| 7 | Operating system time | Needed to align every other timestamp |

Evidence handling rules:

| Rule | Detail |
|---|---|
| Decide the evidence requirement early | If there is any chance of legal, regulatory, disciplinary, or insurance use, preserve by default |
| Work on copies | Examine verified copies; originals stay sealed and untouched |
| Hash at collection | Compute a cryptographic hash such as SHA-256 at acquisition and verify it at each transfer |
| Chain of custody | Record who collected each item, when, where, how, and every subsequent transfer and storage location |
| Write protection | Use a write blocker or equivalent control when imaging storage media so the source cannot be altered |
| Contemporaneous notes | Record actions as they happen, with times; reconstructed notes written days later are visibly weaker |
| Photograph and label | Record the physical state, screen state, cabling, and device identifiers before moving equipment |
| Secure storage | Store evidence with access control and an access log; evidence everyone can open is evidence no one can vouch for |
| Cloud evidence | Snapshot volumes, export audit logs, and preserve tenant-level logs before retention or instance termination destroys them |
| Retention decision | Record how long evidence is kept and who authorises destruction |

### Scoping techniques

| Technique | What it establishes | Data needed |
|---|---|---|
| Indicator sweep | Every host, account, or message that touched a known indicator | Centralised endpoint, proxy, DNS, and email logs |
| Behaviour sweep | Everywhere a technique was used, regardless of the specific indicator | Endpoint telemetry with process, command line, and network events |
| Identity review | Which accounts the adversary controls or used | Authentication logs, privileged group membership, token and session records |
| Timeline reconstruction | Sequence and earliest access date | Synchronised logs across hosts, identity, network, and cloud audit trails |
| Persistence inventory | Every mechanism that would let the adversary return | Autoruns, services, scheduled tasks, startup items, mailbox rules, federation and application registrations |
| Exfiltration assessment | Whether data left, how much, and by which path | Proxy, DNS, cloud storage, and file access records plus staging artefacts |
| Backup trust assessment | Which restore points predate initial access | Backup catalogue plus the established earliest access date |
| Negative confirmation | That a system or segment shows no sign of the incident | The same telemetry used for positive findings, recorded as a checked result |

### Behaviour mapping with MITRE ATT&CK (common incident techniques)

| ATT&CK ID | Technique | Where responders usually meet it |
|---|---|---|
| T1566.001 | Phishing: Spearphishing Attachment | Initial access for mailbox and endpoint compromise |
| T1566.002 | Phishing: Spearphishing Link | Credential harvesting and session theft |
| T1078 | Valid Accounts | Adversary operating with stolen credentials, often indistinguishable from legitimate use without context |
| T1110 | Brute Force | Password guessing against exposed authentication |
| T1190 | Exploit Public-Facing Application | Web and VPN appliance compromise |
| T1133 | External Remote Services | VPN and remote access abuse |
| T1059.001 | Command and Scripting Interpreter: PowerShell | Execution and defence evasion on Windows |
| T1059.003 | Command and Scripting Interpreter: Windows Command Shell | Execution via built-in shell |
| T1055 | Process Injection | Hiding code inside a legitimate process |
| T1003.001 | OS Credential Dumping: LSASS Memory | Harvesting credentials from memory for reuse |
| T1003.006 | OS Credential Dumping: DCSync | Requesting replication data to obtain domain credential material |
| T1021.001 | Remote Services: Remote Desktop Protocol | Lateral movement between Windows hosts |
| T1021.002 | Remote Services: SMB / Windows Admin Shares | Lateral movement and remote execution |
| T1021.004 | Remote Services: SSH | Lateral movement on Linux and network devices |
| T1547.001 | Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder | User-level persistence |
| T1053.005 | Scheduled Task/Job: Scheduled Task | Timed or triggered persistence and execution |
| T1505.003 | Server Software Component: Web Shell | Persistent access to a compromised web server |
| T1071.001 | Application Layer Protocol: Web Protocols | Command and control over HTTP or HTTPS |
| T1105 | Ingress Tool Transfer | Bringing additional tooling into the environment |
| T1560.001 | Archive Collected Data: Archive via Utility | Staging data in an archive before exfiltration |
| T1567.002 | Exfiltration Over Web Service: Exfiltration to Cloud Storage | Data leaving to attacker-controlled cloud storage |
| T1486 | Data Encrypted for Impact | Ransomware encryption |
| T1490 | Inhibit System Recovery | Deleting shadow copies and backups to block recovery |
| T1562.001 | Impair Defenses: Disable or Modify Tools | Tampering with security tooling and logging |

### Eradication specifics

| Item | Action | Verification |
|---|---|---|
| Malware and tooling | Remove binaries, scripts, and dropped files on every affected host, not only the first | Repeat sweep returns no matches |
| Persistence | Remove every mechanism found in the persistence inventory | Autoruns and configuration review clean on re-check |
| Rogue accounts | Delete or disable adversary-created accounts and unexpected group memberships | Directory diff against a known-good baseline |
| Mailbox artefacts | Remove malicious inbox rules, forwarding, delegates, and registered authenticator or application access | Mailbox audit review with the owner |
| Web artefacts | Remove webshells and unauthorised content, then rebuild the application from source where integrity is doubtful | File integrity comparison against the released build |
| Credentials | Reset passwords, revoke sessions and tokens, rotate keys and secrets, replace certificates where compromise is plausible | Old credentials demonstrably fail; new logons are monitored |
| Domain compromise | Reset the Kerberos ticket-granting account password twice, allowing replication between resets, as Microsoft guidance directs for domain recovery | Replication healthy, no legacy ticket anomalies, privileged accounts all reset |
| Entry vector | Patch, reconfigure, or retire the exploited service; add the missing control that allowed access | Vulnerability re-scan and configuration review |
| Logging gaps | Restore or repair logging and security tooling the adversary impaired (T1562) | Test events arrive in the central platform |

### Recovery specifics

| Step | Detail | Trap it avoids |
|---|---|---|
| Verify backup integrity first | Confirm backups are not encrypted, deleted, or corrupted before planning around them | Building a recovery plan on unusable data |
| Choose a restore point older than initial access | Restoring from inside the dwell window can restore the adversary's persistence | Reinfection from a poisoned restore point |
| Scan restored data in isolation | Check restored systems and data with endpoint tooling before reconnecting them | Reintroducing malware into a clean segment |
| Rebuild identity first | Domain controllers and identity services from known-clean media before dependent services | Applications authenticating against a still-compromised directory |
| Reimage rather than clean where confidence is low | A rebuilt host is a known quantity; a cleaned host is an opinion | Hidden persistence surviving a cleanup |
| Stage the return | Bring services back in priority order with monitoring, not all at once | An unobserved failure or reinfection across everything at once |
| Watch intensively after return | Heightened monitoring for an agreed period, with named reviewers | Missing the adversary's second attempt |

### Communications discipline

| Audience | Owner | Content discipline |
|---|---|---|
| Response team | Incident Commander | Facts, tasks, decisions, and next update time; one channel, one log |
| Executives | Incident Commander with communications lead | Impact, decisions needed, expected duration; business language, no speculation |
| Legal and insurer | Counsel | Notification obligations, privilege, evidence, and any extortion communication |
| Affected users | Communications lead | What they must do, what they must not do, and where to get help |
| Customers and partners | Communications lead with counsel | Accurate, approved statements; only what is established, never speculation about cause or attribution |
| Regulators | Counsel | Notifications within the applicable deadline, using the required content and channel |
| Law enforcement | Counsel and Incident Commander | Voluntary engagement, evidence sharing agreed in advance |
| Media and public | Designated spokesperson only | Holding statements prepared in advance; responders do not comment individually |

| Rule | Why |
|---|---|
| Assume the adversary can read internal mail and chat | Move coordination out of band as soon as compromise of those systems is plausible |
| One spokesperson externally | Contradictory statements create legal and reputational damage that outlives the incident |
| Never speculate about attribution or scope in writing | Early statements are routinely wrong and are hard to retract |
| Keep a decision log separate from chat | Chat is unsearchable under pressure and is not a record of who decided what |
| Pre-draft templates in preparation | Notification letters, holding statements, and user instructions written during a crisis are slow and error-prone |
| Respect notification clocks | Examples: GDPR requires notification to the supervisory authority within 72 hours of becoming aware of a personal data breach unless it is unlikely to result in risk; sector and contract rules may be shorter |
| Do not let the technical team negotiate with an extortionist | Negotiation is a legal and executive decision with sanctions and law enforcement implications |

### Ransomware-response considerations (process level)

Anchored to the joint CISA / FBI / NSA / MS-ISAC #StopRansomware Guide checklist. This section is about process decisions, not about operating adversary tooling.

| Stage | Process considerations |
|---|---|
| Detection and analysis | Determine which systems are impacted and isolate them; take the affected segment offline at the switch where possible; if a device cannot be disconnected, power it down to stop spread; triage impacted systems for restoration priority |
| Evidence first where possible | Take a system image and memory capture of a sample of affected devices; preserve highly volatile evidence and evidence with short retention before it is lost |
| Reporting | Report to the relevant authorities and consider requesting assistance; notify the insurer and counsel; follow the breach notification duties in the incident and communications plans |
| Exfiltration check | Treat data theft as a separate question from encryption; double extortion means data is commonly taken before encryption, so restoring from backup does not close the incident |
| Containment and eradication | Identify the initial access path and the tooling used for staging and transfer; reset credentials broadly; remove persistence before any restore |
| Recovery | Rebuild from known-clean sources, restore in dependency order, verify backup integrity, and monitor restored systems before full reconnection |
| Payment decision | An executive and legal decision, never a technical one; it involves sanctions screening, law enforcement advice, insurer terms, and no guarantee of a working decryptor or of data deletion |
| Free decryptors | Check whether a published decryptor exists for the variant through law enforcement or recognised public projects before considering any other route |
| Communications | Prepare for leak-site pressure and staged publication threats; align internal, customer, and regulatory messaging through counsel |

Synthesis (cross-source): combine the #StopRansomware isolation order with the NIST SP 800-86 volatility order. Isolate at the network layer first, because that stops spread without destroying memory; capture memory and disk images from a representative sample second; power down only the devices that cannot be disconnected. One source gives the isolation preference and the other gives the evidence order; together they prevent the common outcome where every affected machine is switched off in the first ten minutes and the investigation loses the only copies of the encryption keys, the running malware, and the network connections that would have scoped the incident.

Synthesis (cross-source): combine the double-extortion model with backup trust assessment. Because exfiltration precedes encryption, the recovery question and the notification question have different evidence and different clocks. Run them as two parallel workstreams with different owners: recovery owns restore points and service order; disclosure owns what was taken, from where, and in which window. Closing the recovery workstream must never close the incident while the disclosure workstream is still open.

### Roles and decision rights

| Role | Owns | Must never be the same person as |
|---|---|---|
| Incident Commander | Overall response, priorities, containment and recovery decisions, executive reporting | The person doing hands-on collection on the critical host |
| Technical lead | Investigation direction, scoping, eradication plan | Sole approver of their own eradication claim |
| Analyst / responder | Collection, analysis, and remediation tasks | The scribe for their own actions |
| Scribe | Timeline, decision log, and evidence register | Nobody; this role is dedicated |
| Communications lead | Internal and external messaging, templates, spokesperson coordination | A responder improvising external statements |
| Legal counsel | Notification, privilege, evidence, extortion, and law enforcement questions | The technical decision maker |
| Business owner | Service impact acceptance and return-to-service sign-off | The person requesting an early, unverified return |
| Executive sponsor | Resource, funding, and risk acceptance above the Incident Commander's authority | Absent; this role must be reachable |

### Severity scheme example

| Level | Description | Activation | Update cadence |
|---|---|---|---|
| SEV-1 | Critical service unavailable, confirmed data breach, or active destructive attack | Full team, executives, counsel, insurer | Hourly or as agreed |
| SEV-2 | Significant compromise contained, or a critical service degraded | Core team and counsel | Several times daily |
| SEV-3 | Limited compromise, no critical service impact, no confirmed data loss | Core team | Daily |
| SEV-4 | Minor incident, single host or account, no spread | Assigned responder | At closure |
| Not an incident | False positive, authorised activity, or test | Record and close with reasoning | None |

### Response metrics that are actually measurable

| Metric | Definition | Use |
|---|---|---|
| Time to declare | First credible report to incident declaration | Finds friction in escalation |
| Time to contain | Declaration to effective containment | Measures decision speed, not tool speed |
| Time to eradicate | Containment to verified removal | Exposes scoping quality |
| Time to recover | Eradication to validated return of service | Separates technical restore from business acceptance |
| Dwell time | Initial access to detection | Bounds investigation depth and backup trust |
| Recurrence rate | Incidents repeating a previous root cause within a defined period | Tests whether lessons learned changed anything |
| Action completion | Corrective actions completed by their dates | Prevents lessons learned becoming a wish list |

### Tabletop exercise design

| Element | Practice |
|---|---|
| Scenario | Base it on a plausible incident for this estate, with a named initial access path |
| Injects | Add facts in stages: a second host, an exfiltration clue, a media enquiry, a notification deadline |
| Participants | Include executives, legal, communications, and service owners, not only responders |
| Decisions | Force real decisions with trade-offs, and record them as the team would in an incident |
| Friction targets | Contact paths, access to tooling, backup knowledge, out-of-band channel, approval for downtime |
| Output | A short list of gaps with owners and dates, fed into preparation |
| Frequency | Regularly, and after any major change to the estate or the team |

## Tooling

> [!TIP]
> Tooling is described by function and documented behaviour. No tool substitutes for the decision process above.

| Function | Tool class | Documented behaviour relied on | Cautions |
|---|---|---|---|
| Case and timeline | Incident case management platform | Records incidents, observables, tasks, timelines, and analyst notes in one case record | A case tool is only as good as the discipline of recording contemporaneously |
| Endpoint visibility | Endpoint detection and response (EDR) platform | Records process creation with command lines, network connections, file and registry activity; supports isolating a host from the network while retaining management access | Isolation capability and telemetry depth vary by product and licence; verify in preparation |
| Live collection | Velociraptor | Uses VQL queries and artifacts to collect endpoint evidence and run hunts across many endpoints from one server; supports offline collectors for disconnected hosts | Collection is an active action on endpoints; scope and authorise it |
| Triage collection | KAPE (Kroll Artifact Parser and Extractor) | Collects defined target artifacts quickly from a host and parses them with companion parsers | Targeted collection is not a full disk image; choose deliberately |
| Memory capture | Vendor or open-source memory acquisition tools | Capture the contents of RAM to a file for later analysis | Capture changes memory slightly and must be documented; capture before shutdown |
| Memory analysis | Volatility 3 | Parses memory images using symbol tables to list processes, network connections, and loaded modules | Results depend on correct symbols for the operating system build |
| Event log hunting | Hayabusa | Applies Sigma-compatible detection rules to Windows event logs and produces a timeline | Rule quality determines result quality; review hits rather than trusting counts |
| Event log search | Chainsaw | Searches and hunts through Windows event logs using Sigma rules and custom detection logic | As above; confirm the log set is complete |
| Endpoint state queries | osquery | Exposes operating system state as SQL-queryable tables for inventory, process, user, and configuration questions | Agent coverage and table availability differ by platform |
| Log analytics | SIEM / log platform | Centralises, indexes, and queries logs and telemetry across sources with saved searches and alerts | Retention and ingestion gaps silently limit every investigation |
| Detection content | Sigma rules and sigma-cli / pySigma | Sigma is a vendor-neutral YAML format for log detection; sigma-cli converts rules to target SIEM query languages using backends and processing pipelines | Conversion is not deployment: field mapping to the local schema must be verified |
| Detection validation | Atomic Red Team | Provides small, ATT&CK-mapped tests that exercise a single technique so defenders can confirm telemetry and detection | Run tests only in authorised environments, never as an unapproved action on production |
| Network evidence | Packet capture and flow records | Flow records show who talked to whom and how much; full capture shows content where not encrypted | Capture volume and retention are limited; preserve early |
| Identity evidence | Directory and identity provider audit logs | Record sign-ins, token issuance, privilege changes, application consents, and mailbox rule changes | Some audit tiers and retention windows are licence-dependent |
| Backup platform | Backup and recovery tooling with immutability options | Catalogues restore points, supports isolated restore, and reports job success or failure | A successful backup job is not proof of a successful restore; test restores |
| Communications | Out-of-band messaging and voice bridge | Provides coordination independent of corporate email and chat | Must be set up and tested before it is needed |
| Hashing and imaging | Standard hashing and imaging utilities | Compute SHA-256 digests and produce bit-level copies of media | Record tool, version, and settings in the evidence log |

Terminal and shell use during response:

| Task | Realistic shell work | Note |
|---|---|---|
| Verify evidence integrity | Compute and compare SHA-256 digests of an original and a copy | Record both values in the custody record |
| Inventory collected files | List files with sizes and timestamps into the case record | Timestamps must state their time zone |
| Search exported logs | Use text search tools to find an indicator across exported log files | Record the exact query or pattern used so it can be repeated |
| Convert detection content | Run sigma-cli to convert a Sigma rule into the local SIEM language | Review the converted query before use |
| Check time synchronisation | Compare host time against the reference source | Clock skew corrupts timelines; record offsets found |
| Package evidence | Create an archive of a defined evidence set with a manifest and digests | Archiving is a custody event; log it |

## Evidence & reporting

Use one structure throughout: Evidence -> Finding -> Path.

| Element | Content required |
|---|---|
| Evidence | The artefact, log extract, image, or record relied on, with its source system, collection time, collector, and hash where applicable |
| Finding | What the evidence establishes, stated at the confidence the evidence supports, with alternative explanations considered |
| Path | How the finding was reached and what follows from it: the reasoning chain, the affected scope, and the action or decision it drives |

### Evidence register

| Field | Record |
|---|---|
| Evidence ID | Unique identifier per item |
| Description | What the item is, in plain language |
| Source | Host, account, tenant, log source, or person it came from |
| Collected by / at | Name, role, date, time, and time zone |
| Method | Tool and settings used, and whether a copy or an original |
| Integrity | Hash algorithm and value, and verification results |
| Custody | Every transfer, storage location, and access, in order |
| Retention | How long it is kept and who authorises disposal |

### Reporting products

| Product | Audience | Timing | Contents |
|---|---|---|---|
| Initial incident notification | Leadership, counsel | At declaration | What is known, what is not, severity estimate, immediate actions, next update time |
| Situation update | Leadership, stakeholders | At the agreed cadence | Change since last update, current scope, decisions needed, expected duration |
| Technical investigation report | Response team, detection engineering | During and at closure | Evidence, findings, paths, timeline, ATT&CK mapping, indicators, open questions |
| Notification letters and regulatory filings | Regulators, affected individuals, partners | Within applicable deadlines | Content determined by counsel for the specific obligation |
| Final incident report | Leadership, audit, insurer | At closure | Full Evidence -> Finding -> Path account, impact, cost, and corrective actions |
| Lessons learned record | Whole response group | Within about two weeks of closure | What worked, what failed, owned and dated improvements |

### Writing rules for findings

| Rule | Reason |
|---|---|
| Separate fact, inference, and opinion | Readers must be able to see what is proven and what is judgement |
| State confidence explicitly | Confirmed, probable, possible, and unknown are different claims |
| Give times with zones | A timeline without a zone is not a timeline |
| Name the evidence behind each finding | A finding with no evidence reference cannot be checked or reused |
| Record negative results | "We searched X and found nothing" is evidence and prevents repeated work |
| Avoid attribution claims beyond the evidence | Technique overlap between actors is common; overclaiming damages credibility |
| Keep the decision log with the report | Decisions made under uncertainty are defensible when the information available at the time is recorded |

## Defence notes

| Lesson from response work | Defensive change it implies |
|---|---|
| Valid accounts are the most reusable adversary path (T1078) | Phishing-resistant multi-factor authentication, conditional access, and rapid session revocation |
| Credential dumping enables lateral movement (T1003) | Credential Guard or equivalent protections, tiered administration, no shared local administrator passwords, privileged access workstations |
| Persistence is varied and cheap to create (T1547, T1053, T1505.003) | Application control, autoruns baselining, and alerting on new services, tasks, and mailbox rules |
| Recovery is inhibited before encryption (T1490) | Isolated or immutable backups, separate backup credentials, and restore testing |
| Defences are impaired early (T1562.001) | Tamper protection on security tooling and alerting on logging or agent stoppage |
| Exfiltration uses ordinary services (T1567.002, T1048) | Egress monitoring, cloud storage controls, and alerting on unusual outbound volume |
| Initial access is usually mundane (T1566, T1190, T1133) | Email filtering and user reporting, patching of edge services, and no exposed remote access without strong authentication |
| Logging gaps decide what can be proven | Centralised logging with retention matched to realistic dwell time, and alerting on log source silence |
| Identity is the recovery dependency | Protected, separately backed-up identity infrastructure and a documented rebuild path |
| Communications fail when they depend on compromised systems | Maintained out-of-band channel and offline plan copies |

Outdated or weak practice to flag, not to copy:

| Practice | Status |
|---|---|
| Treating a hash blocklist as a primary detection strategy | Weak on its own: hashes are trivial for an adversary to change (bottom of the Pyramid of Pain); useful for scoping, not for durable detection |
| Cleaning an infected host in place and returning it to service as the default | Superseded for any host where compromise depth is uncertain; rebuild is the defensible default |
| Restoring the most recent backup without checking it against the initial access date | Unsafe in any incident with dwell time; restore points inside the dwell window may contain persistence |
| Relying on antivirus signature scans to declare a host clean | Insufficient evidence; absence of a signature hit is not absence of compromise |
| Handling incidents in arrival order | Explicitly rejected by NIST SP 800-61 prioritisation guidance |

## Common mistakes

| Mistake | Consequence | Correct approach |
|---|---|---|
| Reimaging or wiping hosts before scoping | Destroys the evidence needed to find other footholds | Preserve first, then rebuild under a recorded decision |
| Powering off every affected machine immediately | Volatile evidence, encryption keys, and connection state are lost | Isolate at the network layer; power down only what cannot be disconnected |
| Containing only the first host found | Adversary returns from an undiscovered foothold | Scope across the estate before declaring containment |
| Resetting one password and stopping | Sessions, tokens, and other accounts remain valid | Reset and revoke broadly, in dependency order, including service accounts |
| Declaring eradication after removing visible malware | Persistence and the entry vector remain | Eradicate persistence and close the root cause, then re-sweep |
| Restoring from a backup taken during dwell time | Persistence is restored with the data | Choose a restore point older than initial access and scan it in isolation |
| Coordinating over compromised email or chat | Adversary reads the response plan as it is written | Move to the out-of-band channel early |
| Communicating speculation to customers or media | Retractions, legal exposure, loss of trust | Approved statements based only on established facts |
| Missing a notification deadline | Regulatory and contractual consequences independent of the technical outcome | Hand notification clocks to counsel at declaration |
| Letting the technical team decide on ransom payment | Sanctions, legal, and insurance consequences | Escalate to executives and counsel; technicians supply facts |
| No scribe and no timeline | The report becomes reconstruction from memory | Assign a scribe at activation and log contemporaneously |
| Skipping lessons learned | The same incident recurs with the same failures | Hold the review, assign owners and dates, and track completion |
| Treating the incident as closed when systems are restored | Exfiltration, disclosure, and corrective actions remain open | Close against explicit criteria covering all workstreams |
| Over-collecting unrelated data | Privacy and legal exposure, slower analysis | Collect to the recorded scope and minimise |
| Assuming tooling coverage that was never verified | Blind spots discovered mid-incident | Verify coverage and retention during preparation |

## Deep dive: identity-first incidents

Modern incidents are identity incidents with host symptoms. A stolen
session token, a consented malicious OAuth application, or a
compromised privileged account gives the adversary durable access
that survives reimaging every endpoint they touched. Scoping that
starts and ends with hosts will declare eradication while the
adversary still holds the keys.

> [!IMPORTANT]
> Eradication is not complete while any adversary-held credential,
> session, token, consent grant, or federation trust remains valid.
> Hosts are replaceable; identity is the persistence layer.

### Identity scoping checklist

| Surface | What to enumerate | Evidence source |
|---|---|---|
| Accounts used | Every account the adversary authenticated as, including service and dormant accounts | IdP sign-in logs, directory audit |
| Sessions and tokens | Active refresh tokens, session cookies, remembered devices | IdP session/token inventory, conditional-access logs |
| Consent grants | OAuth applications consented, scopes held, who consented and when | Directory audit, application consent records |
| Authentication methods | New MFA methods, app passwords, FIDO keys, phone numbers added | Directory audit, authentication-method changes |
| Privilege changes | Role assignments, group memberships, just-in-time activations | Directory audit, privileged-access logs |
| Federation and trust | New federation trusts, signing certificates, SAML/OIDC configuration changes | IdP configuration audit |
| Mailbox persistence | Inbox rules, forwarding, delegates (see email analysis) | Mailbox audit |
| API keys and secrets | Cloud access keys, service-account keys, personal access tokens created or used | Cloud audit logs, secret-manager audit |

Each row is a scoping question with a named data source. "No sign of
identity compromise" is only meaningful after each surface was
actually checked, in a window that starts before earliest known
adversary activity.

### Credential reset sequencing

Resetting credentials in the wrong order locks out responders,
breaks services, or leaves the adversary a working path back in.
Sequence by dependency and record each step in the decision log:

1. **Preserve first.** Export sign-in, audit, and consent records
   before resets change the state being investigated, where
   retention or tooling would otherwise lose them.
2. **Revoke sessions and tokens** for compromised accounts.
   A password reset alone does not invalidate existing sessions in
   many identity systems; the adversary's token keeps working.
3. **Remove persistence grants.** Revoke malicious OAuth consents,
   delete adversary-added authentication methods, app passwords,
   and API keys. These survive password resets by design.
4. **Reset privileged accounts**, then service accounts with their
   service owners present, then general user accounts in scope.
   Service accounts reset without coordination cause outages that
   get blamed on the response.
5. **Domain compromise:** reset the Kerberos ticket-granting
   account (`krbtgt`) password twice, allowing replication between
   resets, per Microsoft forest-recovery guidance — once is not
   enough because the previous password remains valid for ticket
   decryption until the second reset pushes it out.
6. **Rotate shared secrets** the adversary could have read: vault
   contents, application secrets, signing keys where exposure is
   plausible. Record what was rotated and what was judged unexposed,
   with reasoning.
7. **Verify.** Confirm old credentials and tokens demonstrably fail,
   watch first logons of reset accounts, and keep heightened
   monitoring on identity logs through recovery.

### Token theft and adversary-in-the-middle

Session-token theft (including AiTM phishing relays) changes the
evidence picture: sign-ins look legitimate because they are — the
adversary replays a real session. Signals to hunt:

- A valid session used from a new ASN, geography, or user agent
  without a corresponding fresh authentication.
- Authentication succeeding with MFA satisfied, from infrastructure
  the user has never used, minutes after a phishing report.
- Token use inconsistent with device posture: a session bound to a
  managed device appearing from an unmanaged one, where the IdP
  records that binding.
- Mailbox rules or consent grants created shortly after such a
  sign-in; token thieves move to persistence quickly.

Response follows the sequencing above, with session revocation as
the urgent step and phishing-resistant MFA (FIDO2/WebAuthn) as the
structural fix, because origin-bound credentials cannot be relayed
through a lookalike sign-in page.

## Deep dive: cloud and SaaS incident specifics

Cloud incidents break three on-premises assumptions: there may be no
host to image, the control plane is an API whose logs are the
evidence, and the adversary can create resources faster than the
team can inventory them.

| Assumption that fails | Cloud reality | Response adjustment |
|---|---|---|
| "Image the disk" | Ephemeral instances, managed services, SaaS data | Snapshot volumes and export audit logs before termination or retention expiry |
| "Isolate the host" | Identity and API keys are the network | Disable keys and sessions; apply deny policies at the account/subscription level |
| "Check the firewall" | Egress is API calls to storage services | Review cloud audit and storage access logs for exfiltration paths |
| "Our tenant, our logs" | SaaS audit retention is licence-tiered and short | Export early; record retention limits as scoping bounds |
| "Delete the bad resource" | Adversary-created resources may hold evidence or be the only copy | Inventory and preserve, then delete under a recorded decision |

Cloud scoping questions, in order:

1. Which identities (users, roles, service accounts, keys) were
   used, from where, and what did they call?
2. What was created, modified, or deleted — including logging,
   alerting, and backup configuration itself? Adversaries disable
   the evidence first.
3. What data was read or copied, including snapshots shared,
   storage made public, or exports to external accounts?
4. What persistence was planted: new keys, roles, federation,
   scheduled functions, or resources in unused regions?
5. Which other accounts, subscriptions, or tenants share the
   compromised identity or trust?

Containment in cloud is usually an identity action (disable key,
revoke session, attach an explicit deny) plus a network action
(security-group isolation) — in that order, because the API path
bypasses the network path. Eradication must include deleting or
neutralising adversary-created resources and rotating every secret
the compromised identity could read, not only the ones it was seen
using.

## Deep dive: decision log and timeline discipline

The timeline records what happened; the decision log records what
the team chose, with the information available at the time. Both are
written contemporaneously by the scribe. Reconstructed after the
fact, they become advocacy; written live, they are evidence.

### Decision log template

| Field | Content |
|---|---|
| Time (UTC) | When the decision was made |
| Decision | The action chosen, in one sentence |
| Decider | Named person and role |
| Alternatives considered | Options rejected and why |
| Information available | Facts known at the time, with confidence |
| Risk accepted | Business or evidence risk the decision carries |
| Review trigger | Event or time at which the decision is revisited |

Decisions that must always appear: incident declaration, severity
changes, containment strategy and any delay, destructive actions
(reimage, power-off, account disablement affecting services),
external notifications, ransom-related escalations, recovery order,
and closure. A decision made in a corridor and never logged will be
re-litigated in the post-incident review from memory, badly.

### Timeline construction rules

- One time zone for the master timeline (UTC), with local times
  noted only where a witness or business record requires it.
- Every entry carries its source: log system, host, witness, or
  ticket. Unsourced entries are marked as such, not silently
  trusted.
- Record clock-skew findings per source as they are discovered; a
  host five minutes fast corrupts every correlation it touches.
- Distinguish event time, detection time, and report time. Dwell
  time and response metrics depend on keeping them separate.
- Negative entries belong: "searched proxy logs 1–7 May for
  indicator X, no hits" prevents repeat work and bounds claims.
- Never rewrite history. Corrections are appended with a note;
  the original entry and its correction both stay visible.

## Deep dive: notification clocks and legal interfaces

Notification duties run on clocks that start whether or not the
technical investigation feels ready. The responder's job is to hand
counsel the facts early and keep the clocks visible; counsel owns
the legal determination. Examples of the shape (not legal advice,
and always jurisdiction- and sector-specific):

| Regime (example) | Clock shape | Trigger concept |
|---|---|---|
| GDPR Article 33 | 72 hours to the supervisory authority where required | Becoming aware of a personal data breach |
| Contractual duties | Often 24–72 hours to customers or partners | Confirmed incident affecting their data or service |
| Cyber-insurance policy | Prompt notice as a condition of cover | Discovery of a potentially covered incident |
| Sector regulation | Varies; some financial and health regimes are short | Defined incident categories, sometimes before full scoping |
| Law-enforcement reporting | Voluntary in many cases, mandatory in some sectors | Extortion, fraud, or critical-infrastructure impact |

Operational rules:

- Identify applicable clocks at declaration, not at closure, and
  put them on the incident record with owners.
- "Awareness" is a legal concept with a factual basis; record when
  the organisation first had credible evidence, contemporaneously.
- Preserve privilege deliberately if counsel directs it: how the
  investigation is commissioned and reported changes what must be
  disclosed. That is counsel's call, made early.
- Technical staff supply facts (what data, whose, how many records,
  what window); they do not draft the legal conclusion.
- Ransom payment, negotiation, and sanctions screening are
  executive and legal decisions. The technical team's contribution
  is impact facts, recovery options, and decryptor availability.

## Deep dive: recovery validation and return to service

Recovery fails in two directions: returning too early (adversary or
corruption returns with the service) and returning without
validation (the service is up but wrong). Validation is a checklist
with named owners, not a feeling.

| Validation | Method | Owner |
|---|---|---|
| Identity clean | Reset verification, consent and role review, sign-in monitoring | Identity lead |
| Restore point trust | Backup predates earliest adversary activity; integrity scanned in isolation | Recovery lead |
| Application function | Business-user acceptance tests, not only process startup | Business owner |
| Data integrity | Record counts, checksums, or reconciliation against a trusted source | Data owner |
| Logging restored | Test events visible in the central platform for each restored source | Detection lead |
| Monitoring heightened | Named reviewers, defined period, escalation path | Incident Commander |
| Rollback ready | Criteria and mechanism to pull the service again if indicators recur | Recovery lead |

Stage the return: identity and core services first, then
applications in dependency order, then endpoints. Each stage has an
entry condition (previous stage validated), a monitoring window, and
a named owner watching it. The incident stays open through the
monitoring period proportionate to dwell time and adversary
sophistication; closing at "systems restored" abandons the
exfiltration, disclosure, and corrective-action workstreams.

Return-to-service communication states, in business terms: what is
back, what is degraded, what is still unavailable, what users must
do differently (password resets, re-enrolment), and when the next
update arrives. It does not speculate about attribution or declare
the adversary gone beyond what eradication evidence supports.

## Deep dive: playbook quality and exercise injects

A playbook is good if a tired responder at 03:00 can execute it
without inventing steps. Test playbooks against these criteria:

| Criterion | Test |
|---|---|
| Entry condition | Does it state exactly what triggers it and who declares? |
| First hour | Are the first actions sequenced, owned, and tool-specific? |
| Decision points | Are containment trade-offs presented as decisions with criteria, not prose? |
| Contacts | Are names, numbers, and out-of-band paths current and tested? |
| Evidence | Does it say what to preserve before each destructive step? |
| Exit condition | Does it state what "done" means and who accepts it? |
| Dependencies | Are identity, backup, and vendor dependencies named with fallbacks? |

Tabletop injects that reliably expose real gaps:

- The primary IdP is the compromised system; responders cannot log
  in to the tools the playbook assumes.
- Backups exist but the backup console credentials were in the
  compromised vault.
- The adversary is reading internal chat; the team must move
  out-of-band mid-exercise.
- A regulator's clock expires before scoping completes; counsel
  needs facts the team has not prioritised collecting.
- The insurer requires its own forensic firm; the retainer the team
  called is not on the panel.
- A second, unrelated incident starts during recovery; severity and
  staffing decisions must be re-made explicitly.
- The ransom note claims exfiltration; recovery and disclosure
  workstreams must run in parallel with different owners.
- A key responder is unreachable; decision rights must transfer by
  the documented succession, not by improvisation.

Record exercise outcomes as owned, dated actions into preparation —
the same discipline as lessons learned. An exercise whose gaps are
not tracked is theatre.


## Worked walkthrough

A tabletop-grade run-through of a synthetic identity incident in an
authorised lab. All names are fictional; the marker is
`LAB-MARKER-IR-01`. It shows the artefacts a real response produces —
record, timeline, decision log, evidence register — in the order
they are created.

> [!NOTE]
> This is a paper exercise with harmless local commands. In a live
> incident every active step sits inside the authorisation record
> and the Incident Commander's decisions.

### Step 1 — Declare and open the record

Scenario inject: the IdP alerts on a valid session for
`finance.lead@example.org` used from an unfamiliar ASN, twenty
minutes after that user reported a phishing message. The on-call
lead declares `INC-LAB-01`, names an Incident Commander, a scribe,
and a communications lead, and moves coordination to the
out-of-band channel because mailbox compromise is plausible.

```bash
mkdir -p inc-lab-01/{evidence,exports}
cat > inc-lab-01/record.md <<'EOF'
# INC-LAB-01 LAB-MARKER-IR-01
Declared: 2026-12-01T09:30:00Z by on-call lead
Commander: A. Commander   Scribe: S. Scribe   Comms: C. Lead
Scope: identity tenant example.org, mailbox finance.lead, IdP logs
Out of scope: production payment systems (finance owns recall)
Notification clocks: counsel to confirm at declaration
EOF
cat inc-lab-01/record.md
```

### Step 2 — Preserve before containing

Export first, reset second. The scribe logs each export with a hash:

```bash
# Synthetic exports standing in for IdP sign-in and audit logs
printf 'time,user,asn,result\n2026-12-01T09:10Z,finance.lead,AS64500,success-mfa\n' \
  > inc-lab-01/exports/signins.csv
printf 'time,actor,action\n2026-12-01T09:12Z,finance.lead,inbox-rule-create\n' \
  > inc-lab-01/exports/audit.csv
sha256sum inc-lab-01/exports/*.csv | tee inc-lab-01/evidence/hashes.txt
```

`AS64500` is in the private-use ASN range (RFC 6996), so the
synthetic data names no real network. In production these exports
come from the IdP and mailbox audit surfaces named in the identity
scoping checklist, preserved before session revocation changes the
state under investigation.

### Step 3 — Triage, scope, and decide containment

Facts so far: phishing report, then an MFA-satisfied sign-in from
new infrastructure, then an inbox rule created. That shape fits
session-token theft with mailbox persistence. Severity is set from
the prioritisation factors — information impact potentially high
(finance mailbox), functional impact currently low, recoverability
predictable with identity actions — and recorded with its rationale,
not as a bare number.

The decision log entry for containment:

```text
Time (UTC): 2026-12-01T09:45:00Z
Decision: Revoke sessions and reset credentials for finance.lead;
          remove inbox rule after exporting it; hunt tenant for the
          same ASN and rule pattern.
Decider: A. Commander
Alternatives: Observe for one hour to complete scoping — rejected,
          payment-diversion risk outweighs scoping value.
Information available: phishing report, anomalous valid session,
          rule creation; exfiltration unknown.
Risk accepted: user lockout during finance close; comms to brief.
Review trigger: hunt results or any payment instruction found.
```

### Step 4 — Eradicate identity persistence, in sequence

Following the credential-reset sequencing in the deep dive:

1. Export the inbox rule set and consent grants (evidence), then
   remove the rule and any malicious OAuth consent.
2. Revoke sessions and refresh tokens for the account; verify the
   old session fails.
3. Reset the password and review authentication methods for
   adversary-added factors.
4. Hunt the tenant for the same ASN, rule pattern, and consent
   application across all accounts — scoping by behaviour, not only
   by the first account.
5. Ask finance whether any bank-detail instruction was actioned;
   if yes, recall and fraud notification run in parallel, owned by
   finance and counsel.

### Step 5 — Recover, validate, and close against criteria

Recovery validation for this incident: identity clean (reset
verified, no surviving grants), mailbox rules reviewed with the
owner, sign-in monitoring heightened for an agreed period with a
named reviewer, and the phishing message purged tenant-wide with a
verified zero on re-search. The final report follows
Evidence -> Finding -> Path, states exfiltration as unknown with the
searches that bounded it, and converts lessons into owned actions:
phishing-resistant MFA for finance, alerting on inbox-rule creation
and new consent grants, and a playbook update naming token theft as
the first hypothesis when MFA-satisfied sign-ins follow phishing
reports.

Closure requires the Commander, business owner, and counsel to agree
the criteria are met — including the disclosure workstream, which
does not close just because the account is recovered.


## Self-check

- [ ] Authorization gate completed: target, scope, and permission recorded before any active step
- [ ] Incident declared by a named authority, with a named Incident Commander
- [ ] Incident record, timeline, and decision log started at activation and kept contemporaneously
- [ ] Out-of-band communications in use where compromise of normal channels is plausible
- [ ] Incident validated, classified, and prioritised using recorded factors rather than arrival order
- [ ] Earliest known adversary activity established and used to bound scoping and backup trust
- [ ] Evidence preserved in order of volatility, hashed, and under chain of custody
- [ ] Containment strategy chosen against explicit criteria, with the business trade-off recorded
- [ ] Scoping covered accounts, persistence, lateral movement, and exfiltration, not only the first host
- [ ] Eradication removed persistence and closed the root cause, then was verified by a repeat sweep
- [ ] Credentials reset and sessions revoked in dependency order, including privileged and service accounts
- [ ] Recovery used verified restore points older than initial access, restored in dependency order, and monitored
- [ ] Notification obligations identified at declaration and owned by counsel
- [ ] Ransomware payment questions escalated to executives and counsel, never decided technically
- [ ] Final report written as Evidence -> Finding -> Path, with confidence and negative results stated
- [ ] Lessons learned held, with owned and dated corrective actions fed back into preparation
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- NIST SP 800-61 Rev. 2, Computer Security Incident Handling Guide (2012): four-phase lifecycle, precursors and indicators, prioritisation by functional impact, information impact, and recoverability, and containment strategy criteria. Withdrawn 3 April 2025. https://csrc.nist.gov/pubs/sp/800/61/r2/upd1/final
- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile (April 2025): current NIST incident response guidance aligned to the Cybersecurity Framework 2.0 functions. https://csrc.nist.gov/pubs/sp/800/61/r3/final
- NIST SP 800-86, Guide to Integrating Forensic Techniques into Incident Response (2006): forensic process of collection, examination, analysis, and reporting; order of volatility for operating system data; chain of custody and integrity verification. https://csrc.nist.gov/pubs/sp/800/86/final
- RFC 3227, Guidelines for Evidence Collection and Archiving (2002): order of volatility and evidence collection principles. https://www.rfc-editor.org/rfc/rfc3227
- SANS Institute, Incident Handler's Handbook and the PICERL model: Preparation, Identification, Containment, Eradication, Recovery, Lessons Learned.
- CISA, FBI, NSA, and MS-ISAC, #StopRansomware Guide (updated May 2023) and the CISA ransomware response checklist: isolation, imaging and memory capture of a sample of affected devices, triage for restoration, reporting, and containment and eradication steps.
- CISA National Cyber Incident Scoring System (NCISS): prioritisation categories derived from NIST SP 800-61, including functional impact, information impact, and recoverability.
- MITRE ATT&CK, Enterprise matrix: technique names and IDs used for behaviour mapping, including T1566, T1078, T1003, T1021, T1547, T1053, T1505.003, T1071, T1567.002, T1486, T1490, and T1562. https://attack.mitre.org/matrices/enterprise/
- Microsoft Learn, Active Directory recovery guidance: resetting the krbtgt account password twice as part of forest recovery.
- Regulation (EU) 2016/679 (GDPR), Article 33: notification of a personal data breach to the supervisory authority within 72 hours where required. https://eur-lex.europa.eu/eli/reg/2016/679/oj
- SigmaHQ, Sigma specification and rule repository (Detection Rule License 1.1 for rules; sigma-cli and pySigma under LGPL-2.1): vendor-neutral detection format used to carry response findings into detections.
- Velociraptor documentation (Velocidex): VQL-based endpoint collection and hunting, including offline collectors.
- Eric Zimmerman / Kroll, KAPE documentation: targeted artifact collection and parsing.
- Yamato Security, Hayabusa documentation: Sigma-based Windows event log fast forensics and timeline generation.
- WithSecure, Chainsaw documentation: hunting and searching Windows event logs with Sigma rules.
- osquery documentation: SQL-queryable operating system state tables.
- Red Canary, Atomic Red Team: ATT&CK-mapped atomic tests for validating telemetry and detections.
- CERT.LV and Canadian Armed Forces Cyber Command, Threat Hunt Playbook: practitioner incident and hunt workflows built around Velociraptor.
- awesome-incident-response curated list: index of incident response tooling and playbooks used as a discovery map to primary tool documentation.

- NIST Cybersecurity Framework (CSF) 2.0 (CSWP 29, February 2024): the Govern/Identify/Protect/Detect/Respond/Recover functions Rev. 3 maps incident response onto. https://www.nist.gov/cyberframework
- CISA, Known Exploited Vulnerabilities Catalog: authoritative known-exploited status used when an incident's entry vector is a vulnerability. https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- Microsoft Learn, "Prevent dangling DNS entries and avoid subdomain takeover" and Active Directory forest recovery guidance: identity and DNS persistence checks during eradication. https://learn.microsoft.com/en-us/azure/security/fundamentals/subdomain-takeover
- FIRST, Traffic Light Protocol (TLP) Version 2.0: handling labels for incident information shared externally. https://www.first.org/tlp/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

incident-response - build the first-hour picture.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/incident_response.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py incident-response --help
```

Sinopsis: `usage: incident_response [-h] [--hours HOURS] [--max-items MAX_ITEMS] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py incident-response --hours 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py incident-response --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--hours HOURS` | — |
| `--max-items MAX_ITEMS` | — |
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
