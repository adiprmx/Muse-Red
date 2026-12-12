---
name: threat-informed-defense
description: Prioritising defenses by real adversary behaviour: mapping controls and detections to MITRE ATT&CK, finding coverage gaps, and fixing what attackers actually use first. Use when planning detection coverage or a defense roadmap.
---

# Threat-Informed Defense

Defend against what real adversaries actually do, in the order they actually do it — not against a generic
checklist. This skill is the planning and prioritisation discipline that turns knowledge of adversary
behaviour into a ranked, testable defence roadmap.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Prioritise controls, detections, and log sources by observed adversary behaviour so limited defensive effort lands first on the techniques real attackers use against organisations like yours. |
| Primary anchor | MITRE ATT&CK — the shared knowledge base of adversary tactics, techniques, and sub-techniques, used here as the mapping language for coverage and gaps. |
| Other anchors | MITRE Center for Threat-Informed Defense (CTID) projects and methodology; MITRE D3FEND defensive-technique knowledge graph; NIST SP 800-53 control catalogue as mapped to ATT&CK by CTID; ATT&CK Navigator for coverage visualisation. |
| Core tension | Breadth versus depth: ATT&CK contains far more techniques than any team can cover well, so honest prioritisation must sacrifice theoretical completeness for tested coverage of prevalent behaviour. |
| Core discipline | Every coverage claim is graded by evidence — data source present, analytic present, analytic tested — and no technique is called covered on the strength of a tool purchase or a single untested rule. |

Threat-informed defense is the term MITRE's Center for Threat-Informed Defense (CTID) uses for a systematic,
evidence-based approach to defending an organisation: use deep knowledge of how adversaries actually behave
— their tactics, techniques, and procedures — to inform decisions about which defenses to build, buy, tune,
and test. It is not a product, a feed subscription, or a heatmap. It is a decision discipline that sits
upstream of almost every other defensive activity and keeps those activities pointed at real risk.

The idea rests on a simple observation. Defenders have finite time, finite budget, and finite attention.
Adversaries, meanwhile, do not use the full universe of possible techniques with equal frequency. A
comparatively small set of behaviours recurs across intrusions: abusing valid accounts, phishing, running
commands through native interpreters, dumping credentials, moving laterally over remote services,
exfiltrating over ordinary web channels, and — in ransomware cases — encrypting data for impact. A defence
programme that treats every technique in a framework as equally urgent will spread itself thin and still
miss the behaviours most likely to be used against it next quarter. A threat-informed programme starts from
observed behaviour and works backwards to coverage.

CTID frames the work as a continuous loop rather than a one-off project. Cyber threat intelligence describes
what adversaries do. Defensive teams map that behaviour to their controls and detections and find the gaps.
Testing — adversary emulation, purple team exercises, and breach and attack simulation — checks whether the
defences work in practice. The results of testing feed back into both the intelligence picture and the
defensive backlog. When any leg of that loop is missing, the programme degrades: intelligence without
mapping becomes trivia, mapping without testing becomes self-assessment, and testing without intelligence
becomes theatre aimed at techniques nobody uses.

This skill is the planning and prioritisation layer of that loop. Two neighbouring disciplines consume its
output. Purple team operations run the collaborative exercises that test whether a chosen technique is
actually detected and answered; the exercise selection — which adversary, which techniques, in which order —
should come from the prioritised gap list built here, not from whatever an operator finds interesting that
week. Detection engineering builds and tunes the analytics that close the gaps; its backlog — which analytic
to write next, which log source to onboard first — should likewise be ranked by the coverage analysis in
this skill rather than by vendor suggestion or recency bias. Neither of those disciplines is a prerequisite
for this one. What follows is self-contained: the threat picture, the mapping method, the scoring scale, the
gap analysis, and the handoff formats are all defined here.

A second positioning point matters. Threat-informed defense is not threat hunting, and it is not incident
response, although it feeds both. Hunt hypotheses become sharper when they are drawn from techniques known
to be used against your sector and known to sit in your visibility gaps. Incident reviews become more
valuable when each observed technique from a real incident is fed back into the coverage matrix as ground
truth. But the core activity in this skill happens before any single incident or hunt: it is the standing,
periodically refreshed answer to three questions. What will adversaries most plausibly do to us? Where would
we see it, stop it, or miss it? What do we fix first?

Finally, an honesty note that runs through everything below. Coverage work is unusually vulnerable to
self-deception, because a coloured matrix looks like progress even when nothing underneath it changed. This
skill therefore treats language strictly. "Covered" is a claim that must survive questions about telemetry,
analytic fidelity, and test evidence. Where the honest answer is "we do not know," the matrix says so. A
smaller map that is true beats a larger map that is decorative, every time.

## When to use

- You are building or refreshing a detection coverage roadmap and need to decide which ATT&CK techniques to
  address first.
- Leadership asks "are we covered against ransomware?" (or against a named group or campaign) and you need
  an evidence-based answer instead of an assurance.
- A threat intelligence report, ISAC alert, or vendor advisory lands and you must translate it into concrete
  defensive work.
- You are choosing which log sources to onboard next and need a defensible priority order based on technique
  visibility.
- You are selecting techniques for a purple team exercise or a breach and attack simulation scenario set and
  want the selection driven by prevalence and gaps, not habit.
- A control framework audit (for example against NIST SP 800-53) needs to be connected to adversary
  behaviour so control gaps are ranked by real-world exploitability, not catalogue order.
- After an incident, you need to convert the observed technique chain into lasting coverage improvements
  rather than one-off fixes.
- You suspect cargo-cult coverage — detections and controls mapped to techniques your platforms cannot even
  produce — and want to audit the map for relevance.
- A budget request for tooling needs justification in terms of specific techniques that are currently
  invisible or undetected.
- ATT&CK has published a new version and you need to re-baseline your coverage map against changed
  techniques and data sources.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** This skill covers defensive planning and analysis. Apply it only to environments you own or are formally
> engaged to defend.

- The coverage mapping, gap analysis, and prioritisation in this skill are performed on your own
  organisation's (or your client's, under engagement) architecture, telemetry, controls, and detection
  content. Do not map or probe a third party's defences.
- Threat intelligence inputs must come from public sources or from sources you are licensed to use —
  published ATT&CK data, CTID project outputs, vendor and government reports you have lawful access to, and
  sharing-community material received under its sharing rules. Respect the terms attached to shared
  intelligence, including traffic-light or equivalent handling designations where the source applies them.
- Your own incident history and alert data are in scope for analysis under your organisation's normal
  data-handling rules. Handle extracted indicators and internal details accordingly.
- This skill stops at planning and prioritisation. Any follow-on work it generates — adversary emulation,
  purple team execution, breach and attack simulation, penetration testing, or live-fire validation of a
  detection — requires its own authorisation, scope, and safety controls under the discipline that performs
  it. A gap list is not permission to execute techniques in production.
- Defensive changes recommended here (hardening, logging changes, control deployment) go through normal
  change management. Do not weaken or disable an existing control on the strength of a coverage map alone.
- If you are a consultant, confirm in writing which organisations, subsidiaries, and environments the
  coverage assessment covers before collecting architecture or detection inventories.

## Workflow

