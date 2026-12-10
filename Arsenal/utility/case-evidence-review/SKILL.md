---
name: case-evidence-review
description: Review another analyst's case file for authorization fit, evidence traceability, chain of custody, hash integrity, and reproducibility before findings are delivered.
---

# Case & Evidence Review
Audit a finished or in-progress case package — scope, evidence, custody, hashes, and reasoning — so that what gets delivered can survive a hostile re-read.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — case-evidence-review is Operator

A case review is a read-only audit of someone else's work product: the case
file an analyst built while investigating, testing, or examining a system.
The reviewer does not redo the investigation.

> **The principle:** The reviewer answers a narrower and harder question: does this package prove what it claims, was it produced inside its authorization, and could an independent analyst follow it to the same conclusions?

This skill exists because the failure modes of case work are rarely dramatic.
They are clerical and structural: a finding with no evidence behind it, an
evidence item nobody can find anymore, a hash recorded after the file was
edited, a timeline entry pointing at nothing, a test that quietly exceeded
the written scope, a conclusion written stronger than the artefacts support.
Each one is small. Together they decide whether a report is defensible in
front of a client, an auditor, a regulator, or a court — or merely plausible
in front of a friendly reader.

Review outcomes this skill produces:

| Outcome | Meaning |
|---|---|
| Pass | The package meets the quality gates; findings may be delivered as written |
| Pass with corrections | Minor, enumerated defects that do not change conclusions; fix and note, no re-review of substance needed |
| Return for rework | Findings or evidence must be added, corrected, or re-derived before delivery; the specific gaps are listed |
| Block | A scope, custody, or integrity defect undermines the package itself; delivery stops until the defect is resolved or the affected material is withdrawn |

The review disciplines combined here:

| Discipline | Anchor frame |
|---|---|
| Authorization and scope validation | The engagement's own rules of engagement; NIST SP 800-115 assessment planning |
| Evidence handling and chain of custody | NIST SP 800-86; ISO/IEC 27037 |
| Artefact integrity and fixity | Cryptographic hashing practice per NIST SP 800-86 and ISO/IEC 27037; FIPS 180-4 (SHA family) |
| Examination and analysis quality | ISO/IEC 27042 concepts; NIST SP 800-86 examination and analysis phases |
| Incident / investigation process context | ISO/IEC 27043 concepts; NIST SP 800-86 four-phase model (collection, examination, analysis, reporting) |
| Evidence exchange and presentation readiness | ISO/IEC 27035 / 27037 family practice; SWGDE best-practice documents |
| Volatility and collection order (when reviewing live-collection cases) | RFC 3227, Evidence Collection and Archiving |

What a review is not:

| It is not | Why |
|---|---|
| A second investigation | New testing requires its own authorization and belongs to the analyst, not the reviewer |
| A copy-edit | Language polish without traceability checking is not a review |
| A verdict on the analyst | The unit of review is the artefact and the claim, never the person |
| Legal advice | The reviewer flags admissibility and custody risks; counsel decides legal questions |
| A guarantee | A passed review means the package is internally defensible, not that its conclusions are certainly true |

Case package anatomy — the thing being reviewed. Terminology varies by team;
map the local names to these roles before starting:

| Component | Role in the package |
|---|---|
| Scope record | The authorization: targets, permissions, limits, window, authorizer |
| Evidence records | One record per artefact: what it is, where it came from, when, by whom, how it can be reproduced or re-derived, and its integrity value |
| Artefacts | The files themselves: images, captures, logs, screenshots, exports, samples |
| Work log / work items | What the analyst set out to do and what was actually done, task by task |
| Timeline | The chronological account, each entry tied to evidence or to a stated source |
| Findings | Structured claims, each citing the evidence that supports it |
| Paths | Ordered sequences linking findings and evidence into an end-to-end account (for example an attack path or a reconstruction) |
| Report draft | The deliverable built from findings |
| Review record | Your output: checks run, defects found, verdicts, and sign-off |

## When to use

| Situation | Review depth |
|---|---|
| A case is about to be delivered to a client or stakeholder | Full review, all phases, strict gates |
| Findings will be handed to another team (reporting, legal, response) | Full review with emphasis on traceability and custody |
| A senior analyst spot-checks a junior analyst's in-progress case | Partial review: scope plus traceability phases |
| A case is reopened months later and its conclusions are questioned | Full review plus reproducibility re-derivation on sampled findings |
| Evidence may be used in a disciplinary, regulatory, or legal process | Full review with strict custody and fixity gates; flag for counsel |
| A retest or follow-up case builds on an earlier case file | Review the earlier package's findings and evidence links before relying on them |
| A tool-generated case export is imported into a report | Review the mapping: generated records are unreviewed input, not evidence |
| Two analysts disagree about a conclusion | Review the contested finding's evidence chain specifically, and record the outcome |

When not to review — escalate instead:

