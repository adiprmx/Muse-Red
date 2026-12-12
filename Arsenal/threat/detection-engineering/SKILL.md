---
name: detection-engineering
description: Engineer, test, tune and retire portable detections using Sigma rules, detection-as-code pipelines, MITRE ATT&CK coverage mapping and atomic-style validation for authorised defensive operations.
---

# Detection Engineering
Build detections as tested, versioned software: behaviour first, evidence for every claim of coverage, and a lifecycle that retires rules as deliberately as it ships them.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Element | Definition in this skill |
|---|---|
| Detection | Logic over telemetry that identifies a behaviour or condition and produces an alert or a hunt lead |
| Telemetry | The recorded data a detection runs over: process creation, authentication, DNS, proxy, cloud audit and similar events |
| Analytic | A documented detection idea with data model, logic and rationale; MITRE Cyber Analytics Repository (CAR) publishes analytics in this form |
| Rule | An executable or convertible expression of an analytic, for example a Sigma rule |
| Selection | In Sigma, a named set of field conditions inside the `detection` block |
| Filter | In Sigma usage, a named selection used to exclude known benign matches; also, in the Sigma specification, a separate filter document type |
| Condition | The Sigma expression combining selections, for example `selection and not filter_main` |
| Tuning | Evidence-driven adjustment of logic, thresholds or exclusions to improve fidelity |
| False positive | An alert on activity that is not the behaviour the detection targets |
| False negative | The target behaviour occurs and no alert is produced |
| Precision | Of the alerts produced, the share that are true positives; the working measure of alert trust |
| Coverage | A stated, evidenced relationship between a technique and the telemetry and logic that would alert on it |
| Validation | Executing or replaying the target behaviour and proving the alert fires, and proving benign activity does not |
| Detection-as-code | Detections stored, reviewed, tested and deployed through version control and CI/CD like production code |
| ADS | Palantir's Alerting and Detection Strategy framework: the documentation a detection must complete before production |

| Detection level (Pyramid of Pain applied) | Example logic style | Durability |
|---|---|---|
| Hash or exact indicator match | Alert on a known malicious SHA-256 | Lowest; the adversary changes a byte |
| IP or domain match | Alert on resolution of a known C2 domain | Low; infrastructure rotates |
| Artefact pattern | Alert on a characteristic mutex, path or command-line pattern | Medium; tooling changes break it |
| Tool behaviour | Alert on a credential-access tool's characteristic access pattern | Higher; replacing a tool costs the adversary |
| Technique / procedure behaviour | Alert on LSASS memory access by an unusual process (T1003.001), whatever the tool | Highest of these; the adversary must learn new behaviour |

| Portable versus native | Trade-off |
|---|---|
| Sigma (portable) | One YAML rule converts through pySigma backends and pipelines to many target query languages; conversion support varies by backend and modifier |
| Native SIEM or EDR query | Full access to platform functions, aggregations and data model quirks; locked to that platform and harder to share or test elsewhere |
| Hybrid practice | Keep the canonical logic in Sigma where conversion is faithful; keep a native variant, documented as such, where the platform needs functions Sigma cannot express |

| Lifecycle at a glance | Output of the stage |
|---|---|
| Requirements and prioritisation | A ranked detection backlog tied to threat, impact and data availability |
| Research and data validation | A confirmed telemetry plan: source exists, fields populated, latency and retention known |
| Development | A rule plus its ADS documentation and test cases |
| Testing and validation | True-positive and benign-baseline evidence |
| Deployment | A reviewed, versioned release with rollback |
| Tuning and maintenance | Measured changes driven by alert verdicts and environment change |
| Retirement | A deprecated or removed rule with its rationale preserved |

### Frameworks that structure the work

| Framework | Owner / origin | What it contributes |
|---|---|---|
| MITRE ATT&CK | MITRE, from real-world observations | The behaviour catalogue detections map to; tactics, techniques, sub-techniques, data sources and components |
| MITRE D3FEND | MITRE | A catalogue of defensive techniques (for example D3-PSA Process Spawn Analysis) that analytics can reference |
| MITRE CAR | MITRE Cyber Analytics Repository | Published analytics with ATT&CK coverage, D3FEND references, data-model fields, implementations and unit tests |
| Palantir ADS | Palantir, published 2017, MIT-licensed repository | Per-detection documentation: Goal, Categorization, Strategy Abstract, Technical Context, Blind Spots and Assumptions, False Positives, Validation, Priority, Response, Additional Resources |
| Sigma specification | SigmaHQ, public domain specification | The portable rule, correlation and filter formats; version 2.1.0 dated 2 August 2025 |
| Atomic Red Team | Red Canary, MIT licence | A library of small, portable, ATT&CK-mapped tests for validating detections |
| Lockheed Martin Cyber Kill Chain | Hutchins, Cloppert and Amin, 2011 | A coarse sequence for discussing where a detection interrupts an intrusion; superseded for detailed mapping by ATT&CK |

### Currency warnings carried through this skill

| Outdated or superseded item | Current position |
|---|---|
| `sigmac` converter | Reached end of life on 1 August 2024 and its repository was archived; the current toolchain is pySigma plus sigma-cli |
| Sigma specification 1.x / 2.0 assumptions | Correlation and filter formats arrived with the 2.x line; specification 2.1.0 (2025) added, among other items, `neq` and time modifiers and expanded correlation types |
| Four correlation types in older guides | True for early 2.0-era material; the 2.1.0 correlation specification lists event_count, value_count, temporal, temporal_ordered, value_sum, value_avg and value_percentile, and some implementations also list value_median - check the specification and your backend, not an old blog |
| TLP:WHITE in old rule sharing | Deprecated by FIRST TLP 2.0; use TLP:CLEAR |
| Coverage claimed from a rule's existence | Not coverage; coverage requires telemetry presence plus a passing validation |

## When to use

| Trigger | Use this skill to produce |
|---|---|
| Intelligence identifies a procedure the estate must catch | A detection requirement, telemetry check and Sigma rule with ADS record |
| A hunt found activity no rule catches | A promoted detection built from the hunt logic, hardened and tested |
| An incident or red-team exercise exposed a missed technique | A gap entry, a new or repaired detection, and a retest |
| A rule is noisy | A tuning change driven by verdict data, with the exclusion rationale documented |
| A SIEM migration is planned | Sigma canonical rules converted through documented pipelines and backends, with conversion differences tested |
| Leadership asks how much of ATT&CK is covered | An evidenced coverage map with Navigator layers and explicit definitions of covered, partial and gap |
| A community rule set is being adopted | A reviewed subset, converted, tested against local telemetry and baselined before production |
| A detection has not fired or been reviewed for a long period | A health review: telemetry still flowing, logic still valid, retire or revalidate decision |
| A new log source is onboarded | A data validation record and the detections it newly enables |

| Do not use this skill for | Route instead |
|---|---|
| Executing attack techniques outside an authorised test scope | Authorised testing work with its own approval, isolation and cleanup |
| Tuning a rule by deleting the matching logic until alerts stop | Root-cause tuning: fix data, scope or exclusions on evidence |
| Marking ATT&CK coverage for reporting without validation | An honest gap analysis that labels unvalidated claims as such |
| Copying community rules into production unreviewed | Review, conversion testing and benign-baseline testing first |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Detection work is defensive, but its validation half executes real adversary
> behaviour. The authorisation gate separates writing logic from running techniques.

| Gate item | Record before starting |
|---|---|
| Target | The estate segment, platforms, log sources and techniques in scope |
| Scope | Rules to create or change, backends to deploy to, test hosts permitted for validation |
| Permission | Who authorised detection changes in production, and who authorised technique execution for validation, recorded separately |
| Test isolation | Atomic-style tests run only on approved test hosts or ranges, never on unapproved production systems |
| Cleanup duty | Every validation test has a documented cleanup step, executed and verified |
| Data limits | Which telemetry may be queried, for what windows, and what personal or sensitive data in logs must be minimised |
| Change control | The review, approval and rollback route a production rule change must follow |
| Verification requirement | No detection is reported as covering a technique until its validation evidence exists |
| Licence check | Community content is used under its licence: SigmaHQ rules under Detection Rule License 1.1 with attribution; Atomic Red Team under MIT |