```mermaid
flowchart TD
    A["1 · Frame the assessment"] --> B["2 · Collect the threat picture"] --> C["3 · Select relevant techniques"] --> D["4 · Map current controls and detections"] --> E["5 · Score coverage"] --> F["6 · Run gap analysis"] --> G["7 · Prioritise the work"] --> H["8 · Hand off to engineering and exercises"] --> I["9 · Re-measure and refresh"]
```

### Phase 0 - Frame the assessment

Define what is being mapped before mapping anything.

- Name the organisation scope: business units, subsidiaries, environments (endpoints, servers, identity,
  cloud, network, operational technology where applicable).
- Name the platform scope: which ATT&CK matrices apply — Enterprise for Windows, Linux, and macOS; cloud
  platforms; containers; ICS where relevant. Techniques outside your platform scope are excluded now, not
  discovered as "gaps" later.
- Name the decision the work feeds: a detection backlog, a logging budget, an exercise plan, a board answer.
  The decision determines the required precision.
- Set the refresh date. A coverage map without a review date is already decaying; record when this
  assessment will be redone.

### Phase 1 - Collect the threat picture

Assemble the adversary behaviour relevant to your organisation.

- Identify the groups and activity clusters tracked in the ATT&CK Groups knowledge base whose targeting
  matches your sector, geography, and technology profile.
- Collect recent CTI reporting on those actors and on the crimeware ecosystem that targets your sector
  regardless of attribution.
- Add your own history: techniques observed in your incidents, alerts, hunts, and previous exercises.
- Add sharing-community input available to you, such as sector ISAC reporting, at the level of behaviours
  and techniques.
- Record every source with its date. An undated claim about adversary behaviour cannot be weighted.

### Phase 2 - Select relevant techniques

Convert the threat picture into a candidate technique list.

- Extract techniques and sub-techniques from each source report; keep the procedure detail, not just the ID,
  because procedures determine what telemetry and analytics are needed.
- Filter for platform fit: drop techniques your in-scope platforms cannot produce, and record why they were
  dropped.
- Filter for environmental fit: drop techniques that presuppose technology you do not run (for example, a
  hypervisor you do not operate), again recording the reason.
- Note prevalence signals (how many independent sources report the technique) and sophistication signals (is
  it commodity behaviour or specialist tradecraft) for each surviving technique.
- The output is a relevance list, not yet a priority list.

### Phase 3 - Map current controls and detections

For each relevant technique, inventory what you actually have.

- Preventive controls: which ATT&CK mitigations apply, and which controls in your environment implement
  them.
- Telemetry: which ATT&CK data sources and data components would record this behaviour, and whether those
  sources are collected, retained, and searchable in practice.
- Analytics: which detection rules, hunts, or platform detections target this technique, and at what
  fidelity.
- Response: whether an alert on this technique has a defined triage and containment path.
- Verify by inspection and query, not by asking owners for assurances. A log source "being onboarded" is not
  collected.

### Phase 4 - Score coverage

Grade each technique with the working scale defined in this skill.

- Score visibility, detection, prevention, and test status separately; do not collapse them into one
  reassuring colour.
- Mark untested coverage as untested. Tested-and-passed and present-but-untested are different states and
  stay different in every artefact you produce.
- Record the evidence behind each score: rule name, log source, test date, exercise reference.

### Phase 5 - Run gap analysis

Find where relevant behaviour meets absent or weak coverage.

- Build the matrix: technique by data source by analytic by test status.
- Classify each gap as a visibility gap (no telemetry), a detection gap (telemetry without an analytic), a
  fidelity gap (analytic exists but too narrow or noisy to rely on), a prevention gap (nothing impedes the
  technique), or a response gap (detection without a workable response path).
- Rank gaps by adversary prevalence first, then by position in likely attack chains, then by cost to close.

### Phase 6 - Prioritise the work

Turn gaps into an ordered backlog a team can execute.

- Sequence cheap, high-prevalence closures first: analytics on telemetry you already collect outrank new
  platform purchases.
- Group work by enabling capability: one log source may close visibility gaps for many techniques at once.
- Attach an owner and a validation method to every priority item. An item without a test plan is a wish, not
  a priority.
- State explicitly what is being deferred and why, so deferral is a decision on record rather than an
  oversight.

### Phase 7 - Hand off to engineering and exercises

Move each priority item to the discipline that executes it.

- Detection gaps go to detection engineering as backlog items with the technique, procedure examples, and
  required data components specified.
- Visibility gaps go to logging/platform engineering as onboarding requests ranked by technique count
  unlocked.
- Prevention gaps go to hardening work referencing the relevant ATT&CK mitigations.
- Test-status gaps go to exercise planning: purple team exercises for collaborative tuning, simulation
  tooling for repeatable validation at scale.
- Track handoffs to completion; a handoff nobody accepted is still your open item.

### Phase 8 - Re-measure and refresh

Close the loop on a cadence, not on enthusiasm.

- Re-score techniques after each fix lands and after each test.
- Refresh the threat picture on your set cadence and whenever a major campaign targets your sector.
- Re-baseline the map when ATT&CK publishes a new version.
- Report coverage change over time using the metrics defined later in this skill, and retire coverage claims
  for techniques or platforms that no longer apply.

## Techniques

### 1. The definition, used precisely

MITRE's Center for Threat-Informed Defense defines threat-informed defense as a systematic, evidence-based
approach to defending an organisation that applies knowledge of adversary behaviour to improve the
organisation's defenses. Three words in that definition do real work and should not be glossed over.

- Systematic: the work follows a repeatable method — this workflow — rather than depending on whoever
  happens to read a given intel report. If the method lives in one analyst's head, it is not yet systematic.
- Evidence-based: claims about both adversaries and coverage rest on sources and tests that can be shown.
  "Attackers use this" is backed by reporting or observation; "we detect this" is backed by telemetry,
  rules, and test results.
- Adversary behaviour: the unit of analysis is what adversaries do — techniques and procedures — not what
  they are called, not the malware brand of the month, and not easily changed artefacts such as file hashes
  or IP addresses.

CTID itself is worth understanding as an institution. It is a MITRE-operated research and development centre
whose participants are organisations with mature security programmes, and it publishes its project outputs
openly. Its projects — including the Top ATT&CK Techniques work and control-to-ATT&CK mappings discussed
below — are usable by non-participants. When you cite a CTID output, cite the project and its stated
methodology, not a second-hand summary of it.

The feedback loop is the operational heart of the definition:

1. Intelligence describes adversary behaviour.
2. Defence maps behaviour to controls and detections.
3. Testing measures whether those controls and detections work.
4. Test results and incident findings correct both the map and the intelligence picture.

Run the loop in writing. Each cycle should leave artefacts: an updated relevance list, an updated coverage
matrix, a re-ranked backlog, and a short record of what changed and why.

### 2. Building the threat picture

The threat picture answers: whose behaviour should shape our defences? Build it from several source classes,
because each class has a characteristic blind spot.

#### 2.1 The ATT&CK Groups knowledge base

ATT&CK maintains a Groups page set: named intrusion sets and threat groups, each with associated techniques,
software, and references to the reporting behind them.

- Use it to find candidate actors: filter by reported targeting — sector, geography, and victim technology —
  rather than by fame.
