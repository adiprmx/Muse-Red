---
name: offensive-osint-methodology
description: Structured OSINT methodology for authorised intelligence collection and analysis, covering requirements, collection planning, verification, analysis, and reporting.
---
# OSINT Methodology

A structured, repeatable method for intelligence collection and analysis that keeps authorised OSINT lawful, proportionate, verified, and useful for decisions.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

> **The principle:** Tools collect data. Methodology decides whether that data becomes intelligence or noise.

This skill defines a complete working method for
open-source intelligence in authorised testing and
research:

- Start from a decision the collection must support,
  not from a tool that happens to be installed.
- State intelligence requirements before collecting.
- Plan sources deliberately, passive before active.
- Collect with provenance attached to every item.
- Process and normalise before attempting analysis.
- Verify claims against independent sources.
- Analyse with explicit, challengeable reasoning.
- Report with confidence, gaps, and limitations.
- Disseminate, retain, and purge under control.

The method is deliberately tool-agnostic. Any tool
named elsewhere in an engagement can plug into this
cycle, but no tool replaces any stage of it.

Two distinctions run through the whole skill:

- Data is what a source returned. Information is
  data placed in context. Intelligence is analysed
  information that supports a decision.
- A collection success is not an analytical success.
  Gathering ten thousand records and answering no
  question is a failed task, however busy it felt.

The method also assumes restraint. The fact that
something is publicly reachable does not make its
collection proportionate, lawful, or wise in every
context. Methodology includes deciding not to
collect, and recording why.

## When to use

Use this skill when:

- An engagement needs a defensible OSINT workstream
  with an audit trail from question to answer.
- Multiple analysts will collect in parallel and
  their work must merge without chaos.
- A client or lead asks a specific question - what
  is exposed, who owns this, is this ours - rather
  than asking for a general data dump.
- Collection will run over days or weeks and needs
  phasing, review points, and stop conditions.
- Findings may be challenged by the client, by
  legal review, or in a formal report.
- A threat, brand, executive exposure, or footprint
  review needs structured treatment, not ad hoc
  searching.
- A previous effort produced volume without answers
  and must be re-run under discipline.

Do not use this skill when:

- There is no authorisation basis for the target
  or the people the collection would touch.
- The real purpose is to monitor, locate, or build
  a dossier on a private individual outside a
  lawful, documented requirement.
- The requester cannot state what decision the
  intelligence should support.
- The timeline demands answers faster than any
  verification step, and unverified output would
  be acted on as fact.
- Legal or privacy review has not cleared a
  collection that plainly needs clearance.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step - and before passive collection that goes beyond trivial seed confirmation.

The authorisation record for a methodological
engagement must contain:

| Field | What to record |
|---|---|
| Requirement owner | Who asked, and for what decision |
| Authoriser | Named person with authority to approve |
| Permission basis | Contract, consent, or lawful mandate |
| Subjects in scope | Entities, domains, brands, roles covered |
| Subjects excluded | Named exclusions and known near-misses |
| Questions in scope | The intelligence requirements approved |
| Collection window | Start, end, and review dates |
| Source restrictions | Banned sources, terms limits, jurisdictions |
| People data limits | What may be collected, what must not |
| Handling rules | Classification, storage, sharing, purge |
| Escalation route | Who decides scope questions, how fast |
| Stop conditions | Triggers that halt collection immediately |

Binding rules:

- Authorised use only, within the written scope.
- Passive collection first. Any step that contacts
  a target system, creates an account, or interacts
  with a person is active and needs explicit cover.
- Respect privacy law: lawful basis, purpose
  limitation, minimisation, accuracy, retention.
- Respect platform terms. A source that forbids
  the planned access method is not a source.
- No deception to gain access: no impersonation,
  no false pretexts, no friending under cover.
- No collection from private spaces, leaked dumps
  of personal data, or breach corpora of credentials,
  unless a specific lawful authorisation covers it
  and the engagement lead has approved handling.
- Scope questions pause the affected branch. They
  do not pause the analyst's judgement about the
  rest, and they are never resolved by assumption.
- Record refusals and self-imposed limits too;
  they are part of the audit trail.

## Workflow

```mermaid
flowchart LR
    A["1 · Direction"] --> B["2 · Collection planning"] --> C["3 · Collection"] --> D["4 · Processing"] --> E["5 · Verification"] --> F["6 · Analysis"] --> G["7 · Reporting and dissemination"]
```

### Phase 0 - Direction

1. Interview the requirement owner.
2. Convert the request into intelligence
   requirements: specific, answerable questions.
