---
name: siem-log-analysis
description: Query-driven log analysis across Splunk SPL, Microsoft Sentinel KQL, and Elastic: log source fluency, triage query patterns, and hunting pivots in centralised telemetry. Use when investigating an alert or hunting inside a SIEM.
---
# SIEM & Log Analysis

Turn a vague alert or hunting idea into a precise, rerunnable query, validate it against raw events, and record what the telemetry actually proves.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Investigate alerts and hunt for attacker activity by querying centralised logs in a SIEM, moving from a framed question to validated evidence without guessing from summaries alone. |
| Primary anchor | Splunk Search Processing Language (SPL) reference and Search Manual: pipeline commands, search-time and index-time fields, data models, and `tstats`. |
| Other anchors | Microsoft Learn KQL reference and Microsoft Sentinel table reference: Kusto operators, `SecurityEvent`, `SigninLogs`, `AuditLogs`, `AzureActivity`, and Defender XDR hunting tables. |
| Other anchors | Elastic documentation: Kibana Query Language (KQL), Event Query Language (EQL), ES\|QL, and the Elastic Common Schema (ECS) field reference. |
| Other anchors | MITRE ATT&CK: technique IDs used only as a mapping layer over query patterns, never as a substitute for observed evidence. |
| Core tension | Breadth versus precision: a wide query finds the signal but is slow, expensive, and noisy; a narrow query is fast but silently misses variants, late logs, and unparsed fields. |
| Core discipline | Frame the question first, name the sources that can answer it, build the smallest query that tests it, validate hits against raw events, and document the query so another analyst can rerun it and get the same result. |

> **The principle:** A SIEM centralises telemetry from endpoints, identity systems, servers, network devices, and cloud control planes so an analyst can ask one question across many hosts at once. The value is correlation and scale. The risk is false confidence: the SIEM only contains what was collected, parsed, normalised, and retained, and every one of those stages can fail silently.

Three facts shape all work in this skill:

- Absence of results is not evidence of absence. It may mean no activity, a missing source, a broken parser, a time-range error, a field-name error, or retention that has already expired.
- A field name is a local contract. The same concept appears as `src_ip`, `src`, `Source_Network_Address`, `source.ip`, or `IpAddress` depending on platform, add-on, and normalisation. Confirm the actual field name in the actual index or table before trusting a query copied from elsewhere.
- Aggregation hides detail. Every `stats`, `summarize`, or `STATS` result must be traceable back to the raw events that produced it. If you cannot drill from the summary row to its events, you do not yet have a finding.

The three platforms covered here share a pipeline idea but differ in syntax, field naming, and time handling:

| Platform | Query language | Starting point | Time column or control |
|---|---|---|---|
| Splunk | SPL | `index=` and `sourcetype=` in the base search | `_time`, plus `earliest=` and `latest=` modifiers |
| Microsoft Sentinel / Log Analytics | KQL (Kusto Query Language) | A table name, for example `SecurityEvent` | `TimeGenerated`, filtered with `ago()` |
| Microsoft Defender XDR hunting | KQL | A hunting table, for example `DeviceProcessEvents` | `Timestamp`, filtered with `ago()` |
| Elastic Security / Kibana Discover | Kibana KQL for filtering, EQL for sequences, ES\|QL for piped aggregation | An index pattern or data view over data streams | `@timestamp`, plus the Discover time picker |

Fluency means knowing which language answers which shape of question well:

- Filtering and aggregation over many events: SPL `stats`, KQL `summarize`, ES|QL `STATS`.
- Keeping the aggregate beside each event: SPL `eventstats`, KQL patterns using `join` back to a summarised subquery.
- Ordered sequences of events on the same entity: Elastic EQL `sequence by`, SPL `transaction` or `streamstats` patterns, KQL self-joins on time windows.
- Fast counts over large volumes: Splunk `tstats` over indexed fields or accelerated data models, KQL summarisation over materialised or summarised data where available, Elastic aggregations over indexed ECS fields.

## When to use

Use this skill when any of the following applies:

- A SIEM alert, notable event, or incident needs triage and the first task is to establish what actually happened, on which hosts, for which accounts, and in what order.
- An incident responder asks a scoping question: which other hosts, users, or source addresses show the same activity in the window.
- A threat hunt starts from a hypothesis, for example a technique from MITRE ATT&CK, and needs a query that would find it if it occurred in the retained telemetry.
- A detection needs testing: does the query fire on known activity, stay quiet on the agreed baseline, and return results fast enough to run on a schedule.
- A timeline must be built from multiple log sources whose clocks, time zones, and field names differ.
- A coverage question arises: which sources are present, which are missing, and which parsers are dropping or misnaming fields.

Do not use this skill when:

- The evidence exists only on a single host and has not been forwarded; use host forensic acquisition first, then query the SIEM for scoping once collection is confirmed.
- The question is about tuning the SIEM platform itself, index architecture, ingestion licensing, or cluster health, rather than analysing the telemetry inside it.
- No mandate covers the telemetry in question; see the next section and stop until access is authorised.
- The time window is outside retention. State the retention limit as the finding instead of presenting an empty result as a negative result.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Authorization for SIEM work is an organisational mandate, not a personal judgement call. Record it before querying.

Before any investigation or hunt, record all of the following:

- Mandate: the ticket, incident number, hunt plan, or standing SOC authorisation that entitles you to access this telemetry, and who approved it.
- Scope: the tenants, workspaces, indexes, subscriptions, business units, and time window in scope. Data from another tenant or business unit that happens to be reachable is not in scope by default.
- Data classes: whether the telemetry in scope includes content that needs extra care, such as full URLs, DNS queries, proxy logs with user-identifiable browsing, email metadata, or authentication logs tied to named individuals.
- Handling limits: where results may be stored, who may see exports, how long exports are kept, and the approved route for sharing extracts outside the security team.
- Stop conditions: a query that would expose data well beyond the investigation need, discovery of unrelated personal data at scale, or any instruction from the incident lead or data owner to pause.

Rules that apply throughout:

- Authorization is checked per workspace and per data class, not once for the platform. Access to one index or workspace does not imply access to all of them.
- Query the minimum data that answers the framed question. Start with counts and aggregates; open raw events only for the entities and window the aggregates justify.
- Treat log data as personal data where it identifies people. Redact or hash identifiers in reports when the full value is not needed for the finding.
- Preserve evidence integrity: export or snapshot the exact events relied on, with the query text, time range, and time zone, before retention or index rotation can remove them.
- Never alter, delete, or suppress source logs or SIEM records as part of analysis. If a record looks wrong, document it; correction is an engineering action under separate change control.
- Respect legal hold and incident instructions where they exist. They override routine retention and deletion practice.
- If a hunt finds activity outside the original mandate, for example a second unrelated compromise, record it and escalate through the incident process rather than expanding the hunt on your own authority.

Privacy and data-handling limits to state explicitly in the hunt or incident record:

| Limit | Practical meaning |
|---|---|
| Purpose limitation | Telemetry is queried for the stated investigation or hunt, not for general monitoring of an individual. |
| Minimisation | Prefer aggregated counts; justify each expansion to raw events. |
| Retention of extracts | Analyst exports follow the case retention rule, not personal convenience. |
| Access logging | Assume your own queries are logged; write queries you can defend. |
| Cross-border or cross-tenant data | Confirm the workspace you are querying is the one the mandate names. |

## Workflow

```mermaid
flowchart LR
    A["1 · Frame the question"] --> B["2 · Pick sources"] --> C["3 · Build the query"] --> D["4 · Iterate and pivot"] --> E["5 · Validate against raw events"] --> F["6 · Record findings"]
```

### Phase 0 - Frame the question

- Write the question in one sentence that names an actor, an action, an entity, and a time window, for example: did any external source fail to log on to more than ten distinct accounts on domain controllers in the last 24 hours?
- State what a positive result looks like, what a negative result would and would not prove, and what decision the answer drives.
- Note the ATT&CK technique the question relates to, if any, as a label only. The technique does not prove the activity.
- Record the mandate reference from the Authorization section.

### Phase 1 - Pick sources

- List the log sources that could answer the question and the specific index, table, or data stream for each in this estate.
- Check each source is actually flowing: run a count over the last hour and over the investigation window, and compare.
- Check field names in the live schema, not from memory: Splunk field discovery, the KQL schema pane, or the Elastic data view field list.
- Note known gaps at the start: hosts not forwarding, parsers in error, sources with shorter retention than the window.

### Phase 2 - Build the query

- Start with the base filter: platform, time window, source, and the indexed or well-known fields that define the event type.
- Run a count first. If the count is implausible in either direction, fix the base filter before aggregating.
- Add aggregation to answer the framed question: counts, distinct counts, first and last seen, values lists.
- Add thresholds last, and record why each threshold was chosen. A threshold without a stated reason is a future false negative.

### Phase 3 - Iterate and pivot

- From each interesting result, pivot on one entity at a time: source address to accounts, account to hosts, host to processes, process to network destinations, destination to other hosts.
- Change one variable per iteration so you know what changed the result set.
- Keep a query log: every query run, its time range and time zone, its result count, and what it changed in your understanding.
- Watch query cost as you iterate. Widen time or drop the index or table filter only deliberately, and note the cost when you do.