- For each candidate group, pull its technique set as a starting relevance input, not as a finished priority
  list.
- Read the underlying references for the techniques that matter. A group page aggregates reporting of
  different ages and quality; the procedure detail lives in the sources.
- Remember what the knowledge base is not: it is not a complete census of adversaries, and absence of a
  group or technique from it is not evidence of absence in the wild.

#### 2.2 CTI reporting

Vendor, government, and independent research reports supply the procedure-level detail ATT&CK entries
summarise.

- Prefer primary incident reporting over commentary about reporting. The further a claim is from the
  observed intrusion, the less weight it carries.
- Extract behaviours, not branding. Two reports about differently named malware that both abuse valid
  accounts and dump credentials describe the same defensive problem.
- Date every extraction. Tradecraft reporting has a half-life; a technique set from several years ago is a
  hypothesis about today, not a description of it.
- Track reporting on the crimeware ecosystem — initial access brokers, ransomware affiliates, commodity
  loaders — even if your organisation fixates on named state actors. For most organisations, criminal
  behaviour is the higher-probability threat picture.

#### 2.3 Your own incident and alert history

Internal history is the highest-relevance source you own.

- Mine incident records for techniques actually observed against you, including techniques in failed
  attempts. A blocked attempt still tells you what adversaries choose to try on your estate.
- Mine alert data for technique-shaped patterns even where no incident was declared; repeated low-grade
  signals around one technique are prioritisation evidence.
- Mine hunt findings and exercise results the same way. A technique your own red activity used successfully
  is, by definition, relevant and under-covered.
- Weight internal evidence heavily in prioritisation, but do not let it monopolise the picture: your history
  shows what was tried and seen, and is silent about what was tried and missed.

#### 2.4 Sharing communities

Sector information sharing and analysis centres (ISACs) and similar communities circulate reporting that is
often closer to your peer set than global vendor research.

- Treat shared material at the level of behaviours and techniques unless you are cleared and equipped to act
  on raw indicators.
- Observe the sharing rules attached to material you receive.
- Contribute your own anonymised technique observations back where your rules allow; the picture improves
  for everyone, and your own picture improves when peers reciprocate.

#### 2.5 Turning reports into technique lists

TTP extraction is a skill in its own right. A report paragraph becomes a matrix row only after disciplined
reading.

- Read for verbs: what did the adversary do, with what tool, on what platform, producing what observable
  artefact?
- Map each distinct behaviour to the most specific ATT&CK technique or sub-technique that describes it. If
  the report's detail supports a sub-technique, record the sub-technique; coverage differs at that
  granularity.
- Preserve the procedure text alongside the ID. Two procedures under one technique can need different data
  sources and different analytics; the ID alone hides that.
- Flag ambiguous mappings instead of forcing them. A behaviour you cannot confidently map is recorded as
  unmapped with the report text retained — forcing it into a plausible-looking ID corrupts the matrix.
- Record the source, its date, and your confidence for each extracted row.

#### 2.6 The pyramid of pain

David Bianco's pyramid of pain is the classic justification for working at the technique level. It ranks
indicator types by how much pain it causes an adversary when a defender denies or detects that level:
trivial at the bottom (hash values, which an adversary changes at no cost), through IP addresses, domain
names, network and host artefacts, and tools, up to the top — the adversary's tactics, techniques, and
procedures, which are expensive to change because changing them means relearning how to operate.

Use the pyramid for two decisions:

- Why this skill maps techniques rather than indicators: detection and prevention aimed at behaviour keep
  working when hashes, domains, and infrastructure rotate.
- Why intelligence effort should be spent extracting behaviour from reports instead of only harvesting
  indicators from them.

Do not over-claim the pyramid. It is a conceptual model about adversary cost, not a measurement, and
behaviour-level defence is harder to build than indicator blocking — that difficulty is exactly why
prioritisation exists.

### 3. ATT&CK as the mapping language

ATT&CK works as a mapping language because both sides of the map — attack and defence — are indexed by the
same objects.

#### 3.1 Structure

- Tactics are the adversary's tactical goals: the "why" of a step, such as initial access, persistence,
  privilege escalation, credential access, lateral movement, exfiltration, or impact.
- Techniques are how a tactic is achieved: the general method, such as phishing or valid accounts.
- Sub-techniques refine a technique where behaviour, telemetry, or defence meaningfully differs — for
  example, PowerShell as a specific sub-technique of command and scripting interpreter.
- Procedure examples are the concrete implementations reported in the wild. They are the level at which
  detection is designed.
- Data sources and data components name the telemetry that can observe a technique: a data source is the
  class of information (such as process or authentication logging), and a data component is the specific
  element within it (such as process creation or a logon session).
- Mitigations are ATT&CK's defensive concepts for preventing or reducing a technique, each with its own
  identifier.
- Detections, in current ATT&CK presentation, are expressed through analytic concepts tied to data
  components — the logic that turns telemetry into a signal.

#### 3.2 Platform fit and matrices

ATT&CK is organised into matrices by platform domain: Enterprise (covering Windows, Linux, macOS, cloud,
containers, and related platforms), Mobile, and ICS.

- Map only against matrices matching your Phase 0 platform scope.
- A technique that exists only for a platform you do not run is not a gap; including it inflates the
  denominator and makes real coverage look worse than it is — the mirror image of the usual self-deception,
  and just as corrosive to trust in the map.
- Conversely, check platform coverage honestly: a technique mapped as covered "on Windows" says nothing
  about your Linux servers or your cloud control plane. Score per platform where platforms differ.

#### 3.3 Prevalence versus sophistication

Two techniques can both be "relevant" and deserve opposite treatment.

- Prevalence: how widely and frequently the technique is reported across actors and campaigns.
  High-prevalence techniques are the default first call on defensive effort.
- Sophistication: how much skill or custom capability the technique implies. Low-sophistication,
  high-prevalence techniques (valid accounts, phishing, native interpreters) are where most intrusions live.
  High-sophistication techniques matter most when your threat picture includes actors who use them and your
  assets justify the cost.
- Beware the analyst's bias toward the interesting. A coverage programme that masters exotic techniques
  while valid-account abuse is invisible has its priorities inverted.

### 4. Prioritisation inputs

No single input should set priorities alone. Triangulate.

#### 4.1 CTID Top ATT&CK Techniques methodology

CTID's Top ATT&CK Techniques project set out to answer "which techniques should defenders prioritise?" in a
defensible, repeatable way. Describe and use it at the methodology level:

- It combines an assessment of technique prevalence — how commonly techniques are observed — with
  consideration of defensive levers: what a defender can actually do about a technique, such as the
  availability of telemetry and mitigations.
- It published its methodology and a calculator-style approach so organisations can apply the reasoning with
  their own inputs rather than importing a universal ranking wholesale.
- The transferable lesson is the structure: prevalence weighted by actionability. A prevalent technique you
  cannot observe or impede needs a telemetry investment decision; a prevalent technique with cheap available
  analytics needs a sprint task.
- Do not quote a fixed "top ten" from memory or from secondary articles as if it were current. Rankings age,
  and the project's value is the method, not a frozen list.

#### 4.2 ATT&CK Sightings

