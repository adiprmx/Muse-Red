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

## Deep dive: requirements that can actually be answered

A requirement fails in predictable ways. It names a topic instead of a
question ("look at their cloud footprint"), it bundles several questions
into one sentence, it asks for a judgement no open source can support, or
it has no decision attached, so any answer is equally useless. Rewrite
before collecting:

| Weak form | Failure | Answerable rewrite |
|---|---|---|
| "Check their exposure" | No entity, no decision | "Which internet-facing services does example.test operate today, and which are not in the client's asset register?" |
| "Find everything about the CEO" | Unbounded people data | "Which public work profiles does the named executive hold, and do any publish internal hostnames or travel in advance?" |
| "Are they secure?" | Judgement without criteria | "Which of the five agreed exposure checks fail on public evidence, as of the collection date?" |
| "Monitor the brand" | No window or trigger | "Which newly registered lookalike domains appeared in the last 30 days, and which resolve or hold mail records?" |

Decompose each requirement into essential elements of information: the
sub-questions that must each be answered for the parent question to close.
Track them separately, because collection usually answers three of five
and the honest report says exactly which two remain open.

- Priority order is set by the decision deadline, not by ease of collection.
- Each element gets an owner, a planned source class, and a "good enough"
  evidence standard agreed before collection starts.
- If an element cannot be answered from lawful open sources, say so at
  planning time. Discovering it at reporting time reads as failure;
  declaring it early reads as method.
- Requirements change mid-task only through the requirement owner, and the
  change is versioned. Analysts do not silently widen a question because
  the data turned out interesting.

> **The principle:** A requirement you cannot state as a question cannot be
> answered as intelligence.

## Deep dive: source classes and what each can prove

Sources differ in what they are authoritative *for*. A registry record is
strong evidence of registration and weak evidence of current operation. A
job advertisement is strong evidence of a hiring intention and weak
evidence of a deployed technology. Grade the claim against the source
class, not against how polished the page looks.

| Source class | Authoritative for | Weak for | Typical trap |
|---|---|---|---|
| Registries (domain, company, certificate transparency) | Existence, dates, named registrant fields | Current ownership, intent | Privacy-redacted fields read as absence |
| DNS and routing records | Resolution and announcement at query time | Ownership, purpose of a host | Shared hosting and CDNs blur attribution |
| The subject's own publications | What they chose to state, and when | Whether the statement is still true | Undated marketing pages treated as current |
| Code and package indexes | What was published, by which account, when | Whether it runs in production | Test and tutorial code read as production |
| Job advertisements | Skills sought, team shape, named tools | Tools actually in use | Recruiter copy pasted from a template |
| News and trade press | That an event was reported, with a date | Technical detail | Syndicated copies counted as corroboration |
| Aggregators and brokers | Discovery leads | Almost any load-bearing claim | Stale merges of two different entities |
| Archives and caches | Historical state at snapshot time | Current state | Snapshot date ignored in the finding |
| Social and professional profiles | Self-presentation, claimed role | Verified employment, location now | Handle collision with a different person |
| Breach-notification summaries | That an address appeared in a known breach | Credential validity, current risk alone | Summary treated as permission to seek the dump |

Two rules follow. First, prefer the primary record over every summary of
it; aggregators are for finding primaries, not for citing. Second, record
the *as-of* date of every source class that decays: DNS answers, profile
text, and registry fields all change, and a finding without a date cannot
be re-tested.

## Deep dive: collection planning in practice

Build the plan as a matrix, one row per essential element, before opening
a browser:

| Element | Primary source | Fallback source | Passive/active | Stop condition |
|---|---|---|---|---|
| Asset inventory | Certificate transparency, registry | Passive DNS | Passive | Names outside client scope appear |
| Ownership of a host | Registry, routing records | Subject's own site | Passive | Shared infrastructure, attribution unclear |
| Executive work profiles | Professional platforms, company site | Conference programmes | Passive | Family or private accounts surface |
| Lookalike domains | Registry feeds, certificate logs | Search engines | Passive | Domain belongs to an unrelated party |