| Activity | Authorisation posture |
|---|---|
| Writing and converting rules offline | Inside recorded scope |
| Replaying recorded or synthetic events through a rule | Inside recorded scope, on approved data |
| Running an atomic test on a designated test host | Explicit validation approval, prereqs reviewed, cleanup planned |
| Running any technique on a production host | Separate, explicit, exceptional approval; default is no |
| Deploying or changing a production rule | Change control with reviewer, tests passing and rollback ready |
| Suppressing or disabling a production rule | Same change control as deployment; a suppression is a detection change |

## Workflow

```mermaid
flowchart LR
    A["1 · Requirements and prioritisation"] --> B["2 · Research and data validation"] --> C["3 · Development"] --> D["4 · Testing and validation"] --> E["5 · Deployment through detection-as-code"] --> F["6 · Tuning and maintenance"] --> G["7 · Retirement"]
```

### Phase 1 - Requirements and prioritisation

| Step | Action | Output |
|---|---|---|
| 1 | Record the trigger: intelligence, incident lesson, hunt result, red-team finding or coverage gap | The first line of the ADS record |
| 2 | State the behaviour to detect as a falsifiable claim, not "detect anomalies" | ADS Goal |
| 3 | Map the behaviour to ATT&CK tactic, technique and sub-technique | ADS Categorization |
| 4 | Rank against the backlog by threat relevance, impact and data availability | A priority decision with reasons |
| 5 | Name the analyst action an alert must drive | A detection with a decision attached |

### Phase 2 - Research and data validation

| Step | Action | Output |
|---|---|---|
| 1 | Study the procedure from primary reporting, ATT&CK procedure examples and, where available, a CAR analytic | A procedure summary with variations |
| 2 | Identify the telemetry the procedure necessarily creates | Candidate data sources and fields |
| 3 | Confirm each source is collected from the hosts that matter, parsed, and populated with expected types | A data validation record |
| 4 | Check retention and ingestion latency against the investigation window | Known blind spots, recorded in the ADS |
| 5 | Collect benign look-alikes: admin tooling, backup, deployment and management agents doing similar things | The false-positive design set |
| 6 | Stop and record a telemetry gap if the data does not exist | A gap entry instead of a dead rule |

### Phase 3 - Development

| Step | Action | Output |
|---|---|---|
| 1 | Write the logic against the behaviour, not the current tool's name or hash | A draft Sigma rule or native query |
| 2 | Structure selections: core behaviour, context selections, named benign filters | Readable, reviewable logic |
| 3 | Complete the ADS sections, especially Blind Spots and Assumptions and False Positives | A documentation record beside the rule |
| 4 | Set level, status and tags: ATT&CK tags, status starting at `experimental` or `test` | Managed metadata |
| 5 | Write test cases at authoring time: the true-positive event set and the benign set | Tests that CI can run |

### Phase 4 - Testing and validation

| Step | Action | Output |
|---|---|---|
| 1 | Validate syntax and schema with sigma-cli checks | A rule that parses under the specification |
| 2 | Run unit-style tests: recorded true-positive events must match; recorded benign events must not | Pass/fail evidence per test case |
| 3 | Replay over recent historical telemetry and inspect every would-be alert | A pre-production volume and precision estimate |
| 4 | Execute the technique with an atomic-style test on an approved host, where authorised | End-to-end proof: technique ran, telemetry arrived, rule fired, alert visible |
| 5 | Distinguish the four failure points: technique did not run, telemetry missing, logic missed, alert not routed | A precise diagnosis, not "it does not work" |
| 6 | Clean up the test and verify cleanup | A test host returned to its prior state |

### Phase 5 - Deployment through detection-as-code

| Step | Action | Output |
|---|---|---|
| 1 | Open the change as a pull request containing rule, ADS record and tests together | A reviewable unit of change |
| 2 | Obtain review by an engineer who is not the author | Review comments resolved or recorded |
| 3 | Run CI: schema checks, conversion to every target backend, unit tests, duplicate and tag checks | A green pipeline or a blocked merge |
| 4 | Convert with the documented pipeline per backend and diff the output | Known conversion behaviour, no silent loss |
| 5 | Deploy progressively where the platform supports it: test status or limited scope before full production | A controlled release |
| 6 | Record what went live, when, at which version, with rollback instructions | A deployment record |

### Phase 6 - Tuning and maintenance

| Step | Action | Output |
|---|---|---|
| 1 | Review alert volume and analyst verdicts on a fixed cadence | Per-rule precision and volume trend |
| 2 | Classify false positives by cause before touching logic | A tuning hypothesis per cause |
| 3 | Make the narrowest change that addresses the cause; document why each exclusion exists | A tuning change with rationale |
| 4 | Re-run the full test set after every tuning change | Proof the true positive still fires |
| 5 | Re-validate on a schedule and after platform, schema or estate changes | Current validation evidence |
| 6 | Watch for silent breakage: telemetry volume per source, rule error rates | Health alerts on the detections themselves |

### Phase 7 - Retirement

| Step | Action | Output |
|---|---|---|
| 1 | Identify candidates: superseded logic, dead telemetry, behaviour no longer relevant, chronic noise with no fix | A retirement list with reasons |
| 2 | Check dependencies: correlations, dashboards and response playbooks referencing the rule | An impact note |
| 3 | Set status to `deprecated` first where the format supports it, then remove after the notice period | A traceable wind-down |
| 4 | Preserve the rule, its ADS record and its validation history in version control | An auditable archive |
| 5 | Update the coverage map in the same change | A coverage claim that stays honest |


## Techniques

### Sigma rule authoring: required structure

Only three parts are mandatory in the Sigma specification: `title`, `logsource`
and `detection` (which must contain a `condition`). Everything else is optional
to the specification and expected by the SigmaHQ repository conventions. Know
which constraint you are satisfying: a converter accepting a rule does not mean
a reviewer, or production, should.

| Field | Status | Real format facts |
|---|---|---|
| `title` | Required | Short descriptive name, maximum 256 characters in the specification |
| `id` | Optional in spec, expected in practice | Random UUID version 4; stable across edits; a new ID for major logic changes, derived rules kept alongside the original, or merges |
| `name` | Optional | Unique human-readable name; correlation rules may reference rules by `name` or `id` |
| `related` | Optional | List of `id` plus `type`: `derived`, `obsolete`, `merged`, `renamed`, `similar` |
| `taxonomy` | Optional | Field and logsource naming scheme; default is `sigma` |
| `status` | Optional | One of `experimental`, `test`, `stable`, `deprecated`, `unsupported` |
| `description` | Optional | What the rule detects and why it matters |
| `license` | Optional | SPDX identifier, for example `DRL-1.1` for SigmaHQ-derived rules |
| `references` | Optional | Reports and documentation behind the rule |
| `author` | Optional | Author name or handle |
| `date` | Optional | ISO format `YYYY-MM-DD` |
| `modified` | Optional | Same format; updated on change |
| `logsource` | Required | Any of `category`, `product`, `service`, and where needed `definition`; specify only what is needed |
| `detection` | Required | Named selections plus the mandatory `condition` |
| `fields` | Optional | Fields to include in the alert output |
| `falsepositives` | Optional | Known benign triggers, written as specific scenarios, not "unknown" |
| `level` | Optional | One of `informational`, `low`, `medium`, `high`, `critical` |
| `tags` | Optional | ATT&CK tags in the form `attack.<tactic>` and `attack.<technique-id>` in lower case, for example `attack.persistence`, `attack.t1543.003` |
| `scope` | Optional | Scope statements where the specification version in use supports them |