MITRE's Sightings work explored the idea of aggregating reports of techniques actually observed in the wild
by participating organisations, so that prevalence claims rest on observed frequency rather than on report
volume alone.

- Use the concept: distinguish "much written about" from "much observed." The two diverge, because reporting
  follows novelty and disclosure decisions as much as frequency.
- Where sighting-style data is available to you — through your sharing community, your vendors, or your own
  telemetry — treat it as strong prevalence evidence.
- Where it is not available, say so, and mark prevalence estimates drawn from report volume as the weaker
  evidence they are.

#### 4.3 Internal signals

- Incident history (Phase 1) is a prioritisation input, not just a threat-picture input: a technique used
  against you before is presumed likely to be used again.
- Alert and triage history shows which existing analytics produce signal versus noise; a "covered" technique
  whose only analytic is permanently suppressed for false positives is not covered.
- Red and purple findings are ground truth about your estate in a way no external report can be. Every
  technique an exercise executed without detection jumps the queue.

#### 4.4 Combining inputs

- Give each candidate technique a short written rationale citing its inputs: which actors, which reports,
  which internal events.
- Where inputs conflict — external prevalence high, internal relevance low — resolve by platform and
  exposure fit, and record the reasoning rather than averaging the disagreement away.
- Revisit the combination at each refresh; prioritisation is a standing judgement, not a one-time sort.

### 5. Coverage mapping

#### 5.1 ATT&CK Navigator layers

ATT&CK Navigator is MITRE's tool for visualising and annotating ATT&CK matrices. Its layer format — a
structured JSON document describing scores, colours, comments, and metadata per technique — is the common
exchange format for coverage maps.

- Use Navigator layers as the visual artefact of your coverage work: one layer per scoring dimension or per
  platform, rather than one layer trying to say everything.
- Keep the layer file under version control alongside the matrix data behind it. A screenshot of a heatmap
  is not an artefact; the layer and its source data are.
- Write comments on scored techniques: why the score, what evidence, what test. An unexplained colour will
  be misread by every later audience.
- Beware heatmap theatre for leadership audiences. A Navigator view shown upward must be accompanied by the
  scoring definitions and the tested-versus-untested distinction, or it will be read as a stronger claim
  than you made.

#### 5.2 Two different coverages: detection and control

Coverage has two halves that fail independently.

- Detection coverage: can we see the technique and raise a usable signal? (Telemetry plus analytic plus
  triage.)
- Control coverage: can we prevent, impede, or contain the technique? (Mitigations implemented as controls.)
- A technique can be detectable but not preventable, preventable but invisible when it bypasses the control,
  both, or neither. Score and report the two separately.
- Response readiness is the third leg: detection without a workable containment path converts to
  observation, not defence.

#### 5.3 Mapping NIST SP 800-53 controls to ATT&CK

CTID has published mappings between NIST SP 800-53 security controls and ATT&CK techniques, expressing which
controls bear on which adversary behaviours.

- Use such a mapping when your compliance programme and your threat programme need a shared conversation: it
  lets a control gap be discussed in terms of the techniques it leaves exposed, and a technique gap in terms
  of the controls that could close it.
- Treat the mapping as an aid to analysis, not as equivalence. Implementing a mapped control does not
  automatically produce coverage of the technique; configuration and environment decide that. Verify in your
  estate.
- Keep the mapping version-aligned: note which ATT&CK version and which control revision the mapping joins,
  and re-check when either side updates.

#### 5.4 MITRE D3FEND

D3FEND is MITRE's knowledge graph of defensive techniques — the counterpart to ATT&CK on the defensive side.
Where ATT&CK catalogues what adversaries do, D3FEND catalogues what defenders do: defensive techniques
organised by defensive tactic, related to the ATT&CK techniques they counter and to the digital artefacts
they act on.

- Use D3FEND when designing the control half of coverage: given a prioritised ATT&CK technique, it offers a
  structured vocabulary of candidate countermeasures beyond ATT&CK's own mitigation list.
- Use its artefact relations to reason about telemetry: defensive techniques act on artefacts, and artefacts
  point back to the data you must collect.
- D3FEND is a knowledge base for design, not a compliance claim. Selecting a D3FEND technique in a design
  document is not coverage until it is implemented and tested.

### 6. Coverage quality, not just presence

The single most important section of this skill. Most failed coverage programmes fail here: they count
presence and call it protection.

#### 6.1 The four questions

For every technique claimed as covered, ask:

1. Data: is the required data source actually collected, from the relevant systems, retained long enough,
   and searchable?
2. Analytic: does a detection exist that targets this technique's procedures — not merely the tactic, not
   merely the tool name?
3. Fidelity: does the analytic fire on realistic procedures with a false-positive load the team can actually
   triage?
4. Test: has the analytic been exercised against an emulation or simulation of the technique, and when, and
   with what result?

A "yes" to question 2 alone — the state of most self-assessed coverage — is the weakest claim in the
building.

#### 6.2 Tested versus untested coverage

- Tested coverage: an emulation, simulation, or real incident exercised the technique and the detection and
  response performed as recorded.
- Untested coverage: telemetry and analytics exist but have never been exercised against the technique.
- Report the two as separate numbers forever. Merging them is how programmes discover, mid-incident, that
  their map was fiction.
- Prioritise testing by the same ranking as everything else: high-prevalence untested techniques are tested
  first.

#### 6.3 Three different gaps

Distinguish gap types because they have different owners and costs.

- Visibility gap: the telemetry does not exist or is not collected. No analytic can fix this. The fix is
  log-source onboarding, sensor placement, or configuration change.
- Detection gap: telemetry exists, but no analytic (or no usable analytic) targets the technique. The fix is
  detection engineering on data already in hand — usually the cheapest high-value work in the programme.
- Response gap: detection exists and fires, but triage, containment, or escalation for it is undefined or
  unstaffed. The fix is playbook and readiness work.
- A fourth, quieter gap — fidelity gap: an analytic exists but is tuned so narrowly (one hash, one filename,
  one known procedure) that realistic variation passes. Treat narrowness as a gap, not as coverage.

#### 6.4 Fidelity and procedure variation

- Adversaries vary procedures within a technique. Coverage scored against a single procedure example
  overstates itself.
- Where ATT&CK lists multiple procedure examples for a technique, note which ones your analytics address and
  which they do not.
- Prefer analytics keyed to the behaviour's stable features — the parent-child process relationship, the
  authentication pattern, the API sequence — over analytics keyed to names and strings the adversary
  controls.

### 7. Gap analysis method

#### 7.1 Build the matrix

The working artefact is a table, one row per relevant technique (or sub-technique where coverage differs),
with columns:

- Technique ID and name.
- Platform(s) in scope.
- Threat rationale: actors, reports, internal events.
- Required data sources and data components (from ATT&CK).
- Telemetry status: collected / partial / absent.
- Analytic(s): name or reference, or none.
- Prevention: mitigation(s) and implementing control, or none.
- Test status: tested (date, method, result) / untested.
- Scores (per the scale below).
- Gap classification and next action with owner.

Keep the matrix in a durable, diff-able format. The Navigator layer is a view of this matrix, not a
substitute for it.

#### 7.2 The working scoring scale