### Phase 4 - Validate against raw events

- Pick representative rows from the aggregate and drill to the raw events behind them. Read the full raw event, not only the fields your query projected.
- Confirm the event means what the field values suggest: check logon type, result code, process parent, and direction fields in context.
- Run a canary check where possible: find one event you already know exists, from a ticket, an endpoint console, or a seeded test, with a query shaped like your hunt query. If the canary is not found, the query or the source is wrong, not the canary.
- Check the edges of the window for late-arriving or mis-timestamped events that fall just outside it.

### Phase 5 - Record findings

- Write findings in the Evidence -> Finding -> Path pattern defined in the Evidence & reporting section.
- Attach the final query text, platform, workspace or index, time range with time zone, and result counts for every finding.
- State negatives precisely: the sources searched, the window, and the known gaps, so a negative is scoped rather than absolute.
- Hand open pivots to the next analyst as explicit questions, not as impressions.

## Techniques

### Log source fluency

Query skill is wasted on sources you do not understand. The table below is the survey map: what each source proves, what it cannot prove, and where it usually lives. Event IDs in the Windows tables are the core vocabulary; other sources are covered at survey depth because their schemas vary more by vendor and configuration.

| Source | What it proves well | Common blind spots | Typical SIEM location |
|---|---|---|---|
| Windows Security event log | Logons, privilege assignment, account and group changes, process creation when auditing is enabled | No network detail per process; command line only when that audit setting is enabled | Splunk `WinEventLog:Security`, Sentinel `SecurityEvent` or `WindowsEvent`, Elastic `winlogbeat-*` / `logs-system.security-*` |
| Sysmon (Microsoft Sysinternals) | Process creation with hashes and parent, network per process, image loads, injection patterns, DNS per process | Only as good as its configuration; excluded activity is invisible | Splunk `XmlWinEventLog:Microsoft-Windows-Sysmon/Operational`, Elastic `logs-system.sysmon_operational-*` or Winlogbeat Sysmon module |
| Windows PowerShell and other operational logs | Script block and pipeline activity where logging is enabled | Verbose, unevenly enabled, large volume | Platform-specific indexes and tables by channel |
| Linux auth and system logs | SSH and `sudo` activity, local account logons, service messages | Distro and daemon differences; `auth.log` versus `secure` naming | Sentinel `Syslog`, Splunk `linux_secure` / syslog sourcetypes, Elastic system logs data streams |
| Web server and web proxy logs | Requests, response codes, user agents, authenticated user where logged, destination categorisation on proxies | TLS hides paths on network-only sensors; proxy user attribution depends on authentication | Web indexes, `CommonSecurityLog` for CEF-formatted proxy and firewall data in Sentinel |
| DNS logs (resolver, Sysmon 22, DNS server, passive DNS) | Name resolution per host or per process, first-seen domains, query volume | Encrypted DNS bypasses resolver logging; caching hides repeats | DNS indexes, Defender and Sysmon sources, Elastic DNS data streams |
| DHCP logs | Address-to-host mapping at a point in time | Lease churn; shared or NAT addresses weaken attribution | Network indexes; used mainly as a lookup for pivots |
| Firewall and network flow logs | Permitted and denied connections, bytes, ports, direction | No process or user context; sampling on high-volume flow exports | `CommonSecurityLog`, firewall indexes, Elastic network data streams |
| VPN and remote access logs | External logon, assigned address, device posture where logged | Split tunnelling hides later traffic | Identity and network indexes, Sentinel custom or vendor tables |
| Cloud audit logs | Control-plane actions: who created, changed, or deleted what, and from where | Data-plane activity often logged elsewhere or not at all | AWS CloudTrail, Azure Activity Log, Google Cloud audit logs |

### Windows Security event IDs

Learn these IDs as vocabulary. In Splunk they usually appear as `EventCode` or `event.code`-style fields after normalisation; in Sentinel `SecurityEvent` they appear as `EventID`; in Elastic ECS they appear as `event.code`. Always confirm the local field name.

| Event ID | Meaning | Analyst notes |
|---|---|---|
| 4624 | An account was successfully logged on | Read with Logon Type (table below) and source address. The basis for logon baselines and impossible or unusual source checks. |
| 4625 | An account failed to log on | Read with Status and SubStatus codes and source address. Bursts drive brute-force and spraying analysis. |
| 4648 | A logon was attempted using explicit credentials | A process presented credentials different from its own logon session, as with run-as style use. Worth review when the target account or server is unusual for the source user. |
| 4672 | Special privileges assigned to new logon | Marks a logon receiving administrative-equivalent privileges. Pair with 4624 by Logon ID to identify privileged sessions. |
| 4688 | A new process has been created | Process and parent, plus command line only when command-line auditing is enabled. Without that setting, treat absence of command line as a collection gap. |
| 4720 | A user account was created | Who created which account, on which host. Pair with 4732 to see whether the new account was immediately given group membership. |
| 4732 | A member was added to a security-enabled local group | Local group change; high value when the group is the local Administrators group. For domain groups, the corresponding domain-level events differ, so check the channel and target. |
| 4740 | A user account was locked out | Lockout source workstation field helps locate the system presenting bad credentials. Clusters of lockouts can indicate spraying or a stale credential in a service. |
| 4776 | The computer attempted to validate the credentials for an account | NTLM credential validation, seen on the authenticating machine or domain controller. Useful where 4625 coverage is incomplete for NTLM paths. |
| 5140 | A network share object was accessed | Share access, with share name and source address. Volume and share choice matter more than a single access. |
| 5145 | A network share object was checked for access | Detailed file-share audit where enabled; shows relative target names and access masks, and is high volume. Use for scoped questions, not broad browsing. |

Logon types give 4624 and 4625 their meaning. The values below are the ones an analyst uses daily:

| Logon Type | Meaning | Typical interpretation |
|---|---|---|
| 2 | Interactive | Logon at the console or a directly attached session. |
| 3 | Network | Access over the network, for example to a share or service. The most common type in server logs. |
| 4 | Batch | Scheduled task style logon. |
| 5 | Service | A service started with the account. |
| 7 | Unlock | A workstation was unlocked. |
| 8 | NetworkCleartext | Network logon where credentials were passed in a form the receiving side could use directly; review the application involved. |
| 9 | NewCredentials | Explicit-credential logon, correlating with 4648; the same local identity with different network credentials. |
| 10 | RemoteInteractive | Remote Desktop / Terminal Services style interactive logon. |
| 11 | CachedInteractive | Logon using cached credentials, for example when a domain controller was unreachable. |

Reading pattern: a Type 10 success from an external or unusual source, a Type 3 failure burst, and a Type 9 logon to a server the user never touches are three different stories told by the same two event IDs. Never report 4624 or 4625 counts without logon type and source.

### Sysmon event IDs

Sysmon, from Microsoft Sysinternals, records endpoint activity that the native Security log does not. Its configuration decides what is logged and what is excluded; the widely used SwiftOnSecurity configuration is a common starting baseline, and many estates adapt it. Treat a missing Sysmon event type as a configuration question first.

| Sysmon ID | Event type | Analyst notes |
|---|---|---|
| 1 | ProcessCreate | Process, parent, command line, hashes, user, integrity level. The single most useful hunting source on Windows endpoints. |
| 3 | NetworkConnection | Which process connected to which destination address and port, and whether the connection was initiated by that process. |
| 7 | ImageLoad | A DLL or other image loaded by a process. Used for side-loading and unsigned-module questions; high volume, so filter by process or path. |
| 8 | CreateRemoteThread | A process created a thread in another process. A classic process injection signal (ATT&CK T1055 at survey level); legitimate cases exist but are uncommon enough to review. |
| 10 | ProcessAccess | A process opened another process with stated access rights. Access to the LSASS process image is the credential-dumping pattern to check first. |
| 11 | FileCreate | A file was created or overwritten, with the creating process. Used for dropped tools, web shells, and staged payloads. |
| 12 | RegistryEvent (Object create / delete) | Registry key or value created or deleted. |
| 13 | RegistryEvent (Value Set) | Registry value set. Together 12 and 13 cover persistence locations such as Run keys and services, subject to configuration. |
| 17 | PipeEvent (Pipe Created) | A named pipe was created. Useful for inter-process and some remote execution patterns. |
| 18 | PipeEvent (Pipe Connected) | A named pipe connection. Pair with 17 and with the connecting process. |
| 22 | DNSQuery | The query name, the querying process, and the result where recorded. The per-process DNS source. |
| 23 | FileDelete | A file was deleted, with archiving behaviour depending on configuration and version. Useful for cleanup and anti-forensics questions. |

Sysmon also defines other IDs, including 2, 5, 6, 9, 14, 15, 16, and 26; only rely on an ID your local Sysmon version and configuration actually emit.

### Linux, network, and cloud sources at survey depth

Linux authentication logs:

- Debian and Ubuntu family: `/var/log/auth.log`. Red Hat family: `/var/log/secure`. Both carry SSH daemon messages, `sudo` use, and PAM authentication results.
- Key phrases to search before field extraction is trusted: `Failed password`, `Accepted password`, `Accepted publickey`, `sudo:` command lines, and `session opened for user`.
- In Sentinel these commonly arrive in the `Syslog` table with facility and process fields; in Splunk as syslog sourcetypes; in Elastic in system log data streams. The message text often still needs parsing, so a phrase search is the honest starting point.
- Journal-based estates may forward journald instead; confirm which form the SIEM holds before writing a phrase-based hunt as a negative.

Web and proxy logs:

- Core fields: timestamp, source address, method, URI or host, status code, bytes, user agent, authenticated user where present.
- High-value shapes: first-seen user agents per host, rare URI paths, POST requests to unusual destinations, and long URI or header values. Each needs a baseline before it needs an alert.

DNS logs:

- Core fields: querying host or process, query name and type, response code, resolved addresses where logged.
- High-value shapes: first-seen domains for the estate, very long or high-entropy subdomains, TXT-heavy querying, and one host querying a domain no other host queries.

DHCP logs:

- Use DHCP as a pivot source, not a detection source: given an internal address and a time, which host name or MAC held the lease then. Always state the lease time window in the finding.

VPN logs:

- Core fields: user, source address, assigned internal address, connect and disconnect times, device identifier where logged.
- The assigned address is the bridge: pivot from it into firewall, proxy, and authentication logs for the session window.

Cloud audit logs:

| Cloud source | What it records | SIEM form |
|---|---|---|
| AWS CloudTrail | Management events by default: API calls, actor identity, source address, error codes | Dedicated index or table per connector; event names such as `ConsoleLogin` are the vocabulary |
| Azure Activity Log | Subscription-level control-plane operations: resource writes, deletes, role assignments | Sentinel `AzureActivity` table |
| Google Cloud audit logs | Admin Activity logs by default, with Data Access logs depending on configuration | Dedicated index or table per connector |

For all three, the first questions are the same: which actor, from which source address, performed which operation, on which resource, with what result. Failed authorisations at volume, first-seen operations for an actor, and changes to logging itself are the standing hunt shapes.

### Splunk SPL

#### The pipeline model

An SPL search is a pipeline. The base search retrieves events; each command after a pipe transforms the result set for the next command. Read a search left to right and ask at each pipe: how many rows go in, how many come out, and what fields exist now.

```spl
index=wineventlog sourcetype=WinEventLog:Security EventCode=4625
| stats count AS failures BY src_ip, user
| where failures >= 20
| sort - failures
```

Field names in examples in this skill use common Splunk and Common Information Model (CIM) style names such as `src_ip`, `user`, and `dest`. Your estate may expose `src`, `Account_Name`, or vendor-specific names instead. Substitute the live field names; the patterns are the content, not the literal field strings.

#### Core commands

| Command | What it does | Hunting note |
|---|---|---|
| `search` | Filters events or results; also implicit in the base search | Base-search terms use indexed data and are the cheapest filter. `search` after aggregation filters result rows. |
| `where` | Keeps rows where an expression is true; compares fields to fields | Use `where src_port > 1024`; use `search` for simple field-equals-value filtering. |
| `eval` | Creates or overwrites a field with an expression | The shaping tool: `eval`, `if()`, `case()`, `coalesce()`, `lower()`, string and time functions. |
| `stats` | Aggregates events into one row per `by` group | The workhorse. Functions include `count`, `dc()` for distinct count, `values()`, `list()`, `earliest()`, `latest()`, `min()`, `max()`, `sum()`, `avg()`. |
| `eventstats` | Adds an aggregate value to every event without collapsing rows | Compare each event with its group, for example an event count against the host daily average, while keeping raw rows for drilling. |
| `streamstats` | Adds running aggregates in event order | Time gaps between consecutive events for a host or user; running counts that reveal when a burst started. |
| `rex` | Extracts fields from a field, usually `_raw`, with a regular expression and named groups | `rex field=_raw "user=(?<extracted_user>\\S+)"`. Test the extraction on raw events before aggregating on it. |
| `regex` | Keeps or drops events whose field matches or does not match a regular expression | A filter, not an extractor. Do not confuse it with `rex`. |
| `table` | Presents only the listed fields, in order | For analyst-readable output. Presentation only; it does not reduce search cost earlier in the pipeline. |
| `fields` | Keeps (`fields`) or removes (`fields -`) fields from that point on | Early `fields` trims work for later commands; late `fields` is only display shaping. |
| `dedup` | Keeps the first event per combination of field values | Dangerous for evidence: it discards real events. Use only when duplicates are a known collection artefact and say so. |
| `sort` | Orders results; prefix with `-` for descending | `sort - count` after `stats` is the standard ranking idiom. Sorting large unaggregated sets is expensive. |
| `head` | Keeps the first N results | Pair with `sort` for top-N. Never present `head` output from an unsorted search as a ranking. |
| `transaction` | Groups events sharing field values into sessions, with `maxspan` and `maxpause` limits | Convenient but heavy and easy to misuse. Prefer `stats` with `range(_time)`, `earliest()`, and `latest()` grouped by the session key where the question allows. |
| `tstats` | Aggregates from indexed fields, tsidx summaries, or data models, without scanning raw events in the usual way | Orders of magnitude faster for counts over long windows. Only fields present in the index or data model are available. |

#### Time modifiers and index discipline

Time is the first performance and correctness control in Splunk:

```spl
index=proxy earliest=-24h latest=now
| timechart span=1h count BY action
```

- Use `earliest=` and `latest=` in the base search, or the time picker, and record which you used. Relative modifiers include `-15m`, `-24h`, `-7d`, and snap-to modifiers such as `-1d@d` for the start of yesterday.
- `_time` is the event time Splunk assigned at indexing or parsing. `_indextime` is when the event was indexed. A gap between them reveals forwarding or ingestion delay.
- Name the index in the base search. `index=*` across a large estate is slow, often incomplete under time limits, and hides which sources were actually searched, which ruins a negative finding.
- Prefer indexed terms in the base search: `index`, `sourcetype`, `host`, and major event identifiers. Leading-wildcard searches and base searches with no indexed term are the common causes of slow, truncated hunts.
- Search modes matter: verbose mode returns events and field discovery; fast mode limits field extraction. A field missing in fast mode may exist in the data. Know which mode produced a result before calling a field absent.

#### Data models, `tstats`, and accelerated reports

Data models in Splunk define a normalised view over raw data; the Authentication, Network Traffic, and Endpoint data models are the security staples. Acceleration builds summaries of a data model so `tstats` can answer from summaries instead of raw events.

```spl
| tstats count FROM datamodel=Authentication
    WHERE Authentication.action="failure"
    BY Authentication.src, Authentication.user
| rename Authentication.* AS *
| sort - count
```

- `summariesonly=true` in `tstats` restricts the search to accelerated summaries: faster, but it can miss very recent events not yet summarised. For incident scoping over the last minutes, compare a summaries-only count with a raw count.
- Accelerated reports are saved searches whose results are precomputed on a schedule. Treat their output as a cache: check the last run time before quoting numbers from one.
- A data model is only as complete as its constraints and the add-ons mapping sources into it. A source that is collected but not mapped is invisible to `tstats` over that model while still visible to a raw `stats` search. Cross-check one known event both ways during Phase 4 validation.

#### Enterprise Security notable events at concept level

Splunk Enterprise Security (ES) turns correlation searches into notable events, which appear as incidents for analyst review with extracted entities such as user and destination. For this skill, the operational points are:

- A notable event is a pointer back to a correlation search and its contributing events, not a self-contained proof. Triage always drills into the underlying events.
- The correlation search text is the detection logic. Read it, note its time range and thresholds, and rerun or adapt it during triage rather than trusting the notable summary fields alone.
- Suppression and throttling settings shape what analysts see. Absence of a notable does not mean the correlation search found nothing; it may have been throttled. Check the search directly when scoping matters.

#### SPL pattern: failed-logon burst per source

Question: which sources produced the most failed logons in the last hour, and how many distinct accounts did each touch?

```spl
index=wineventlog sourcetype=WinEventLog:Security EventCode=4625 earliest=-1h
| stats count AS failures, dc(user) AS distinct_users,
        values(dest) AS target_hosts, earliest(_time) AS first_seen,
        latest(_time) AS last_seen
        BY src_ip
| where failures >= 20
| sort - failures
| convert ctime(first_seen) ctime(last_seen)
```

`dc(user)` is the pivot between the next two patterns: high failure count with low distinct users points one way; high distinct users points the other.

#### SPL pattern: password spraying versus brute force

The distinction is the shape of the aggregation, and getting it right changes the response. Both map to ATT&CK T1110 (Brute Force); password spraying is sub-technique T1110.003.

Password spraying: one source, one or few passwords tried against many accounts, so failures per account stay low while distinct accounts per source are high.