| File convention (SigmaHQ practice) | Detail |
|---|---|
| Encoding and layout | YAML, UTF-8, 4-space indentation in repository examples |
| Key order in shared rules | title, id, name, related, taxonomy, status, description, license, references, author, date, modified, logsource, detection, fields, falsepositives, level, tags |
| Repository organisation | SigmaHQ/sigma organises rules by log source area (for example windows process creation) and separates generic rules, threat-hunting rules, emerging-threats rules, compliance rules and placeholder rules |

### Logsource taxonomy

| Logsource key | Meaning | Examples of real values |
|---|---|---|
| `product` | The product or platform generating the log | `windows`, `linux`, `macos`, cloud provider names |
| `service` | A specific service within a product | `sysmon`, `security`, `system`, `powershell` style service names as defined by the taxonomy in use |
| `category` | A cross-product event category defined by the Sigma taxonomy | `process_creation`, `file_event`, `file_access`, `network_connection`, `dns_query`, `registry_event`, `image_load`, `pipe_created`, `process_access`, `driver_load`, `create_remote_thread` |

| Logsource discipline | Reason |
|---|---|
| Prefer `category` where a cross-product category exists | The same rule then converts for Sysmon, Windows Security and EDR telemetry via different pipelines |
| Specify only the keys needed | Over-specification silently excludes valid sources at conversion |
| Verify the category against the taxonomy of your specification version | Category lists evolve; a guessed category converts to nothing |

### Selections and conditions

| Construct | Semantics |
|---|---|
| A selection as a map (key/value pairs) | All pairs must match: AND within the map |
| A selection as a list of maps | Any map may match: OR across the list items |
| A value list on one field | Any value may match: OR, unless the `all` modifier changes it to AND |
| A keyword selection | Field-agnostic keyword matching over the event, used sparingly because backends handle it differently |
| `condition: selection` | The named selection alone decides |
| `condition: selection and not filter_main` | Core pattern: behaviour present, known benign pattern absent |
| `condition: 1 of sel_*` | Any one of the selections matching the wildcard pattern |
| `condition: all of sel_*` | Every selection matching the pattern must match |
| `condition: selection and (filter_a or filter_b)` | Parentheses control precedence; never rely on implicit precedence in a shared rule |
| Near and aggregation expressions | Where the specification and backend support them, proximity and count expressions belong in correlation rules rather than overloaded conditions |

| Naming discipline | Pattern |
|---|---|
| Behaviour selections | `selection_` prefix with a descriptive suffix |
| Benign exclusions | `filter_` prefix, named for the benign pattern, for example a filter for a named management agent |
| Condition readability | The condition should read as a sentence a reviewer can verify against the ADS Goal |

### Value modifiers (Sigma specification)

Modifiers chain after a field name with `|`, apply in written order, and divide
into transformation modifiers (generally backend-agnostic) and type modifiers
(the backend must support them; convert and test per backend).

| Modifier | Group | Effect |
|---|---|---|
| `contains` | Generic | Wildcards around the value: match anywhere in the field |
| `startswith` | Generic | Value at the start of the field |
| `endswith` | Generic | Value at the end of the field, for example `Image|endswith: '\whoami.exe'` |
| `all` | Generic | List values are AND-linked instead of OR; not allowed on a single value |
| `exists` | Generic | Value is `true` or `false`: field present or absent; presence only, not a value match |
| `cased` | Generic | Case-sensitive match; default Sigma matching is case-insensitive. Note: some backends, documented for Splunk SPL and Elasticsearch, have no native case-sensitive operator and produce no extra constraint |
| `neq` | Generic and numeric | Field differs from the value; added in specification 2.1.0, so older tooling may reject it |
| `windash` | String | Generates permutations of hyphen, slash, en dash, em dash and horizontal bar for Windows command-line flags |
| `re` | String (type) | Value is a regular expression from the documented PCRE subset; case-sensitive by default; wildcards are not additionally parsed |
| `re|i`, `re|m`, `re|s` | Regex sub-modifiers | Case-insensitive; multi-line anchors; dot matches newline. Sub-modifiers follow `re` |
| `base64` | Encoding | Value is Base64-encoded before matching |
| `base64offset` | Encoding | Three variants covering 0-2 byte offsets, for a value appearing inside a larger encoded string; usually preferred over `base64` for substring hunting |
| `utf16le` / `wide` | Encoding | Encode as UTF-16 little-endian; `wide` is the alias |
| `utf16be` | Encoding | Encode as UTF-16 big-endian |
| `utf16` | Encoding | Encode as UTF-16 with byte order mark; encoding modifiers must be followed by `base64` or `base64offset`, never end a chain |
| `cidr` | Type | Value is a CIDR network range, IPv4 or IPv6 |
| `fieldref` | Type | Value is the name of another field to compare against |
| `expand` | Transformation | Placeholder expansion resolved by a processing pipeline, the basis of SigmaHQ placeholder rules |
| `gt`, `gte`, `lt`, `lte` | Numeric comparison | Greater than, greater or equal, less than, less or equal |
| `minute`, `hour`, `day`, `week`, `month`, `year` | Time (2.x line) | Extract a numeric time component from a timestamp field |

| Modifier pitfall | Correction |
|---|---|
| Using `re` where `contains` or `endswith` suffices | Prefer the simpler modifier; regex is costlier and backend variance is larger |
| Ending a chain with `utf16le` or `wide` | Follow encoding modifiers with `base64` or `base64offset` |
| Applying `all` to a single value | Use a separate selection instead; some backends cannot support single-value `all` |
| Assuming `cased` constrains every backend | Test the converted query; on some backends it adds nothing |
| Using a 2.1.0 modifier against older pinned tooling | Check `sigma list modifiers` for the installed pySigma version before relying on it |

### A worked Sigma shape (original example)

```yaml
title: Whoami Execution From An Office Application Process Tree
id: 11111111-2222-4333-8444-555555555555
status: experimental
description: Detects whoami.exe started with an Office application in its ancestry, a discovery behaviour (T1082 and T1016 style recon) rarely produced by normal document work.
author: Detection Engineering
date: 2026-01-15
references:
    - https://attack.mitre.org/techniques/T1082/
tags:
    - attack.discovery
    - attack.t1082
logsource:
    category: process_creation
    product: windows
detection:
    selection_img:
        Image|endswith: '\whoami.exe'
    selection_parent:
        ParentImage|endswith:
            - '\winword.exe'
            - '\excel.exe'
            - '\powerpnt.exe'
    filter_main_admin_script:
        ParentCommandLine|contains: '\managed-admin-scripts\'
    condition: selection_img and selection_parent and not filter_main_admin_script
falsepositives:
    - Managed administrative scripts launched from documents in the named managed folder
level: medium
```

| Reading the example | Point |
|---|---|
| Two selections ANDed | Image alone is daily admin noise; image plus Office ancestry is the behaviour |
| The filter is named for a specific benign pattern | A filter named "filter" teaches the next engineer nothing |
| `falsepositives` names the same pattern as the filter | Documentation and logic agree, as ADS requires |
| Status is `experimental` | It has not yet earned `stable`; that requires validation evidence |

### Sigma correlation rules

A correlation is a separate YAML document that watches the matches of referenced
rules (by `id` or `name`), groups them, and fires on a condition inside a
`timespan`. Correlation fields: `correlation.type`, `correlation.rules`,
`correlation.group-by`, `correlation.timespan`, `correlation.condition`
(with exactly the comparison operators `gt`, `gte`, `lt`, `lte`, `eq`, `neq`,
and a `field` where the type requires one).

| Correlation type (specification 2.1.0) | Aggregated value | Needs `field` | Typical use |
|---|---|---|---|
| `event_count` | Number of matching events per group and window | No | Brute force (T1110) style repeated failures, alert storms |
| `value_count` | Number of distinct values of `field` | Yes | One source touching many ports, hosts or accounts |
| `temporal` | Number of distinct referenced rules that matched in the window | No | Several techniques from one host in a short span |
| `temporal_ordered` | As `temporal`, but matches must occur in the listed rule order | No | Ordered chains: failures then success, access then exfiltration |
| `value_sum` | Sum of a numeric `field` | Yes | Total bytes, total amount thresholds |
| `value_avg` | Average of a numeric `field` | Yes | Sustained rate anomalies |
| `value_percentile` | Percentile of a numeric `field` | Yes | Tail behaviour against a distribution |
| `value_median` | Listed by some 2.1-era implementations and summaries alongside the value aggregations | Yes | Central-tendency thresholds; verify support in your specification copy and backend before use |

