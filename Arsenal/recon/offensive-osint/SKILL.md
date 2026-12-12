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

## Deep dive: passive source families, one by one

The four tools in this skill are collectors. What decides the
quality of the result is the source family underneath each
module, because each family has its own freshness, coverage,
and failure mode. Naming the family in the run log — not just
the tool — is what lets a reviewer judge a claim later.

| Source family | What it actually observes | Freshness | Characteristic failure |
|---|---|---|---|
| Certificate Transparency logs | TLS certificates as they are issued | Near real time at issuance | Names that were certified but never deployed |
| RDAP / registry data | Domain registration record | As updated by registrar | Redacted or proxied registrant fields |
| Passive DNS | DNS answers seen by sensors | Hours to years of history | Sensor coverage gaps read as absence |
| Internet scan data | Banners from third-party scanning | Days to weeks old | Stale banners presented as current state |
| Search-engine indexes | Pages a crawler chose to index | Crawl-dependent | Index lag; de-indexed pages still cached |
| Code and document search | Publicly published files | Commit / upload time | Forks and mirrors counted as originals |
| Breach corpora | Records from disclosed breaches | Breach date, often old | Old passwords treated as current exposure |
| Web archives | Snapshots of pages over time | Snapshot date | A snapshot read as a continuous record |

> **The principle:** Every passive source is a photograph taken by somebody else, at a time they chose, of the part they could see. The analyst's job is to date the photograph before quoting it.

### Certificate Transparency: the hostname ledger

Certificate Transparency (CT) is the append-only public
logging of TLS certificates, specified in RFC 9162
(*Certificate Transparency Version 2.0*, obsoleting RFC 6962).
Because publicly trusted certificates must be logged, CT logs
are a near-complete ledger of hostnames an organisation has
ever asked a certificate authority to certify.

What CT gives the assessor:

- Subdomains that DNS enumeration never finds, because they
  were certified for a launch, a test, or a vendor and then
  forgotten.
- Naming conventions: environment labels, region codes,
  product codenames, and acquisition brands appear in
  certificate names years before they appear in marketing.
- Issuance timing: a burst of certificates for a new brand
  name is a dated, attributable event.
- Wildcard certificates, which prove a namespace exists
  while hiding the names inside it — a coverage limit to
  record, not a gap to guess across.

What CT does not give:

- Proof a host exists today. A certificate is evidence of
  intent at issuance, not of a running service.
- Hosts that never used publicly trusted TLS: internal
  names, IP-only services, and private-CA estates are
  invisible here.
- Ownership. Anyone can request a certificate for a domain
  they control; lookalike domains have their own CT entries
  and must not be merged into the target's inventory.

Working rules:

1. Query CT through an aggregator the tools already wrap
   (theHarvester's `crtsh` and `certspotter` sources, for
   example) and record which log set answered.
2. Deduplicate names, then split them into current,
   historical, and never-resolved buckets using passive DNS
   dates — never by guessing from the name.
3. Treat a CT-only hostname as a lead with grade C until a
   second family (passive DNS, scan data, or the client's
   own asset list) confirms it.
4. Report the defensive mirror: the client should monitor
   CT for its own domains, because an attacker reading the
   same ledger sees the same forgotten names.

### RDAP: registration data without the WHOIS folklore

RDAP (Registration Data Access Protocol) is the structured,
JSON-based successor to WHOIS; RFC 9083 defines its JSON
responses and RFC 9082 its query format. ICANN has required
RDAP from generic top-level domain registries and registrars
since 28 January 2025, so new tooling should query RDAP
first and treat legacy WHOIS text as a fallback.

Fields that matter in an assessment:

| Field | Assessment use |
|---|---|
| Registrar | Consolidation and takeover-risk review |
| Creation / expiry / update dates | Domain age, lapse risk, recent changes |
| Name servers | Hosting and DNS-provider footprint |
| Status flags | Transfer locks, holds, pending deletion |
| Registrant organisation | Ownership clustering, where not redacted |

Redaction is the norm, not an obstacle to defeat. Privacy
services and data-protection redaction mean the registrant
person is usually absent; the correct response is to work
with the organisation, registrar, and infrastructure fields
that remain, and to record the redaction as a limit. Trying
to unmask a redacted registrant through side channels is
outside this skill.