```spl
index=wineventlog sourcetype=WinEventLog:Security EventCode=4625 earliest=-24h
| stats count AS attempts, dc(user) AS distinct_users BY src_ip
| where distinct_users >= 10 AND attempts >= 10
| eval attempts_per_user = round(attempts / distinct_users, 2)
| where attempts_per_user <= 3
| sort - distinct_users
```

Brute force against one account: many failures, one or few accounts, often from one or few sources.

```spl
index=wineventlog sourcetype=WinEventLog:Security EventCode=4625 earliest=-24h
| stats count AS failures, dc(src_ip) AS distinct_sources,
        values(src_ip) AS sources BY user
| where failures >= 30
| sort - failures
```

After either shape, run the same aggregation over 4624 successes for the same users and sources; a success from a spraying or brute-forcing source inside the failure window changes severity and becomes a priority incident.

#### SPL pattern: rare parent-child process pairs

Question: which parent-to-child process relationships are rare in this estate? Rare is not malicious, but rare pairs are a finite review list, and known-bad shapes (office or server processes spawning shells) sit inside it.

```spl
index=sysmon sourcetype=XmlWinEventLog:Microsoft-Windows-Sysmon/Operational
    EventCode=1 earliest=-7d
| stats count AS pair_count, dc(host) AS hosts,
        values(CommandLine) AS sample_command_lines
        BY ParentImage, Image
| where pair_count <= 5
| sort pair_count
```

Discipline for this pattern:

- Build it over at least a week where retention allows; a day of data calls ordinary monthly activity rare.
- Review by pair, not by count alone. A common pair on one host can still be the incident.
- Follow a suspect pair with a host-scoped raw search for the full command lines and the Sysmon 3 connections of the child process.

#### SPL pattern: first-seen values against a baseline lookup

A baseline lookup is a CSV or KV store table of known-good values built from an agreed historical window. The hunt asks what appears now that is not in the baseline.

Build the baseline once, from a window you trust, and record its window and source in the lookup name or hunt record:

```spl
index=sysmon EventCode=1 earliest=-30d latest=-7d
| stats count BY Image
| fields Image
| outputlookup known_process_images.csv
```

Hunt against it with `OUTPUTNEW`, which returns lookup fields only for rows that match, so non-matches stay empty:

```spl
index=sysmon EventCode=1 earliest=-24h
| lookup known_process_images.csv Image OUTPUTNEW Image AS known_image
| where isnull(known_image)
| stats count AS first_seen_count, values(host) AS hosts BY Image
| sort - first_seen_count
```

Cautions:

- A baseline built during an unrecognised compromise blesses the attacker tooling as known-good. Build baselines from windows with independent reason to be trusted.
- First-seen is a triage queue, not a verdict. Software rollouts produce first-seen bursts; correlate with change records before escalating.
- Refresh baselines on a stated cadence and version them; a stale baseline turns every hunt into noise.

### Microsoft Sentinel KQL

#### The pipeline model

A KQL query starts with a table and pipes rows through operators. KQL is read-only, case-sensitive for table and column names, and strict about columns: after `summarize`, only the aggregated and grouped columns exist. Most beginner KQL errors are column errors: projecting a column that `summarize` already dropped, or filtering on a computed column before the `extend` that creates it.

```kusto
SecurityEvent
| where TimeGenerated > ago(1h)
| where EventID == 4625
| summarize Failures = count() by IpAddress, TargetAccount
| where Failures >= 20
| order by Failures desc
```

Filter on `TimeGenerated` first in Log Analytics and Sentinel tables. In Defender XDR hunting tables the time column is `Timestamp`. Mixing the two is a common copied-query failure.

#### Core operators

| Operator | What it does | Hunting note |
|---|---|---|
| `where` | Keeps rows where a predicate is true | Stack multiple `where` clauses freely; filter on time, then on indexed identifiers, then on computed values. |
| `project` | Keeps, renames, or computes only the listed columns | Use at the end for readable output, or early to cut wide rows such as raw event payloads. |
| `project-away` | Drops the listed columns and keeps the rest | Safer than `project` when you only need to remove a few heavy columns. |
| `extend` | Adds or replaces a column while keeping all others | The computed-column tool: parsing, time bucketing helpers, classification flags. |
| `summarize` | Aggregates rows by group keys | Functions include `count()`, `countif()`, `dcount()` for distinct count, `sum()`, `avg()`, `min()`, `max()`, `make_set()`, `make_list()`, and `arg_max()` / `arg_min()` to return the row values at the extreme of another column. |
| `order by` | Sorts rows; `sort by` is an alias | State `desc` or `asc` explicitly for count columns; default direction surprises people. |
| `take` | Returns an arbitrary N rows | For sampling shape only. `take` is not top-N; use `top N by` or `order by` plus `take` for rankings. |
| `join` | Combines two tables on a key, with an explicit `kind=` | See join notes below. Always write the kind; the default is not plain inner. |
| `parse` | Extracts fields from a string column using a pattern with typed captures | Good for stable message formats; test against variant messages before relying on it. |
| `mv-expand` | Expands a dynamic array or bag column into one row per element | Essential for entity arrays and JSON lists. Remember row counts multiply after expansion. |
| `has` / `has_any` | Whole-term match, case-insensitive, using the term index | Faster than substring matching and the right default for token-like values. |
| `contains` | Substring match, case-insensitive | Scans values; use when a true substring is required and accept the cost. |
| `startswith` | Prefix match | Right shape for paths, command prefixes, and user-agent families. |
| `ago()` | Current time minus a timespan, for example `ago(1h)`, `ago(24h)`, `ago(7d)` | The standard time filter anchor. |
| `bin()` | Rounds a datetime down to a bucket, for example `bin(TimeGenerated, 1h)` | The time-series grouping tool inside `summarize ... by`. |

Join kinds that matter for hunting:

| `kind=` | Rows returned | Typical use |
|---|---|---|
| `inner` | Only rows with a match on both sides, duplicates preserved | Enrich events with a second table where a match is required. |
| `leftouter` | All left rows, with right columns filled where a match exists and empty where not | Enrichment that must not silently drop events. |
| `leftanti` | Left rows with no match on the right | First-seen and gap analysis: activity with no baseline entry. |
| `leftsemi` | Left rows that have a match, left columns only | Filtering one table by existence in another without widening columns. |

The default join flavour when `kind=` is omitted is `innerunique`, which de-duplicates the left side on the join key before matching. That silently changes counts. Always write `kind=` explicitly in a hunt or detection query.

String matching discipline:

- `==` is case-sensitive exact match; `=~` is case-insensitive exact match.
- Prefer `has` or `has_any` for term matching over `contains` where the value is a token, because `has` can use the term index.
- Use `in` and `in~` for value lists, and `has_any` for term lists in text columns.

#### Key tables

| Table | Contents | Notes |
|---|---|---|
| `SecurityEvent` | Windows Security event log collected into Log Analytics | Columns include `EventID`, `TargetAccount`, `IpAddress`, `Computer`, `Activity`, and `TimeGenerated`. |
| `SigninLogs` | Microsoft Entra ID interactive sign-ins | Columns include `UserPrincipalName`, `IPAddress`, `ResultType` (0 is success), `ResultDescription`, `AppDisplayName`, and location fields. |
| `AuditLogs` | Microsoft Entra ID directory audit events | Directory changes: role assignments, account changes, group changes, with actor and target resources. |
| `AzureActivity` | Azure subscription Activity Log | Control-plane operations with `Caller`, `OperationNameValue`, `ResourceGroup`, and `ActivityStatusValue`. |
| `CommonSecurityLog` | CEF-formatted events from firewalls, proxies, and other appliances | Vendor fields land in a mix of common columns and additional fields; confirm per device type. |
| `DeviceProcessEvents` | Defender XDR advanced hunting: process creation | Uses `Timestamp`, not `TimeGenerated`. Columns include `FileName`, `FolderPath`, `ProcessCommandLine`, `InitiatingProcessFileName`, `AccountName`, and `DeviceName`. |
| `DeviceNetworkEvents` | Defender XDR advanced hunting: network connections per device | Columns include `RemoteIP`, `RemotePort`, `RemoteUrl`, `InitiatingProcessFileName`, and `DeviceName`. |

Sentinel and Defender column names differ for similar concepts. A query that runs in Log Analytics may fail in advanced hunting on the time column alone. Test each query in the console where it will actually run.

#### Analytics rules and incidents at concept level

Microsoft Sentinel analytics rules are scheduled KQL queries (or other rule types) whose results generate alerts, which are grouped into incidents for investigation. For this skill:

- The rule query is the detection. Open it, read its lookback, frequency, threshold, and entity mapping before judging an incident.
- Entity mapping decides which users, hosts, and addresses become incident pivots. A rule with weak mapping produces incidents that are hard to scope even when the query is sound.
- An incident groups alerts; it does not prove they share a cause. Scope from the underlying tables, not from the incident title.
- Tuning history matters: a rule whose threshold was raised last month explains a quieter queue better than attacker absence.

#### KQL pattern: failed-logon burst per source

The Sentinel mirror of the SPL pattern, on `SecurityEvent`:

```kusto
SecurityEvent
| where TimeGenerated > ago(1h)
| where EventID == 4625
| summarize Failures = count(),
            DistinctUsers = dcount(TargetAccount),
            TargetHosts = make_set(Computer),
            FirstSeen = min(TimeGenerated),
            LastSeen = max(TimeGenerated)
            by IpAddress
| where Failures >= 20
| order by Failures desc
```

The same question on cloud sign-ins uses `SigninLogs`, where `ResultType` is the result code and success is `0`:

```kusto
SigninLogs
| where TimeGenerated > ago(1h)
| where ResultType != "0"
| summarize Failures = count(),
            DistinctUsers = dcount(UserPrincipalName),
            Apps = make_set(AppDisplayName)
            by IPAddress
| where Failures >= 20
| order by Failures desc
```

#### KQL pattern: password spraying versus brute force

Spraying shape: many distinct accounts per source, few failures per account. ATT&CK T1110.003.

```kusto
SigninLogs
| where TimeGenerated > ago(24h)
| where ResultType != "0"
| summarize Attempts = count(),
            DistinctUsers = dcount(UserPrincipalName)
            by IPAddress
| where DistinctUsers >= 10 and Attempts >= 10
| extend AttemptsPerUser = todouble(Attempts) / todouble(DistinctUsers)
| where AttemptsPerUser <= 3.0
| order by DistinctUsers desc
```

Brute-force shape: many failures against one account.

```kusto
SigninLogs
| where TimeGenerated > ago(24h)
| where ResultType != "0"
| summarize Failures = count(),
            DistinctSources = dcount(IPAddress),
            Sources = make_set(IPAddress)
            by UserPrincipalName
| where Failures >= 30
| order by Failures desc
```

Success-after-failure check: join failures to a later success for the same account. Filter both sides before the join.

```kusto
let Failures =
    SigninLogs
    | where TimeGenerated > ago(24h)
    | where ResultType != "0"
    | summarize FailureCount = count(),
                FirstFailure = min(TimeGenerated)
                by UserPrincipalName, IPAddress;
let Successes =
    SigninLogs
    | where TimeGenerated > ago(24h)
    | where ResultType == "0"
    | project UserPrincipalName, IPAddress,
              SuccessTime = TimeGenerated;
Failures
| join kind=inner Successes on UserPrincipalName, IPAddress
| where SuccessTime > FirstFailure
| project UserPrincipalName, IPAddress, FailureCount,
          FirstFailure, SuccessTime
| order by FailureCount desc
```

#### KQL pattern: rare parent-child process pairs

Defender XDR hunting, on `DeviceProcessEvents`. The initiating process is the parent.

```kusto
DeviceProcessEvents
| where Timestamp > ago(7d)
| summarize PairCount = count(),
            Devices = dcount(DeviceName),
            SampleCommandLines = make_set(ProcessCommandLine, 5)
            by InitiatingProcessFileName, FileName
| where PairCount <= 5
| order by PairCount asc
```

Follow a suspect pair with the network activity of the child process on the affected device:

```kusto
DeviceNetworkEvents
| where Timestamp > ago(7d)
| where DeviceName == "WS-1042"
| where InitiatingProcessFileName == "powershell.exe"
| project Timestamp, RemoteIP, RemotePort, RemoteUrl,
          InitiatingProcessCommandLine
| order by Timestamp asc
```

The device and process above are the pair result from the hunt record; substitute your own pair values before running, and do not run hunting queries with placeholder literals and report the empty result.

#### KQL pattern: first-seen values with `leftanti` join

Build the known set as a `let` statement from a trusted historical window, then keep current rows with no match.

```kusto
let KnownProcesses =
    DeviceProcessEvents
    | where Timestamp between (ago(30d) .. ago(7d))
    | distinct FileName;
DeviceProcessEvents
| where Timestamp > ago(24h)
| join kind=leftanti KnownProcesses on FileName
| summarize FirstSeenCount = count(),
            Devices = make_set(DeviceName)
            by FileName
| order by FirstSeenCount desc
```

The same cautions as the SPL baseline pattern apply: the trusted window must deserve trust, rollouts create first-seen bursts, and the baseline window and refresh cadence belong in the hunt record. In Sentinel, the equivalent durable form is a watchlist or a summarised reference table; the join logic is identical.

Note on `parse` and `mv-expand` in practice: test `parse` patterns against the message variants in the data, because a pattern matching only one daemon wording silently drops the others, and count rows after `mv-expand` as elements rather than original events, because expansion multiplies rows by design.

### Elastic: Kibana KQL, EQL, and ES|QL

Elastic Security stores telemetry in data streams and indexes using the Elastic Common Schema (ECS) where Beats, Elastic Agent integrations, or ingest pipelines have normalised it. A data stream is a named, append-only structure backed by multiple indexes with lifecycle-managed retention, typically named `logs-<dataset>-<namespace>` for Elastic Agent data; a data view or index pattern decides which streams a Discover session or rule searches, so a stream outside the data view is invisible to that session and the oldest `@timestamp` actually present, not the configured retention, bounds any negative. Confirm the ECS mapping in the data view before trusting a field name, exactly as with the other platforms.

#### ECS field names to know

| ECS field | Meaning |
|---|---|
| `source.ip` | Source address of a network or logon event |
| `destination.ip` | Destination address |
| `destination.port` | Destination port |
| `user.name` | Account name associated with the event |
| `process.name` | Process name for the event |
| `process.parent.name` | Parent process name |
| `process.command_line` | Full command line where collected |
| `event.code` | Vendor or system event code, for example a Windows event ID as a string |
| `event.category` | Broad category such as `process`, `network`, `authentication`, or `file` |
| `event.type` | Subtype within the category, such as `start`, `connection`, or `access` |
| `host.name` | Host that generated or is described by the event |
| `@timestamp` | Event timestamp used by the Discover time picker |

Note the type trap: `event.code` is commonly a keyword string in ECS-mapped data, so a Kibana KQL filter writes it quoted, while the same ID is an integer comparison in Sentinel `SecurityEvent`. Copied filters fail quietly across that boundary.

#### Kibana KQL for discovery

Kibana Query Language (KQL) in Discover and Lens is a filter language: field, colon, value, combined with `and`, `or`, `not`, grouping, ranges, and wildcards. It selects events; aggregation is done by visualisations, Lens, transforms, or ES|QL.

Failed logons in the last hour (set the time picker to the last hour, or state the range in the hunt record):

```text
event.code: "4625" and event.category: "authentication"
```

Failed logons from one source, excluding a known scanner range the team has agreed to exclude:

```text
event.code: "4625" and source.ip: "203.0.113.10"
    and not user.name: "healthcheck"
```

Process starts for a named process on a named host:

```text
event.category: "process" and event.type: "start"
    and process.name: "powershell.exe" and host.name: "WS-0142"
```

#### EQL for event sequences

Event Query Language (EQL) expresses single events and, uniquely among the three platforms here, ordered sequences in one query. An EQL query names an event category, then a `where` condition using ECS fields, `==` and `!=` comparisons, `in` lists, boolean operators, and the `:` match operator for wildcard-style string matching on supported fields.

Sequence: a process starts, then the same process instance makes an outbound network connection. This is the documented Elastic pattern shape, keyed by `process.entity_id` so both steps belong to the same process instance:

```eql
sequence by process.entity_id
  [process where event.type == "start" and process.name == "msxsl.exe"]
  [network where event.type == "connection"
     and network.direction == "egress"]
```

Sequence with a time bound and a host key, for shell-then-network review:

```eql
sequence by host.name with maxspan=5m
  [process where event.type == "start"
     and process.name in ("cmd.exe", "powershell.exe", "bash", "sh")]
  [network where network.direction == "egress"
     and not cidrMatch(destination.ip, "10.0.0.0/8")]
```

Read sequence results carefully:

- `sequence by` requires every step to share the `by` field value. If the field is missing on one event type, the sequence never completes, silently. Validate the field exists on both event categories in your data before trusting a negative.
- `with maxspan=` bounds the whole sequence duration. Choose it from the behaviour being hunted, and record it; a maxspan that is too short manufactures negatives.
- EQL is for sequences and single events with rich conditions. It is not an aggregation language; counting and ranking belong to ES|QL or aggregations.

#### ES|QL basics

ES|QL is Elastic's piped query language for aggregation and transformation over Elasticsearch data. A query starts with a source command such as `FROM`, then pipes through processing commands.

```esql
FROM logs-system.security-*
| WHERE event.code == "4625"
| STATS failures = COUNT(*) BY source.ip
| SORT failures DESC
| LIMIT 20
```

Core ES|QL commands for SIEM work:

| Command | What it does |
|---|---|
| `FROM` | Selects indexes or data streams to query |
| `WHERE` | Keeps rows where a condition is true |
| `STATS ... BY ...` | Aggregates, for example `COUNT(*)`, `COUNT_DISTINCT(field)`, `SUM(field)`, `AVG(field)` |
| `EVAL` | Adds a computed column, keeping the others |
| `KEEP` | Keeps only the listed columns |
| `DROP` | Drops the listed columns |
| `SORT` | Orders rows, with `DESC` or `ASC` |
| `LIMIT` | Caps the rows returned |
| `MV_EXPAND` | Expands a multivalue column into one row per value |