| Correlation caveat | Reality |
|---|---|
| Backend support varies sharply | Documented example: Security Onion's implementation rejects `temporal_ordered`; other engines implement all listed types. Convert and test per target |
| Older guides list only four types | They describe the early 2.0 set: event_count, value_count, temporal, temporal_ordered (sometimes spelled `ordered_temporal` in secondary writing; the specification spelling is `temporal_ordered`) |
| Group-by fields with missing values | Events missing a `group-by` field are not counted by documented implementations; filter placeholder values in the referenced rule |
| Timespan semantics | Windows are evaluated as the target system implements them; boundary behaviour differs between engines and must be tested, not assumed |
| Thresholds are hypotheses | A count such as 100 failures in an hour is a starting point to be tuned on local baselines, never a universal constant |

### Sigma filter documents

| Fact | Detail |
|---|---|
| Purpose | Filter documents inject shared exclusion logic into rules at conversion time, so common benign patterns are maintained once |
| Relationship to in-rule filters | An in-rule `filter_` selection lives inside one rule; a filter document applies across a rule set through the pipeline |
| Risk | A shared filter is a shared blind spot; every filter change is a detection change and goes through the same review and tests |

### Conversion: pySigma, pipelines and backends

| Component | Real behaviour |
|---|---|
| pySigma | The Python library that parses Sigma rules and converts them; backends and pipelines ship as separate packages to keep the core vendor-neutral |
| sigma-cli | The `sigma` command-line frontend over pySigma: plugin management, `sigma convert`, `sigma check`, and listings such as `sigma list pipelines` and `sigma list modifiers` |
| Backend | Converts the parsed rule into one target query language, for example Splunk SPL, Elasticsearch Lucene or ES|QL, Microsoft KQL for Sentinel and Defender, QRadar, Sumo Logic, OpenSearch or Loki query forms, among the documented backend set |
| Processing pipeline | Maps generic Sigma field names and log sources onto a target data model, for example Sysmon field names, Windows Security event fields, or Elastic Common Schema fields; pipelines, not backends, own field naming |
| Output format | A backend may offer formats beyond raw queries, for example a Splunk `savedsearches.conf` form via `-f savedsearches` |
| Legacy `sigmac` | End of life 1 August 2024, repository archived; a pipeline still calling `sigmac` is unmaintained, not legacy-but-supported |

| Conversion command pattern | Purpose |
|---|---|
| `sigma plugin install splunk` | Install a backend plugin into sigma-cli |
| `sigma convert -t splunk -p sysmon <rule-or-directory>` | Convert process-creation style rules to Splunk queries for Sysmon telemetry |
| `sigma convert -t elasticsearch -p ecs_windows <rule>` | Convert the same rule for an ECS-mapped index |
| `sigma check <rules>` | Run specification and repository-style checks before review |
| `sigma list pipelines` / `sigma list modifiers` | Confirm what the installed toolchain actually supports |

| Conversion discipline | Reason |
|---|---|
| Pin pySigma, sigma-cli and backend versions in CI | Modifier and pipeline behaviour changes between releases; an unpinned pipeline changes production queries silently |
| Diff converted output on every toolchain upgrade | A converter change is a detection change |
| Test the converted query, not only the Sigma source | Backends drop or approximate unsupported constructs, documented for `cased` on some targets |
| Keep one canonical Sigma source per detection | Forked native copies drift; where a native variant is unavoidable, link it with `related` and document the divergence |

### Detection-as-code pipeline

| Pipeline stage | Checks that belong there |
|---|---|
| Lint and schema | YAML parses, required fields present, specification schema validation, file and key conventions |
| Metadata | `id` uniqueness, ATT&CK tag format and existence, status and level values from the allowed sets, `date` and `modified` formats |
| Logic tests | Stored true-positive events match; stored benign events do not; condition references resolve |
| Conversion | Every target backend converts without error; converted output is snapshotted for diff review |
| Duplication | New logic compared with existing rules for exact and near duplicates |
| Documentation | ADS record present and complete for production status; `falsepositives` not empty or "unknown" for `stable` rules |
| Deployment | Staged rollout, deployment record, automated rollback on health-check failure |

| Repository practice | Detail |
|---|---|
| One rule per file, tests beside the rule | A pull request changes logic, documentation and tests as one unit |
| Folder organisation by log source or tactic | Mirrors SigmaHQ practice; pick one scheme and keep it consistent |
| Version control history as audit | Every change carries author, time and reason; post-incident review reads the history, not memories |
| Licence hygiene | SigmaHQ rules are Detection Rule License 1.1: attribution must be retained when rules are shared and in alert output showing matches; pySigma and sigma-cli are LGPL-2.1; the specification itself is public domain |

### ATT&CK coverage mapping and gap analysis

| Coverage state | Honest definition | Evidence required |
|---|---|---|
| Detected | Telemetry exists, logic exists, and a validation in the current review period proved the alert fires | Validation record naming technique, test, date and result |
| Logged only | Telemetry exists and is searchable, but no alerting logic fires | A telemetry query result; this is visibility, not detection |
| Partial | Some procedure variants or platforms are detected; others are named as not detected | A variant-level note in the coverage record |
| Blind | No telemetry, or telemetry not collected from the relevant segment | A gap entry with the missing data source named |
| Not applicable | The technique cannot occur in this segment, with the reason stated | An architecture fact, reviewed when the estate changes |

| Gap analysis step | Action |
|---|---|
| 1 | Inventory detections from the rule repository, using their ATT&CK `tags` as the index, not from slide decks |
| 2 | Build a Navigator layer per dimension: one for actor technique sets that matter, one for evidenced detection coverage, one for telemetry-only visibility |
| 3 | Overlay actor layers on the coverage layer; the intersection of "actor uses it" and "not detected" is the prioritised gap list |
| 4 | Score gaps by actor relevance, technique role in observed intrusions, and cost to close (telemetry project versus rule only) |
| 5 | Convert top gaps into Phase 1 requirements; convert telemetry gaps into data engineering work, not rules |
| 6 | Re-issue layers on a cadence and after major changes; a layer is a dated snapshot, not a permanent claim |

| Navigator fact | Detail |
|---|---|
| Layer format | JSON files annotating techniques with scores, colours, comments and metadata; layer version 4.5 is documented in practitioner material |
| Domains | Enterprise, Mobile and ICS matrices are separate domains; do not merge their scores |
| Discipline | Colour conventions are local; publish the legend with the layer (for example covered, partial, gap) or the colours mean nothing |

| Coverage anti-pattern | Why it misleads |
|---|---|
| Counting a technique as covered because a rule tags it | Tags are claims; validation is evidence |
| Counting techniques instead of procedure variants | One variant detected out of many observed is partial coverage at best |
| Averaging coverage into a single percentage for leadership | Averages hide which actor-relevant techniques are blind |
| Mapping only techniques you already detect | The map then describes the rule set, not the threat |

### Detection testing and validation

| Test layer | Method | Proves | Does not prove |
|---|---|---|---|
| Syntax and schema | sigma-cli checks and CI schema validation | The rule is well-formed | That it matches anything real |
| Unit test on stored events | Replay curated true-positive and benign events through the logic | Logic matches and excludes as designed, on those events | Performance on live telemetry variety |
| Historical replay | Run the converted query over recent production telemetry | Volume and precision estimate on real data | That a future variant will match |
| Atomic-style execution | Run one ATT&CK-mapped atomic test on an approved host with Invoke-AtomicRedTeam or equivalent, then check telemetry, rule and alert | The end-to-end chain works today, on that host class | Coverage of other variants, platforms or hosts |
| Adversary emulation / purple team | A planned sequence of techniques run with defenders observing | Chain-level detection and response timing | Anything outside the emulated plan |
| Continuous validation | Scheduled atomic-style tests and health checks in a test segment | That coverage has not silently rotted | Production-segment equivalence, unless the segment is representative |

