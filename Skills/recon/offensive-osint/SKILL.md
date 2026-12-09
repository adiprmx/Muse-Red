---
name: offensive-osint
description: Hands-on OSINT tooling for authorised reconnaissance with recon-ng, theHarvester, Maltego, and SpiderFoot, from passive collection to verified evidence.
---
# OSINT Tooling

Run recon-ng, theHarvester, Maltego, and SpiderFoot as a disciplined, passive-first tool chain that turns public data into verified, reportable findings.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

This skill is about tooling, not theory alone.
It covers how to configure, run, combine, and
quality-check four widely used open-source intelligence
tools in an authorised assessment:

- recon-ng for modular, database-backed reconnaissance.
- theHarvester for fast email, subdomain, and host discovery.
- Maltego for visual link analysis and entity graphs.
- SpiderFoot for broad automated footprint mapping.

Used well, the four tools complement each other.
Used carelessly, they duplicate work, burn API quotas,
violate platform terms, and produce noisy graphs that
no reviewer can trust.

The operating principles are simple:

- Passive collection first, always.
- One tool seeds the next; never run all four blindly.
- Every result is a lead until it is corroborated.
- Raw tool output is evidence input, not a finding.
- Rate, scope, and source are recorded for every run.
- Personal data is minimised, protected, and purged
  on the schedule agreed with the client.

> **The principle:** If that basis does not exist, the tools do not run.

This skill assumes a lawful engagement: a penetration test, a red team exercise with written rules, a threat intelligence task, or research on your own organisation.

## When to use

Use this skill when:

- An engagement scope names domains, brands, or a legal
  entity and asks for an external footprint.
- You need employee email formats and public contact
  surfaces before a phishing simulation is authorised.
- You need subdomain and host discovery from public
  sources before any active scanning phase.
- You are building an entity graph of companies,
  domains, infrastructure, and public affiliations.
- A threat intelligence task asks which public data
  sources mention a target, indicator, or persona.
- You must show a client what an unauthenticated
  observer can learn without touching their systems.
- A previous scan produced raw lists and someone must
  deduplicate, verify, and grade them.

Do not use this skill when:

- The target is a private individual with no engagement
  basis covering that person.
- The task is to locate, follow, or profile someone
  outside a lawful, documented purpose.
- Active probing, port scanning, or exploitation is
  the actual goal; use the relevant testing skill.
- The only available data source requires breaching
  platform terms, fake accounts, or credential use
  that the engagement has not authorised.
- Legal review has flagged the collection as
  disproportionate for the stated purpose.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step, and before any tool is even configured with a target value.

Minimum authorisation record:

| Field | What to record |
|---|---|
| Client / owner | Legal entity that owns the assets |
| Authoriser | Named person, role, contact |
| Permission basis | Contract, statement of work, or written consent |
| In-scope domains | Exact domains and subdomains allowed |
| In-scope entities | Companies, brands, subsidiaries in scope |
| In-scope people | Roles only, unless named individuals are authorised |
| Out-of-scope | Known domains, partners, personal accounts excluded |
| Collection window | Start and end dates for collection |
| Data handling | Storage location, retention, purge date |
| API keys used | Owner of each key, service, quota limits |
| Platform terms | Sources checked, restrictions noted |
| Stop conditions | Events that pause or end collection |

Rules that bind every run in this skill:

- Authorised use only. No exceptions, no informal
  verbal approvals for expanded scope.
- Passive sources first. A source that queries a
  public index is passive; a source that connects
  to the target is not, and needs explicit approval.
- Respect privacy law in the operating jurisdiction,
  including lawful basis, minimisation, and retention.
- Respect platform terms of service. If a source
  forbids automated collection, do not automate it.
- Do not create deceptive accounts, impersonate
  anyone, or befriend and follow targets to gain
  access to non-public content.
- Do not collect credentials, private messages, or
  content behind authentication unless the engagement
  explicitly covers it and the account is provided.
- If a tool module would exceed scope, disable it
  before the run, not after reviewing its output.
- Record any scope question and pause that branch
  until the authoriser answers in writing.

## Workflow

```mermaid
flowchart LR
    A["1 · Intake and scoping"] --> B["2 · Passive seed expansion"] --> C["3 · Structured enrichment with recon-ng"] --> D["4 · Visual analysis with Maltego"] --> E["5 · Verification"] --> F["6 · Analysis and hand-off"]
```

### Phase 0 - Intake and scoping

1. Read the authorisation record end to end.
2. List seed entities: root domains, company names,
   brand names, known email domains.
3. Mark each seed as in scope, out of scope, or
   unknown. Unknown seeds are not queried.
4. Agree the questions the collection must answer.
5. Agree output format, retention, and purge date.
6. Confirm which API keys may be used and their quotas.