Planning discipline that saves engagements:

1. Sequence passive before active, and within passive, primary before
   aggregator. Early primary records often shrink the question.
2. Budget time per element and set a review point. Open-ended searching
   expands to fill the week and starves verification.
3. Write the negative-search plan too: which sources will be checked so
   that "not found" later names a real search, with dates.
4. Decide capture format per source now — export, page save, screenshot —
   so provenance is uniform when several analysts collect in parallel.
5. List sources you will *not* use and why: terms forbid it, jurisdiction,
   disproportionate people data. A recorded refusal is audit evidence.
6. Agree escalation triggers: a live credential, a child's data, an
   apparently active compromise. Each has a named recipient and a clock.

> [!IMPORTANT]
> Collection that cannot be paused safely was planned wrong. Every branch
> needs a stop condition an analyst can invoke without asking permission.

## Deep dive: provenance, hashing, and the evidence manifest

Provenance attached later from memory is fiction with good intentions.
Capture it at collection time, mechanically. The manifest below is a
complete, runnable example: it walks an evidence directory, hashes every
file with SHA-256, and writes a JSON manifest an independent reviewer can
recompute. Run it on the preserved originals, never on working copies you
have annotated.

```python
#!/usr/bin/env python3
"""Build a SHA-256 evidence manifest for an OSINT collection folder."""
import hashlib
import json
import pathlib
import sys
from datetime import datetime, timezone

def sha256_of(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> int:
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
    entries = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        if path.name == "manifest.json":
            continue
        entries.append({
            "path": str(path.relative_to(root)),
            "bytes": path.stat().st_size,
            "sha256": sha256_of(path),
        })
    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "file_count": len(entries),
        "files": entries,
    }
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"manifest.json: {len(entries)} files hashed")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

Each manifest entry still needs its human provenance beside it in the
collection register: source URL or system, query or selector used,
collector identity, capture timestamp with timezone, and the requirement
element the item serves. The hash proves the file did not change after
capture; the register proves where it came from. Neither substitutes for
the other.

- Re-hash on every transfer and record the verification, not just the send.
- Screenshots without URL and timestamp are illustrations, not evidence.
- Keep originals read-only where the storage allows it; analyse copies.
- If a source disappears after capture, the preserved copy plus manifest
  is the finding's foundation — note the disappearance and its date.

## Deep dive: entity resolution without merging strangers

Most OSINT harm comes from confident merges: two people, companies, or
hosts collapsed into one because a name matched. Resolve entities on
independent markers, and keep the merge reversible.

| Marker strength | Examples | Merge weight |
|---|---|---|
| Strong | Same unique identifier published by both records; subject links record A from record B | Can support a merge alone, still logged |
| Medium | Same employer plus same rare role; same domain in contact fields | Needs a second medium marker |
| Weak | Same name, same city, same handle, similar photo | Never sufficient; lead only |
| Negative | Different employers at the same date; conflicting birth years; handle created before subject's known activity | Blocks the merge until explained |

Working rules:

- Maintain an entity register with one row per candidate entity and a
  status: confirmed, probable, lead, rejected — with the basis in text.
- Rejected merges stay in the register. They stop the next analyst, or
  the same analyst next month, from re-merging the same strangers.
- Companies merge and rebrand; people change names and employers. Date
  every marker, because a true statement in 2022 can be a false merge in
  2026.
- Handle reuse is common and handle collision is not identity. The same
  string on two platforms is a question, not an answer.
- When a merge drives a load-bearing finding, a second analyst re-derives
  it from the register before the report ships.

## Deep dive: verification drills

Verification is a set of drills, not a feeling of care. Run the drill that
matches the claim type:

1. **Currency drill.** For every key record, ask: when was this true, and
   what would show it changed? Re-query the primary source at reporting
   time for anything described as current.
2. **Independence drill.** Trace each corroborating source to its origin.
   Two articles citing one press release are one source. A broker record
   copied from the registry you already hold adds nothing.
3. **Origin drill.** For images and documents, find the earliest
   publication you can. Recycled media with a new caption is the classic
   open-source deception, accidental or deliberate.
4. **Consistency drill.** Check internal agreement: dates against
   weekdays, time zones against claimed locations, shadows and weather
   against claimed times where imagery matters, document metadata against
   claimed authorship.
5. **Absence drill.** Before writing "no record exists", list the sources
   actually searched, the selectors used, and the dates. Absence from a
   source that would not hold the record proves nothing.
6. **Adversarial drill.** State the strongest innocent explanation for the
   pattern and what evidence would distinguish it. If nothing could, the
   claim is not ready.

> **The principle:** Corroboration means independent origins, not repeated
> copies. Count origins, not mentions.

## Deep dive: structured analysis, worked small

Analysis of competing hypotheses, in miniature. Question: a lookalike
domain for the client was registered last week. Hypotheses: (H1) phishing
preparation, (H2) defensive registration by the client or its agent,
(H3) unrelated speculator, (H4) legitimate same-name business elsewhere.

| Evidence | H1 | H2 | H3 | H4 |
|---|---|---|---|---|
| Resolves to a credential-harvest lookalike page | Supports | Refutes | Refutes | Refutes |
| Mail records present, no web content | Weak support | Neutral | Neutral | Neutral |
| Registrant privacy, new registrar account pattern | Neutral | Neutral | Supports | Weak refute |
| Client confirms no defensive registration | Neutral | Refutes | Neutral | Neutral |
| Name matches a real firm in another country, site is theirs | Refutes | Refutes | Refutes | Supports |

The discipline is in the refutations: seek evidence that kills hypotheses,
not only evidence that flatters the favourite. Record which evidence was
sought and not found, and let the surviving hypothesis carry a confidence
grade that reflects how much discriminating evidence actually existed.

Other techniques earn their place the same way: timelines for sequence
claims, link charts for relationship claims (observed and inferred edges
visually distinct), and pre-mortems for high-impact judgements — assume
the judgement is wrong in six months and write how that happened.

## Deep dive: confidence language that means something

| Wording | Meaning in this skill | Requires |
|---|---|---|
| Confirmed | Direct primary evidence, current | Named source, date, preserved copy |
| High confidence | Multiple independent sources agree | Independence drill passed |
| Medium confidence | One good source, or sources partly dependent | Gaps named in the finding |
| Low confidence | Single weak source or inference chain | Labelled assessment, not fact |
| Lead | Unverified candidate | Never in an executive summary as fact |
| Not found | Searched named sources on named dates | The search itself documented |

- Grade source reliability and claim confidence separately; a reliable
  source can carry an outdated claim.
- Never upgrade wording because a reader wants certainty. Offer the
  additional collection that would earn the upgrade instead.
- Percentages without a base rate are decoration. Prefer the table.

## Deep dive: reporting and dissemination control

- Answer first, method second, appendix last. Decision-makers read the
  first page; auditors read the appendix; both must be served.
- Every finding carries Evidence -> Finding -> Path, confidence, and date.
- Recommendations name an owner and a test: how the client will know the
  exposure closed. "Monitor the brand" is not a recommendation; "alert on
  new certificate issuance for these patterns, reviewed weekly by X" is.
- Dissemination matches the agreed audience and channel. People data in a
  report narrows the audience automatically.
- Retention and purge dates are executed, not aspirational: working data
  deleted or archived under the agreed rule, with the act logged.
- A short methods note travels with the report so a later reader can
  re-run the collection and compare like with like.

## Quality review before close

1. Re-read the requirement and check every essential element is answered,
   declared unanswerable, or explicitly deferred with owner approval.
2. Sample-check provenance: pick findings at random and walk each back to
   a preserved original and a register entry.
3. Challenge merges and load-bearing claims with the drills above.
4. Confirm exclusions were honoured: no family members, no private
   accounts, no out-of-scope entities drifted into the dossier.
5. Confirm the purge or archive step is scheduled with a date and owner.


## Deep dive: search craft that scales beyond one query

Search engines are discovery sources with opaque ranking, personalisation,
and index lag. Treat them as such: useful for finding primaries, useless
as sole evidence, and dangerous when a single query's first page becomes
the analyst's worldview.

Query construction discipline:

- Start from identifiers, not topics: exact domain, exact handle, exact
  document title, exact error string, each quoted, each recorded.
- Vary one dimension at a time — engine, language, date range, file type —
  and log which variation produced which candidate. Unlogged variation
  cannot be reproduced or audited.
- Use site-restricted queries against primary sources you already trust
  (registries, the subject's own domains, code indexes) before open web.
- Search for the negative space: the old name, the predecessor company,
  the deprecated product. Footprints persist under former identities.
- Record zero-result queries. They are the absence evidence later.

| Selector type | Strong query form | Weak form to avoid |
|---|---|---|
| Domain | Quoted exact domain plus file-type or path terms | Company name alone |
| Person (in scope) | Name plus employer plus role, quoted in parts | Name alone on a common name |
| Document | Exact title or unique phrase from the document | Topic keywords |
| Hostname | Quoted hostname in code and certificate indexes | Subdomain guessing without a source |
| Brand abuse | Brand plus login, verify, support terms | Brand alone, drowned in marketing |

Language and jurisdiction matter. A subject operating in two countries
publishes in two languages and registers in two registries; searching one
produces a confident half-picture. Plan language coverage at collection
planning, use translation support with originals retained, and never let
machine translation silently upgrade a tentative reading into a finding.

## Deep dive: timelines and chronology errors

Sequence claims — who knew what when, whether exposure preceded an
incident, whether a domain predates a campaign — live or die on
chronology discipline.

- Store every timestamp in UTC with the original offset preserved beside
  it. Display conversions are where off-by-one-day errors breed.
- Distinguish event time, publication time, capture time, and snapshot
  time. Four different facts, routinely collapsed into one date.
- A page's displayed date may be a last-edited date, a template default,
  or a lie. Corroborate load-bearing dates against archives or registries.
- Weekday consistency is a cheap drill: a claimed Monday event dated on a
  Sunday needs explanation before it needs reporting.
- Build the timeline as data, not prose: one row per event, source and
  grade per row. Prose timelines hide gaps; tabular ones expose them.

| Time field | Meaning | Source of truth |
|---|---|---|
| Event time | When the thing happened | Primary record, corroborated |
| Publication time | When a source stated it | The publication itself |
| Capture time | When you preserved it | Collection register |
| Snapshot time | When an archive froze it | Archive metadata |

## Deep dive: working with other analysts

Parallel collection fails on merge, not on effort. Agree before starting:

1. One register, one entity list, one claim list — shared, versioned,
   with collector identity on every row.
2. Naming conventions for evidence files that encode date, source class,
   and requirement element, so folders sort into sense.
3. A daily merge point where duplicates are collapsed and conflicts are
   surfaced while re-collection is still cheap.
4. A challenge rotation: each analyst's load-bearing claim is re-derived
   by another before reporting.
5. A single report author. Committees produce voice; authors produce
   accountability. Contributors review, the author decides wording.

Handover is a deliverable, not an afterthought: registers, manifests,
negative searches, rejected merges, and open elements transfer together,
or the next analyst re-pays every cost you already paid.

## Deep dive: when to stop collecting

Stopping is a methodological decision with criteria, not exhaustion:

- Every essential element is answered to its agreed evidence standard.
- New sources repeat known origins without adding independence.
- Marginal collection touches more people data than the decision needs.
- The decision deadline arrives; report with gaps named rather than
  silently extending.
- A stop condition fires: scope breach risk, live credential, child
  safety, apparent active compromise. Escalate, then decide.

Record the stop decision and its basis. "We stopped because the questions
were answered" and "we stopped because time ran out" produce different
confidence in everything above them, and the reader is entitled to know
which one applies.

> **The principle:** Intelligence is finished when the decision can be
> made, not when the internet runs out of pages.


## Worked walkthrough

Lab example, end to end, against a domain you own. Register or use a
throwaway domain under your control — call it `lab-example.test` in your
notes, substituting your real lab domain in commands — publish one page
and one subdomain, then answer a written requirement about it as if for a
client. Owning the target makes every step authorised and every answer
checkable against ground truth.

> [!CAUTION]
> Substitute only a domain you own or one named in written authorisation.
> The method is identical; the permission is not transferable.

### Step 1 - Requirement and plan

Requirement: "Which public services does the lab domain expose today,
and which of them are absent from the owner's asset list?" Essential
elements: registered names, resolving hosts, certificates issued,
published contact points. Plan matrix rows name a primary and fallback
source per element, all passive, with stop condition: any name belonging
to a third party ends that branch.

### Step 2 - Primary records first

```bash
# DNS answers at query time. Record resolver, timestamp, and full output
# in the collection register; answers decay and must be dated.
dig +noall +answer lab-example.test A
dig +noall +answer lab-example.test MX
dig +noall +answer lab-example.test TXT
dig +noall +answer www.lab-example.test CNAME
```

Check certificate transparency for names you did not publish on purpose:
a forgotten staging subdomain with a public certificate is the classic
finding this drill exists to surface. Record each certificate's issuer,
names, and validity window, and grade the claim "exposed" only after a
resolving record confirms the name still answers.

### Step 3 - Preserve and hash

Save each source output into the evidence folder with the naming
convention from the planning section, then run the manifest script from
the provenance deep dive over the folder. Recompute one hash by hand with
`sha256sum` and compare: the drill proves the manifest, not just the tool.

```bash
sha256sum evidence/dig-a-record.txt
python3 manifest.py evidence/
cat evidence/manifest.json
```

### Step 4 - Verify against ground truth

Because you own the domain, verification is exact: compare the collected
inventory with the zone you actually configured. Every discrepancy is a
method lesson — a cached answer, a wildcard record inventing hosts, a
certificate for a deleted name. Log each with its cause. On a client
engagement this ground-truth step is replaced by the independence and
currency drills; the lab teaches what those drills are compensating for.

### Step 5 - Report in miniature

One page: answer first, findings as Evidence -> Finding -> Path,
confidence per finding, gaps named, purge date for working data. If the
miniature report cannot be written from the register alone, the register
is missing provenance — fix the template now, in the lab.

| Artefact | Proves | Disposition |
|---|---|---|
| Plan matrix | Collection was requirement-led | Keep as template |
| Dated DNS and certificate records | Primary-source discipline | Purge with lab data |
| Manifest plus hand-checked hash | Evidence integrity loop works | Keep the script |
| Discrepancy log vs ground truth | Verification drills calibrated | Keep as reference |
| One-page report | Reporting form closes the cycle | Purge; keep template |

## Sources & references

- Bellingcat Online Investigation Toolkit:
  https://www.bellingcat.com/resources/ — documented, source-linked
  investigation methods, verification guides, and tool notes.
- OSINT Framework: https://osintframework.com — categorised index of
  open-source resources for source discovery; a map, not an authority.
- Sherlock project: https://github.com/sherlock-project/sherlock —
  username enumeration across a maintained site list, treated as leads.
- WhatsMyName project: https://github.com/WebBreacher/WhatsMyName and
  https://whatsmyname.app — curated per-site detection data for
  cross-checking enumeration.
- ExifTool by Phil Harvey: https://exiftool.org — metadata inspection
  for preserved originals, with tag-family documentation.
- Have I Been Pwned: https://haveibeenpwned.com — breach-notification
  summaries; never a route to credential material.
- Certificate transparency logs and registry RDAP services — primary
  records for names, issuance, and registration dates; consult the
  specific log or registry you query and cite it by name.
- Platform terms and applicable privacy law for the engagement's
  jurisdictions, read with client legal guidance — the boundary that
  decides which sources may be used at all.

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