3. Rank requirements by decision impact.
4. Agree what a good answer looks like for each.
5. Record authorisation and scope in full.
6. Set review points and stop conditions.

### Phase 1 - Collection planning

7. For each requirement, list candidate sources.
8. Classify each source: passive or active,
   primary or aggregator, free or keyed, dated or not.
9. Check each source against terms and scope.
10. Sequence sources: cheapest, most passive,
    most authoritative first.
11. Estimate volume and set handling capacity.
12. Write the collection plan and have it reviewed.

### Phase 2 - Collection

13. Collect requirement by requirement, not
    source by source across everything at once.
14. Attach provenance at capture time: source,
    query, timestamp, collector, source grade.
15. Capture originals before summarising anything.
16. Log dead ends and empty results; absence is
    data when the source was expected to know.
17. Stop and escalate on any stop condition.
18. Review volume daily against the plan.

### Phase 3 - Processing

19. Normalise formats: names, domains, dates,
    identifiers, transliteration where relevant.
20. Deduplicate on canonical values, keeping all
    source tags on the merged record.
21. Resolve entities: decide which records refer
    to the same real thing, and record the basis.
22. Flag contradictions instead of silently
    picking a winner.
23. Quarantine records that fail provenance or
    legality checks.

### Phase 4 - Verification

24. Corroborate each load-bearing claim with an
    independent source.
25. Check currency: current, historical, or stale.
26. Check for planted, satirical, or manipulated
    content where the claim matters.
27. Grade source reliability and claim confidence
    separately.
28. Downgrade or discard what cannot be verified,
    and record the downgrade.

### Phase 5 - Analysis

29. Answer each requirement from verified records
    only, citing the record set used.
30. Apply at least one structured technique from
    this skill to any high-impact judgement.
31. State alternative explanations and why they
    were set aside.
32. Separate fact, assessment, and speculation
    visibly in working notes.
33. Peer-review judgements before reporting.

### Phase 6 - Reporting and dissemination

34. Write the report to the agreed structure.
35. Attach the Evidence -> Finding -> Path chain
    for every finding.
36. State gaps, limitations, and what would be
    needed to close them.
37. Disseminate only to the agreed audience
    through the agreed channel.
38. Retain and purge working data on schedule,
    and log both actions.

## Techniques

### Intelligence requirements

| Requirement type | Example shape | Good signal | Edge case |
|---|---|---|---|
| Footprint | Which domains do we expose? | Bounded asset list | Shadow assets blur the boundary |
| Ownership | Who controls this asset? | Registry-grade evidence | Privacy shields and resellers |
| Exposure | What can an outsider learn? | Verified public records | Historical data inflates risk |
| Identity | Is this account ours? | Multiple matching markers | Impersonation copies markers too |
| Timeline | When did this change? | Dated primary records | Undated aggregators break sequence |
| Threat | Who is discussing this target? | Attributable public posts | Sarcasm and bots distort volume |
| Verification | Is this claim true? | Independent corroboration | Circular reporting mimics it |

Writing requirements well:

- One question per requirement.
- Name the decision it feeds.
- Name the deadline; intelligence late is trivia.
- Name the tolerance for uncertainty.
- Ban compound questions that hide two answers.

### Source planning matrix

| Source family | Passivity | Strength | Weakness |
|---|---|---|---|
| Official registries | Passive | Authoritative, dated | Narrow coverage |
| Certificate transparency | Passive | Complete for issued certs | No non-TLS services |
| Passive DNS | Passive | Historical depth | Paid depth limits |
| Search engines | Passive | Breadth, document finds | Ranking hides results |
| Public social platforms | Passive if unauthenticated | Current, human context | Terms, bias, manipulation |
| Code repositories | Passive | Technical truth | Only what was committed |
| Archives and caches | Passive | Historical pages | Incomplete snapshots |
| Commercial aggregators | Passive | Correlation at scale | Opaque provenance |
| Direct target contact | Active | Ground truth | Needs explicit approval |

### Collection discipline

| Practice | Condition | Signal | Edge case |
|---|---|---|---|
| Provenance at capture | Always | Auditable record set | Retrofitted tags are unreliable |
| Originals before notes | Always | Reviewable evidence | Storage volume grows fast |
| Negative logging | Source expected to know | True absence signal | Source outage mimics absence |
| Small-batch review | New source or seed | Errors caught early | Slower at very large scale |
| Query logging | Repeatable work | Runs can be reproduced | Queries may contain sensitive terms |
| Time-boxing | Open-ended topics | Prevents drift | May cut a productive trail |