### Phase 1 - Passive seed expansion

7. Run theHarvester against in-scope domains with
   passive sources only.
8. Run SpiderFoot in passive mode on the same seeds.
9. Import both result sets into a single working list.
10. Deduplicate on normalised values: lower-case
    domains, stripped subdomains, canonical emails.
11. Tag every item with its source and first-seen date.
12. Remove out-of-scope and personal items on sight.

### Phase 2 - Structured enrichment with recon-ng

13. Create a recon-ng workspace for the engagement.
14. Add companies and domains from the verified seeds.
15. Run only the modules whose sources are approved.
16. Harvest contacts, hosts, and profiles in stages,
    reviewing after each module family.
17. Export tables after each stage, not only at the end.
18. Note modules that failed, were rate-limited, or
    returned empty, with the reason where known.

### Phase 3 - Visual analysis with Maltego

19. Import verified entities into Maltego.
20. Run transforms selectively on small entity sets,
    never on the whole graph at once.
21. Inspect each new layer before expanding further.
22. Prune dead ends, duplicates, and out-of-scope
    branches visibly, keeping a note of what was cut.
23. Highlight clusters: shared infrastructure, shared
    registrants, shared analytics identifiers.
24. Export the graph and the underlying entity list.

### Phase 4 - Verification

25. Corroborate each candidate finding with a second,
    independent source where one exists.
26. Resolve live DNS only if the scope permits that
    level of activity; otherwise use passive DNS.
27. Check timestamps: is the record current, historical,
    or a stale cache entry?
28. Grade confidence for every retained item.
29. Discard or quarantine single-source, low-confidence
    items that cannot be checked.

### Phase 5 - Analysis and hand-off

30. Group verified items into findings by impact.
31. Build the Evidence -> Finding -> Path chain for
    each finding, as described later in this skill.
32. Write the tooling appendix: tools, versions,
    modules, sources, dates, and quotas consumed.
33. Deliver raw exports through the agreed channel
    only, never through personal accounts or drives.
34. Purge working data on the agreed date and record
    the purge in the engagement log.

## Techniques

### theHarvester - fast passive discovery

theHarvester queries search engines and public data
sources for emails, subdomains, hosts, and names
associated with a domain.

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Email harvest, single source | Testing a new source | Small, clean result set | Source may be cached or stale |
| Email harvest, all sources | Full passive sweep | Broadest address coverage | Heavy duplication across sources |
| Subdomain enumeration | Domain with many services | Hostnames for later mapping | Wildcard and parked hosts inflate counts |
| DNS brute force mode | Only if scope allows active steps | Names not in any index | This is active; needs explicit approval |
| Result limit raised | Large organisation | More records per source | Quota burn and diminishing returns |
| Source exclusion | Source breaches terms or quota | Cleaner legal position | Coverage gap must be noted |

Practical notes:

- Run per-source first when calibrating a new target.
- Save output in a structured format for import.
- Treat every email as unverified until its format
  and domain are confirmed from another source.
- Employee names returned by a source are leads for
  role-based analysis, not a licence to profile
  those people beyond the engagement purpose.
- Search engine sources change without notice;
  a source that worked last month may return nothing
  today, and that absence proves nothing.

### recon-ng - modular framework

recon-ng organises reconnaissance into modules that
read from and write to a shared workspace database.
That structure rewards staged, reviewed execution.

| Module family | Condition | Signal | Edge case |
|---|---|---|---|
| Domain to company | Seed is a bare domain | Registered organisation name | Resellers and privacy shields mask owners |
| Company to domains | Known legal entity | Additional in-scope candidates | Subsidiaries may be out of scope |
| Host harvesting | Domains confirmed in scope | Subdomains with source tags | Historical hosts may be decommissioned |
| Contact harvesting | Email discovery approved | Addresses and roles | Generic mailboxes mixed with personal ones |
| Profile harvesting | Public profiles in scope | Usernames reused across sites | Same handle, different person is common |
| Credential modules | Only with explicit authorisation | Public exposure references | Never collect or test actual passwords here |
| Reporting modules | End of a stage | Consistent exported tables | Exports inherit every data error upstream |

Practical notes:

- One workspace per engagement; never mix clients.
- Install and enable only the modules you will run.
- Add API keys through the framework key store and
  record which key owner each belongs to.
- Run a module, review its table, then run the next.
  Blind chains propagate one bad seed everywhere.
- Use the query interface to audit what the database
  actually holds before exporting anything.
- Back up the workspace before large module batches.

### Maltego - link analysis

Maltego represents entities and the transforms that
connect them, producing a graph an analyst can read.