| Condition | Escalation |
|---|---|
| The scope record is missing entirely and testing already happened | Stop; this is an authorization incident, not a review task |
| Evidence appears fabricated or back-dated | Stop; preserve the package as-is and escalate to management / counsel |
| A hash mismatch affects the central artefact of a legal matter | Stop delivery; escalate before any remediation attempt |
| The reviewer performed part of the work under review | Recuse; independence is a gate, not a preference |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before opening artefacts or running any verification,
> record all three items. The review itself is read-only, but it is still work
> performed under the engagement's authority and confidentiality terms.

| Gate item | What must be recorded |
|---|---|
| Target (of the review) | The exact case package: its identifier, location, owner, and the version or snapshot being reviewed |
| Scope (of the review) | Which components are in the review (scope record, evidence, findings, timeline, artefacts), the review depth (full / partial / sampled), and any sampling rule |
| Permission | Who commissioned the review, the reviewer's independence from the work, and the reviewer's authorization to access the evidence the case contains |

> [!WARNING]
> Authorized use only. Review access does not extend the underlying
> engagement's testing authorization, and it does not create one.

Reviewer conduct rules:

| Rule | Application |
|---|---|
| Read-only by default | The reviewer never edits the case under review; corrections are returned as a defect list for the analyst to apply |
| No target contact | Reviewing a case never involves touching the original target system; reproducibility checks run against the case's own artefacts and records |
| Hash verification is local | Verification reads case-local artefacts and compares recorded digests; it does not fetch fresh copies from the target |
| Confidentiality follows the case | Evidence seen in review carries the case's classification; the review record inherits it |
| Conflicts declared | If the reviewer trained, supervised, or assisted the analyst on this case, that relationship is declared in the review record |
| Sampling declared | If only a sample of evidence or findings was checked, the sample rule and size are stated; an undeclared sample presented as a full review is a review defect |

The scope record being reviewed must itself contain, at minimum:

| Field | Why the reviewer needs it |
|---|---|
| Authorizer (name, role) and date | Establishes that permission existed before activity began |
| Authorized targets (assets, accounts, environments) | The boundary every activity record is checked against |
| Permitted and prohibited techniques | Activity within the asset list can still be out of scope by technique |
| Testing / collection window | Activity timestamps outside the window are scope defects |
| Source constraints (addresses, accounts, locations) where applicable | Activity from an unlisted source is a scope defect |
| Data-handling limits | Governs what evidence may contain and how it must be stored |
| Amendments | Scope changes must appear as dated amendments, not silent edits |

## Workflow

```mermaid
flowchart LR
    A["1 · Intake and package inventory"] --> B["2 · Scope validation"] --> C["3 · Evidence inventory and traceability"] --> D["4 · Custody review"] --> E["5 · Integrity and fixity verification"] --> F["6 · Reproducibility review"] --> G["7 · Findings and reasoning review"] --> H["8 · Verdict, defect list, and handoff"]
```

### Phase 1 — Intake and package inventory

1. Record the gate items above in the review record.
2. Inventory the package: confirm the presence of the scope record, evidence
   records, artefacts, work log, timeline, findings, and report draft.
3. Note missing components immediately; a missing component is a finding
   about the package, not a reason to improvise around it.
4. Freeze the reviewed snapshot: record the package's location and, where
   the tooling supports it, the state (version, export date, or digest) so
   the review can be tied to exactly what was reviewed.
5. Agree the review depth and sampling rule with the commissioner, in
   writing, before checking begins.

### Phase 2 — Scope validation

1. Read the scope record in full before any other component.
2. Build the activity list from the work log, timeline, and evidence records:
   every target touched, technique used, account used, and timestamp.
3. Check each activity against the scope record (the full matrix is in
   Techniques).
4. Classify each mismatch: clerical (record error), boundary (arguably
   covered, wording ambiguous), or breach (activity outside any reasonable
   reading of the permission).
5. Record scope defects with the exact evidence record that proves the
   activity and the exact scope line it conflicts with.

### Phase 3 — Evidence inventory and traceability

1. List every evidence record; assign or confirm a unique ID for each.
2. Check each record for completeness (fields in Techniques).
3. Build the reference graph: findings -> evidence, paths -> findings and
   evidence, timeline entries -> evidence, work items -> evidence.
4. Flag every broken edge: references to IDs that do not exist, findings
   with no evidence, evidence cited by nothing, timeline entries with no
   source.
5. Check direction of support: evidence must predate or coincide with the
   claim it supports; evidence created after the report draft is a red flag
   requiring explanation.

### Phase 4 — Custody review

1. For each artefact, reconstruct the custody chain from its records:
   collection, each transfer, each access, storage locations, to the present.
2. Flag gaps: undocumented transfers, unaccounted time, unnamed custodians,
   storage outside the approved location.
3. Check that analysis was performed on copies and originals were preserved,
   where the case type requires it.
4. Check derivative handling: annotated, cropped, converted, or extracted
   items must exist as separate records linked to their originals.