### Cross-platform translation

The same question in three dialects. Field names are the common forms for each platform; substitute live names in your estate. The point of the table is that the logic survives translation while the syntax, time handling, and field names do not.

#### Failed logons in the last hour, grouped by source

Splunk SPL:

```spl
index=wineventlog EventCode=4625 earliest=-1h
| stats count AS failures, dc(user) AS distinct_users BY src_ip
| sort - failures
```

Sentinel KQL:

```kusto
SecurityEvent
| where TimeGenerated > ago(1h)
| where EventID == 4625
| summarize Failures = count(),
            DistinctUsers = dcount(TargetAccount) by IpAddress
| order by Failures desc
```

Elastic ES|QL:

```esql
FROM logs-system.security-*
| WHERE event.code == "4625" AND @timestamp > NOW() - 1 hour
| STATS failures = COUNT(*),
        distinct_users = COUNT_DISTINCT(user.name) BY source.ip
| SORT failures DESC
```

#### Top talkers: outbound connections by destination

Splunk SPL, over Sysmon network connections:

```spl
index=sysmon EventCode=3 earliest=-24h
| stats count AS connections BY DestinationIp, DestinationPort
| sort - connections
| head 20
```

Sysmon records connections per process but not byte counts; take byte volume from firewall or flow sources for the same destinations when the question needs bytes as well as counts.

Sentinel KQL, over CEF network data:

```kusto
CommonSecurityLog
| where TimeGenerated > ago(24h)
| summarize Connections = count(),
            BytesSent = sum(SentBytes)
            by DestinationIP, DestinationPort
| top 20 by Connections desc
```

Confirm the byte column name for your device type in `CommonSecurityLog`; CEF mappings vary by vendor.

Elastic ES|QL:

```esql
FROM logs-*
| WHERE event.category == "network" AND @timestamp > NOW() - 24 hours
| STATS connections = COUNT(*) BY destination.ip, destination.port
| SORT connections DESC
| LIMIT 20
```

#### Rare processes in the last seven days

Splunk SPL:

```spl
index=sysmon EventCode=1 earliest=-7d
| stats count AS seen, dc(host) AS hosts BY Image
| where seen <= 5
| sort seen
```

Sentinel KQL (Defender XDR hunting):

```kusto
DeviceProcessEvents
| where Timestamp > ago(7d)
| summarize Seen = count(), Devices = dcount(DeviceName)
            by FileName
| where Seen <= 5
| order by Seen asc
```

Elastic ES|QL:

```esql
FROM logs-system.sysmon_operational-*
| WHERE event.code == "1" AND @timestamp > NOW() - 7 days
| STATS seen = COUNT(*),
        hosts = COUNT_DISTINCT(host.name) BY process.name
| WHERE seen <= 5
| SORT seen ASC
```

### Query craft

#### Time normalisation and time zones

- Record every window twice: the platform expression used, and the absolute start and end with time zone, for example UTC. Relative expressions such as `-24h` mean different absolute windows when rerun later.
- SIEMs index in UTC internally in most deployments, while analysts, tickets, and endpoint clocks speak local time. A one or five hour discrepancy between an endpoint report and SIEM results is a time zone question first, not a missing-data claim.
- Align sources before correlating: check each source's timestamp field semantics. Event creation time, collection time, and index time are three different times and all three appear in real data.
- For timeline work, convert every event to one stated zone in the report and keep the original timestamps in the attached evidence.

#### Index-time versus search-time fields in Splunk

- Index-time fields are extracted when data is indexed: `index`, `sourcetype`, `host`, `source`, and `_time` are the core set, plus any fields an estate chooses to index. Filters on them in the base search are fast because they use the index itself.
- Search-time fields are extracted when the search runs, from the raw event, by add-ons, extractions, lookups, and `eval` or `rex`. They are flexible and slower, and they depend on the search's app context and permissions.
- Practical rule: constrain with index-time fields first, express the question with search-time fields second. A hunt whose base search is only a search-time field expression over all indexes will be slow and may time out into a partial result that looks complete.
- `tstats` can only use indexed fields and data model fields. If a field is search-time only, `tstats` cannot see it; that is a design fact, not an error message you will necessarily get.

#### Late-arriving logs

- Forwarders buffer, networks partition, and agents catch up. An event for 09:00 may arrive at 11:30. In Splunk compare `_time` with `_indextime`; in Log Analytics compare `TimeGenerated` with ingestion time fields where available; in Elastic compare `@timestamp` with ingest timestamp fields where the pipeline sets them.
- For recent-window incident work, state the ingestion lag you observed and rerun the scoping query after the lag has passed before declaring a host clean.
- Scheduled detections need a lookback that exceeds expected lag, or they systematically miss the tail of every window.

#### Deduplication

- Duplicates come from double forwarding, agent and network collection of the same event, retries, and overlapping index routing. Duplicates inflate counts and can manufacture a burst.
- Detect them before analysing: group by the event's identifying fields and timestamp and look for exact repeats, or compare counts from two collection paths for the same host and hour.
- If deduplication is justified, do it explicitly and record it: SPL `dedup` on stated fields, KQL `distinct` on stated columns or a summarise-by-all-key-columns shape, Elastic guidance to fix the pipeline or use collapse-style aggregation with the method stated. Never deduplicate silently and then quote counts.

#### Cardinality traps and aggregation cost

- `stats` in SPL collapses rows; `eventstats` keeps every row and attaches aggregates, so `eventstats` output costs roughly the input size plus computation. Using `eventstats` over a week of raw endpoint data to get a number `stats` could produce is the classic self-inflicted timeout.
- In KQL, `summarize` is cheap relative to joins over unsummarised tables. Filter and summarise each side before joining; joining two raw tables on a high-cardinality key and summarising after is the expensive order.
- High-cardinality `by` keys, such as full URLs, command lines, or hashes across an estate, explode group counts and memory on every platform. Group by the normalised form the question needs: process name before full path, registered domain before full query name, then drill into the groups that matter.
- `values()` and `make_set()` lists have platform limits and silently truncate at scale in some configurations. For evidence, prefer counts plus a separately scoped sample query over a truncated values list quoted as complete.
- `transaction` in SPL holds state per session and degrades sharply with span and volume. Reach for it last, with tight `maxspan` and `maxpause`, and say why `stats` could not answer.

#### Sampling dangers

- Some platforms and modes sample: flow records sample packets, some search modes return partial results under load or time limits, and top-N visualisations sample the tail away.
- A sampled source can support rate and shape statements, not exact counts or absence statements. Label sampled data in the finding.
- In Splunk, check job status for partial or truncated results before quoting a count; a finished-looking result set from a still-running or finalised-early job is a known trap.
- Never use `take` in KQL or `head` without `sort` in SPL as evidence about frequency. Both return an arbitrary slice.

#### Canary validation

Canary thinking: before trusting a hunt query's negative, prove the query can find something you know is there.

- Pick a known event: a logon from the incident ticket, a process execution confirmed in the endpoint console, or a test event generated under change control for detection testing.
- Query for that single event with filters shaped like the hunt query. If it is not returned, work the failure in order: time window and zone, source presence, field name, field value form, permissions on the index or workspace.
- Only after the canary is found does a wider negative mean anything, and even then it means: not found in these sources, in this window, with these fields, given these known gaps.

#### Documenting queries for rerun

A query is documented when another analyst, with the same access, can rerun it and reconcile the result. The minimum record:

| Element | Example of the detail needed |
|---|---|
| Platform and workspace | Product, workspace or index names, data view where relevant |
| Full query text | Exactly as run, including time modifiers and thresholds |
| Absolute window | Start and end with time zone, plus the relative expression used |
| Result | Row count and the headline aggregates, not only a screenshot |
| Field assumptions | Non-obvious field names and how they were confirmed |
| Known gaps | Missing sources, lag, sampling, parser issues affecting this query |
| Purpose | The framed question from Phase 0 that this query answers |

Store the query log with the case or hunt record, not in a personal notebook. Hunts that cannot be rerun cannot be reviewed, tuned, or defended.

### ATT&CK mapping

Map a query pattern to ATT&CK only after the pattern is written, as a label for coverage tracking. Use only mappings you can state plainly:

| Query pattern in this skill | ATT&CK mapping | Confidence note |
|---|---|---|
| Failed-logon bursts, single-account brute force | T1110 Brute Force | Direct: the pattern is the technique's observable shape in authentication logs. |
| Many accounts, few attempts each, one source | T1110.003 Password Spraying | Direct sub-technique; the distinct-account shape is the discriminator. |
| Successful logon from an unusual source, type, or hour after failures | T1078 Valid Accounts | The query shows valid credential use; whether the account use is illegitimate is an investigation conclusion, not a query result. |
| Shell and interpreter process creation with encoded or downloaded content in the command line | T1059 Command and Scripting Interpreter, with the relevant sub-technique for the interpreter observed | Name the sub-technique only when the interpreter in the data matches it, for example PowerShell or a Unix shell. |
| Sysmon 8 CreateRemoteThread, Sysmon 10 access patterns consistent with injection | T1055 Process Injection | Survey level: these events are consistent with injection and also occur in some legitimate software; the mapping labels the hunt, it does not decide the verdict. |