The following is this skill's working scale. It is a local convention for honest scoring — label it as such
wherever you publish scores, and do not present it as an industry standard.

Score each dimension 0–3:

Visibility (V):

- V0 — no telemetry for this technique on in-scope platforms.
- V1 — partial telemetry: some systems or some data components.
- V2 — telemetry collected from substantially all in-scope systems, retained and searchable.
- V3 — V2, plus telemetry quality verified (fields complete, timestamps sound, parsing correct) within the
  last cycle.

Detection (D):

- D0 — no analytic targets this technique.
- D1 — an analytic exists but is untested, or known to be narrow (single-procedure) or chronically noisy.
- D2 — an analytic exists and has passed a test against at least one realistic procedure within the last
  cycle.
- D3 — analytics have passed tests against multiple procedure variations, with triage feedback confirming
  usable fidelity.

Prevention (P):

- P0 — no control impedes this technique.
- P1 — a control exists that raises cost for some procedures (for example, partial hardening or incomplete
  deployment).
- P2 — controls implementing the relevant ATT&CK mitigation(s) are deployed across substantially all
  in-scope systems.
- P3 — P2, plus bypass attempts in testing were impeded or detected, within the last cycle.

Test status is recorded as its own field (tested date and method), not folded into the scores, so a high
score from an old test ages visibly.

Rules for using the scale:

- Score what you verified, not what a vendor datasheet promises.
- Score per platform where platforms differ; never average a strong platform and an absent platform into a
  medium score.
- A score may go down at refresh — telemetry broke, a rule was retired, a test failed. Downward movement is
  the scale working, not a team failing.

#### 7.3 Finding the cheapest high-value gaps first

- Sort gaps by prevalence of the technique, then look for the class of fix: detection gaps on existing
  telemetry are usually closable in days; visibility gaps need onboarding projects; prevention gaps need
  change windows.
- Look for enabling fixes: a single data source (for example, process creation logging with command lines,
  or centralised authentication logs) can move dozens of techniques from V0. Rank log sources by techniques
  unlocked, not by volume or ease of ingestion alone.
- Look for chain position: a gap on a technique that sits early in the observed chains for your sector
  (initial access, credential access) usually outranks a gap on a late, noisy technique that other layers
  would catch.

### 8. From gaps to work

#### 8.1 Detection engineering backlog

- Write each detection item with: technique and sub-technique, procedure examples to catch, required data
  components, expected fidelity concerns, and the test that will validate it.
- Sequence the backlog by the gap ranking, and protect it from being re-sorted by whichever report was
  published most recently. New intelligence enters through the threat-picture refresh, not by interrupting
  the queue — unless it describes active targeting of your organisation.

#### 8.2 Log-source onboarding priorities

- Rank candidate log sources by: number of prioritised techniques they make visible, their role in
  high-prevalence chains, and retention/searchability you can actually achieve.
- Specify data components, not just sources: "authentication logs" is not an onboarding spec; the logon
  types, result fields, and source systems are.
- Include parsing and field quality in the onboarding definition of done, matching V3 in the working scale.

#### 8.3 Control hardening from ATT&CK mitigations

ATT&CK mitigations name defensive concepts per technique. Cite only mitigations you have verified; examples
used in this skill:

- M1047 Audit — auditing systems and accounts to find the weaknesses a technique abuses, such as excessive
  privileges or dormant accounts relevant to valid-account abuse.
- M1026 Privileged Account Management — managing and restricting privileged accounts so credential theft and
  valid-account abuse yield less.
- M1038 Execution Prevention — preventing code from executing in ways that techniques such as
  scripting-interpreter abuse rely on, through application controls and related restrictions.

For each hardening item: name the mitigation, the technique(s) it addresses, the systems in scope, and the
test that will show it impedes the procedure without breaking the business process.

#### 8.4 Exercise and simulation selection

- Purple team exercise candidates: high-prevalence techniques with D1 scores — analytics exist but are
  untested — and techniques where detection and response must be rehearsed together.
- Simulation scenario candidates: techniques needing repeatable, frequent re-validation, and broad sweeps
  after telemetry or platform changes.
- Feed every exercise result back into the matrix the same week. An exercise whose results never change a
  score was entertainment.

### 9. Sector and organisation tailoring

- Crown jewels first: identify the systems, identities, and data whose compromise defines a catastrophic
  outcome for your organisation, and weight techniques that reach them. A technique on the path to the crown
  jewels outranks a more prevalent technique that is not.
- Identity tiering: in most estates, identity is the control plane. Techniques against your directory,
  identity provider, and privileged-access path deserve scrutiny out of proportion to their raw prevalence,
  because they convert one foothold into estate-wide access.
- Internet-facing surface: weight techniques aimed at what you expose — public applications, remote access
  services, and mail — by your actual exposure inventory, not by a generic perimeter diagram.
- Size realism: a small organisation's correct roadmap may be a short list executed well — identity
  hardening, phishing-resistant authentication where feasible, logging on key sources, tested detections for
  a dozen techniques. That is not a failed version of a large programme; it is the discipline applied at
  scale.
- Cargo-cult coverage, the failure this section exists to prevent: mapping and buying coverage for
  techniques your platforms cannot produce, copying a peer's heatmap, or adopting a published priority list
  without re-running the relevance filters against your own estate. If a row in your matrix cannot name the
  system in your estate where the behaviour would occur, delete the row.

### 10. Keeping it current

- ATT&CK releases updates on a roughly twice-yearly cadence: techniques are added, revised, split into
  sub-techniques, or deprecated. At each release, diff your matrix: new techniques in your platform scope
  enter Phase 2 filtering; changed data-source definitions may change your visibility scores.
- Intel refresh cadence: set it explicitly (for example, a quarterly threat-picture review, plus
  event-driven reviews when a campaign targets your sector). An unscheduled refresh happens only when
  someone has spare time, which is to say never.
- Deprecate deliberately: when a technique is deprecated in ATT&CK, when a platform leaves your estate, or
  when an analytic is retired, retire the coverage claim with it. Zombie coverage — claims for things that
  no longer exist — destroys trust in the whole map.
- Version every artefact: matrix, Navigator layer, backlog. A reader must be able to tell which ATT&CK
  version and which assessment date a score belongs to.

### 11. Metrics that resist gaming

Any coverage metric will be gamed if gaming it is easier than doing the work. Choose metrics where the
honest path is the easy path.

- Tested coverage percentage: of relevant techniques in scope, the share at D2 or better — tested — reported
  separately from the share with any analytic at all. The gap between the two numbers is itself a headline
  metric.
- Gap burn-down: count and age of open gaps by class (visibility, detection, fidelity, prevention,
  response). Age matters: a gap list that only grows is a programme failing politely.
- Intel-to-detection time: elapsed time from a technique entering your relevance list to a tested detection
  existing for it. This measures the loop, not any single team.
- Telemetry unlock count per onboarding: techniques moved from V0 by each log-source project, validating the
  onboarding ranking.
- Exercise conversion rate: share of exercise findings that changed a matrix score or closed a backlog item.
  Low conversion means exercises and the map are disconnected.
- Metrics to avoid: raw counts of rules written, raw percentage of the entire ATT&CK matrix "covered" (the
  denominator includes techniques irrelevant to you, so the number rewards scope inflation in whichever
  direction suits the presenter), and any metric a team can raise by renaming existing rules.