| Transform use | Condition | Signal | Edge case |
|---|---|---|---|
| Domain to DNS records | Infrastructure mapping | Hosting and mail relationships | Shared hosting links unrelated tenants |
| Domain to registrant | Ownership analysis | Common ownership clusters | Privacy protection hides the real owner |
| Email to person entities | Contact surface review | Public affiliations | Common names create false merges |
| Company to domains | Footprint expansion | Forgotten brand domains | Dormant domains may belong to others now |
| Indicator expansion | Threat intelligence task | Related infrastructure | Threat feeds vary widely in quality |
| Graph merge | Combining analyst work | Single shared picture | Merges can silently duplicate entities |

Practical notes:

- Start graphs from verified seeds only.
- Expand in small layers and annotate as you go.
- Use notes and bookmarks on the graph itself so a
  reviewer can follow your reasoning later.
- Distinguish observed links from inferred links,
  visually and in the exported entity list.
- A dense graph is not a strong graph. Prune it.
- Save graph versions at each phase boundary.

### SpiderFoot - automated footprinting

SpiderFoot runs many modules against a target and
correlates the results into a browsable data set.

| Scan profile | Condition | Signal | Edge case |
|---|---|---|---|
| Passive scan | Default for this skill | Public-source footprint | Still touches third-party APIs at volume |
| Footprint scan | Broader mapping approved | DNS and network relationships | Includes steps some scopes class as active |
| Investigate scan | Specific entity focus | Deep data on one seed | Easy to drift onto linked third parties |
| Module subset | Quota or terms limits | Controlled, explainable run | Subset choice must be documented |
| Correlation rules | Large result sets | Auto-flagged relationships | Rules can overstate weak connections |

Practical notes:

- Choose the scan type deliberately; the default in
  the interface is not the default for your scope.
- Disable modules that resolve, probe, or connect
  to the target unless that activity is approved.
- Watch API quota consumption during long scans.
- Export results in a structured format and keep
  the scan identifier with the export.
- Re-running a scan is a new collection event;
  record it as such, with its own date and config.

### Cross-tool corroboration

| Claim type | First source | Second source | Confidence rule |
|---|---|---|---|
| Subdomain exists | theHarvester | SpiderFoot or passive DNS | Two sources: medium or higher |
| Email format pattern | recon-ng contacts | Published documents | Pattern needs three examples |
| Domain ownership | Maltego transform | Registry record | Registry outranks aggregators |
| Shared infrastructure | Maltego graph | Passive DNS history | Shared IP alone is weak evidence |
| Public profile match | recon-ng profiles | Direct public page view | Handle match alone is not identity |
| Historical host | SpiderFoot | Archive or passive DNS | Label historical, never current |

### Source quality grading

| Grade | Meaning | Handling |
|---|---|---|
| A | Primary source, current, attributable | Can support a finding alone |
| B | Reputable aggregator, dated | Supports a finding with a note |
| C | Single aggregator, undated | Lead only until corroborated |
| D | Scraped, anonymous, or unclear origin | Quarantine; do not report as fact |
| F | Contradicted by a better source | Discard and log the contradiction |

### Handling people data

| Data item | Default handling | Exception |
|---|---|---|
| Work email, published | Collect if in scope | None usually needed |
| Role and title, published | Collect if relevant | Keep to role relevance |
| Personal email | Do not collect | Written authorisation naming it |
| Personal social profile | Do not expand | In-scope public persona work only |
| Home address or phone | Never collect for reporting | Escalate if found; minimise and flag |
| Family or associate data | Never collect | None in this skill |

If a tool returns sensitive personal data outside
the agreed purpose, stop that module, minimise the
record, and notify the engagement lead the same day.

## Tooling

Terminal tooling:

- A shell with per-engagement working directories
  and dated run logs.
- Text processing for deduplication and normalisation:
  sorting, unique filtering, and column tools.
- Structured data tools for JSON and CSV inspection.
- DNS lookup utilities, used only at the activity
  level the scope permits.
- Hashing utilities to fingerprint exported files
  so delivered evidence can be verified later.
- A password manager or secrets store for API keys;
  never plain text files in the working directory.

Browser tooling:

- A clean browser profile with no personal logins
  for viewing public pages as an outside observer.
- Archive and cache viewing for historical pages,
  labelled as historical in every note.
- Screenshot capture with URL and timestamp visible
  or recorded alongside the image.
- Developer tools for checking page source claims
  such as analytics identifiers or exposed comments.

OSINT tools named in this skill:

- recon-ng: modular reconnaissance framework with
  a workspace database and a module marketplace.
- theHarvester: email, subdomain, and host discovery
  from public sources.
- Maltego: visual link analysis with transforms
  across infrastructure, entities, and indicators.
- SpiderFoot: automated footprinting with selectable
  modules, scan profiles, and correlations.

Supporting source families:

- Public DNS and passive DNS services.
- Certificate transparency logs.
- Internet registry and routing records.
- Search engines and their cached indexes.
- Public code and document repositories, where
  organisational material is published openly.