### Phase 5 — Integrity and fixity verification

1. Identify every record that carries both a digest and a case-local
   artefact path.
2. Recompute the digest locally and compare, character for character.
3. Classify results: match, mismatch, unverifiable (missing artefact,
   missing digest, unsupported algorithm).
4. Treat every mismatch as a hard defect: quarantine the affected finding's
   reliance on that artefact pending explanation.
5. Check algorithm currency: MD5 or SHA-1 as the sole integrity value is a
   defect in a modern package (see Techniques for the reasoning and the
   legacy exception).

### Phase 6 — Reproducibility review

1. Select findings for re-derivation: all Critical / High findings in a
   strict review, plus a declared sample of the rest.
2. From the evidence record alone, attempt to re-derive the result: rerun
   the recorded command or procedure against the case's own artefacts, or
   re-perform the documented analysis steps.
3. Record outcomes: reproduced, reproduced with differences (explained),
   not reproducible (record insufficient), not reproducible (result differs).
4. Check that environment and tool versions needed for reproduction are
   recorded; an unrecorded dependency is a reproducibility defect even when
   the re-run happens to succeed on your machine.

### Phase 7 — Findings and reasoning review

1. Read each finding against its evidence: does the evidence show what the
   finding claims, at the strength the finding claims it?
2. Check confidence language: validated, probable, and speculative claims
   must be labelled as such and must match the evidence weight.
3. Check paths: each step cites a finding or evidence item; each step's
   preconditions are satisfied by the previous step's demonstrated result.
4. Check the timeline for internal consistency: ordering, timezones,
   impossible sequences, and entries that contradict evidence timestamps.
5. Check for silent scope of conclusion: a finding about one host written
   as if it covered the estate is a reasoning defect.

### Phase 8 — Verdict, defect list, and handoff

1. Assign the review outcome (Pass / Pass with corrections / Return for
   rework / Block) per the gates in Evidence & reporting.
2. Write the defect list: each defect with its location, the check that
   found it, its severity, and the exact correction required.
3. Distinguish defects that change conclusions from defects that do not;
   say so explicitly per defect.
4. Hand the review record to the analyst and the commissioner; the analyst
   corrects, the reviewer re-checks corrections (a delta review), and only
   then is the package released.
5. Archive the review record with the case; a review that is not kept with
   the case did not happen, for audit purposes.

## Techniques

### Scope validation matrix

Check every recorded activity against every scope dimension:

| Dimension | Pass | Defect |
|---|---|---|
| Target | Activity names an asset on the in-scope list | Asset absent from the list, or on the out-of-scope list |
| Technique | Method is permitted or not mentioned in a permissive scope | Method is on the prohibited list |
| Time | Timestamp inside the authorized window, timezone stated | Outside the window, or timestamp so vague the check cannot be performed |
| Account / role | A provided or authorized account was used | A personal, third-party, or escalated account with no recorded permission |
| Source | Activity originated from an approved source where sources were constrained | Unlisted source address or location |
| Data | Evidence contains only data classes the scope allowed collecting | Evidence holds prohibited data (for example bulk personal data where only proof-of-access was allowed) |
| Amendment cover | Out-of-original-scope activity is covered by a dated amendment that predates it | Amendment dated after the activity (retroactive cover is a breach with paperwork) |

Scope defect severity:

| Class | Definition | Review consequence |
|---|---|---|
| Clerical | The activity was authorized; the record misstates a detail (typo in a hostname that evidence resolves unambiguously) | Correction; does not block |
| Boundary | The scope wording genuinely admits two readings and the analyst took the wider one | Correction plus a scope-wording fix for future cases; commissioner decides whether conclusions stand |
| Breach | Activity outside any reasonable reading of the permission | Block; escalate; affected findings are withdrawn or re-derived from in-scope evidence only |

### Evidence record completeness

A complete evidence record carries:

| Field | Purpose |
|---|---|
| Unique ID | Stable reference target for findings, timeline, and work items |
| Title / description | What the artefact is, in the analyst's words |
| Source | Where it came from: system, asset, account, collection method |
| Collected by / collected at | Attribution and a timestamp with timezone |
| Artefact location | Where the file lives inside the case package |
| Integrity value | Digest with algorithm stated (for example `sha256:` followed by 64 hex characters) |
| Reproduction information | The command, procedure, or steps that produced it, sufficient for Phase 6 |
| Notes | Limitations, offline constraints, deviations — stated, not implied |

Completeness checks:

| Check | Defect it catches |
|---|---|
| ID unique across the package | Two artefacts sharing one ID, which silently corrupts every reference |
| Timestamp present and plausible | Undated evidence; evidence dated before the scope window or after the report |
| Source named | Artefacts of unknown origin that cannot be tied to the authorized target |
| Reproduction field present, or its absence justified | An offline observation may legitimately have no re-runnable command, but only when the record's notes explicitly document the offline limitation and the manual procedure used |
| Digest present for case-local files | Unfixed artefacts that could have changed since collection without detection |