| Atomic Red Team facts | Detail |
|---|---|
| Nature | A library of small, portable tests mapped to ATT&CK techniques and sub-techniques; it is content, not an execution platform by itself |
| Atomic definition | YAML per technique (atomics organised by technique ID) describing tests with supported platforms, input arguments, dependencies, executor (for example PowerShell, command shell, bash), commands and cleanup commands |
| Execution framework | Invoke-AtomicRedTeam, a PowerShell module: `-ShowDetails` inspects a test without running it, `-CheckPrereqs` and `-GetPrereqs` handle prerequisites, execution runs a numbered test, `-Cleanup` runs the cleanup action |
| Licence | MIT, for both the atomics library and Invoke-AtomicRedTeam (Red Canary) |
| Failure interpretation | A test that executes with no alert is a finding (blind spot or broken chain), not a pass; a test that fails its prerequisites is no evidence at all |
| Safety | Review the atomic's commands before execution; run only on authorised hosts; always run cleanup |

| Validation record field | Content |
|---|---|
| Technique and variant | ATT&CK ID plus the specific atomic or procedure used |
| Host class and data sources | Where it ran and which telemetry was expected |
| Chain checkpoints | Technique executed; telemetry arrived; logic matched; alert created; analyst could see it |
| Result per checkpoint | Pass or fail with timestamps and query references |
| Cleanup | Cleanup executed and verified, or the residue recorded |

| Other validation sources | Use |
|---|---|
| MITRE CAR analytics and their unit tests | Published analytics include implementations and test cases tied to datasets and ranges such as Splunk Attack Range style replay |
| Stratus Red Team (cloud) | Cloud technique emulation mapped to ATT&CK for cloud matrices, used the same way as atomics for cloud detections |
| CALDERA | An adversary-emulation platform that can execute planned operations, including via its Atomic plugin importing Atomic Red Team tests |
| Recorded attack datasets | Replay of captured telemetry from exercises and ranges where live execution is not authorised |

### Tuning and false-positive management

| False-positive cause class | Diagnostic signal | Correct tuning move |
|---|---|---|
| Benign product behaviour | Alerts concentrate on one signed product or agent | A named filter for that product's specific pattern, documented in the ADS |
| Administrative practice | Alerts track admin hours, jump hosts or a management tool | Scope by source system, account class or tool path; never by "admins" in general |
| Threshold too low | True behaviour present but at background rates | Re-derive the threshold from a local baseline window; record the baseline |
| Missing context field | Alerts lack the field that separates benign from malicious | Fix parsing or enrichment; do not widen exclusions to compensate |
| Over-broad selection | One selection matches far beyond the target procedure | Narrow to the procedure: add ancestry, command-line or target-object conditions |
| Stale exclusion | An exclusion written for a retired system still suppresses matches | Review exclusions on the same cadence as rules; expire them |
| Duplicate detection | Two rules fire on the same behaviour | Merge, or use `related` with type `merged` or `similar` and retire one |

| Tuning rule | Reason |
|---|---|
| Every exclusion is a hiding place | Document why it exists, who owns it, and when it is reviewed |
| Tune on verdicts, not on volume alone | A high-volume rule can be precise; a low-volume rule can be useless |
| Change one variable per tuning change | Attribution of effect requires it; bundle changes and you learn nothing |
| Re-run true-positive tests after every tuning change | The commonest tuning outcome is a quietly dead detection |
| Prefer adding discriminating context over suppressing the rule | Suppression trades a known noise problem for an unknown blindness problem |
| Set a precision floor per level | A `critical` rule analysts no longer trust is worse than no rule; demote or fix it |

| Detection health metric | What it reveals |
|---|---|
| Alerts per rule per period | Volume trend and sudden silence or storms |
| Analyst verdict rate (true/false/benign-positive) | Precision and triage value |
| Time from event to alert | Ingestion and scheduling latency in the chain |
| Validation age | Days since the last passing end-to-end validation |
| Telemetry volume per depended-on source | Silent source outages before they become missed incidents |
| Mean time to tune after a false-positive class is identified | Responsiveness of the maintenance loop |

### Detection lifecycle and maturity

| Status transition | Gate |
|---|---|
| `experimental` to `test` | Syntax, unit tests and historical replay pass; ADS complete in draft |
| `test` to `stable` | End-to-end validation passes; benign-baseline precision acceptable; ADS reviewed; owner named |
| `stable` to `deprecated` | Superseded, telemetry dead, or value no longer justifies cost; dependents notified |
| `deprecated` to removed | Notice period elapsed; coverage map updated; archive preserved |
| Any status to `unsupported` | The target platform or data no longer supports the logic; the rule remains as documentation only |

| ADS record (Palantir framework) | What the author must write |
|---|---|
| Goal | The specific behaviour, as a falsifiable claim |
| Categorization | ATT&CK tactic and technique, parent and child |
| Strategy Abstract | Data sources, enrichment, logic and filtering in brief |
| Technical Context | How the underlying mechanism works, enough for a responder who is not a specialist |
| Blind Spots and Assumptions | What must be true for the rule to fire, and how an adversary defeats it |
| False Positives | The defining traits of legitimate activity that triggers it |
| Validation | Steps or a script that produce a true positive on demand |
| Priority | Criteria for each severity level |
| Response | Triage and investigation steps for the responder |
| Additional Resources | Internal and external references behind the rule |

### Cross-source synthesis: from hunt to durable detection

No single framework above contains this whole chain; it combines a hunt result,
the ADS quality bar, Sigma portability, atomic validation and Navigator honesty.

| Step | Synthesis move |
|---|---|
| 1 | Capture the hunt's working query and the exact events it matched, as the seed test set |
| 2 | Generalise from the incident's artefacts to the procedure: replace hashes and addresses with behaviour conditions ranked by Pyramid of Pain durability |
| 3 | Write the Sigma rule and the ADS record together; the Blind Spots section is written from the hunt's own dead ends |
| 4 | Test in three layers before production: stored events, historical replay, atomic-style execution of the ATT&CK technique |
| 5 | Deploy through detection-as-code with the hunt reference in `references` and the incident technique in `tags` |
| 6 | Update the Navigator coverage layer in the same change, moving the technique only as far as the validation evidence allows (Detected, not merely Logged) |
| 7 | Schedule the revalidation at deployment time; a detection without a revalidation date is assumed to rot silently |

| Synthesis: correlation over single events | Pattern |
|---|---|
| Sequence detection | Use a `temporal_ordered` correlation where the backend supports it (ordered failures then success for T1110 style brute force followed by logon); where it does not, implement the sequence natively and keep the Sigma correlation as the documented intent |
| Breadth detection | Use `value_count` over distinct targets to catch one-to-many behaviour a single-event rule cannot see |
| Chain detection | Use `temporal` correlation across rules for different tactics from one host to raise priority only when the chain appears together |


### ATT&CK detection strategies, analytics and data components

ATT&CK's defensive model changed materially in v18 (October 2025):
detections attached to techniques were replaced by **Detection
Strategies**, **Analytics** were added as their platform-specific
implementations, **Data Components** were substantially updated, and
**Data Sources** were deprecated. Material written against the older
model — technique pages listing data sources and free-text detection
notes — describes a retired structure, and coverage work that still
keys off deprecated data-source names will drift from the knowledge
base it claims to map to.

| Object | What it is | How detection engineering uses it |
|---|---|---|
| Detection Strategy (DETxxxx) | The behaviour-focused approach for detecting a technique or sub-technique | The requirement statement: what behaviour, in principle, distinguishes this technique; cite it in the ADS Goal and Categorization |
| Analytic (ANxxxx) | A platform-specific implementation of a strategy, with detection logic described against named log sources | The design input for a rule: translate its logic into Sigma or native query, then test — an analytic is a specification, not a deployable rule |
| Data Component (DCxxxx) | The event or artefact type the analytic consumes, such as process creation or host status | The telemetry requirement: check collection against components, not product names |
| Log source reference | The named source and channel carrying the component, in forms such as a Sysmon or cloud audit channel | The collection plan: aggregate references across priority techniques to see which channels carry the most detection weight |
| Mutable element | A parameter the analytic expects each environment to set, such as a time window or user context | The tuning backlog, declared in advance: every mutable element becomes a named local decision in the ADS, with the chosen value and its evidence |