### 12. Worked miniature example

A ransomware affiliate chain against a mid-size organisation with Windows endpoints, a central directory,
and cloud email. The chain below is a composite of commonly reported affiliate behaviour. Each step is
mapped, scored with this skill's working scale, and given a verdict. Scores shown are the example's starting
state.

Step 1 — Initial access.

- Behaviour: phishing mail delivers a lure; a user enables content and a loader runs. In parallel, the
  affiliate tries credentials bought from an access broker against the organisation's remote access service.
- Techniques: T1566 Phishing; T1078 Valid Accounts.
- Telemetry: mail gateway and mailbox audit logs; authentication logs from the remote access service and
  identity provider.
- Starting scores: T1566 — V2, D2, P1. T1078 — V1, D1, P1.
- Verdict: phishing detection is tested and adequate for now. Valid accounts is the real exposure:
  authentication logs are collected centrally for some services only (V1), the one analytic
  (impossible-travel style alerting) is untested (D1), and dormant and over-privileged accounts were never
  audited — mitigation M1047 Audit not yet applied, and M1026 Privileged Account Management only partially
  implemented (P1).

Step 2 — Execution and discovery.

- Behaviour: the loader invokes PowerShell to fetch the next stage, then the operator enumerates files,
  shares, and directory objects to find valuable targets.
- Techniques: T1059.001 PowerShell (a sub-technique of command and scripting interpreter); discovery
  techniques as a class.
- Telemetry: process creation logging with command lines is enabled on servers but not on most workstations;
  directory query logging is minimal.
- Starting scores: T1059.001 — V1, D1, P0.
- Verdict: a textbook split gap. On servers there is a detection gap (telemetry exists, analytic is a single
  narrow rule — D1). On workstations there is a visibility gap (no process telemetry — V1 driven by partial
  coverage). No execution-prevention control (M1038) is deployed, so P0.

Step 3 — Credential access and lateral movement.

- Behaviour: the operator dumps credentials from the compromised host, then uses remote services to move to
  a file server and a backup server using a harvested privileged account.
- Techniques: T1003 OS Credential Dumping; T1021 Remote Services; T1078 Valid Accounts again — now with a
  privileged account.
- Telemetry: endpoint sensor covers credential-access behaviour on most endpoints; network and host
  authentication logs exist but are not centralised for the servers involved.
- Starting scores: T1003 — V2, D2, P1. T1021 — V1, D0, P1.
- Verdict: credential dumping is the best-covered step in the chain (tested analytic, D2) — keep it
  maintained, spend nothing new here. Lateral movement over remote services has no analytic at all (D0)
  despite partial telemetry: the cheapest high-value detection item in the whole example.

Step 4 — Exfiltration and impact.

- Behaviour: archives of interest are staged and exfiltrated over a common web service, then encryption is
  deployed for impact.
- Techniques: T1567 Exfiltration Over Web Service; T1486 Data Encrypted for Impact.
- Telemetry: proxy logs capture destination and volume for most egress; endpoint sensor can observe mass
  file modification.
- Starting scores: T1567 — V2, D1, P0. T1486 — V2, D2, P1.
- Verdict: exfiltration has telemetry but only an untested, volume-threshold analytic (D1) that nobody
  trusts. Impact detection is tested (D2), but by the time T1486 fires the incident is already a disaster —
  its P1 rests on backup isolation, which is the control that actually decides outcomes here. Lesson
  recorded: late-chain detection quality must not substitute for early-chain gaps.

Resulting priority order for the example:

1. Centralise authentication logging for all remote access and server authentication (closes the V1 on T1078
   and T1021 — an enabling visibility fix for two chain steps).
2. Write and test a lateral-movement analytic on that telemetry (T1021, D0 to D2) — cheapest closure,
   telemetry largely exists once item 1 lands.
3. Run the account audit and privileged-account work (M1047, M1026) to move T1078 prevention from P1 toward
   P2.
4. Extend process creation logging to workstations, then broaden the PowerShell analytic beyond its single
   procedure (T1059.001).
5. Tune and test the exfiltration analytic against a simulated staging-and-upload procedure (T1567, D1 to
   D2).
6. Defer: new tooling for credential dumping (already D2) and any work on techniques outside the observed
   chain and platform scope.

Note what the example demonstrates: the priority order came from prevalence in a realistic chain, chain
position, gap class, and cost to close — not from the order techniques appear in the matrix, and not from
which gap looked worst in isolation. T1003 had a middling prevention score and still correctly received no
new spend, because its detection was tested and the chain offered cheaper, earlier wins elsewhere.

## Tooling

> [!TIP]
> Tooling is described capability-first. Any tool named is an example of the capability, interchangeable with
> an equivalent; no tool on this list creates coverage by being purchased.

### Capability: technique knowledge base access

- What it must do: let analysts browse tactics, techniques, sub-techniques, procedure examples, data
  sources, mitigations, and group associations, in a versioned dataset they can cite.
- Example tools: the ATT&CK website and the official ATT&CK data in its structured repository form
  (STIX/TAXII distribution and the downloadable datasets), which let you work against a pinned ATT&CK
  version instead of a moving web page.

### Capability: coverage visualisation and layer management

- What it must do: render technique-by-score heatmaps, hold comments and scoring metadata per technique, and
  export a portable layer file that can be versioned and diffed.
- Example tools: ATT&CK Navigator (browser-based, open source), driven by its JSON layer format.

### Capability: matrix and backlog management

- What it must do: hold the coverage matrix as structured data — one row per technique with the columns
  defined in this skill — support sorting and filtering by score, gap class, and platform, and export
  cleanly for reporting.
- Example tools: a spreadsheet is acceptable at small scale; a ticket system or GRC platform with custom
  fields is the usual step up. The format matters less than the discipline of keeping evidence links on
  every row.

### Capability: detection content management

- What it must do: store analytics as versioned, testable code, with each rule traceable to the technique(s)
  it claims to cover.
- Example tools: your SIEM's content repository, or detection-as-code practice using public rule formats
  and repositories such as the Sigma project (generic signatures) and vendor or community rule sets mapped
  to ATT&CK — always re-scored against your own telemetry before being counted as coverage.

### Capability: telemetry verification

- What it must do: let you prove a data source is collected, complete, and searchable — counts by source
  system, field completeness checks, and sample queries per data component.
- Example tools: your SIEM/log platform's own search and inventory functions, plus endpoint sensor consoles
  for coverage counts. A screenshot of a dashboard is not verification; a query result with a timestamp is.

### Capability: validation and exercise support

- What it must do: execute or simulate selected techniques safely and record per-technique results that feed
  the matrix.
- Example tools: the exercise and simulation tooling owned by the neighbouring disciplines that run testing
  — for example, adversary emulation plan tooling in the style of MITRE CALDERA, and breach and attack
  simulation platforms. This skill consumes their results; it does not operate them.

### Capability: intelligence intake

- What it must do: collect reports, extract technique references, and retain source and date metadata for
  every claim entering the threat picture.