### Entity resolution

| Match basis | Strength | Typical failure |
|---|---|---|
| Exact unique identifier | Strong | Identifier reused or resold |
| Registry record | Strong | Stale or shielded record |
| Multiple weak markers | Medium | Coincidence across common names |
| Single handle or name | Weak | Different people, same handle |
| Stylistic similarity | Very weak | Imitation is cheap |
| Shared infrastructure | Weak to medium | Shared hosting false positives |

Rules:

- Record the basis for every merge decision.
- Keep unmerge cheap: never destroy source records
  when merging them into an entity.
- A person merge needs more than a name.
- When in doubt, keep entities separate and note
  the suspected link as unconfirmed.

### Verification techniques

| Technique | Use when | Signal | Edge case |
|---|---|---|---|
| Independent corroboration | Any load-bearing claim | Two unrelated sources agree | Sources copying each other |
| Primary source check | Aggregator claim matters | Original record confirms | Original may need interpretation |
| Timestamp triangulation | Currency is disputed | Records bracket the event | Timezone and cache confusion |
| Reverse lookup | Image or document origin | Earlier occurrence found | Metadata stripped or forged |
| Internal consistency | Single-source claim | Details cohere | Skilled fabrication also coheres |
| Adversarial check | Claim is convenient | What would disprove it? | Analyst resists disproving own work |
| Circular reporting check | Many sources agree | Trace who cited whom | Origin may be one weak source |

### Structured analysis

| Technique | Purpose | Output |
|---|---|---|
| Competing hypotheses | Avoid locking onto first story | Hypotheses scored against evidence |
| Key assumptions check | Surface hidden dependencies | Assumptions listed and tested |
| Link analysis | Show entity relationships | Graph with observed vs inferred links |
| Timeline analysis | Sequence events | Dated chronology with gaps marked |
| Indicator grading | Weight evidence quality | Reliability and confidence grades |
| Devil's advocacy | Challenge the lead judgement | Strongest counter-case on record |
| Gap analysis | Direct further collection | Named unknowns with owners |

Confidence language:

| Level | Meaning | Report wording |
|---|---|---|
| High | Multiple strong sources, no contradiction | "We assess with high confidence..." |
| Medium | Plausible, partly corroborated | "We assess with medium confidence..." |
| Low | Single source or indirect inference | "Low confidence; treat as a lead..." |
| Unknown | Cannot be graded honestly | "We cannot assess..." |

> [!WARNING]
> Never upgrade confidence to make a report sound stronger. A low-confidence statement that is honest is worth more than a firm claim that collapses.

### Analysis pitfalls as signals

| Pitfall | Signal in the work | Correction |
|---|---|---|
| Confirmation bias | Only supporting records kept | Log disconfirming records too |
| Mirror imaging | Target assumed to think like analyst | Use target's own stated context |
| Availability bias | Recent items dominate | Weight by relevance, not recency |
| Anchoring | First figure never revised | Re-grade after verification phase |
| Volume fallacy | Count treated as importance | Rank by decision impact |
| Persona certainty | Handle treated as person | Return to entity resolution rules |

## Tooling

Terminal tooling:

- Per-engagement directories with dated working
  logs and a single collection register.
- Text and structured-data tools for normalisation,
  deduplication, and cross-source joins.
- Spreadsheet or lightweight database tooling for
  entity registers and claim tracking.
- Hashing tools to fingerprint evidence files.
- Secure storage for working data, with access
  limited to the engagement team.

Browser tooling:

- A clean, unauthenticated browser profile for
  public-source viewing as an outside observer.
- Archive and cache services for historical state,
  always cited with their snapshot dates.
- Screenshot and page-save capture that records
  URL, timestamp, and collector identity.
- Translation support for foreign-language sources,
  with the original text retained beside any
  translation used in analysis.

OSINT tools and source systems:

- Framework and automation tools for repeatable
  passive collection, configured to the collection
  plan rather than to their maximum settings.
- Visual link analysis tools for entity graphs,
  with observed and inferred links distinguished.
- Registry, certificate transparency, passive DNS,
  and routing record services as primary sources.
- Search engines, public document indexes, and
  public code indexes as discovery sources.
- Threat and brand monitoring feeds where the
  requirement explicitly includes them.

Tooling rules:

- The collection plan names the tool; the tool
  never silently expands the plan.
- Record tool, version, configuration, and source
  list for every automated run.
- Never invent local paths, scripts, or installs;
  use tools by their published documentation.