Migration discipline for an existing rule estate:

| Step | Action |
|---|---|
| 1 | Pin the ATT&CK version every coverage claim was mapped against; strategies and analytics are added, revised and deprecated between releases |
| 2 | Re-map each production rule from technique-only tagging to technique plus, where one exists, the detection strategy and analytic it implements |
| 3 | Replace deprecated data-source labels in telemetry inventories with data components and their log source references, verifying each channel is actually collected and parsed |
| 4 | Extract mutable elements from adopted analytics into the ADS Blind Spots and False Positives sections; an unexamined default is an unmade tuning decision |
| 5 | Treat a technique with a strategy but no analytic for your platform as a design task, and a technique with no strategy as a research task — neither is coverage |

The model also sharpens gap language: "we collect the data component
but have implemented no analytic" and "we implemented the analytic but
the log source channel is not forwarded from this segment" are
different gaps with different owners, and the coverage states above
(Logged only, Partial, Blind) should be annotated with which of the
two applies.

### Data-source quality scoring and normalisation contracts

Coverage claims inherit the quality of the telemetry beneath them.
DeTT&CT, the open framework from Rabobank's cyber defence centre,
scores that quality explicitly instead of assuming it: each data
source is rated across device completeness, data field completeness,
timeliness, consistency and retention, and visibility and detection
are then scored per technique against that foundation. Adopt the
dimensions even without adopting the tool:

| Dimension | Measurement, not impression | Failure it exposes |
|---|---|---|
| Device completeness | Reporting hosts divided by inventoried hosts in the segment, per source | The rule works on the hosts that report; the silent third of the estate is unmeasured, not covered |
| Data field completeness | Null or placeholder rate for every field the rule conditions on | A selection on a field that is empty in 40% of events has a 40% blind spot inside its own logic |
| Timeliness | Event time to searchable time, as a distribution per source | Correlation windows and TTD claims built on assumed-real-time data |
| Consistency | Same field, same meaning and format across producers and versions | One agent version logging full paths, another logging basenames, quietly splitting one detection into two half-detections |
| Retention | Searchable history per source against investigation and replay needs | Historical replay and slow-intrusion hunts that cannot reach the relevant window |

Field completeness is cheap to measure and should be a CI-adjacent
check on sampled telemetry before a rule is promoted:

```python
#!/usr/bin/env python3
"""Field-completeness audit for sampled JSONL telemetry.

Usage: python3 field_audit.py events.jsonl Image ParentImage CommandLine
Reports, per required field, the share of events where it is present
and non-empty. A rule conditioning on a sparse field inherits that
sparsity as a blind spot, whatever its logic says.
"""
import json
import sys
from collections import Counter

def audit(path: str, fields: list[str]) -> dict[str, float]:
    total = 0
    present = Counter()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            event = json.loads(line)
            total += 1
            for field in fields:
                value = event.get(field)
                if value is not None and str(value).strip() not in ("", "-"):
                    present[field] += 1
    if total == 0:
        raise ValueError(f"no events in {path}")
    return {field: present[field] / total for field in fields}

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    for field, rate in audit(sys.argv[1], sys.argv[2:]).items():
        flag = "  <-- sparse: rule logic will miss these events" if rate < 0.95 else ""
        print(f"{field}: {rate:.1%} populated{flag}")
```

Normalisation is the other half of the contract. Whether the estate
normalises to Elastic Common Schema, the Open Cybersecurity Schema
Framework (OCSF — categories, event classes, objects and attributes
with numeric identifiers, now a Linux Foundation project) or a local
model, the detection-relevant rules are the same:

| Rule | Reason |
|---|---|
| Map to the schema's semantics, not its field names alone | Dumping vendor fields into an unmapped bucket produces normalised storage and unnormalised detection |
| Preserve the raw event beside the normalised form | Mapping errors are inevitable; raw retention makes them correctable and replays honest |
| Version the mapping and pin the schema version | Attribute meanings change between schema releases; a silent remap is a silent detection change |
| Test detections against each producer after mapping | Two sources mapped to one class can still populate different attributes; the rule must fire on both |
| Record unmapped-but-needed fields as telemetry gaps | A field the schema cannot yet express is a known blind spot, not a reason to abandon the schema or to pretend the field is covered |

### Statistical baselining without self-deception

Some behaviours have no fixed signature: beacon regularity, data
volume per principal, authentication geography. Baselining analytics
compare an entity against its own history or a peer group, and they
fail in characteristic ways that fixed rules do not:

| Failure mode | Mechanism | Countermeasure |
|---|---|---|
| Training-window contamination | The baseline period already contains the adversary, so malicious behaviour defines normal | Exclude known incident windows; prefer peer-group comparison where the entity's own history is suspect |
| Seasonality mistaken for anomaly | Weekly, monthly and business-cycle rhythms dwarf the signal | Baseline per comparable period (same weekday, same business phase) or model the rhythm explicitly |
| Mean-and-standard-deviation fragility | A few extreme benign events inflate both, hiding real outliers | Use robust statistics — median and median absolute deviation — which resist the outliers they are meant to find |
| Threshold without an alert budget | A statistically sound threshold still produces more alerts than analysts can work | Derive the threshold from the verdict capacity backwards, and state the expected alert rate in the ADS Priority section |
| Backtest leakage | Tuning on the same window used to claim precision | Split history: tune on one window, report precision on a later, untouched window |
| Slow drift normalisation | Gradual adversary or business change is absorbed into a rolling baseline | Cap baseline adaptation, review baseline movement itself as a signal, and re-anchor periodically against peer groups |

A baselining detection earns `stable` the same way a fixed rule does:
stored true-positive and benign sets, historical replay with a
precision estimate, and a validation that the behaviour it targets
actually moves the statistic it watches. "Anomaly" is a hypothesis
about a distribution, and the ADS must name the distribution, the
window and the entity key — otherwise the alert is unexplainable and
will be closed unread.

## Tooling

| Tool class | Real documented behaviour | Use in this skill |
|---|---|---|
| Terminal and shell | File editing, YAML and JSON inspection, text search, version control operations | Author, diff and audit rules and test data reproducibly |
| sigma-cli | `sigma convert`, `sigma check`, `sigma plugin install`, `sigma list pipelines`, `sigma list modifiers` over pySigma | Validate and convert rules for every target backend |
| pySigma backends | Separate packages per target language, for example Splunk, Elasticsearch, Kusto (Microsoft), QRadar, OpenSearch, Loki class backends | Produce platform queries from one canonical rule |
| pySigma pipelines | Named processing pipelines per data model, for example Sysmon, Windows Security and ECS mappings | Map Sigma fields and log sources onto local telemetry schemas |
| Git and pull-request review | Branching, diffs, review approval, history | The detection-as-code backbone: every production change reviewed and reversible |
| CI runners | Execute the pipeline stages in the Techniques section on every change | Block merges on failing schema, tests or conversion |
| SIEM and EDR query consoles | Native query languages (for example Splunk SPL, KQL, Lucene and EQL style languages) | Historical replay, converted-query testing and native variants |
| Sysmon and platform audit logging | Sysmon event IDs such as 1 (process creation), 11 (file creation), 13 (registry value set); Windows Security 4688 (process creation) and 7045 (service installed) as documented event sources | The telemetry many Windows detections depend on; verify field availability per source |
| Atomic Red Team with Invoke-AtomicRedTeam | PowerShell module executing YAML atomics by ATT&CK ID with `-ShowDetails`, `-CheckPrereqs`, `-GetPrereqs` and `-Cleanup` | Repeatable end-to-end validation on approved hosts |
| ATT&CK Navigator | Browser tool producing JSON layer files over Enterprise, Mobile and ICS matrices | Coverage visualisation and gap overlays |
| MITRE CAR | Published analytics with pseudocode, platform implementations and unit tests | Reference analytics and test design patterns |
| SigmaHQ rule repository | A large community rule set organised by log source and rule class, under Detection Rule License 1.1 | A reviewed starting set and authoring conventions, never an unreviewed production import |