### Passive DNS and internet scan data

Passive DNS services record DNS answers observed by sensors
and let the assessor ask what a name resolved to, and when,
without querying the target's authoritative servers. Internet
scan services (the Shodan and Censys class of source, both
wrapped by theHarvester, recon-ng, and SpiderFoot modules)
record banners from their own scanning.

Both families share one discipline: the observation belongs
to the sensor, and its date is part of the evidence.

- A passive DNS record proves the name resolved at the
  sensor's observation time. First-seen and last-seen dates
  bound the claim; outside that window the record is silent.
- A scan banner proves a service answered the scanner then.
  Version strings in banners are self-reported and routinely
  backported, proxied, or spoofed; a banner is a lead for
  the active phase, never a vulnerability finding alone.
- Shared infrastructure needs care in both families: one IP
  hosting many tenants, one certificate covering many names,
  and one ASN announcing many customers all create graph
  edges that look like ownership and are not.
- Querying these services is passive toward the target but
  visible to the service: API keys attribute the queries to
  the assessor's account, which is another reason the run
  log records which key was used.

### Search engines and public code search

Search operators turn a general index into a scoped one.
The operator set varies by engine, so the run log records
the exact query string, not a paraphrase.

| Intent | Query shape | Guardrail |
|---|---|---|
| Pages on one domain | `site:` plus the domain | Results are the index's view, not the site map |
| Documents naming the org | `site:` plus `filetype:` for office formats | Metadata in found documents is people data; minimise |
| Login and admin surfaces | `site:` plus title terms for sign-in pages | Discovery only; no credential testing in this skill |
| Code mentioning the domain | Code-search for the domain string | Forks, mirrors, and test fixtures inflate counts |
| Leaked configuration shapes | Code-search for key-shaped strings near the domain | Stop at existence; never use a found secret |

Public code search deserves its own caution. A secret in a
public repository is a finding about exposure; using it is
an unauthorised access. The correct handling is to record
the repository, the file, the commit date, and the secret
type — without copying the secret value into the report —
and to hand it to the client for rotation. The same rule
covers document metadata: author names and internal paths
in published files are footprint evidence, and the people
named in them get the minimisation rules from the
people-data table, not a profile.

### Breach exposure, handled as evidence

Breach corpora answer one question well: has this address
or domain appeared in a disclosed breach, and what data
classes were exposed? Have I Been Pwned is the reference
service; its API documentation is explicit that searching
by email or domain requires authorisation, that domain
search requires verifying control of the domain, and that
the Pwned Passwords range API is the free, keyless,
k-anonymity service for checking a password without sending
it.

Rules for breach data in this skill:

- Domain-level checks run only for domains the client owns
  and has verified, or under an engagement clause naming
  breach-exposure review.
- Report breach name, breach date, and data classes. Never
  report, store, or test the passwords themselves.
- Date every claim. A 2016 breach exposing an address that
  has since been retired is a historical note; the same
  address in a recent stealer-log corpus is an incident.
- Absence from a corpus proves nothing. Corpora are
  incomplete, sensitive breaches are withheld from public
  search, and a clean result is recorded as "not found in
  the named corpus on the named date", never as "not
  breached".

> [!WARNING]
> Downloading, buying, or querying raw credential dumps outside a vetted service with an authorisation model is outside this skill. The finding is exposure; the passwords are never the deliverable.

### Username and handle correlation

The same handle on two platforms is a hypothesis, not an
identity. Handle reuse is common, handles are recycled after
deletion, and impersonation accounts exist precisely to be
found. Correlation strengthens only when independent
attributes agree:

| Attribute | Strength |
|---|---|
| Same handle alone | Weak — lead only |
| Same handle and same avatar image | Medium — images are copied too |
| Same handle and a self-link between profiles | Strong — the owner asserted the link |
| Same handle, same biography text, same link target | Strong, still dated |
| Handle match plus a published work email on one profile | Strong for role attribution, not for private life |

Even a strong correlation stays inside the engagement
purpose: a public professional profile in scope does not
make the person's private accounts, family, or location
history in scope. Expansion stops at the boundary recorded
at intake, and the graph shows the boundary.

### Archives and historical evidence

Web archives preserve pages that no longer exist: old team
pages, retired product names, previous email formats,
decommissioned login portals. Historical evidence is
valuable exactly when it is labelled historical.