- If a tool cannot attach provenance, wrap its
  output in a manual provenance record at import.

## Evidence & reporting

The reporting chain is fixed:

Evidence -> Finding -> Path

- Evidence: original records with provenance -
  source, query, timestamp, collector, grade, and
  the preserved file, export, or screenshot.
- Finding: the verified statement the evidence
  supports, with confidence and corroboration.
- Path: the consequence - how this finding affects
  the decision, exposure, or risk in question,
  stated in proportion to the evidence.

Evidence handling:

| Element | Standard |
|---|---|
| Originals | Preserved unedited; analysis on copies |
| Provenance | Source, query, time, collector on every item |
| Grading | Source reliability and claim confidence separate |
| Storage | Agreed location only, access controlled |
| Sharing | Agreed audience and channel only |
| Retention | Purge date set at planning, honoured at close |
| Chain log | Every transfer or export recorded |

Report structure:

1. Requirement restated, exactly as approved.
2. Answer first: the judgement, with confidence.
3. Findings, each with Evidence -> Finding -> Path.
4. Method summary: sources, phases, tools, dates.
5. Gaps and limitations, stated plainly.
6. Alternative explanations considered.
7. Recommendations or decision options.
8. Appendix: evidence inventory, grades, hashes.

Writing standards:

- Fact, assessment, and speculation are labelled
  and never blended in one sentence.
- Every number carries its source and date.
- Absence claims state which sources were checked
  and when; "not found" names the search.
- Confidence wording follows the table in this
  skill, not the writer's mood.
- Personal data appears only where the finding
  requires it, minimised to role and relevance.

## Defence notes

A sound methodology is also a defensive mirror.

- Organisations that know their public footprint
  can shrink it: the same requirements method run
  defensively produces a remediation backlog.
- Publish with intent: every public document,
  record, and profile should have an owner and a
  reason to exist.
- Keep registries accurate; stale ownership data
  creates both risk and false intelligence.
- Monitor primary sources about yourself -
  certificate logs, passive DNS, code indexes -
  rather than reacting to aggregator noise.
- Prepare staff guidance on public sharing,
  conference material, and social profiles.
- Maintain an impersonation response process;
  methodology-grade evidence speeds takedowns.
- Apply retention discipline internally: data you
  no longer publish is data no one can collect.
- Review third parties: partners and suppliers
  publish information about you as well.
- Treat every defensive review as a new collection
  event with its own date; footprints drift.

## Common mistakes

- Starting collection before the requirement is
  written, then inventing the question to fit data.
- Confusing a tool's maximum settings with a plan.
- Collecting because a source exists, not because
  a requirement needs it.
- Attaching provenance later from memory.
- Merging entities on a name or handle alone.
- Letting two sources that copied each other count
  as corroboration.
- Reporting historical records as current exposure.
- Blending fact and assessment in report prose.
- Upgrading confidence language under pressure
  from a reader who wants certainty.
- Treating absence from one source as proof of
  non-existence.
- Expanding onto linked third parties who were
  never in scope.
- Keeping personal data "just in case" beyond the
  agreed retention date.
- Skipping peer review on the highest-impact
  judgement in the report.
- Losing the negative results, so the next analyst
  repeats the same dead ends.

## Self-check

Before any methodological OSINT work is closed:

- [ ] Requirement owner and decision are recorded
- [ ] Target, scope, and permission were recorded
      before any active step
- [ ] Authorised use only, throughout the work
- [ ] Intelligence requirements are single, ranked,
      and answerable questions
- [ ] Collection plan was written and reviewed
- [ ] Sources were classified passive or active
      and checked against terms and scope
- [ ] Passive collection ran before any active step
- [ ] Provenance was attached at capture time
- [ ] Originals are preserved and hashed
- [ ] Records were normalised and deduplicated
      with source tags retained
- [ ] Entity merges record their basis
- [ ] Load-bearing claims were corroborated with
      genuinely independent sources
- [ ] Currency of every key record was checked
- [ ] Source reliability and claim confidence
      were graded separately
- [ ] At least one structured analysis technique
      supports each high-impact judgement
- [ ] Alternative explanations are on record
- [ ] Fact, assessment, and speculation are
      separated in the report
- [ ] Evidence -> Finding -> Path chain exists
      for every finding
- [ ] Gaps, limitations, and absence searches
      are stated plainly
- [ ] Personal data was minimised and retention
      and purge dates are honoured
- [ ] Dissemination matched the agreed audience
      and channel

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