| Tooling rule | Reason |
|---|---|
| Pin toolchain versions in the repository | Converter behaviour is part of the detection |
| Never edit a converted query as the canonical copy | The next conversion overwrites it and the divergence is lost |
| Keep test events under version control with the rule | A test that lives in someone's home folder does not exist for CI |
| Treat a SIEM content app or pack as a deployment artefact | The repository is the source of truth, the platform is a target |
| Check a backend's modifier support before designing around a modifier | Unsupported constructs convert silently or fail late |

## Evidence & reporting

Use the Evidence -> Finding -> Path structure for detection work.

| Element | Contents |
|---|---|
| Evidence | Numbered items (for example E-DE-001): the rule version (repository commit or rule `id` plus `modified`), converted query per backend, test event sets, validation run records with timestamps, telemetry samples showing fields populated, historical replay results |
| Finding | Numbered items (for example F-DE-001): a bounded claim such as "this rule detects procedure variant X on platform Y", its coverage state (Detected, Partial, Logged only, Blind), and the evidence IDs it rests on |
| Path | Numbered items (for example P-DE-001): the reproducible route - how to run the tests, the atomic ID and test number used, the queries run against telemetry, and the exact failure checkpoint if validation failed |

| Report or record | Required content |
|---|---|
| ADS record | All ten Palantir ADS sections, reviewed before production |
| Validation report | Technique and variant, host class, chain checkpoints with pass/fail, cleanup verification, rule version validated |
| Coverage report | Navigator layer plus the table behind it: per technique, coverage state, evidence link, gap owner and next action; definitions of each state printed with the report |
| Tuning report | Rule, false-positive cause class, verdict data window, the change made, before and after volume and precision, true-positive retest result |
| Deployment record | Rule IDs and versions, backends, pipeline versions, approver, time, rollback step |
| Retirement note | Reason, dependents checked, coverage-map change, archive location |

| Claim language | Use it when |
|---|---|
| "Validated on [date] against [test]" | An end-to-end validation passed and is recorded |
| "Implemented, not yet validated" | Logic is deployed but no end-to-end evidence exists |
| "Telemetry present, no detection" | The Logged only state; never shorten this to "covered" |
| "Partially detected" | Named variants are detected and named variants are not; list both |
| "No validation evidence" | The honest state of an inherited or community rule before local testing |
| "Deprecated" / "unsupported" | The Sigma status values, used with their lifecycle meaning |

| Evidence rule | Practice |
|---|---|
| A coverage claim without a validation record is a draft claim | Label it as such in every report |
| Keep the failing evidence | A failed validation with its checkpoint diagnosis is more valuable than a deleted failure |
| Date every claim | Coverage decays; an undated map is assumed stale |
| Separate rule counts from coverage | "Rules deployed" is an inventory number, not a defence claim |

## Defence notes

| Engineering practice | Defensive payoff |
|---|---|
| Behaviour-first logic at the top of the Pyramid of Pain | Detections survive indicator rotation and tool rebranding |
| Telemetry validation before rule writing | Effort goes into detections that can actually fire |
| Benign-baseline testing before production | Analyst trust is protected; trusted rules get investigated properly |
| Detection-as-code with review and CI | Changes are auditable, reversible and consistently tested |
| Scheduled revalidation | Silent rot - schema changes, retired agents, renamed fields - is found by tests, not by incidents |
| Honest Navigator maps | Investment goes to actor-relevant gaps instead of cosmetic matrix colouring |
| Retirement discipline | Analyst attention is a finite defensive resource; dead rules spend it |

| Defensive caution | Reason |
|---|---|
| A detection is not a control | Alerting without a response path changes no outcome; every ADS carries its Response section |
| Correlation raises value only when base rules are sound | Correlating noisy rules manufactures confident noise |
| Exclusions accumulate into adversary playbooks | Review them as attack surface, on a cadence |
| Cloud and identity telemetry differ from endpoint telemetry | Log sources such as cloud audit trails have their own latency, default-off data events and field models; validate them separately (documented for CloudTrail, Azure Activity Log and Google Cloud Audit Logs class sources) |

## Common mistakes

| Mistake | Consequence | Correction |
|---|---|---|
| Writing a rule before checking the telemetry exists | A dead rule and a false coverage claim | Phase 2 data validation gates development |
| Detecting a tool name or hash and calling it technique coverage | Coverage evaporates on the adversary's next build | Write against the procedure; map honestly as Partial |
| Using `sigmac` in a current pipeline | Unmaintained conversion, silent divergence from the specification | Migrate to pySigma and sigma-cli; pin versions |
| Assuming all Sigma backends support all modifiers | Converted queries that drop constraints, documented for `cased` on some backends | Convert and test per backend; snapshot outputs |
| Copying correlation thresholds from guides as constants | Thresholds detached from local baselines alert wrongly in both directions | Derive thresholds from local replay data |
| Designing a `temporal_ordered` correlation for a backend that rejects it | A detection that never deploys | Check backend support first; keep a native fallback documented |
| Treating an atomic test execution as a pass | The technique ran; nothing proved the alert fired | Check all chain checkpoints: execution, telemetry, logic, alert visibility |
| Skipping atomic cleanup | Test artefacts pollute later tests and production telemetry | Run `-Cleanup` and verify |
| Tuning by broadening exclusions until silence | A formally live, practically blind detection | Tune by cause class; re-run true-positive tests after each change |
| Leaving `falsepositives: Unknown` on a production rule | Responders cannot triage and reviewers cannot judge | Name specific benign scenarios or keep the rule out of `stable` |
| Claiming ATT&CK coverage from rule tags | Leadership acts on unvalidated claims | Coverage states require validation evidence |
| Merging Enterprise, Mobile and ICS scores into one map | Incomparable domains produce a meaningless picture | One layer per domain |
| Deploying community rules unreviewed | Local false positives, wrong fields, licence attribution lost | Review, convert, baseline and retain DRL 1.1 attribution |
| Editing converted queries instead of the Sigma source | Divergence lost at the next conversion | The repository rule is canonical; native variants are explicit and linked |
| Never retiring rules | Alert fatigue and a coverage map full of fossils | Lifecycle gates with deprecated-then-removed discipline |


## Worked walkthrough

End to end in a lab: one Sigma rule for a benign marker binary,
validated, converted, and exercised against a positive and a
negative event before it is allowed near production. The marker
stands in for a real technique; nothing here runs on a system
you do not own.

1. Write the rule. The selection is deliberately narrow — one
   image name — so the walkthrough tests the pipeline, not the
   analyst's optimism:

```yaml
title: Lab Marker Binary Execution
id: 7c9e2b41-5a6d-4f08-9b3c-1d2e3f405162
status: test
description: Detects execution of the benign lab marker binary used for detection validation.
references:
    - https://attack.mitre.org/techniques/T1059/001/
author: Muse-Red lab
date: 2026/12/11
logsource:
    product: windows
    category: process_creation
detection:
    selection:
        Image|endswith: '\lab_marker.exe'
    condition: selection
falsepositives:
    - Authorized detection-validation runs in the lab
level: medium
tags:
    - attack.execution
    - attack.t1059.001
```

2. Validate and convert with sigma-cli. `sigma check` runs the
   specification checks; `sigma convert` renders the rule for a
   backend through a processing pipeline — the pipeline, not the
   rule, owns field-name mapping:

```bash
sigma check lab_marker.yml
sigma convert -t splunk -p sysmon lab_marker.yml
sigma convert -t elasticsearch -p ecs_windows lab_marker.yml
```