- Example tools: structured threat-intelligence platforms where available; at smaller scale, a disciplined
  shared repository of reports with an extraction log satisfies the capability. MITRE's TTP extraction
  research and tooling experiments (such as the TTPDrill line of work) illustrate the automated end of this
  capability; manual extraction with recorded confidence remains valid.

Tooling anti-patterns:

- Buying a "coverage dashboard" that auto-scores your environment without showing its evidence per
  technique.
- Counting a vendor's ATT&CK mapping for a product as your coverage: the vendor maps what the product can do
  in principle; your matrix must record what it does in your estate, tested.
- Maintaining the map in a slide deck. Slides are where coverage data goes to become unverifiable.

## Evidence & reporting

All reporting from this discipline uses the same three-part structure, explicitly, for every item:

**Evidence -> Finding -> Path**

### Evidence

The verifiable artefacts behind a claim. For a coverage item, evidence is some combination of:

- The threat source: report or knowledge-base entry, with date, supporting the technique's relevance.
- The telemetry proof: query or inventory output showing the data source collected, from which systems, as
  of when.
- The analytic reference: rule name and version, or an explicit "none."
- The control reference: the implemented control standing behind a mitigation claim.
- The test record: date, method (emulation, simulation, incident), and result for tested coverage.

Evidence is quoted or linked, never paraphrased from memory. If a piece of evidence cannot be produced, the
item is reported as unverified, in those words.

### Finding

The judgement the evidence supports, stated in the vocabulary of this skill:

- The technique, its relevance rationale, and its scores (V, D, P) with test status.
- The gap classification where a gap exists: visibility, detection, fidelity, prevention, or response.
- The confidence in the finding and what would change it.

A finding never upgrades its evidence. Untested analytics produce findings phrased as "analytic present,
effectiveness unknown" — never as "covered."

### Path

The forward route the finding implies:

- The next action, its owner, and the backlog or project it lives in.
- The validation that will close it: the test to be run and the score change expected.
- The deferral record where the decision is to wait: reason, risk accepted, and review date.

### Reporting formats

- The coverage summary: relevant techniques in scope, counts by score band, tested versus untested split,
  top gaps by class. Always state the ATT&CK version and assessment date on it.
- The leadership answer: for a question such as "are we covered against ransomware?", answer in the Evidence
  -> Finding -> Path shape at chain level — the observed chain, where the chain is seen and impeded, where
  it is not, and what is being done in what order. Refuse, politely and in writing, to compress this into a
  single percentage or a green/amber/red with no chain behind it.
- The change report: at each refresh, what scores moved, in which direction, and on what evidence. Downward
  moves are reported with the same prominence as upward ones.

## Defence notes

Notes for the defenders who consume this work — including the future you who inherits the matrix.

- The matrix is a defensive asset and a sensitive one. A coverage map is, read backwards, a list of what an
  adversary can do to you unobserved. Store it, share it, and classify it accordingly.
- Keep procedure detail in the matrix. When an incident occurs, the rows for the involved techniques — with
  their procedure examples, data components, and known gaps — are the fastest orientation a responder can
  get.
- Do not let the map become a compliance artefact. The moment scores are reported upward as performance
  targets, they will be managed instead of measured. Keep the scoring conversation technical and the
  leadership conversation at chain level.
- Pair every visibility investment with the analytic that will use it, scheduled in the same plan. Telemetry
  collected "for coverage" with no analytic and no hunt using it is cost without defence, and it will be the
  first thing cut — correctly.
- Defend the deferral list. Saying "we are knowingly not covering this yet, for these reasons, reviewed on
  this date" is a defensive act: it stops the deferred item being rediscovered as a scandal after an
  incident, and it stops quiet scope creep.
- Watch for single points of telemetry failure. If many high scores rest on one sensor or one log pipeline,
  that dependency belongs in the matrix as a risk note; its outage silently converts tested coverage into no
  coverage.
- Small estates: keep the whole programme on a few pages if that is what honesty supports. A two-page matrix
  that is current and tested defends better than a forty-tab workbook nobody refreshes.

## Common mistakes

- Heatmap-first reporting: presenting a coloured Navigator view before the scoring definitions, evidence,
  and test status exist. The colours become the claim, and the claim is unfounded.
- Counting presence as coverage: scoring a technique covered because a product was bought, a rule exists
  untested, or a vendor datasheet maps the product to the technique.
- Full-matrix denominators: measuring yourself against every ATT&CK technique including platforms you do not
  run, producing a permanently alarming (or, after scope games, permanently soothing) number that means
  nothing.
- Indicator-led intelligence: building the threat picture from hashes and IP addresses instead of behaviours
  — the bottom of the pyramid of pain — so the picture expires within days.
- Copying a published priority list wholesale: importing another organisation's or a project's ranking
  without re-running relevance filtering against your sector, platforms, and exposure.
- Interesting-technique bias: prioritising sophisticated or novel techniques over prevalent commodity
  behaviour such as valid accounts and phishing.
- Averaging away platform differences: one score for "the estate" where Windows is instrumented and
  everything else is dark.
- Exercises disconnected from the map: running purple team or simulation work on techniques chosen by habit,
  then never updating scores from the results.
- Zombie coverage: leaving scores in place after the analytic was retired, the platform was decommissioned,
  or ATT&CK deprecated the technique.
- Treating the mapping exercise as the outcome: delivering the matrix as the final product instead of the
  ranked, owned, testable backlog the matrix exists to produce.
- Ignoring the response leg: polished detection scores with no triage or containment path behind the alerts.
- Refreshing on enthusiasm: no cadence, no ATT&CK version re-baseline, so the map quietly describes an
  estate and a threat landscape that no longer exist.

## Worked walkthrough

Authorized example: a small organisation wants its detection
coverage scored against the techniques its sector actually faces,
using only its own telemetry inventory and public ATT&CK data. No
adversary emulation is run in this walkthrough; the deliverable is
a prioritised gap list whose every score can be traced to an
evidence statement.

> [!TIP]
> Score what you can prove. A technique is "covered" when a named
> detection, fed by a named log source, was tested against a named
> procedure — not when a vendor matrix paints the cell green.

| Step | Action | Output |
|---|---|---|
| 1 | Frame: sector, assets, and the decision the scores will drive | Assessment charter |
| 2 | Threat picture: ATT&CK Groups relevant to the sector, plus internal incident history | Candidate technique list with sources |
| 3 | Prioritise: prevalence, choke-point value, and actionability per technique | Weighted shortlist, weights recorded |
| 4 | Map controls: for each technique, the detection, its log source, and its last test date | Coverage table with evidence links |
| 5 | Score with the scale in Techniques §7.2; untested coverage scores below tested | Scored matrix |
| 6 | Gap analysis: cheapest high-value gaps first | Prioritised backlog |
| 7 | Hand off: each gap becomes an engineering ticket with a retest criterion | Ticket list |
| 8 | Re-measure after fixes; keep the old layer for comparison | Navigator layers, before and after |

The scoring step is mechanical once the evidence table exists, so
it should be scripted and repeatable. The script below reads a
small coverage table (technique, weight, detection state) and
emits both a ranked gap list and an ATT&CK Navigator layer JSON
fragment that can be loaded into Navigator for visualisation:

```python
#!/usr/bin/env python3
"""Score ATT&CK coverage from an evidence table; emit Navigator layer."""
import csv
import json
import sys

# state -> score: tested coverage outranks claimed coverage.
SCORES = {"tested": 3, "present-untested": 2, "partial": 1, "absent": 0}
COLOURS = {3: "#31a354", 2: "#a1d99b", 1: "#fee08b", 0: "#d7301f"}

rows = list(csv.DictReader(open(sys.argv[1], newline="",
                                 encoding="utf-8")))
techniques, gaps = [], []
for row in rows:
    score = SCORES[row["state"]]
    weight = float(row["weight"])
    techniques.append({
        "techniqueID": row["technique"],
        "score": score,
        "color": COLOURS[score],
        "comment": f"{row['state']}; evidence: {row['evidence']}",
        "enabled": True,
    })
    if score < 3:
        gaps.append((weight * (3 - score), row["technique"],
                     row["state"], row["evidence"]))

layer = {
    "name": "threat-informed coverage (lab example)",
    "versions": {"attack": "16", "navigator": "5.1.0", "layer": "4.5"},
    "domain": "enterprise-attack",
    "techniques": techniques,
}
with open("coverage-layer.json", "w", encoding="utf-8") as fh:
    json.dump(layer, fh, indent=2)

print("prioritised gaps (weight x distance from tested):")
for value, technique, state, evidence in sorted(gaps, reverse=True):
    print(f"  {technique}: {state}, priority {value:.1f} ({evidence})")
print("wrote coverage-layer.json")
```

With this evidence table as input:

```csv
technique,weight,state,evidence
T1566.001,5,tested,mail gateway rule tested 2026-11
T1078,5,partial,IdP logs present; no impossible-travel alert
T1059.001,4,present-untested,PowerShell logging on; rule never fired in test
T1486,5,absent,no ransomware behaviour detection
T1003.001,3,tested,EDR credential-access rule tested 2026-10
```

```bash
python3 score_coverage.py coverage.csv
```

Reading the result: the ranking puts the absent ransomware
detection and the partial valid-accounts coverage ahead of the
untested PowerShell rule, because weight and distance-from-tested
multiply. Each gap ticket then names the log source to onboard or
the rule to test, and the retest criterion is a procedure-level
emulation or tabletop replay that must produce an alert. When the
fixes land, the same script re-scores the updated table and the
two Navigator layers are compared cell by cell — improvement is
shown as evidence changing state, not as colours changing mood.

## Self-check

- [ ] Scope is defined: organisations, environments, and ATT&CK platform matrices in scope are written down,
      with a refresh date set.
- [ ] Authorisation is confirmed: the environments mapped are owned or covered by a defence engagement, and
      intelligence sources are public or licensed.
- [ ] The threat picture cites dated sources: ATT&CK Groups, CTI reporting, internal history, and sharing
      input are each represented or their absence is noted.
- [ ] Technique extraction preserved procedure detail and source confidence, and ambiguous mappings are
      flagged, not forced.
- [ ] Relevance filtering removed techniques the in-scope platforms cannot produce, with reasons recorded.
- [ ] Every scored technique has evidence for its telemetry, analytic, and control claims — or is marked
      unverified.
- [ ] Visibility, detection, and prevention are scored separately on the working scale, per platform where
      platforms differ.
- [ ] Tested and untested coverage are reported as separate numbers everywhere they appear.
- [ ] Every gap is classified (visibility, detection, fidelity, prevention, response) and has an owner and a
      next action.
- [ ] The backlog is ranked by prevalence, chain position, and cost to close — and the deferral list is
      explicit.
- [ ] Handoffs to detection engineering, logging, hardening, and exercise planning are recorded and tracked.
- [ ] Metrics reported are the gaming-resistant set: tested coverage, gap burn-down and age,
      intel-to-detection time.
- [ ] The matrix and any Navigator layer are versioned, dated, and aligned to a named ATT&CK version.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- MITRE — MITRE ATT&CK (attack.mitre.org): the knowledge base of adversary tactics, techniques, and
  sub-techniques, including Groups, procedure examples, data sources and data components, and mitigations.
- MITRE Center for Threat-Informed Defense (ctid.mitre.org): the definition of threat-informed defense and
  the centre's published project outputs.
- MITRE CTID — Top ATT&CK Techniques project: methodology and calculator approach for prioritising
  techniques by prevalence and defensive actionability.
- MITRE CTID — NIST SP 800-53 to ATT&CK mappings: published mapping of security controls to adversary
  techniques.
- MITRE — ATT&CK Navigator (github.com/mitre-attack/attack-navigator): the layer-based visualisation and
  annotation tool and its JSON layer specification.
- MITRE — D3FEND (d3fend.mitre.org): the knowledge graph of defensive techniques and their relations to
  ATT&CK techniques and digital artefacts.
- MITRE — ATT&CK Sightings: reporting and exploration of aggregating techniques observed in the wild by
  defenders.
- National Institute of Standards and Technology — NIST SP 800-53, Security and Privacy Controls for
  Information Systems and Organizations: the control catalogue referenced by the CTID mapping.
- David J. Bianco — "The Pyramid of Pain" (2013, via the author's published writing and SANS-associated
  presentations): the model ranking indicator and behaviour types by adversary cost.
- MITRE — CALDERA (caldera.mitre.org): the adversary emulation platform cited as an example of validation
  tooling whose results feed coverage scoring.
- Sigma project (sigmahq.io / github.com/SigmaHQ/sigma): generic detection rule format and public rule
  repository cited as an example of detection content requiring local re-scoring.
Primary sources with URLs (verified for this revision):

| Source | URL | What it anchors |
|---|---|---|
| MITRE ATT&CK, Enterprise Techniques | https://attack.mitre.org/techniques/enterprise/ | Technique and sub-technique knowledge base |
| MITRE Center for Threat-Informed Defense | https://ctid.mitre.org/ | Threat-informed defense definition and project outputs |
| MITRE CTID, Mappings Explorer | https://ctid.mitre.org/mappings/ | Control-to-technique mappings, including NIST SP 800-53 |
| MITRE D3FEND | https://d3fend.mitre.org/ | Defensive technique knowledge graph |
| MITRE ATT&CK Navigator | https://github.com/mitre-attack/attack-navigator | Layer format and coverage visualisation |
| MITRE CALDERA | https://caldera.mitre.org/ | Adversary emulation for coverage validation |
| NIST SP 800-53 Rev. 5 | https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final | Control catalogue referenced by the mappings |
| Sigma project | https://github.com/SigmaHQ/sigma | Detection rule format requiring local re-scoring |
| David J. Bianco, "The Pyramid of Pain" | https://detect-respond.blogspot.com/2013/03/the-pyramid-of-pain.html | Indicator-versus-behaviour cost model |

Coverage claims in a report should cite the ATT&CK version and
Navigator layer used, so scores remain comparable when the
knowledge base moves.


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

threat-informed-defense - ATT&CK Navigator layer from your detections.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/threat_informed.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py threat-informed --help
```

Sinopsis: `usage: threat_informed [-h] [--input INPUT] [--name NAME] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py threat-informed --input 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py threat-informed --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--input INPUT` | JSON {TID: score 1-5} |
| `--name NAME` | — |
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