- Record the snapshot timestamp with every archived claim.
- A page present in 2021 and absent now supports "was
  published", never "is published".
- Archive gaps are not evidence of absence; crawlers miss
  pages, robots exclusions apply, and some content was
  never archived.
- Deleted-but-archived personal data gets extra care:
  republication in a report can re-expose what the owner
  removed. Minimise, aggregate, and prefer the pattern
  (email format) over the person.

## Entity resolution and the working data model

Tools emit rows; analysis needs entities. The step between
them — deciding that `WWW.Example.COM.`, `www.example.com`,
and a certificate name for the same host are one entity with
three observations — is where OSINT quality is made or lost.

A minimal working model that survives review:

| Table | Key fields |
|---|---|
| Entity | Canonical value, type, first seen, last seen, grade |
| Observation | Entity, source family, tool, module, query, timestamp, raw value |
| Relationship | From entity, to entity, type, observed or inferred, evidence |
| Lead | Claim, grade, corroboration needed, owner, disposition |

Canonicalisation rules applied before deduplication:

- Domains: lower-case, strip the trailing dot, decode
  punycode for display but keep the ASCII form as the key.
- Emails: lower-case the domain; treat the local part as
  case-sensitive in the record even where providers fold it.
- URLs: strip tracking parameters and default ports; keep
  the original in the observation row.
- Names: keep the published form; never merge two people
  on name similarity alone.
- IP addresses: one entity per address, with the ASN and
  hosting context as dated observations, not identity.

The merge rule is conservative: merge on exact canonical
match automatically; merge on similarity only by analyst
decision, recorded with the reason. Splitting a wrongly
merged entity later is possible only if observations were
kept separate, which is why the observation table exists.

A small, dependency-free normaliser illustrates the shape.
It reads one value per line and emits canonical domains
with their observation count; it is a teaching example of
the canonicalisation step, not a replacement for the tools.

```python
#!/usr/bin/env python3
"""Canonicalise domain observations from a text file.

Usage: normalise_domains.py observations.txt
Each input line is one raw value (domain, host, or URL).
Output is tab-separated: canonical domain, count.
"""
import sys
from collections import Counter
from urllib.parse import urlparse


def canonical(raw: str) -> str | None:
    value = raw.strip().lower()
    if not value:
        return None
    if "://" in value:
        value = urlparse(value).hostname or ""
    value = value.split("/")[0].split(":")[0].rstrip(".")
    if "." not in value or " " in value:
        return None
    return value


def main(path: str) -> int:
    counts: Counter[str] = Counter()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            name = canonical(line)
            if name:
                counts[name] += 1
    for name, count in sorted(counts.items()):
        print(f"{name}\t{count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
```

## Automation, quotas, and reproducibility

A run that cannot be repeated cannot be reviewed. Each tool
in this skill supports a scripted, logged invocation; the
exact flags belong to the installed version, so `--help`
output for the version used is filed with the run log.

theHarvester, passive sources only, structured output:

```bash
# Two CT-backed sources against an in-scope domain.
# -d domain, -b source list, -l result limit, -f output file
# (writes XML and JSON). Confirm flags with: theHarvester -h
theHarvester -d example.com -b crtsh,certspotter -l 500 -f harvest-example
```

Note what is absent: no DNS brute force (`-c`), no
takeover check (`-t`), no Shodan host query (`-s`), no
screenshot capture. Each of those changes the activity
level and needs its own line in the authorisation record.

recon-ng is driven by workspaces and modules; a resource
file makes the sequence repeatable:

```text
workspaces create example-engagement
marketplace install recon/domains-hosts/hackertarget
db insert domains example.com
modules load recon/domains-hosts/hackertarget
options set SOURCE example.com
run
show hosts
```

Module paths and command verbs differ across recon-ng
major versions — version 5 uses `marketplace`, `modules
load`, and `options set` where version 4 used different
verbs — so the resource file and the framework version are
filed together, and a module is installed only after its
source and key requirements are checked in the marketplace
listing.

SpiderFoot's command line selects modules by use case;
`passive` is the profile this skill defaults to:

```bash
# Passive-use-case scan, JSON output. Confirm with: sf.py -h
python3 sf.py -s example.com -u passive -o json > spiderfoot-example.json
```