### Traceability — the reference graph

The Evidence -> Finding -> Path structure, reviewed as a graph:

| Edge | Must hold | Typical break |
|---|---|---|
| Finding -> Evidence | Every finding cites at least one existing evidence ID | Finding written from memory or from a tool console that was never captured |
| Evidence -> Finding | Every evidence record is cited by at least one finding, work item, or timeline entry — or is marked as unused / negative | Orphan evidence: collected, never used, never explained; raises "what else was collected and not reported" |
| Path -> Finding / Evidence | Every path step cites an existing finding or evidence ID and a stated step type | Narrative paths with steps that exist only as prose |
| Timeline entry -> Evidence | Every factual timeline entry cites evidence or a named external source | Timeline written as a story at the end of the case |
| Work item -> Evidence | Completed work items point at the evidence they produced | "Done" items with no product |
| Report claim -> Finding | Every factual claim in the report draft maps to a finding | Executive-layer claims with no finding beneath them |

Graph defect patterns:

| Pattern | What it usually means |
|---|---|
| Dangling reference (ID cited, record absent) | Evidence was deleted, renamed, or never saved; every citing claim is unsupported until resolved |
| Unlinked evidence cluster | A line of investigation was dropped mid-case without a note; check for unreported negative or positive results |
| Circular support (finding A cites finding B, B cites A, neither cites evidence) | Reasoning loop with no artefact at the bottom; both findings fail review |
| Single-evidence overloading | One screenshot carrying five findings; each claim must be separately supported |
| Post-dated evidence | Evidence timestamps after the finding was drafted; suggests reconstruction rather than capture — sometimes legitimate (re-export), always requiring a note |

### Chain of custody review

NIST SP 800-86 defines the expectation: preserve the integrity of the
information and maintain a strict chain of custody — a log of every person
who had custody of the evidence, the actions they performed, and the times,
with evidence stored securely when not in use and analysis performed on
copies whose integrity is verified against the original. ISO/IEC 27037
describes the custody record as the chronology of movement and handling of
potential digital evidence from identification or acquisition to its present
status and location.

A reviewable custody chain answers, for each artefact:

| Question | Record that answers it |
|---|---|
| What is it? | Evidence ID, description, digest |
| Where did it come from? | Source system / scene, collection method, collector |
| When was it collected? | Timestamp with timezone |
| Who has held it since? | Ordered custodian list, one entry per transfer |
| What was done to it at each step? | Action per custody entry (copied, imaged, exported, analysed, converted) |
| Where is it now? | Current storage location inside the approved evidence store |
| How do we know it has not changed? | Digest recorded at collection, stored separately from the artefact where the process supports it, and re-verified at review |

Custody defect taxonomy:

| Defect | Severity in review |
|---|---|
| No custody record at all for a key artefact | Block for any legal / regulatory use; major defect otherwise |
| Gap in the chain (a transfer or period unaccounted) | Major; the artefact's continuity is unproven for that interval |
| Custodian unnamed ("the team", "IT") | Minor to major depending on artefact importance; a chain names people or accountable roles |
| Original edited in place (annotation on the original file) | Major; derivatives must be separate objects linked to a preserved original |
| Hash recorded only after analysis | Major; the digest proves the post-analysis state, not the collected state |
| Hash stored only inside the same editable record as the artefact, with no separate log | Moderate; a holder who can alter the file can alter the recorded hash — NIST SP 800-86 practice is a hash record that people with access to the evidence cannot rewrite |
| Evidence stored outside the approved location (personal drive, chat attachment) | Major; both a custody and a confidentiality defect |
| No access record for shared evidence storage | Minor to major; ISO/IEC 27037 expects access events to be documentable |

Derivative and copy rules the reviewer enforces:

| Rule | Reason |
|---|---|
| Originals are preserved unaltered; all work happens on copies | NIST SP 800-86's core handling instruction |
| A copy is verified against the original's digest at creation | An unverified copy is a new, unproven artefact |
| Every transformation creates a new evidence record linked to its parent | Cropping, annotating, recompressing, or format-converting a file produces a different digital object with a different digest; pretending one digest covers both is an integrity error |
| Screenshots of evidence are evidence about the viewing, not the underlying data | They support "the analyst saw X" and must be cited as such |

### Artefact hashing and integrity verification

| Algorithm | Status for evidence use | Review position |
|---|---|---|
| SHA-256 (FIPS 180-4) | Current standard for evidentiary hashing; no practical collision attacks | Required as the primary digest in a modern package |
| SHA-512 / SHA-384 (FIPS 180-4) | Equally sound, less common in tooling defaults | Accept |
| SHA-3 family (FIPS 202) | Sound; appears in newer tooling | Accept |
| SHA-1 | Collision attacks are practical (the SHAttered collision, 2017, and later chosen-prefix work) | Defect as sole digest; acceptable only as a legacy secondary value alongside SHA-256 |
| MD5 | Collisions have been practical for many years and are used in real attacks | Defect as sole digest; legacy artefacts carrying only MD5 must be re-hashed from the preserved original and the limitation noted |