- Threat intelligence feeds, for indicator work
  that the engagement explicitly includes.

> [!TIP]
> Never invent local paths, wrapper scripts, or install locations for these tools. Install and run them by their published documentation, record the version used, and note the source of each API key.

## Evidence & reporting

Every reported item follows one chain:

Evidence -> Finding -> Path

- Evidence: the raw, dated, sourced record. Tool
  name, module or source, query, timestamp, and the
  exported file or screenshot that proves it.
- Finding: the analyst statement the evidence
  supports, with a confidence grade and the
  corroboration that was performed.
- Path: why it matters - the realistic route from
  this public exposure to harm, stated without
  exaggeration and without performing the harm.

Evidence handling rules:

| Rule | Practice |
|---|---|
| Originals preserved | Exports kept unedited; analysis on copies |
| Timestamps | Collection time recorded in UTC and local time |
| Source tags | Every row carries its tool and source |
| Hashing | Delivered exports hashed and listed |
| Screenshots | URL, date, and collector recorded |
| Retention | Purge date set at intake and honoured |
| Access | Working data limited to the engagement team |

Reporting structure:

1. Executive summary: what an outsider can learn.
2. Scope and method: tools, modules, sources, dates.
3. Findings, each with its Evidence -> Finding ->
   Path chain and confidence grade.
4. Entity inventory: verified domains, hosts,
   contacts, and profiles, with source tags.
5. Limitations: sources unavailable, quota limits,
   stale data, and uncorroborated leads excluded.
6. Recommendations: remove, restrict, monitor, or
   accept each exposure, with an owner suggested.
7. Appendix: raw export inventory and hashes.

> [!WARNING]
> Never present a tool's raw count as a result. "SpiderFoot found 400 events" is not a finding. "Twelve current subdomains expose a legacy login page, corroborated by two sources" is a finding.

## Defence notes

Understanding these tools is also the defence.

- Publish less: remove staff directories, direct
  emails, and internal naming hints from public pages.
- Use role-based contact addresses in public material
  instead of named personal mailboxes.
- Standardise an email format that does not help an
  attacker guess executive addresses, or accept the
  risk consciously and monitor for abuse.
- Register and monitor lookalike and legacy domains;
  forgotten domains are the most common graph surprise.
- Review certificate transparency logs for your own
  domains; anything issued is publicly visible.
- Keep DNS tidy: remove records for dead services,
  which otherwise advertise abandoned attack surface.
- Train staff that public posts, conference slides,
  and code commits are intelligence sources.
- Monitor the same sources these tools use, so the
  organisation sees its footprint as an outsider does.
- Apply data protection by design: publish personal
  data only with a clear purpose and lawful basis.
- Rate-limit and monitor your own public endpoints
  where feasible, and review logs for harvesting.

## Common mistakes

- Running every tool at full scope on day one and
  drowning the engagement in unreviewed data.
- Treating a handle match as proof of identity.
- Treating a shared IP address as proof of common
  ownership on shared hosting.
- Forgetting that DNS brute force and some scan
  profiles are active, not passive, steps.
- Mixing two clients or engagements in one workspace,
  one graph, or one SpiderFoot instance history.
- Storing API keys in plain text inside the project
  folder or in screenshots.
- Reporting raw counts instead of verified findings.
- Ignoring timestamps and reporting historical hosts
  as current exposure.
- Expanding a Maltego graph until it is unreadable,
  then presenting density as thoroughness.
- Collecting personal data because a module returned
  it, rather than because the purpose required it.
- Breaching a platform's terms because the tool made
  it one click away.
- Skipping the purge step and keeping working data
  indefinitely on a laptop.
- Quoting a source's marketing claim about coverage
  as if it were measured accuracy.

## Self-check

Before closing any run with these tools, confirm:

- [ ] Authorisation record is complete and signed off
- [ ] Target, scope, and permission were recorded
      before any active step
- [ ] Every seed was confirmed in scope before querying
- [ ] Passive sources ran before any active option
- [ ] Active options were individually approved
- [ ] Modules breaching terms or quota were disabled
- [ ] No deceptive accounts or impersonation were used
- [ ] Each tool run logged tool, version, module,
      source, query, and timestamp
- [ ] Results were deduplicated and normalised
- [ ] Candidate findings were corroborated or graded
      as single-source leads
- [ ] Historical data is labelled historical
- [ ] Personal data was minimised and exceptions
      were escalated the same day
- [ ] Evidence -> Finding -> Path chain exists for
      every reported finding
- [ ] Raw exports are preserved, hashed, and listed
- [ ] Limitations and excluded leads are documented
- [ ] Retention and purge dates are set and recorded
- [ ] No local paths, scripts, or installs were
      invented in the report

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