Quota discipline across all four tools:

| Control | Practice |
|---|---|
| Key ownership | One named owner per API key; client keys stay client property |
| Budget | Agreed query ceiling per source before the run |
| Pacing | Tool rate options set deliberately, not left at maximum |
| Failure log | Rate-limited, empty, and errored modules recorded with reason |
| Re-runs | A re-run is a new collection event with its own log entry |

> [!TIP]
> File the exact command line, tool version, module list, and source list for every run. "Ran SpiderFoot" is not reproducible; the command, version, and profile are.

## Analysis tradecraft: from rows to judgement

Collection produces rows. The report needs judgements:
what the footprint means, how confident the judgement is,
and what would change it.

- State the question before collecting. "Which forgotten
  hostnames still resolve?" produces a different run from
  "what can an outsider learn about our staff?", and mixing
  the two produces a graph that answers neither.
- Keep competing explanations alive until evidence kills
  one. A shared IP can mean shared hosting, a CDN, a
  corporate egress, or common ownership; the graph edge is
  labelled with the explanation the evidence supports, and
  the others stay in the notes.
- Separate observation, inference, and assumption in
  writing. "CT shows `vpn-old.example.com` certified in
  2022" is observation. "The name suggests a retired VPN
  gateway" is inference. "It is decommissioned" is an
  assumption until passive DNS or the client confirms it.
- Grade the judgement, not just the row. A finding built
  from three grade-B observations that agree can outrank
  one grade-A observation that stands alone.
- Write the negative space. Sources checked with no result,
  modules that failed, and scope boundaries that stopped
  expansion are part of the answer; a client who cannot see
  the limits cannot price the risk.
- Date the whole product. A footprint report is true as of
  its collection window, and the window is printed on the
  summary, not buried in an appendix.

| Judgement shape | Weak form | Reportable form |
|---|---|---|
| Exposure count | "400 subdomains found" | "38 current hostnames corroborated by two families; 12 expose login pages" |
| Identity claim | "Handle matches, same person" | "Profiles self-link; role attribution graded strong, dated" |
| Infrastructure claim | "Same IP, same owner" | "Shared hosting; ownership inference rejected, evidence listed" |
| Breach claim | "Staff passwords leaked" | "14 addresses in two named breaches, data classes listed, dates given" |
| Absence claim | "No forgotten hosts" | "No CT or passive-DNS host outside the client inventory in the window" |

## Monitoring: turning one run into a control

The same collection, repeated on a schedule the client
agrees, becomes a defensive control rather than a one-off
snapshot. The design rules change slightly:

- Baseline first: the verified entity inventory from the
  initial run is the reference; monitoring reports deltas,
  not the whole graph again.
- Alert on the events that matter: new CT issuance for
  in-scope domains, new lookalike registrations, new
  breach-corpus appearances for verified domains, new
  public code mentioning internal names.
- Keep the passive boundary. Monitoring that drifts into
  active probing of third parties — including lookalike
  domain owners — leaves this skill's authorisation shape.
- Review the source list on a cadence. Sources die, change
  terms, or change coverage; a monitoring run that silently
  lost its best source reports calm, not safety.
- Retire data on schedule. Monitoring accumulates people
  data by default; retention and purge rules from intake
  apply to every cycle, not just the first.

## Worked walkthrough