Contradiction resolved — older forensic guidance and older tooling list MD5
and SHA-1 as routine acquisition hashes, and many published guides still
show them. That guidance is outdated for new work: collision practicality
changed the position. A reviewer accepts historical packages on their own
terms (with the limitation recorded) and requires SHA-256 or stronger as
the sole-or-primary digest in current packages. Both halves of that rule
matter; failing a 2015 case for lacking SHA-256 is as wrong as passing a
new case that relies on MD5.

Verification procedure (reviewer-side):

| Step | Action |
|---|---|
| 1 | Confirm the record states the algorithm and the digest in an unambiguous format |
| 2 | Confirm the artefact path resolves inside the case package (a path escaping the package is itself a defect — the reviewed artefact is not the case's artefact) |
| 3 | Recompute the digest from the artefact as stored, using a standard local tool |
| 4 | Compare the full digest string, not a prefix |
| 5 | Record per-artefact result in the review record: match / mismatch / unverifiable with reason |
| 6 | On mismatch: stop, do not "fix" the record, quarantine reliance, escalate per Phase 5 |

What a matching hash does and does not prove:

| Proves | Does not prove |
|---|---|
| The file's bytes are identical to the bytes present when the digest was recorded | That the digest was recorded at collection time (that is a custody question) |
| Continuity from the recorded baseline to now | That the content is true, complete, or was collected from the claimed source (provenance questions) |
| That a copy is faithful to its baseline | That the analysis performed on the copy was correct (a reasoning question) |

A review that reports "hashes verified" without separating these is
overclaiming; the review record states fixity results and custody results
as separate lines.

### Reproducibility checks

ISO/IEC 27037 names the properties evidence handling must preserve:
auditability, repeatability, reproducibility, and justifiability. The
reviewer tests the middle two directly.

| Property | Review test |
|---|---|
| Repeatability | Same analyst procedure, same artefact, same tool: does the recorded procedure produce the recorded result again? |
| Reproducibility | Different tool or environment, same artefact: does the result hold? (Applied where the case type makes it meaningful — for example re-parsing a capture with a second parser) |
| Auditability | Can a third party examine the record of what was done and form an independent view? |
| Justifiability | Does the record explain why this method was chosen, including where a deviation occurred? |

Reproduction record requirements:

| Field | Without it |
|---|---|
| Exact command / procedure as run | The reviewer must guess; guessing is not reproduction |
| Tool name and version | Tool behaviour changes between versions; an unversioned result is time-bombed |
| Input artefact ID | Reproduction against the wrong file proves nothing |
| Environment notes (OS, relevant configuration) | Environment-dependent results cannot be interpreted |
| Expected output / result summary | "It worked" is not comparable; a stated expected result is |
| Deviation notes | Silent deviations make the next reproduction fail mysteriously |

Reproducibility verdicts:

| Verdict | Meaning | Consequence |
|---|---|---|
| Reproduced | Same result from the recorded procedure | Finding's method is sound |
| Reproduced with differences | Result equivalent; differences explained (timestamps, ordering, tool version formatting) | Pass with the explanation recorded |
| Not reproducible — record insufficient | The procedure cannot be attempted as documented | Defect against the record; analyst supplements or the finding is downgraded |
| Not reproducible — result differs | The procedure runs and produces a materially different result | Major defect; the finding is withdrawn or re-derived before delivery |
| Not applicable — with reason | Offline observation, one-time live state, or external data that has since changed, with the limitation documented in the record at collection time | Acceptable only when the limitation was recorded contemporaneously, not invented at review |

Volatility context for live-collection cases: RFC 3227 orders collection
from most volatile to least volatile (registers and cache; routing and
process state and memory; temporary filesystems; disk; remote logs; archival
media). When reviewing a live-response case, check the collection order in
the timeline against that principle: memory captured after a reboot, or disk
imaged before running processes were recorded, is a method defect the
timeline will reveal if the reviewer looks.

### Findings quality review

| Check | Question |
|---|---|
| Claim–evidence fit | Does the cited evidence actually contain the claimed fact? Open it and look |
| Strength calibration | Is a single observation written as a single observation, or inflated into a pattern? |
| Confidence labelling | Are validated findings distinguished from probable and speculative ones? A validated finding resting on low-confidence evidence is a defect |
| Negative results | Are tested-and-clean areas recorded, or does the package only contain positives? Missing negatives distort the report's coverage claims |
| Alternative explanations | For interpretive findings, were plausible alternatives considered and ruled out with reasons? |
| Quantification honesty | Counts and samples stated exactly ("7 of 40 sampled") rather than vaguely ("many") |
| Conclusion scope | Does the finding claim only the assets, period, and population actually examined? |
| Severity / impact support | Where the finding carries a rating, does the evidence support the demonstrated impact behind it? |

Path review:

| Check | Standard |
|---|---|
| Step typing | Each step is a recognized kind (for example: initial access, execution, traversal / exploitation step, data access) as the case's own convention defines |
| Step grounding | Each step cites the finding or evidence that demonstrates it |
| Precondition continuity | Step n's required access or state is exactly what step n−1 demonstrated — no silent privilege jumps |
| Speculative steps marked | A step that is plausible but undemonstrated is labelled as such and the path's overall confidence reflects it |
| End-state support | The final impact claimed for the path is the sum the steps actually reach, not a larger headline |

Timeline review:

| Check | Standard |
|---|---|
| Every entry sourced | Evidence ID or named external source per factual entry |
| Timezone discipline | One stated timezone (UTC preferred for multi-party cases) with conversions shown where source data used local time |
| Chronological consistency | No effect before its cause; no entries that contradict artefact timestamps without explanation |
| Clock-skew note | Where systems' clocks may differ, the package states how times were normalized |
| Gaps acknowledged | Silent periods in an active incident window are noted as gaps, not smoothed over |

### Review sampling strategy

Full verification of every artefact is not always proportionate. Sampling is
legitimate when it is declared and risk-weighted:

| Stratum | Sampling rule |
|---|---|
| Evidence behind Critical / High findings | 100% — no sampling |
| Evidence behind contested or surprising findings | 100% |
| Custody chains for legally significant artefacts | 100% |
| Routine evidence behind lower findings | Declared random or systematic sample, size stated |
| Hash verification | All records carrying both digest and artefact where tooling makes it cheap; otherwise the same strata as above |

Synthesis — the three-line verdict: mature review practice separates every
review outcome into three independent lines — fixity (do the artefacts match
their digests?), custody (can possession be accounted for continuously?),
and reasoning (does the evidence support the claims at the stated strength?).
A package can pass any one and fail the others, and collapsing them into a
single "looks fine" is how defective cases ship. This separation is a
synthesis of NIST SP 800-86's handling requirements with ISO/IEC 27037's
four properties: hashing answers fixity, the custody log answers continuity,
and the repeatability / reproducibility tests answer reasoning. Report the
three lines separately in every review record.

Synthesis — risk-weighted review depth: combine the sampling strata above
with the traceability graph. Artefacts that sit on many paths (high fan-in
from findings) get verified first, because one defective hub artefact
invalidates every claim downstream of it, while a defective leaf artefact
costs one finding. Graph position, not file size or recency, is the right
priority order for a time-boxed review.

## Tooling

> [!TIP]
> The review is deliberately tool-light: standard-library scripting and
> ordinary shell tools cover it, which keeps the review itself reproducible.

| Tool class | Use in review |
|---|---|
| Terminal / shell | Listing package contents, comparing file inventories, reading records, checking timestamps |
| Standard hashing utilities (for example `sha256sum` on Linux, `shasum -a 256` on macOS, `Get-FileHash` in PowerShell) | Recomputing digests for fixity verification |
| A scripting runtime with only its standard library (for example Python 3) | Parsing structured records, building the reference graph, batch-verifying digests, emitting the review result |
| Text search (for example `grep` / `ripgrep`) | Finding every citation of an evidence ID across findings, timeline, and work log |
| Spreadsheet or structured editor | The defect register: defect, location, check, severity, required correction, re-check status |
| Document editor | The review record and handoff summary |
| Diff tool | Comparing a corrected package against the reviewed snapshot for the delta review |

Tooling rules:

| Rule | Reason |
|---|---|
| The reviewer's tools never write into the case package | Review tooling that modifies the reviewed material destroys the snapshot the verdict refers to; outputs go to the review record, outside the case |
| Verification commands are recorded verbatim in the review record | The review must itself pass a reproducibility check |
| No network dependency for core checks | Inventory, graph, and hash checks are local operations; a review that needs the target or a service is no longer read-only |
| Automated checks assist, humans decide | A script can prove a reference dangles or a digest mismatches; classifying a scope defect or a reasoning defect is a judgement the reviewer signs |

## Evidence & reporting

The review applies the Evidence -> Finding -> Path structure as its audit
spine, and produces a review record with the same discipline it enforces.

Review gates — all must pass for a Pass verdict:

| Gate | Test |
|---|---|
| G1 Scope | No breach-class scope defects; boundary defects resolved by the commissioner in writing |
| G2 Traceability | No dangling references; no finding without evidence; no report claim without a finding |
| G3 Custody | No unexplained custody gaps on artefacts that carry findings |
| G4 Fixity | No unexplained digest mismatches; algorithm defects corrected or formally noted as limitations |
| G5 Reproducibility | All Critical / High findings reproduced or carrying a contemporaneously documented not-applicable reason |
| G6 Reasoning | Confidence labels match evidence weight; path steps grounded; conclusion scope matches examination scope |
| G7 Independence | Reviewer independence and any sampling are declared in the review record |

Verdict mapping:

| Gate result | Verdict |
|---|---|
| All gates pass | Pass |
| Only minor defects, none affecting conclusions | Pass with corrections (defects listed; corrections verified by delta check) |
| Any major defect in G2, G5, or G6 | Return for rework |
| Any breach in G1, or unexplained failure in G3 / G4 on a load-bearing artefact | Block |

The review record (the reviewer's own deliverable) contains:

| Section | Content |
|---|---|
| Review header | Case identifier, snapshot reviewed, reviewer, commissioner, dates, independence and sampling declarations |
| Gate results | One line per gate: pass / fail with the defect IDs behind any failure |
| Three-line verdict | Fixity line, custody line, reasoning line, stated separately (see Techniques) |
| Defect register | Every defect: location, check, severity, whether it changes conclusions, required correction, re-check result |
| Verification log | The exact commands run and their summarized outputs (counts of digests checked / matched / mismatched, references checked / dangling) |
| Scope defects | Each with the proving evidence record and the conflicting scope line quoted |
| Handoff statement | The verdict, what may be delivered now, what is withheld, and the delta-review arrangement |

Reporting discipline for reviewers:

| Rule | Application |
|---|---|
| Quote, do not paraphrase, scope lines and record fields in defects | Paraphrase invites argument about wording; the defect is in the exact text |
| Counts are exact | "34 of 34 digests matched" — never "hashes looked fine" |
| Separate observation from judgement | The log states what the check produced; the verdict states what it means |
| No silent fixes | If the reviewer corrected anything directly (against the read-only rule, by explicit instruction), it is listed in the record |

## Defence notes

A well-reviewed case is a defensive asset: it teaches the defended
organization where its own evidence and process would fail under scrutiny.

| Defence-facing output of a review | Value |
|---|---|
| Recurring record defects (undated evidence, missing reproduction fields) | Points at the collection template or training gap to fix, once, for every future case |
| Custody gaps concentrated at one handoff (for example lab intake) | Identifies the exact process step needing a form, a log, or a second person |
| Scope-wording ambiguities | Feeds back into sharper rules of engagement for the next engagement |
| Tool defaults that emit weak digests | One configuration change (default to SHA-256) removes a whole defect class |

Defensive handling of the review itself:

| Practice | Note |
|---|---|
| The review record is classified like the case | It names weaknesses in evidence handling and may quote sensitive artefacts |
| Defects are fixed in the case, not debated in the report | The delivered report should never contain reviewer–analyst argument; the argument lives in the review record |
| Blocked material is withheld, not footnoted | A finding whose evidence failed integrity review does not ship with a caveat; it ships when fixed, or not at all |
| Retention follows the case | Review records are kept for exactly as long as the case they audit, and destroyed with it |

For the defending organization reading a review of an incident case:

| Lesson pattern | Typical root cause |
|---|---|
| Evidence collected after containment began | Collection order not planned; volatile data lost before anyone thought about evidence (RFC 3227 ordering is the corrective) |
| Logs cited but not preserved | Log retention shorter than the investigation; the timeline cites records that no longer exist |
| Hash recorded at report time | Fixity treated as paperwork rather than as a collection-time act |

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Reviewing only the report draft | The draft is the claim, not the proof; every structural defect lives underneath it | Review scope, evidence, graph, custody, and fixity before reading conclusions |
| Trusting the analyst's summary of the evidence | Summaries inherit the analyst's errors and optimism | Open the artefacts behind load-bearing claims yourself |
| Checking that a digest exists, not that it matches | An unverified digest is decoration | Recompute and compare in full for the declared strata |
| Accepting MD5 as fine because "the tool produced it" | Practical collisions make MD5 unfit as a sole integrity proof in current work | Require SHA-256 or stronger as primary; note legacy MD5-only artefacts as limitations |
| Treating a hash match as proof the evidence is genuine | Fixity proves continuity from recording time, not provenance or truth | Keep fixity, custody, and reasoning verdicts separate |
| Editing the case to fix defects during review | The reviewed snapshot no longer exists; the verdict refers to nothing | Defect list out, analyst corrects, delta review re-checks |
| Marking an out-of-scope activity as a "minor note" | Scope breaches are authorization failures, not style issues | Classify with the scope matrix; breach means Block and escalate |
| Accepting a retroactive scope amendment at face value | An amendment dated after the activity documents a breach, not a permission | Compare amendment and activity timestamps explicitly |
| Sampling without declaring it | A partial review read as a full one misleads everyone downstream | Declare the sample rule and size in the review header |
| Reviewing your own work (or your trainee's, undeclared) | Independence is the review's entire value | Recuse or declare; an undeclared conflict voids the review |
| Downgrading a "result differs" reproduction to a paperwork issue | The finding may simply be wrong | Major defect; withdraw or re-derive the finding |
| Accepting "not reproducible" invented at review time | One-time-state claims are legitimate only when recorded at collection | Require the contemporaneous limitation note |
| Ignoring orphan evidence | Unused evidence can hide unreported results, positive or negative | Every artefact is cited, marked unused, or explained |
| Letting a path's headline exceed its steps | Readers act on the headline | End-state claims limited to what grounded steps reach |
| Writing the review record from memory days later | The review becomes the kind of undocumented work it exists to catch | Record checks and counts as they are performed |

## Self-check

Before signing a review record, confirm every line:

- [ ] The review's own authorization gate (target package, review scope, commissioner, independence) is recorded
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] The reviewed snapshot is identified precisely enough that the verdict can be tied to it
- [ ] Every recorded activity in the package was checked against the scope record, including time, technique, account, and data dimensions
- [ ] Scope defects are classified (clerical / boundary / breach) with the proving record and the conflicting scope line quoted
- [ ] The full reference graph was built: findings, paths, timeline entries, and work items checked in both directions
- [ ] Every dangling reference and every orphan evidence record appears in the defect register
- [ ] Custody chains for load-bearing artefacts were reconstructed and every gap is listed
- [ ] Digests were recomputed, not merely sighted, for the declared strata, with exact match / mismatch counts recorded
- [ ] MD5 or SHA-1 as a sole digest was treated as a defect in current work, with the legacy exception applied only to historical packages
- [ ] Fixity, custody, and reasoning verdicts are stated as three separate lines
- [ ] All Critical / High findings were reproduction-tested, or carry a contemporaneously documented not-applicable reason
- [ ] Confidence labels in findings match the weight of their cited evidence
- [ ] Path end-states do not exceed what their grounded steps demonstrate
- [ ] Sampling, if any, is declared with its rule and size in the review header
- [ ] The reviewer made no edits to the case package; all corrections are listed for the analyst
- [ ] The verdict follows the gate mapping, and blocked material is withheld rather than caveated
- [ ] The review record, including the verbatim verification commands, is archived with the case

## Sources & references

Authoritative references this content is anchored to. Positions are stated
as published by their owners; where practice has moved on from older
guidance, the Techniques section says so explicitly.

| Source | What was taken from it |
|---|---|
| NIST SP 800-86, Guide to Integrating Forensic Techniques into Incident Response (2006) | The four-phase model (collection, examination, analysis, reporting); chain of custody as a log of every custodian, their actions, and times; secure storage; analysis on copies; integrity verification by comparing message digests of original and copy |
| ISO/IEC 27037:2012, Guidelines for identification, collection, acquisition and preservation of digital evidence | The four processes (identification, collection, acquisition, preservation); the roles Digital Evidence First Responder (DEFR) and Digital Evidence Specialist (DES); the properties auditability, repeatability, reproducibility, justifiability; custody as the chronology of movement and handling from acquisition to present status |
| ISO/IEC 27042:2015, Guidelines for the analysis and interpretation of digital evidence | Analysis and interpretation discipline behind the reasoning review |
| ISO/IEC 27043:2015, Incident investigation principles and processes | Investigation process context for case structure |
| RFC 3227, Guidelines for Evidence Collection and Archiving (2002) | Order of volatility for collection; the custody questions a record must answer (where, when, by whom discovered, handled, held, and how transfers occurred) |
| FIPS PUB 180-4, Secure Hash Standard | The SHA-2 family (including SHA-256 and SHA-512) as standardized, approved hash functions |
| FIPS PUB 202, SHA-3 Standard | The SHA-3 family as a standardized alternative |
| Stevens et al., "The first collision for full SHA-1" (SHAttered, 2017), and subsequent chosen-prefix collision research | The practical-collision basis for treating SHA-1 as unfit for new evidentiary use |
| Wang et al. and the public MD5 collision literature (2004 onward, including chosen-prefix collisions used in real attacks) | The basis for treating MD5 as unfit as a sole integrity digest |
| NIST SP 800-115, Technical Guide to Information Security Testing and Assessment (2008) | Assessment planning and authorization documentation against which engagement scope records are checked |
| SWGDE (Scientific Working Group on Digital Evidence), published best-practice documents, including Best Practices for Computer Forensic Acquisitions and Best Practices for Archiving Digital and Multimedia Evidence | Practitioner corroboration for acquisition documentation, archiving, and custody practice |
| ENFSI, Best Practice Manual for Digital Forensics (European Network of Forensic Science Institutes) | Practitioner corroboration for laboratory quality and reproducibility expectations |
| Federal Rules of Evidence, Rule 902(13)–(14) (US) | Self-authentication of electronic records and of data copied from a device or file by a process of digital identification — the legal context that makes hash records matter (cited as context, not legal advice) |
| Berkeley Protocol on Digital Open Source Investigations (UC Berkeley Human Rights Center with the UN Office of the High Commissioner for Human Rights, 2020) | Corroboration for capture-time hashing, timestamping, and preservation practice for online-collected material, complementing ISO/IEC 27037 |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