Rules for mapping:

- One pattern can map to several techniques and one technique needs several patterns. Record the primary mapping and note alternates instead of forcing a single label.
- Never upgrade a finding's severity because of its ATT&CK label. Severity comes from observed scope and impact.
- If you are not sure of a technique ID, write the behaviour in plain words and leave the ID out. A wrong ID in a report propagates into coverage metrics and misleads the next hunt.

### Metrics, hygiene, and coverage

A SIEM that silently drops a source produces confident, wrong negatives. Hygiene checks are part of analysis, not platform administration trivia.

Checks to run and record during investigations and hunts:

| Check | How | What a bad result means |
|---|---|---|
| Source presence | Count events per source per day over the window; compare with the previous equivalent period | A source at zero or at a fraction of its usual volume is a missing-data finding, stated alongside any negative result. |
| Parser and normalisation failures | Look for events landing in generic or parse-failure indexes, unparsed message fields, or a sudden drop in a key field's fill rate | Queries on the missing field undercount silently; findings must name the affected field and period. |
| Clock skew | Compare a host's event times with its arrival times and with a known-good reference event; look for hosts minutes or hours off | Skew breaks correlation windows and sequence queries; state the skew when it affects a timeline. |
| Field fill rate | For the key fields of a hunt, count events where the field is present versus total events in the source | A field present in only part of the data, for example command line on some hosts only, bounds what the query can claim. |
| Retention reality | Find the oldest event actually present per source, not the configured retention | The hunt window is limited by the shorter of the two; report the real limit. |

Missing sources as a finding:

- When a host, site, or log type that should be present is absent for the window, write it as its own finding with Evidence -> Finding -> Path form: the count query as evidence, the gap as the finding, and the collection fix as the path.
- Do not bury the gap in a footnote of a negative hunt result. The next analyst plans around stated gaps; buried gaps get rediscovered during incidents.

Parser failure patterns worth knowing:

- A field extraction tied to one message format breaks when a vendor update changes the wording; phrase-based and `parse` based queries then return partial data with no error.
- Time parsing failures can file events under arrival time or a default time, scattering them outside hunt windows.
- Character encoding and truncation at collection cut long command lines and URLs, which matters when the hunt keys on their content. Check raw event length against the source where a critical negative depends on full content.

## Tooling

| Tool or surface | Role in this skill | Notes |
|---|---|---|
| Splunk Search and Reporting (Splunk Web search) | Writing and running SPL, inspecting raw events, job status, and field discovery | Check job completeness before quoting counts; use the fields sidebar to confirm search-time fields. |
| Splunk Enterprise Security | Notable event and incident review; correlation search inspection | Always drill from the notable to the correlation search and its events. |
| Microsoft Sentinel (Logs, Incidents, Hunting) | KQL over Log Analytics tables, incident triage, saved and scheduled hunts | The schema pane is the authority for table columns in that workspace. |
| Microsoft Defender XDR advanced hunting | KQL over `Device*` and related hunting tables | Time column is `Timestamp`; hunting tables have their own retention, separate from Sentinel. |
| Kibana Discover and Elastic Security | Kibana KQL filtering, timeline review, EQL and ES\|QL querying, detection rule inspection | Confirm the data view before querying; field lists differ per data view. |
| Sysmon and its configurations | Endpoint telemetry source for Windows process, network, and related events | Know which configuration is deployed; the SwiftOnSecurity configuration is a common reference baseline, adapted by many estates. |
| Sigma (concept level) | Vendor-neutral detection rule format that can be converted to SPL, KQL, or EQL style queries | Useful for sharing pattern logic across platforms; always review converted syntax by hand before use. |
| ATT&CK Navigator (concept level) | Visualising which techniques the hunt library covers | A coverage view, not evidence; keep it downstream of the query log. |
| A text editor and version control for queries | Keeping hunt and detection queries as reviewed, diffable text | Query changes get the same review discipline as code when they drive alerting. |

## Evidence & reporting

Report every result, positive or negative, in the library's Evidence -> Finding -> Path pattern.

- Evidence: the concrete artefacts. The full query text, platform and workspace or index, absolute time window with time zone, result counts, and representative raw events with identifiers such as host, account, source address, event ID, and timestamp.
- Finding: what the Evidence establishes, stated at the strength the data supports. Separate observation (these events occurred) from assessment (this is consistent with password spraying) and from unknowns (the proxy source for the same window was not collected).
- Path: the next step the Finding implies. A pivot query to run, a host to acquire, a baseline to build, a parser to fix, or a detection to promote, each with an owner where known.

Worked shape, compressed:

- Evidence: SPL query (failed-logon burst pattern, last 24 hours, `index=wineventlog`) returned one source with 412 failures against 96 distinct accounts and a subsequent 4624 success for one of those accounts from the same source; raw events attached.
- Finding: the shape matches password spraying (T1110.003) with at least one successful account compromise; other accounts targeted by the same source cannot be cleared from this source alone because VPN logs for the window were not yet ingested.
- Path: force reset and session revocation for the compromised account, scope the same source across VPN and proxy logs once ingestion completes, and promote the spraying query to a scheduled detection with the threshold recorded.

Reporting rules:

- Every number in a report traces to a query in the query log. If a number came from a dashboard, name the dashboard and its underlying search, and its last run time where it is scheduled.
- Negatives are reported with their scope: sources, window, fields, canary result, and known gaps. The phrase "no evidence of" is followed by "in" and that scope, every time.
- Redact credentials, session tokens, and personal data that appear in raw events before attaching them outside the case system. Command lines and URLs in evidence often contain them.
- Preserve the exact events relied on, in the case system, before retention can expire them; a finding that outlives its events cannot be re-examined.
- Distinguish detection language from incident language: a hunt result is a lead, an incident is a declared assessment. Do not let a query result declare an incident by wording alone.

## Defence notes

The same fluency that finds attacks also shows defenders where collection and detection are weak. Standing defensive uses:

- Collection first: the highest-value defensive action from most hunts is fixing a missing source, a broken parser, or an audit setting that was never enabled, such as process command-line auditing for Windows 4688 or a Sysmon configuration gap.
- Detection as code: hunts that prove stable and precise graduate to scheduled searches, analytics rules, or Elastic rules, with thresholds, exclusions, and ATT&CK labels recorded in the rule, and a test that shows the rule fires on the canary pattern.
- Baseline ownership: known-good lookups, watchlists, and reference sets need an owner and a refresh cadence. An unowned baseline rots into either noise or a blind spot.
- Least privilege in the SIEM: analyst access is scoped by workspace, index, and role, and query audit logs are reviewed. The SIEM aggregates the estate's most sensitive telemetry; its own access is a security control.
- Protect the pipeline: forwarder credentials, ingestion keys, and index permissions are attack targets. Integrity of the log path is what makes every other control in this skill meaningful.
- Tune by evidence: suppression and threshold changes cite the query results that justify them, with dates, so a future analyst can tell a tuned detection from a silenced one.
- Measure the queue honestly: notable and incident volumes, time to triage, and hunt negative rates with their stated gaps are the metrics that show whether the SIEM is working. Vanity counts of rules or ingested volume do not.

## Common mistakes

- Searching all indexes or all tables because the source was not identified first, then presenting a slow partial result as a complete negative.
- Trusting a copied query's field names without checking the live schema, and reporting the resulting empty set as absence.
- Reporting 4625 or failed sign-in counts without logon type, result code, source, and distinct-account shape, so spraying and brute force are indistinguishable in the report.
- Calling every failed-logon burst brute force, including single-password spraying and benign lockout storms from a stale service credential, without checking the shape.
- Using `eventstats` or unsummarised joins where `stats` or `summarize` would answer, timing out, and quoting the partial results.
- Omitting `kind=` in a KQL join and silently accepting the default `innerunique` de-duplication.
- Filtering Defender hunting tables on `TimeGenerated` or Sentinel tables on `Timestamp`, getting an error or an empty set, and moving on without resolving which happened.
- Treating `event.code` as an integer in Elastic and as a string in KQL in the same translated hunt, without checking types.
- Building an EQL sequence on a `by` field that one event category does not carry, then reporting no sequences as no activity.
- Deduplicating by reflex with `dedup` or `distinct`, discarding real repeated events such as repeated failed logons, and then counting what remains.
- Quoting a `values()` or `make_set()` list as complete when it was truncated by platform limits.
- Ignoring ingestion lag: scoping an incident over the last hour while a key source lags two hours, and clearing hosts on that basis.
- Mixing time zones between an endpoint report, a ticket, and the SIEM window, and investigating the gap as if it were attacker behaviour.
- Promoting a hunt query straight to an alerting detection with an unrecorded threshold and no canary test.
- Writing findings as impressions without the query, window, and counts, so nobody can rerun or challenge them.
- Expanding a hunt into telemetry the mandate does not cover because the workspace made it reachable.