Scenario: the client owns `example.com` (a reserved example
name standing in for the client's real domain) and asks what
an outsider can learn passively. Authorisation record names
the domain, passive sources only, no DNS brute force, no
active probing, people data limited to published role
addresses. The walkthrough runs the chain end to end.

**Step 1 — CT-backed seed expansion.** Two certificate
transparency sources, structured output, no target contact:

```bash
theHarvester -d example.com -b crtsh,certspotter -l 500 -f harvest-example
ls -l harvest-example.json harvest-example.xml
```

Expected: a JSON/XML pair listing hostnames seen on issued
certificates. Every name is a lead graded C until a second
family confirms it; wildcard names are recorded as namespace
evidence, not expanded by guessing.

**Step 2 — passive footprint sweep.** SpiderFoot's passive
use-case profile on the same seed, JSON preserved raw:

```bash
python3 sf.py -s example.com -u passive -o json > spiderfoot-example.json
sha256sum harvest-example.json spiderfoot-example.json | tee run-hashes.txt
```

**Step 3 — canonicalise and merge.** Extract hostnames from
both exports into one observation list, then deduplicate on
canonical form with the normaliser from the data-model
section above:

```bash
python3 - <<'EOF'
import json
names = set()
data = json.load(open("harvest-example.json"))
for host in data.get("hosts", []):
    names.add(host.split(":")[0])
for row in json.load(open("spiderfoot-example.json")):
    if row.get("type") in ("INTERNET_NAME", "DOMAIN_NAME"):
        names.add(row.get("data", ""))
open("observations.txt", "w").write("\n".join(sorted(names)))
print(len(names), "raw observations")
EOF
python3 normalise_domains.py observations.txt > entities.tsv
wc -l observations.txt entities.tsv
```

The gap between the two counts is the deduplication result;
it is reported as method, never as a finding.

**Step 4 — grade and corroborate.** Each retained entity
gets a row in the working model: canonical value, source
families that saw it, first/last seen, grade. Names seen by
CT and passive DNS rise to grade B or higher; CT-only names
stay leads. Published role addresses are kept; any personal
address a module returned is minimised and logged as an
exception the same day.

**Step 5 — report the chain.** One finding, written in full:

| Element | Content |
|---|---|
| Evidence | CT issuance for `vpn-old.example.com` (dated), passive DNS last-seen inside the collection window, SpiderFoot passive row — three families, hashes in `run-hashes.txt` |
| Finding | A hostname outside the client's asset inventory still resolves; graded B, current as of the collection window |
| Path | Forgotten remote-access naming invites credential guessing against a possibly unpatched gateway; no connection was made in this passive phase |

**Step 6 — close out.** Raw exports delivered through the
agreed channel, purge date recorded, monitoring
recommendation (CT watch on the client's own domains)
handed over. Nothing in the run touched the target.

> **The principle:** The walkthrough's product is not the hostname list. It is the graded, dated, corroborated chain a reviewer can re-run from the filed commands.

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


## Sources & references

- Laurie, B., Messeri, E., and Stradling, R., "Certificate
  Transparency Version 2.0", RFC 9162, IETF, December 2021 —
  the append-only CT log protocol behind the hostname-ledger
  method. https://www.rfc-editor.org/info/rfc9162
- Newton, A., Ellacott, B., and Kong, N., "JSON Responses for
  the Registration Data Access Protocol (RDAP)", RFC 9083,
  IETF, 2022, with RFC 9082 (RDAP query format) — structured
  registration data replacing WHOIS text.
- MITRE ATT&CK, Reconnaissance tactic (TA0043), including
  T1589 Gather Victim Identity Information, T1590 Gather
  Victim Network Information, and T1591 Gather Victim Org
  Information — the technique framing for footprint work.
  https://attack.mitre.org/
- theHarvester project documentation (laramies/theHarvester)
  — source list, `-d`/`-b`/`-l`/`-f` flags, and the
  passive/active source split. https://github.com/laramies/theHarvester
- recon-ng project and marketplace documentation
  (lanmaster53/recon-ng, lanmaster53/recon-ng-marketplace)
  — workspace/module model and version-5 command verbs.
  https://github.com/lanmaster53/recon-ng
- SpiderFoot project documentation (smicallef/spiderfoot)
  — module set, use-case profiles including passive, and
  CLI flags. https://github.com/smicallef/spiderfoot
- Maltego documentation (Maltego Technologies) — entity,
  transform, and graph model used for link analysis.
  https://www.maltego.com/
- Have I Been Pwned, "API Documentation" — authorisation
  model for email/domain breach search, domain verification,
  and the keyless Pwned Passwords range API.
  https://haveibeenpwned.com/api/v3
- ICANN, Registration Data Access Protocol (RDAP) resources
  — the 28 January 2025 RDAP requirement for gTLD registries
  and registrars. https://www.icann.org/rdap

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-osint - passive collection without touching the target.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_osint.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py osint --help
```

Sinopsis: `usage: offensive_osint [-h] [--limit LIMIT] [--no-ct] [--no-wayback] [--no-rdap] [--out OUT] [--evidence EVIDENCE] domain`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py osint target.tld
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py osint --evidence ./evidence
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
| `--no-ct` | — |
| `--no-wayback` | — |
| `--no-rdap` | — |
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