3. Exercise the logic offline against synthetic events. This is
   the unit test that must pass before any live atomic runs:

```python
# test_lab_marker.py - mirrors the rule's single selection.
def matches(event: dict) -> bool:
    return event.get("Image", "").lower().endswith("\\lab_marker.exe")

positive = {"Image": r"C:\Lab\lab_marker.exe", "CommandLine": "lab_marker.exe --check"}
negative = {"Image": r"C:\Windows\System32\notepad.exe", "CommandLine": "notepad.exe"}
near_miss = {"Image": r"C:\Lab\lab_marker.exe.bak", "CommandLine": "lab_marker.exe.bak"}
assert matches(positive)
assert not matches(negative)
assert not matches(near_miss), "endswith must anchor at the image name"
print("positive fires; negative and near-miss stay silent")
```

4. Only now run the live validation in the lab (the marker
   binary, or the mapped Atomic Red Team test for the real
   technique), confirm the alert arrives with the rule's title
   and level, and record time-to-alert. Then tune: if the
   near-miss class appears in production telemetry, the
   selection grows a second condition — it does not get a
   suppression entry as a first resort.

Expected result: `sigma check` reports no errors, both
conversions render a query naming the marker image, the Python
test prints its pass line, and the lab run produces exactly one
alert. Any other combination stops promotion to production.

## Self-check

- [ ] Are target, scope, permission and the separate validation authorisation recorded before any active step?
- [ ] Is the detection's Goal a falsifiable behaviour claim, mapped to ATT&CK technique and sub-technique?
- [ ] Was telemetry validated - source collected, fields populated, latency and retention known - before logic was written?
- [ ] Does the Sigma rule use correct fields, logsource, modifiers and condition syntax for specification 2.1.0?
- [ ] Are mandatory-versus-conventional fields understood: only `title`, `logsource` and `detection` are specification-required?
- [ ] Are benign filters named for specific patterns, and does `falsepositives` describe real scenarios?
- [ ] Was the rule converted with pySigma / sigma-cli (not `sigmac`) and tested on every target backend?
- [ ] Do stored true-positive events match and stored benign events not match, in CI?
- [ ] Did historical replay produce a volume and precision estimate before production?
- [ ] Where technique execution was used, was it authorised, isolated, prereq-checked and cleaned up?
- [ ] Does every coverage claim name its state and link its validation evidence?
- [ ] Was the Navigator layer updated in the same change as the rule?
- [ ] Is the ADS record complete, including Blind Spots and Assumptions, Validation and Response?
- [ ] Are tuning changes single-variable, rationale-documented and followed by a true-positive retest?
- [ ] Are licence duties met: DRL 1.1 attribution for SigmaHQ-derived rules, MIT terms for Atomic Red Team?
- [ ] Is a revalidation date set, and is retirement handled through `deprecated` before removal?
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

| Source | What it anchors |
|---|---|
| SigmaHQ, Sigma Rules Specification 2.1.0 (2025-08-02), including the Correlation Rules and Filter specifications (sigmahq.io) | Required fields, logsource, detection, condition, status and level values, correlation types and fields |
| SigmaHQ, Sigma modifier documentation (sigmahq.io/docs/basics/modifiers) | The modifier list and per-modifier semantics, including `cased` backend caveats and `windash` dash variants |
| SigmaHQ/sigma rule repository and its README and licence files (github.com/SigmaHQ) | Repository organisation, rule classes, Detection Rule License 1.1; specification public domain. Used as a learning index only |
| SigmaHQ, pySigma documentation and sigma-cli documentation | Backends versus processing pipelines, conversion commands, plugin model, `sigmac` end of life on 1 August 2024 |
| MITRE ATT&CK knowledge base (attack.mitre.org) | Tactics, techniques, sub-techniques, data sources, Navigator layer practice |
| MITRE Cyber Analytics Repository (car.mitre.org) | Analytic structure: ATT&CK coverage, D3FEND references such as D3-PSA and D3-PLA, data-model fields, implementations, unit tests |
| MITRE D3FEND | Defensive technique catalogue referenced by CAR analytics |
| Palantir, Alerting and Detection Strategy framework (published 2017, MIT-licensed repository) | The ten ADS sections and the rule that each is completed and reviewed before production |
| Red Canary, Atomic Red Team and Invoke-AtomicRedTeam repositories (github.com/redcanaryco, MIT licence) | Atomic YAML structure, executors, prerequisites, `-ShowDetails`, `-CheckPrereqs`, `-GetPrereqs`, `-Cleanup`. Used as learning indexes only |
| MITRE CALDERA documentation | Adversary emulation platform and its Atomic plugin relationship to Atomic Red Team |
| DataDog Stratus Red Team documentation | Cloud technique emulation for validation of cloud detections |
| FIRST, Traffic Light Protocol 2.0 (first.org/tlp) | Handling labels for shared detections; TLP:CLEAR replacing TLP:WHITE |
| Practitioner detection-engineering guidance (Vectra, Deepwatch, SenseOn and similar published lifecycle guides) | Lifecycle stage naming, detection-as-code practice, tuning and retirement discipline, cross-checked against the primary sources above |
| David J. Bianco, The Pyramid of Pain (2013, updated 2014) | Durability ranking used to prioritise behaviour over indicators |
| Lockheed Martin, Cyber Kill Chain (Hutchins, Cloppert and Amin, 2011) | The sequence model referenced for interruption points, with ATT&CK preferred for detailed mapping |
| MITRE ATT&CK v18 release notes (October 2025) | Detection Strategies and Analytics replacing technique detections; Data Components updated; Data Sources deprecated |
| Rabobank, DeTT&CT (Detect Tactics, Techniques and Combat Threats) | Data-source quality dimensions and per-technique visibility/detection scoring |
| Open Cybersecurity Schema Framework (OCSF), Linux Foundation project | Vendor-neutral event categories, classes, objects and attributes for normalisation |

### Verified primary links

> [!TIP]
> The specification outranks every blog post about it. When a rule
> behaves differently in a backend than the specification promises,
> the backend's pipeline documentation is the next primary source.

- SigmaHQ, *Sigma Rules Specification* (v2.1.0) — required fields,
  logsource, detection, condition, status and level values.
  https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html
- SigmaHQ, *Sigma Taxonomy* — allowed log sources and field names
  for rules shared in the official repository.
  https://sigmahq.io/sigma-specification/specification/sigma-appendix-taxonomy.html
- SigmaHQ, *Sigma Rules* documentation — rule components and
  detection patterns. https://sigmahq.io/docs/basics/rules.html
- SigmaHQ, *SigmaHQ Rule Conventions* — repository structure,
  filenames, titles, and reference requirements.
  https://sigmahq.io/sigma-specification/sigmahq/sigmahq-rule-convention.html
- SigmaHQ rule repository — the community rule corpus and its
  licence files. https://github.com/SigmaHQ/sigma
- MITRE ATT&CK — tactics, techniques, sub-techniques, and data
  sources used for coverage mapping. https://attack.mitre.org
- MITRE Cyber Analytics Repository (CAR) — analytic structure with
  ATT&CK coverage, data-model fields, and unit tests.
  https://car.mitre.org
- MITRE D3FEND — defensive-technique knowledge graph referenced by
  CAR analytics. https://d3fend.mitre.org
- Red Canary Atomic Red Team — atomic test structure and executors
  used for detection validation.
  https://github.com/redcanaryco/atomic-red-team
- Palantir Alerting and Detection Strategy framework — the ADS
  sections completed before a detection reaches production.
  https://github.com/palantir/alerting-detection-strategy-framework
- FIRST Traffic Light Protocol — handling labels for shared
  detections. https://www.first.org/tlp/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

detection-engineering - one detection, three query languages.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/detection_engineering.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py detection-engineering --help
```

Sinopsis: `usage: detection_engineering [-h] [--field [FIELD ...]] [--table TABLE] [--level LEVEL] [--out OUT]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py detection-engineering --table 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py detection-engineering --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--table TABLE` | — |
| `--level LEVEL` | — |
| `--out OUT` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