## Worked walkthrough

One detection question answered three ways: in a local lab with
synthetic logs, then as Splunk SPL and Microsoft Sentinel KQL. The
question: "Which accounts had many failed logons followed by a
success from the same source?" — the password-spraying shape,
ATT&CK T1110.003. All data is synthetic; the marker account is
`lab.user@example.org`.

> [!NOTE]
> The lab version exists so the logic can be run and checked before
> it is translated. A query that has never met data is a hypothesis,
> not a detection.

### Step 1 — Generate synthetic authentication logs

```python
#!/usr/bin/env python3
"""Synthetic auth log: one spray pattern, one benign user, one typo burst."""
import csv
import io

rows = []
# Spray: 12 failures then a success, same source, one account.
for minute in range(12):
    rows.append((f"2026-12-01T09:{minute:02d}:00Z", "lab.user@example.org",
                 "192.0.2.50", "failure"))
rows.append(("2026-12-01T09:13:00Z", "lab.user@example.org",
             "192.0.2.50", "success"))
# Benign: two failures (typos) then success from the usual source.
rows += [
    ("2026-12-01T09:20:00Z", "other.user@example.org", "192.0.2.60", "failure"),
    ("2026-12-01T09:21:00Z", "other.user@example.org", "192.0.2.60", "failure"),
    ("2026-12-01T09:22:00Z", "other.user@example.org", "192.0.2.60", "success"),
]
out = io.StringIO()
writer = csv.writer(out)
writer.writerow(["time", "user", "src", "result"])
writer.writerows(rows)
open("lab-siem/auth.csv", "w").write(out.getvalue())
print(out.getvalue())
```

Source addresses are from TEST-NET-1 (RFC 5737): documentation
space that can never be a real attacker or a real user.

### Step 2 — Run the detection logic locally

```python
#!/usr/bin/env python3
"""Flag (user, src) pairs with >=10 failures before a success."""
import csv
from collections import defaultdict

failures = defaultdict(int)
for row in csv.DictReader(open("lab-siem/auth.csv")):
    key = (row["user"], row["src"])
    if row["result"] == "failure":
        failures[key] += 1
    elif row["result"] == "success" and failures[key] >= 10:
        print(f"ALERT {key[0]} from {key[1]}: "
              f"{failures[key]} failures then success at {row['time']}")
        failures[key] = 0
print("done")
```

Expected output: exactly one alert, for `lab.user@example.org` from
`192.0.2.50` with 12 failures. The typo burst stays silent — that
negative case is half the test. A threshold of ten is a starting
judgement to tune against the tenant's own failure distribution,
not a constant of nature.

### Step 3 — Translate to Splunk SPL

```spl
index=auth sourcetype=lab:auth
| bin _time span=1h
| stats count(eval(result="failure")) AS failures,
        count(eval(result="success")) AS successes,
        min(_time) AS first_seen, max(_time) AS last_seen
        BY _time, user, src
| where failures >= 10 AND successes >= 1
| table _time, user, src, failures, successes
```

`stats` with `count(eval(...))` keeps failures and successes in one
row per account/source/hour, so the threshold test is a single
`where`. In production, prefer `tstats` over the accelerated data
model for the same shape at volume, and state the index and time
bounds in the saved search so cost is predictable.

### Step 4 — Translate to Microsoft Sentinel KQL

```kusto
SigninLogs
| where TimeGenerated >= ago(24h)
| extend Result = iff(ResultType == 0, "success", "failure")
| summarize Failures = countif(Result == "failure"),
            Successes = countif(Result == "success"),
            FirstSeen = min(TimeGenerated),
            LastSeen = max(TimeGenerated)
        by bin(TimeGenerated, 1h), UserPrincipalName, IPAddress
| where Failures >= 10 and Successes >= 1
| project TimeGenerated, UserPrincipalName, IPAddress,
          Failures, Successes, FirstSeen, LastSeen
```

`ResultType == 0` is a successful sign-in in `SigninLogs`; every
other code is a failure whose specific reason belongs in triage,
not in the detection threshold. The KQL and SPL versions must be
kept semantically identical — same window, same grouping, same
threshold — or the two platforms will disagree about the same
incident.

### Step 5 — Triage and tune

For each alert: is the source known egress (VPN, NAT) shared by
many users? Did the success satisfy MFA, and was it the user's
usual device? What did the session do next? Tune from answers:
allow-list verified shared egress with an expiry and an owner,
raise the threshold only with the distribution that justifies it,
and record the ATT&CK mapping (T1110.003 Password Spraying) plus
the data source in the rule so coverage reporting stays honest.


## Self-check

- [ ] The framed question, decision it drives, and mandate reference were recorded before querying.
- [ ] Every source used was checked as flowing for the window, and known gaps were recorded at the start.
- [ ] Field names and types were confirmed in the live schema for each platform touched.
- [ ] The base filter named the index, table, or data view and an explicit time window with time zone.
- [ ] Spraying and brute-force shapes were distinguished by distinct-account and per-account counts, not by volume alone.
- [ ] Every aggregate result was drilled back to representative raw events and read in full.
- [ ] A canary event known to exist was found with a hunt-shaped query before any negative was reported.
- [ ] Join kinds, deduplication, and any sampling were explicit and recorded in the query log.
- [ ] Ingestion lag, clock skew, and parser health were checked where a negative or a timeline depended on them.
- [ ] Findings follow Evidence -> Finding -> Path, with negatives scoped to sources, window, fields, and gaps.
- [ ] Raw evidence relied on was preserved in the case system before retention could expire it.
- [ ] ATT&CK labels were applied only where the behaviour plainly supports them, with unsure IDs left out.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- Splunk documentation: SPL Search Reference and Search Manual, including the command reference for `stats`, `eventstats`, `streamstats`, `tstats`, `transaction`, `rex`, and `eval`, time modifiers, data models, and Splunk Enterprise Security notable events and correlation searches. `stats`: https://help.splunk.com/en/splunk-enterprise/spl-search-reference/9.0/search-commands/stats ; `tstats`: https://help.splunk.com/en/splunk-cloud-platform/spl-search-reference/9.3.2408/search-commands/tstats
- Microsoft Learn: Kusto Query Language reference, including tabular operators (`where`, `project`, `project-away`, `extend`, `summarize`, `join`, `parse`, `mv-expand`), scalar functions (`ago()`, `bin()`), and aggregation functions (`count()`, `dcount()`, `arg_max()`). Sentinel KQL tasks: https://learn.microsoft.com/en-us/kusto/query/tutorials/common-tasks-microsoft-sentinel
- Microsoft Learn: Microsoft Sentinel documentation and table references for `SecurityEvent`, `SigninLogs`, `AuditLogs`, `AzureActivity`, and `CommonSecurityLog`, and Microsoft Defender XDR advanced hunting schema for `DeviceProcessEvents` and `DeviceNetworkEvents`.
- Microsoft documentation: Windows security auditing event reference for event IDs 4624, 4625, 4648, 4672, 4688, 4720, 4732, 4740, 4776, 5140, and 5145, including logon type values.
- Microsoft Sysinternals: Sysmon documentation, including the event ID schema for ProcessCreate, NetworkConnection, ImageLoad, CreateRemoteThread, ProcessAccess, FileCreate, registry, pipe, DNS query, and file delete events.
- SwiftOnSecurity Sysmon configuration: a widely used community reference configuration for Sysmon collection, cited at survey level as a baseline many estates adapt.
- Elastic documentation: Kibana Query Language syntax, Event Query Language (EQL) syntax and sequence queries, ES|QL reference including `FROM`, `WHERE`, `STATS`, `EVAL`, and `MV_EXPAND`, and the Elastic Common Schema (ECS) field reference. EQL: https://www.elastic.co/guide/en/elasticsearch/reference/8.7/eql.html
- MITRE ATT&CK: technique and sub-technique pages for T1110 Brute Force, T1110.003 Password Spraying, T1078 Valid Accounts, T1059 Command and Scripting Interpreter, and T1055 Process Injection. Example: https://attack.mitre.org/techniques/T1110/003/
- SANS Institute reading room papers on SIEM, log management, and log analysis practice, for source coverage, normalisation, and detection engineering hygiene at survey level.
- Cloud provider documentation: AWS CloudTrail event reference, Microsoft Azure Activity Log overview, and Google Cloud audit logs documentation, for the cloud audit source descriptions.

- NIST SP 800-92, Guide to Computer Security Log Management:
  log generation, collection, storage, analysis, and prioritisation
  foundations beneath the platform-specific query craft above.
  https://doi.org/10.6028/NIST.SP.800-92

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

siem-log-analysis - offline log triage that finds the signal.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/siem_log_analysis.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py siem-log-analysis --help
```

Sinopsis: `usage: siem_log_analysis [-h] [--fail-threshold FAIL_THRESHOLD] [--evidence EVIDENCE] log`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py siem-log-analysis access.log
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py siem-log-analysis --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--fail-threshold FAIL_THRESHOLD` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
