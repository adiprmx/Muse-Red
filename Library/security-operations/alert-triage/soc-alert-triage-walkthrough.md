# Walking Through SOC Alert Triage: From a Noisy Queue to a Defensible Decision

*You are here: Library ▸ Security Operations ▸ Alert Triage — up to the [Alert Triage index](README.md) · [Security Operations branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"]
    B["Security Operations"]
    C["Alert Triage"]
    D["SOC alert triage walkthrough"]
    A --> B
    B --> C
    C --> D
```

A security operations centre — a SOC, pronounced "sock" — is the team that watches an organisation's systems
around the clock and answers one recurring question: something just triggered a warning, so what do we do
about it? This chapter walks you through that work end to end, at thinking pace. You will learn what an alert
actually is, the order in which a good analyst asks questions about it, and how two very different alerts —
one real attack, one innocent false alarm — each reach an honest, documented ending. The tools matter less
than you might expect.

> The reasoning order is the job.

**Before you start:** Read the trunk foundations first
— [networks, systems and identity](../../02-foundations-networks-systems-and-identity.md) and [how security
work is framed](../../03-foundations-how-security-work-is-framed.md), with [how the web
works](../../01-foundations-how-the-web-works.md) as background. Two foundation ideas carry this chapter:
first, computers constantly record what they do in logs — plain records of events such as sign- ins, program
launches, and network connections; second, security work runs on written authority, so an analyst, like a
recon operator, works inside a <mark>mandate</mark> that says which queues they may work and which actions need someone
else's approval. If logs and <mark>mandate</mark>s feel unfamiliar, re-read the foundations before continuing.

**The full reference:** This chapter is the guided walk. The complete reference — every checklist, table, and
self-check in full — is [the SOC alert triage skill](../../../Arsenal/security-operations/soc-alert-triage/SKILL.md).
> [!NOTE]
> **At a glance:** Triage is the first structured judgement on an alert, and an <mark>alert</mark> is a claim, not a verdict.
> The analyst checks <mark>fidelity</mark>, assembles context, scores severity from factors, and tests the benign and malicious stories against all of the evidence.
> The product is a <mark>disposition</mark>, a documented evidence trail, and one of three endings: a closure, a tuning action, or an escalation.

## First principles: telemetry, detection, alert

> **The big idea:** An alert is a claim, not a verdict.

Before triage makes sense, you need to see where an alert comes from. The chain has three links, and confusing
them is the root of most beginner mistakes. **<mark>Telemetry</mark>** is the raw recording. Every server, laptop, sign-in
system, firewall, and cloud service quietly writes down what happens to it: this account signed in, from this
address, at this time; this program started, launched by that program; this host connected to that
destination. Telemetry is not smart. It does not know good from bad. It is simply the organisation's memory of
its own activity — millions of small, factual records called **events**. An event is one observable
occurrence: a single sign-in, a single file write, a single connection.

**Detection** is a rule watching the telemetry. Somewhere, a person or a vendor wrote a pattern that says: "if
you see this behaviour, it deserves a human's attention." A detection might watch for many failed sign-ins
followed by a success, or for a program behaving the way credential-stealing tools behave, or for a cloud
administrator creating a new access key at an unusual hour. Detections are written in the hope that the
behaviour they describe is rare, important, and usually malicious. Hope is the right word — a detection is a
claim about the world, written in advance, by someone who could not see your exact environment. An <mark>alert</mark>
is what happens when reality matches a detection. One notification lands in a queue, saying: the pattern
fired, here are the events that matched, here are the user and host involved. That is all an alert is. It is
not a verdict that an attack happened. It is not proof that the rule was even right. The source skill states
the stance in one line worth memorising: the alert is a claim, not a verdict. The rule author, the vendor's
<mark>severity</mark> label, and the alert's alarming title are inputs to check — not conclusions to confirm.

**Triage** is the first structured judgement on that claim. The word comes from medicine, where it means
sorting patients by urgency so the most serious cases get attention first. A SOC analyst doing triage answers,
in order: did the detection fire correctly? Did the activity it describes actually happen? Did it succeed? And
does it matter in this environment? Notice that those are four separate questions. An alert can pass the first
two and fail the third — the activity happened exactly as described, but it was an authorised administrator
doing authorised work. An alert can fail the very first — the rule matched the wrong thing entirely — and then
the other three never arise. Keeping the questions separate, and answering them in order, is the whole craft
in miniature. What triage is not matters just as much. Triage is not a full investigation, not an eradication,
and not a verdict on who attacked you. Triage scopes and routes. Its product is a <mark>disposition</mark> — a recorded
verdict on the case — plus a <mark>severity</mark> judgement, a documented evidence trail, and then one of three endings: a
closure, a tuning action, or a clean <mark>escalation</mark> to someone whose job the next stage is. The analyst's scarcest
resource is attention, and good triage protects it: every false lead worked at length is time taken from a
real one. But the opposite failure costs more. The skill names the core tension plainly — the queue rewards
fast closure, but a fast wrong closure of a true positive costs far more than a slow correct one.
## The words of the trade, defined once

> **The big idea:** Learn the four dispositions as definitions, not vibes — the distinctions carry real consequences.

The skill defines its terms once and uses them consistently, and this chapter does the same. An **alert** is
the single notification. The events behind it are its evidence. A **case** is the tracked unit of work that
holds the alert, its evidence, its timeline, and its <mark>disposition</mark> — think of it as the case file that
everything about this alert must live inside. An **incident** is bigger: a confirmed event, or set of events,
that crosses the organisation's threshold for formal incident handling — declared incidents, in the framing of
NIST SP 800-61, the incident-handling guide the skill uses as its primary anchor. **<mark>Fidelity</mark>** is the signal
quality of a detection in your environment: how reliably its alerts correspond to the behaviour it claims to
detect. **<mark>Enrichment</mark>** is context added to an alert — who owns this host, how privileged is this account, has
this been seen before — before or during triage. **<mark>Prevalence</mark>** is how often the same activity has been seen
across the estate, and how it was judged before. **<mark>Escalation</mark>** is a documented transfer of a case to a higher
tier or a specialist team, with context attached — not a shout across the room. And **<mark>dwell time</mark>** is the
interval between an adversary's first access and its detection; triage rarely knows it, but a good analyst
asks about it, because an alert about activity that began months ago is a different emergency from one about
activity that began minutes ago. Dispositions — the verdicts — come in exactly four kinds, and the
distinctions between them carry real consequences, so learn them as definitions, not vibes:

| Disposition | Did the behaviour happen? | Was it malicious or unauthorised? | What it says about the detection |
|---|---|---|---|
| True positive | Yes, as the rule describes | Yes, or credibly suspected on the evidence | The detection worked and has value |
| Benign true positive | Yes, exactly as the rule describes | No — authorised, expected, or test activity | The logic is correct; the alerting policy or context is incomplete |
| False positive | No — the rule matched something outside its intent, or the data was wrong | No | The detection logic, parsing, or enrichment has a defect |
| Undetermined | Cannot be established from the available evidence | Cannot be established | The evidence, access, or telemetry is insufficient |

Why does <mark>benign true positive</mark> deserve its own bucket, instead of being lumped in with false positive? Because
the two have different owners, different fixes, and different risks. A false positive goes to the detection
engineer as a defect: the rule matched the wrong thing, and the fix is to correct logic or data. A benign true
positive goes to a policy decision: the behaviour is real and authorised, so should it alert at all, and at
what priority? Its fix is context, a scoped exception, or a lower priority — and editing the rule's logic to
hide authorised behaviour can blind a working detection. There is a sharper risk, too: suppress a benign
pattern too broadly and you build a hiding place, because an adversary who mimics the authorised tool,
account, or time window inherits the exception. Finally, the metrics differ. Counting benign true positives as
false positives overstates how broken your detections are and understates how much of your alert load is a
policy choice the organisation can revisit. Three classic coding errors follow from blurring these lines: an
approved vulnerability scan that fires a rule correctly is a benign true positive, not a false positive; a
rule that matched a harmless string inside an unrelated address is a false positive, not benign, because the
target behaviour never happened; and a brute-force attack where every attempt failed is a true positive — a
failed attack — because success is a <mark>severity</mark> factor, not the test of whether the behaviour occurred.

```diff
- an approved vulnerability scan that fires a rule correctly is a false positive
+ an approved vulnerability scan that fires a rule correctly is a benign true positive, not a false positive
```

## Before the shift: the analyst's mandate

> **The big idea:** Work outside the mandate is not initiative — it is unrecorded risk.

Just as recon begins with a scope document, triage begins with a mandate: the written statement of which
queues the analyst may work, which actions they may take alone, and which always need a named approver.

> [!CAUTION]
> **The gate:** Work outside the mandate is not initiative; the skill calls it unrecorded risk.

Before a shift, an analyst should
know: which queues, tenants, and severities are theirs; how an alert is claimed, since claiming makes you its
owner until handover; which dispositions and severities they may close without review — a first-tier analyst
closing a high-severity true positive alone is a control failure; which tiers, teams, and on-call paths they
may escalate to directly, because escalation that needs permission first will be delayed exactly when it
matters most; whether they may request containment — host isolation, account disablement, session revocation —
and from whom, since triage often identifies the need while the authority to execute sits elsewhere; who they
may contact directly, because unapproved contact can tip off an adversary or breach a client contract; which
consoles and log sources they are actually provisioned for, because an access gap discovered mid-case becomes
an investigation gap; and how shift handover works, because cases that cross shifts are where context is most
often lost.

A typical mandate lets an analyst claim, enrich, and investigate cases in their queues alone; close false
positives and benign true positives with evidence recorded, within severity limits; and link duplicate cases.
It reserves other actions: executing an isolation or disabling a privileged account needs approval;
suppressing a detection or adding an allowlist entry is never the triage analyst's call — they file a tuning
ticket and the detection owner decides; declaring an incident belongs to a named authority, with triage
supplying the evidence pack; and notifying customers or regulators belongs to counsel and management, always.
Privacy limits ride alongside. Inspect only the user, host, and time window the alert is about — do not browse
a user's wider activity out of curiosity. Reading message or document content needs a stronger justification
than reading metadata about it. Alerts about administrators, executives, or legal staff follow the same
evidence standard, handled more discreetly, not more loosely. An analyst working for a managed security
service provider across several client tenants never carries information from one tenant's case into
another's. And there are stop conditions: if the evidence suggests insider misuse by the very person you would
normally contact, stop contacting, preserve the case, and escalate through the alternate path in local policy;
if the alert involves your own account or close contacts, declare the conflict and hand the case over; if the
case may involve child-safety or imminent-harm material, do not view or copy content — follow the immediate
escalation route for that category. These are not edge-case decorations. They are the boundaries that keep
urgent work lawful.
## The workflow at a glance

> **The big idea:** Eight phases — six run per alert, and two close the loop per case and per rule.

The skill's workflow has eight phases. Phases one to six run per alert; phases seven and eight close the loop
per case and per rule. Here is the map, before we walk it slowly:

1. **Intake and claim** — own the alert, read it fully, link its relatives.
2. **Fidelity check** — did the rule fire on what it was designed to fire on?
3. **Context assembly** — asset, identity, baseline, prevalence, corroboration, change.
4. **Severity judgement** — scored from factors, recorded with reasons.
5. **Disposition** — one of the four verdicts, tested both ways.
6. **Escalation or closure** — a named owner accepts it, or it closes complete.
7. **Documentation** — a record a stranger could replay.
8. **Feedback into tuning** — the case improves the system that produced it.

Now the slow walk, phase by phase — and then two full alerts, worked end to end, so you can watch the phases
breathe.
```mermaid
flowchart TD
    A["1 · Intake and claim"]
    B["2 · Fidelity check"]
    C["3 · Context assembly"]
    D["4 · Severity judgement"]
    E["5 · Disposition"]
    F{"6 · Escalate or close"}
    G["7 · Documentation"]
    H["8 · Feedback into tuning"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

## Phase 1: intake and claim — look at the queue before the alert

> **The big idea:** A single alert is a sentence, and the queue is the paragraph.

> [!TIP]
> The first move surprises beginners: do not open an alert yet. Scan the whole queue first. Look for bursts —
> many alerts at once — for repeats of one rule, and for alerts sharing a user, a host, or a source address.
> Why? Because a single alert is a sentence, and the queue is the paragraph. Twelve alerts about one host are
> probably one event wearing twelve costumes, and the analyst who opens them one at a time will do the same work
> twelve times and understand it less each time. Bursts also change priorities: a rule suddenly firing hundreds
> of times usually means the rule, a data feed, or a deployment broke — a different problem from an attack, and
> one you want to spot before you have "triaged" forty identical cases. Then work the queue in the order local
> policy sets, normally by severity and age together — never by which alert looks easiest. Cherry-picking easy
> closures while hard cases age is a measurable failure pattern, not a personal style. Claim the alert you take
> in the case system, so ownership is visible; an unclaimed alert is an unworked alert, and a double-claimed
> alert gets contradictory work. Read the full alert payload: the rule's name and description, the triggering
> events, the entities involved, the timestamps, and any vendor severity or score. Note three times separately —
> when the event happened, when the alert fired, and the gap between them — because a stale alert changes what
> evidence may still exist: logs rotate, sessions expire, memories fade. Finally, check immediately whether the
> same entities already have an open case, and link rather than duplicate where they do. The phase's exit test
> is simple: the case is owned, the alert is fully read, and related open cases are linked.

## Phase 2: the fidelity check — did the rule see what it claims?

> **The big idea:** State what the rule saw, in plain language, before judging the alert.

> [!WARNING]
> Now state, in plain language, what behaviour the detection claims to have seen, taken from the rule's logic or
> the vendor's description — not from the alert's title. Then compare the triggering events against that claim,
> field by field: process, command line, account, destination, file, API call. Check the data itself while you
> are there: are fields parsed correctly, is the time zone right, is the asset mapped to the right host, is this
> a duplication or replay of old events? Then decide, provisionally, whether the rule fired on what it was
> designed to fire on. That provisional call chooses which checklist you run next. If the rule clearly fired on
> something outside its intent, record the false-positive mechanism now — write down exactly how the mismatch
> happened — and still complete a light context check before closing. Why not close immediately? Because a
> broken rule and a real attack can coincide, and the light check is cheap insurance against closing the one
> alert that mattered on the day the rule also happened to be sloppy. The exit test: you can say, in one
> sentence, what the rule saw and whether that matches its intent.

<mark>Fidelity</mark> is worth one more paragraph, because it is a property of a detection in an environment, not of a
single alert. A high-fidelity detection's alerts usually mean what they claim, on assets where the claim
matters; its fields parse correctly, its alerts arrive with user, asset, and process context attached, and a
true alert points to a concrete next step. A low-fidelity detection fires often on activity outside its
intent, on broken data, or on behaviour so common the alert carries no decision value; its volume swings with
patch cycles, deployments, and scanner schedules that have nothing to do with adversaries. During triage you
judge a rule's fidelity from its history here — its disposition record in this estate — never from the
vendor's marketing claim. Three questions do most of the work: has this rule ever produced a true positive
here? What is its commonest benign mechanism, visible in its last several closed cases? And is its noise
coming from logic, from data, or from policy — three causes with three different owners and three different
fixes?

## Phase 3: context assembly — the alert, surrounded by facts

> **The big idea:** An alert in isolation is almost uninterpretable — context is what makes it decidable.

An alert in isolation is almost uninterpretable. The same behaviour is an emergency on one host and a Tuesday
on another. Context assembly gathers the surrounding facts in a fixed order — cheap, local facts first,
because they settle most cases:

1. **The asset.** Which host or resource is this? Who owns it, what is its role, how critical is it, and
is it a server, a workstation, or a shared system? The same suspicious program on an identity server and
on a test workstation are two different cases wearing one alert title.
2. **The identity.** Which user or service account? What is its role and privilege level, and is it a
human, a shared account, or an automated one? Verify privilege from group membership and entitlements,
not from a job title — titles lag reality.
3. **The baseline.** Is this activity normal for this user, this host, and this hour, judged from prior
telemetry rather than impression? Beware short baselines: a process that runs monthly will look anomalous
against a two-week window, every month, forever.
4. **Prevalence.** Is this the first occurrence in the estate, the first for this entity, or a routine
repeat with prior dispositions? One host suggests targeting or a local cause; many hosts suggest a
deployment, a campaign, or a broken rule. <mark>Prevalence</mark> lowers suspicion only when a benign mechanism is
actually identified — estate-wide prevalence can also mean estate-wide compromise.
5. **Corroboration.** Can you see the same activity in at least one independent telemetry source —
endpoint records plus proxy records, an identity log plus a cloud audit trail? Two agreeing sources
support a firmer disposition. But check independence honestly: two consoles fed by one underlying feed
are the same data twice, not <mark>corroboration</mark>.
6. **Change context.** Open change records, maintenance windows, deployments, vulnerability scans, and
penetration-test schedules covering these entities and this window. This is the commonest single source
of benign explanations. Handle it with care in both directions: no change record does not prove malice,
because informal work happens; a change record does not prove this specific activity was part of it.
7. **Threat intelligence, last.** Indicator reputation, known campaign or tool associations, first-seen
and last-seen dates. Intelligence describes the indicator, not your case. Reputation can be stale, shared
infrastructure pollutes it, and a clean reputation never clears behaviour you have directly observed to
be malicious.

> [!TIP]
> Record everything — including the lookups that returned nothing, the ones that timed out, and the automated
> <mark>enrichment</mark> you spot-checked and found wrong. A gap recorded is evidence; a gap silently skipped becomes the
> next analyst's false assumption. And time-box the work: set a local working limit per severity, and when the
> box expires, decide on what exists or escalate as <mark>undetermined</mark>. A low-impact case closed late with perfect
> context is worse than a prompt, adequately evidenced closure.

## The first-questions checklists: one per alert family

> **The big idea:** Pull primary evidence first, and pivot on success and follow-on activity.

Phase 3 tells you what context to gather. The skill's first-questions tables tell you, for each common alert
family, which evidence to pull first and which questions pivot the case. They exist because improvised triage
under queue pressure skips the same steps every time — usually the step that would have changed the answer.
There are six families in the skill: authentication anomalies, endpoint and malware alerts, phishing reports,
network detections, cloud control-plane alerts, and data-loss-prevention alerts. Here is the shape of each, in
narrative form. **Authentication anomalies** — impossible or unusual travel, brute force, password spraying,
repeated multi-factor failures, dormant accounts waking, privilege changes outside process. Pull the identity
provider's sign-in log for the full window, not only the alerted event: result, source address, device,
client, multi-factor outcome. The pivots: did any attempt succeed? Was there a success after the failures, a
new multi-factor registration, a token granted to a new client? Is this one user targeted, or one source
spraying many accounts? And what did any successful session do next — mailbox rules, consent grants, group
changes, data access? The benign stories you must rule out are specific: a corporate VPN exit making locations
look foreign, genuine travel with matching calendar or helpdesk evidence, a new phone after a replacement, a
mail client retrying an old password. A benign story has to explain the source, the timing, and the failures
together — not just one of them.

**Endpoint and malware alerts** — malware detections, suspicious process execution, credential-dumping
behaviour, process injection, defence tampering, ransomware behaviour notes. Pull the full process tree first:
the parent-child chain of programs, with command lines, signer, hashes, and user context. What launched this,
and what did it launch — and does that chain make sense for this user? Establish what the engine actually
flagged — behaviour, reputation, or signature — and whether the activity was blocked, quarantined, or only
observed. Check prevalence of the hash and the behaviour across the estate. Then inspect follow-on activity:
network connections, file writes, persistence, credential access after the flagged event. The benign
explanations to rule out are signed administrative tooling, software deployment and backup agents, scheduled
detection-validation exercises on record, a business application's installer behaving like a dropper, and
developer activity — compilers and debuggers produce genuinely suspicious- looking chains. Decide from
behaviour evidence, not from the malware family name in the title. **Phishing reports** — user-reported
suspicious email, phish-button submissions, mailbox-rule alerts with an email trigger. Preserve the original
message with full headers from the mailbox or gateway — never work from a screenshot or a forward, because
headers carry the authentication evidence. Search delivery scope: who else received this message, who opened
it, who clicked? Analyse the lure: sender authentication results, display name versus real address, link
destinations, attachment types, and whether the message asks for credentials, payment changes, or secrecy.
Check sign-in logs for recipients in the window after delivery, and check mailbox artefacts — new inbox rules,
forwarding, delegates, consent grants — for anyone who clicked. Dispositions are recorded per message and per
user outcome separately: one delivered phish can be one campaign case with several linked per-user compromise
cases beneath it.

**Network detections** — command-and-control indicators, DNS anomalies, beaconing, scanning, unusual data
transfer, intrusion-detection alerts. Identify both endpoints: the internal host and its owner, and the
external destination's ownership, category, and first-seen date. Characterise the traffic: volume, frequency,
duration, protocol, whether connections succeeded, how much data moved and in which direction. One failed
lookup is a different animal from a sustained, successful pattern. Tie the traffic to a process or scheduled
job on the host, and grade the indicator itself: where did it come from, how old is it, is it an exact match
or a substring or shared-hosting match? Threat-feed entries can be stale or absurdly broad. Corroborate across
endpoint, proxy, DNS, and flow records — and remember the benign cast: content-delivery and update
infrastructure with rotating addresses, authorised scanning, backup and telemetry uploads on schedule, and
sandbox detonation traffic from a known research system. **Cloud control-plane alerts** — audit-log detections
for identity changes, new keys or roles, policy changes, logging changes, public-exposure changes, unusual API
calls. The cloud control plane is the layer where the cloud itself is administered, so these alerts are about
who changed the rules of the world, not merely who acted in it. Read the full audit record: principal, source,
API action, target resource, result, request parameters. Identify the principal — human, assumed role, service
account, managed identity — and whether it normally makes this call from this source. Check deployment
pipelines and change records for a release that produces exactly this pattern; infrastructure-as-code
deployment roles are the great benign impersonator here. Assess blast radius: did the change grant privilege,
widen network or data access, or reduce logging? And check for concealment — logging or audit changes near the
event — because an authorised change does not usually arrive holding hands with reduced visibility.

**Data-loss-prevention alerts** — sensitive-data movement across email, endpoint, cloud storage, and web
upload channels. Identify the data: the classification matched, the pattern type, the permitted sample
context, the volume. Is this a real document, or a pattern collision — test data, templates, example values
that merely look like the real thing? Identify the channel and destination, and whether that destination is
approved for this data class. Identify the actor and the business context: does this user handle this data,
for this destination, in their normal work? Check match quality — exact document fingerprint, or a generic
pattern that fires on invoices and identity documents in an ordinary HR workflow? And keep the policy's intent
in view: is it aimed at exfiltration, at mis-addressing, or at records handling? A suspected disclosure routes
to the privacy and incident path — never to a quiet closure. Notice the rhythm shared by all six: pull primary
evidence first, pivot on success and follow-on activity, name the benign stories explicitly, and require the
benign story to explain all of the evidence, not part of it. That last clause is Phase 5 arriving early, and
it is time to meet severity first.

## Phase 4: severity judgement — impact, scored and written down

> **The big idea:** Severity is scored from factors and written down — never copied from the vendor's label.

Severity is a judgement about impact and urgency, made from factors, recorded with reasons, and revised as
evidence arrives. It is not the vendor's label copied into the case, and it is not a measure of how
interesting the alert looks. The skill scores eight factors:

| Factor | Low end | High end |
|---|---|---|
| Impact if true | Nuisance or policy noise | Service degradation, data loss, or destruction in progress |
| Scope | One event, one entity | Multiple systems, shared services, or spreading |
| Confidence | Weak match, single source, benign story untested | Behaviour and success confirmed, benign story excluded |
| Asset value | Test or low-sensitivity system | Identity, payment, safety-related, or primary revenue system |
| Data sensitivity | Public or internal data only | Regulated personal, health, payment, or authentication data |
| Adversary progression | Reconnaissance, or a single blocked attempt | Lateral movement, collection, exfiltration, or impact behaviour observed |
| Success | Attempt blocked or failed | Activity succeeded and access or change persists |
| Exposure and urgency | Internal only, no time pressure | Active and ongoing, or a notification clock may be running |

Adversary progression is mapped with MITRE ATT&CK — the public catalogue of adversary tactics and techniques,
each with an identifier, so severity can rest on observed behaviour rather than alert titles. Reconnaissance
sits low; execution, persistence, privilege escalation, and defence evasion sit in the middle; lateral
movement, collection, exfiltration, and impact sit high. Three combination rules keep the scoring honest.
First, the highest credible factor leads: one high-end factor — confirmed exfiltration, an identity-system
compromise — sets the floor for severity, and you do not average it away with low scores elsewhere. Second,
confidence gates the action, not the concern: high impact with low confidence means escalate for investigation
at high priority, while labelling the confidence honestly — it does not mean declare an incident, and it does
not mean relax. Third, severity and priority are different things: severity describes the case, priority
describes its order against other cases given staff and time, and where the local system separates them,
record both. Re-judge whenever new evidence changes impact, scope, or confidence, and record the change and
its reason; a severity set at intake and never revised is a known failure pattern. Where your judgement
differs from the vendor's severity, the case note says why.

> [!IMPORTANT]
> The skill includes an example severity scheme — explicitly an example, a starting template to adopt or adapt
> locally, not a standard and not a promise about any real organisation's response times. In outline: the top
> level covers confirmed compromise of identity infrastructure, confirmed exfiltration of regulated data,
> destructive activity in progress, or a critical service down from a security cause, and it pages the incident
> lead immediately, opens a bridge, and engages counsel for notification assessment. The next level covers a
> confirmed, contained compromise of a server or privileged account, malware executed with persistence on an
> important asset, or a cloud change that materially weakened a control. Below that sit confirmed low-impact
> true positives needing same-shift work, and at the base, blocked attempts and low- confidence detections
> worked in queue order. What changes per level is operational and concrete: who gets paged, whether a bridge
> opens, how management is notified, whether counsel is engaged, the update cadence, and who holds closure
> authority. A scheme is a local agreement about paging, staffing, and authority — copying another
> organisation's numbers describes someone else's SOC. One legal shadow falls across severity work, and triage
> must surface it early. Several regimes start a breach-notification clock when the organisation becomes aware
> of a qualifying breach, not when the investigation finishes — which makes triage timestamps evidence with
> legal weight. Under the GDPR's Article 33, for example, a controller notifies the supervisory authority
> without undue delay and, where feasible, not later than 72 hours after becoming aware of a personal-data
> breach, unless the breach is unlikely to risk individuals' rights and freedoms. Whether a case qualifies, and
> when awareness began, are counsel's determinations — never the analyst's. The analyst's duty is narrower and
> vital: surface the possibility early, with facts — data classes, subjects, window, confirmation state. A late
> escalation that hides a possible clock is a serious triage failure.


```diff
- Severity is the vendor's label, copied into the case.
+ Severity is a judgement about impact and urgency, made from factors, recorded with reasons, and revised as evidence arrives.
```

## Phase 5: disposition — test both stories, then commit

> **The big idea:** Test both stories explicitly — if neither accounts for the evidence, the disposition is undetermined.

> [!WARNING]
> Now the verdict, chosen deliberately. Test the benign explanation explicitly: does an authorised, expected
> explanation account for all of the evidence — every field, every timing, every follow-on action — or only the
> convenient parts? Then test the malicious explanation explicitly: what would this activity give an adversary,
> and is any part of it unexplained by the benign story? If neither story accounts for the evidence, the
> disposition is <mark>undetermined</mark>. Do not average the two into a closure. Undetermined is not a failure state; it is
> the honest one, and it has defined exits — escalate, hold with a review time, or record a logging gap — which
> the next phase covers. Record the disposition with the evidence references that support it, in the case,
> before any closure or escalation action. The order matters: the verdict and its grounds go on record while
> they are still the reason for what happens next, not reconstructed afterwards to justify it. Two stance rules
> protect this phase. Benign needs proof too: closing as benign requires the evidence that makes it benign — the
> change record, the scan schedule, the owner confirmation — not merely the absence of evidence that it is
> malicious. Absence of evidence is not evidence of absence, and a queue that forgets this will eventually close
> a real incident quietly. And read evidence before labels wherever the tooling allows: look at the raw fields
> before the headline severity anchors your judgement, because anchoring on the first story is the failure mode
> this entire phase is built to resist.


```diff
- No malicious evidence was found, so the alert is benign.
+ Benign needs proof too — absence of evidence is not evidence of absence, and a case neither story explains is undetermined.
```

## Phase 6: escalation or closure — a named owner, or a complete record

> **The big idea:** Escalation is a transfer of ownership with evidence attached, made on criteria — not on anxiety.

> [!TIP]
> The exits, by disposition. True positives at or above the local threshold escalate — using the escalation note
> structure below — within the response expectation for their severity. True positives below the threshold still
> go somewhere real: routed to the owning team as a tracked task — an account reset, a host rebuild, a mailbox
> review — never as a chat message that evaporates. Undetermined cases with high potential impact escalate for
> investigation with their open questions listed; undetermined with low impact are held, enriched further, or
> re-queued per local policy, always with a review time set. Benign true positives and false positives close
> only after documentation is complete, and a tuning ticket is filed wherever the pattern is repeatable. Where
> containment is needed, the request travels with the evidence and the specific action asked for — never assume
> the escalation alone implies it. Escalation itself is a transfer of ownership with evidence attached, made on
> criteria — not on anxiety, not on volume, and not because an analyst has been stuck a long time with nothing
> to show. The destinations, in brief: escalate to the second tier when the disposition stays undetermined after
> first- tier checks, when behaviour is confirmed but scope is unclear, or when the case needs log sources,
> access, or techniques outside the first-tier mandate. Escalate to specialists — third tier, digital forensics
> and incident response, threat intelligence, platform teams — when evidence suggests hands-on adversary
> activity, novel tooling, or estate-wide scope, or when a detection or logging defect blocks triage of a whole
> class. Escalate toward incident declaration when the evidence meets the organisation's declaration threshold:
> confirmed compromise, confirmed or credibly suspected data access or exfiltration, destructive activity, or
> loss of a critical service from a security cause. Suspicion without <mark>corroboration</mark> escalates for investigation
> first, labelled as undeclared — a precise and useful state that gets responders working without starting
> formal clocks prematurely. Management is engaged when a top- severity condition exists, when a decision is
> needed that the SOC cannot take, or when a notification clock may be running. Counsel receives facts and
> questions when a personal-data breach is confirmed or credibly suspected, when extortion or law-enforcement
> contact appears, or when disclosure duties may apply — counsel is never a substitute for technical
> investigation. And an asset owner is asked for actions — rebuild, patch, reset, business validation — never
> asked to decide whether activity was malicious. That judgement is the analyst's, and it is already recorded.

The practical test of readiness comes from the NIST framing: would a reasonable incident lead, reading only
this case record, have enough to declare or to decline? If not, the escalation is not ready. Which brings us
to the note itself.


```mermaid
flowchart TD
    A["Disposition recorded with evidence"]
    B{"Disposition"}
    C["True positive at or above the threshold"]
    D["Escalate with the eleven-element note"]
    E["True positive below the threshold"]
    F["Route to the owning team as a tracked task"]
    G["Undetermined with high potential impact"]
    H["Escalate for investigation with open questions"]
    I["Benign true positive or false positive"]
    J["Close with documentation complete and a tuning ticket where repeatable"]
    A --> B
    B --> C
    C --> D
    B --> E
    E --> F
    B --> G
    G --> H
    B --> I
    I --> J
```

### The escalation note: how a hand-off earns trust

A good escalation note lets the receiver start work immediately and trust what has already been done. The
skill's structure has eleven elements, and each one prevents a specific waste — the receiver repeating work,
chasing the wrong entity, or re-asking a question you already answered:

| Element | What it must contain |
|---|---|
| One-line summary | What happened, to whom or what, in plain language — not the alert title copied over |
| Disposition and confidence | The current verdict, or undetermined — and what would change it |
| Severity and deciding factors | The level set, and the two or three factors that decided it |
| Timeline | Event, alert, claim, and key evidence times, each with its time zone |
| Entities | Users, hosts, addresses, resources, data classes — identifiers copied exactly |
| Evidence checked | Sources consulted, what each showed, and the queries or filters where re-running matters |
| Negative results | What was searched and found clean or empty |
| Benign explanations tested | Which were ruled out, by what evidence; which remain open |
| Actions already taken | Contacts made, approvals requested, containment requested or applied, cases linked |
| Open questions | Numbered, each with why it matters and what evidence would answer it |
| Specific ask | The exact decision, access, or investigation being requested |

Identifiers are copied exactly from source systems, never retyped from memory — one wrong character in a
hostname, account, or hash sends the next analyst to the wrong entity, confidently. Shift handover obeys the
same discipline: a written handover artefact, not a conversation; every open case carrying a next action —
"monitoring" is not a next action, so state what will be checked, by when, and what result would escalate it;
explicit acknowledgement from the incoming analyst for the highest severities, because silence is not
acceptance; and anything agreed in chat or on a call written into the case before the shift ends, because no
case lives only in chat.

## Worked alert one: a true positive, walked to escalation

> **The big idea:** The benign story must account for all of the load-bearing evidence, not the convenient parts.

Now watch the whole machine run. This is a teaching narrative built from the alert types and evidence sources
the source skill itself uses — an authentication anomaly, worked with the identity checklist. It is an
illustration of the method, not a report of a real incident. The queue scan comes first. No burst, no storm —
but one alert stands out by shape: an identity detection reporting repeated sign-in failures for a single
staff account, followed by a success, from a source address the account has never used. You claim it.
Ownership is visible. The alert payload shows the rule's claim plainly: many failed sign-ins interleaved with
failures across a short window, then a successful sign-in with multi-factor satisfied, then token issuance to
a client the account has not used before. Event time and alert time are close; the evidence should still
exist.

Fidelity check. You state the rule's claim in plain language: this detection fires when failed sign-ins are
followed by a success from an unusual source — the classic silhouette of password guessing or spraying that
eventually lands. Field by field, the triggering events match that claim: the failures are real failures, the
success is a real success, the source is genuinely new for this account, the parsing and asset mapping are
correct, and this is no replay of old events. The rule fired on exactly what it was designed to fire on.
Provisional call: the behaviour happened as described. The authentication checklist is the right one to run.
Context assembly, in the fixed order. The asset here is really the identity itself: a standard staff account —
but check privilege from entitlements, not title, and it holds membership of a group granting access to a
shared finance mailbox. The baseline is damning in a quiet way: this account signs in from managed devices, in
office hours, through the corporate VPN. The alert window is outside those hours, the device is unmanaged and
previously unseen, and the source is not a VPN exit — that benign explanation, the first one every analyst
reaches for, fails on the evidence rather than on suspicion. Prevalence: the same source address has touched a
handful of other accounts with failures only — one source, many accounts, one success. That pattern has a name
in the checklist's pivot questions: spraying, with a single landing. Corroboration: the identity log's success
is matched by mailbox audit records — the new session read mail, and, inside the same window, created an inbox
rule that forwards messages matching finance-related terms to an external address and marks them as read.
Change context: nothing. No travel on record, no helpdesk ticket, no phone replacement, no password change
initiated by the user. Threat intelligence, consulted last, adds little — the source address carries no useful
reputation either way — and you record it as a hint that settled nothing, because that is what it was.

Now the pivot questions, answered in order. Did any attempt succeed? Yes. Was there a success after failures,
a new client, a token? Yes to all three. What followed the sign-in? Mailbox access and a forwarding rule
designed to hide itself — the rule marks forwarded mail as read, which is concealment behaviour, and
concealment is the detail that separates a careless sign-in from an adversary settling in. Map the progression
in ATT&CK terms, as the skill's defence notes do: valid-account use, technique T1078, is what makes malicious
activity look ordinary; the mailbox rule is collection and exfiltration preparation riding an ordinary
service. Severity, scored from factors and written down. Impact if true: a staff mailbox read and silently
copied — real, but one account. Scope: one account confirmed, a handful sprayed. Confidence: high — behaviour
confirmed, success confirmed, benign stories excluded one by one on evidence. Asset value and data
sensitivity: a finance-adjacent shared mailbox lifts both. Progression: valid account, collection behaviour,
concealment — well past a blocked attempt. Success: complete, and the access persists — the rule is still in
place, the token still valid. The highest credible factors — confirmed success with persistence and
concealment, regulated-adjacent data — set the floor. Under a local scheme of the kind the skill gives as an
example, this is a confirmed account compromise needing immediate second-tier and incident-lead attention; the
declaration decision itself belongs to the named authority, and your job is to make that decision easy.

Disposition: true positive. Test the benign story one final time, explicitly, the way Phase 5 demands: travel
fails on device and source; VPN fails on the exit records; a forgotten password and a mail client retrying
fails on the successful new-client session and explains none of the mailbox rule; the user, contacted through
the approved route — after the lead agrees contact is safe, since the mandate's caution about tipping off is
weighed and, here, the account owner is the victim, not the suspect — reports no travel, no new device, and no
knowledge of the rule. The benign story accounts for none of the load- bearing evidence. The malicious story
accounts for all of it. Record the disposition with its evidence references, then the containment requests,
sent with evidence and specific asks: revoke the account's sessions and tokens, reset credentials through the
incident process, remove the forwarding rule while preserving a copy as evidence, and hold the mailbox audit
records. Then escalate, with the eleven-element note: the one-line summary leads with effect, not tooling — a
staff account was signed into from an unusual source after repeated failures, read a finance mailbox, and
created a hidden forwarding rule. Open questions are numbered: which messages were forwarded in the window;
whether the sprayed accounts share any follow-on success; whether the same source appears against other
tenants of the estate's identity system. The specific ask: incident-lead review for declaration, and second-
tier scoping of the forwarding window. The case does not close. It changes hands, carrying everything.

## Worked alert two: a false positive, walked to a documented closure

> **The big idea:** A good false-positive closure makes the detection itself better than it was yesterday.

Contrast is the teacher, so take the opposite journey — an endpoint alert this time, worked with the EDR
checklist, ending not in escalation but in a closure so well documented that it improves the detection itself.
The queue scan shows a modest cluster: one rule, a handful of hosts, one morning. You claim one case and link
the siblings as related, not duplicates — same rule, different hosts, and the distinction will matter. The
alert claims credential-dumping behaviour: a process on a workstation accessed the memory of the system
process that holds sign-in material — the behaviour catalogued under ATT&CK technique T1003, OS Credential
Dumping, and one of the highest-value signals an endpoint tool can raise, per the skill's defence notes. The
vendor severity is high. You read the raw fields before the title anchors you — and the anchoring risk here is
real, because everything about this alert's presentation says emergency.

Fidelity check. State the claim: the rule fires when a process reads the credential store's memory in the
manner the rule's logic describes. Compare field by field — and here the case turns. The process that
performed the access is the organisation's own backup and recovery agent, running under its service account,
from its signed installation path. The access pattern the rule matched is a partial match: the agent
enumerates process memory during its snapshot routine, and the rule's matching — tuned for a far more specific
access pattern — caught this broader behaviour because of how one field is matched. In the skill's language,
the rule matched something outside its intent. Record the false-positive mechanism now, provisionally, in the
case — and still run the light context check, because a mechanism is a hypothesis until context confirms it.
Context assembly. The asset: an ordinary workstation, standard criticality. The identity: a service account,
automated, whose entire job is this agent. Baseline: the same access pattern appears in this host's telemetry
on the agent's regular schedule — and prevalence settles the shape of the morning: the same rule fired on
every host that received the agent's update the previous evening, and the update is a recorded change, with a
deployment record naming the new agent version. Corroboration: the endpoint record agrees with the software
inventory and the change record — three genuinely independent sources, not one feed wearing three hats.
Follow-on activity, the checklist's decisive pivot: none. No network connections from the agent beyond its
backup target, no file writes outside its catalogue, no persistence actions, no credential use after the
flagged access — the activity stops exactly where the benign mechanism says it should stop. Check the would-be
hiding-place risk before anyone suggests an exception: the agent is signed, runs from a protected path under a
dedicated service account, and those exact-match properties are what any future exception must be scoped to —
never to the behaviour in general, because credential access is precisely the behaviour an adversary would
mimic.

Severity: scored honestly and low. Impact if the claim had been true would be high — that is the claim's
nature — but confidence in the malicious story has collapsed: behaviour as the rule intends it did not occur,
success is not applicable, progression is absent, and the benign mechanism explains the source, the timing,
the version change, and the estate-wide pattern together. Severity follows the evidence, not the title.
Disposition: false positive — and note carefully why it is not benign true positive. The behaviour the rule
targets — a process harvesting credential material — never happened. The agent did something else, which the
rule's matching mistook for it. That is a logic defect, and the distinction routes the fix correctly: this
goes to the detection owner as a defect with the mechanism stated, not to a policy discussion about whether
credential access should alert. The closure note names the mechanism, cites the change record, the deployment
inventory, the baseline pattern, and the absent follow-on activity. Negative results are recorded: the
searches for connections, writes, and persistence in the window, each with its scope, each empty. The tuning
ticket is filed with case examples attached — this case and its linked siblings — proposing a logic
correction, tested the way the tuning loop demands: replay the change against historical events, including any
past true positives for this rule, and confirm they still fire. The hosts' cases close, linked, with the
master mechanism recorded in each. Nothing was escalated, nobody was paged, and the work was not wasted: the
queue is quieter tomorrow for a defensible reason, and the detection is better than it was yesterday. That is
what a good false-positive closure is for.

## Phase 7: documentation — the case record is the incident record

> **The big idea:** In triage, the record is a large part of the work.

Both worked alerts now converge on the phase beginners most want to skip and professionals most rely on.
Documentation is not the paperwork after the work. In triage, the record is a large part of the work, because
the record is what every later reader — the next analyst, the incident lead, an auditor, counsel, a court —
will actually receive. The skill's documentation phase has five moves. Write the timeline: event time, alert
time, claim time, key evidence times, disposition time, escalation or closure time — each with its time zone,
because a mixed-zone timeline is a false timeline. Write the summary in plain language: what happened, what
was checked, what was decided, what happens next. Attach or reference the evidence — log extracts,
screenshots, query text, enrichment results — each labelled with source and time window, preferring raw
extracts over screenshots because a screenshot cannot be re-queried. Record negative results: searches that
returned nothing are evidence, and they stop the next analyst repeating them. And record every external
contact, every approval requested or granted, and every action taken on an asset or account.

The structure underneath is the same one this whole library uses: **Evidence → Finding → Path**. Evidence is
the log extract or audit record, with its source system, time window, time zone, and how it was obtained.
Finding is what the evidence establishes, stated at the confidence the evidence supports, with the disposition
it drives. Path is how the finding was reached and what follows: the checks run, the benign and malicious
explanations tested, and the closure, routing, or escalation the finding produces. Writing rules follow from
the audience. Write for the replay reader: the test of a case note is whether an analyst who has never seen
the alert can replay the decision from the record alone. Separate facts, inferences, and hypotheses, and label
each — hypotheses belong in the record because they guide investigation, but presented as findings they
corrupt it. Use confidence words precisely: confirmed, probable, possible, and unknown are different claims.
Copy identifiers exactly. Name the mechanism in every closure: "Benign: approved scanner, change record
referenced", or "False positive: rule matched a substring, defect ticket raised" — never a bare "benign" or
"FP", which is indistinguishable from an unworked case. And make corrections additively: a wrong entry is
corrected by a new entry that references it, never silently edited, because a record that shows its
corrections is a record that can be trusted. Some things never go in a ticket at all: speculation stated as
fact, blame or commentary on a user's competence, passwords or full personal-data extracts, opinions about
other teams or vendors, and a closure reason of "no action needed" with no evidence behind it. Assume every
line will be read later, by someone with standing to act on it, and write lines that survive that reading.

Case-handling discipline wraps around the writing. Claim means ownership — of progress, documentation, and
handover. One case, one story: one alert cluster about one activity gets one case, because splitting one
activity across unlinked cases destroys scope, and merging unrelated activity destroys the record. A duplicate
is linked to its master and closed as duplicate with the link recorded, its evidence preserved. Related but
distinct cases — the per-user compromise cases under one phishing campaign — stay separate, linked both ways,
with the relationship stated in each. A closed case contradicted by new evidence is reopened, or superseded by
a linked new case, with the reason recorded; reopen rate is a quality metric, not an embarrassment to hide.
Waiting is a state with an owner: who you are waiting on, since when, and the chase date. And clocks are
honest: organisations set their own acknowledgement and response expectations per severity in local policy —
this skill sets none, and any numbers in a local scheme are local agreements, not industry standards — and a
missed expectation is recorded and explained, never repaired by quietly downgrading severity. Severity
downgraded to stop a clock is listed among the common mistakes for a reason: reporting improves while risk
stands still, and trust in the whole scheme collapses.

## Phase 8: feedback into tuning — every case teaches the system

> **The big idea:** Every closure code either improves a detection or teaches the programme the wrong lesson.

The last phase is where a SOC gets better instead of merely older. Disposition data is the tuning programme's
primary input, and every closure code either improves a detection or — if coded carelessly — teaches the
programme the wrong lesson. That is the deep reason the disposition definitions mattered so much earlier in
this chapter. The tuning loop runs in seven steps. Collect dispositions per rule over a defined window:
volume, disposition mix, common benign mechanisms, common defect mechanisms — producing a ranked list of rules
by analyst load and by defect rate. Classify the cause for each candidate rule, separating logic defects, data
defects, and benign-policy volume, because they have different fixes and different owners. Choose the fix
type. Test before release, by replaying the change against historical events including past true positives,
confirming the true positives still fire. Release under a change or tuning ticket referencing the justifying
cases — never as an undocumented console edit. Measure afterwards, comparing volume and disposition mix over a
comparable window. And review or expire every exception at its date, renewed only on fresh disposition
evidence. No permanent silent exceptions.

The fix types, compared:

| Fix type | What it does | Best for | Principal risk |
|---|---|---|---|
| Suppression | Stops alerts for a defined pattern from reaching the queue, usually for a fixed period | Scanner windows, maintenance, a noisy source while a real fix is built | The pattern is broader than intended and hides real activity; suppressions are forgotten into permanence |
| Allowlist or exception | Declares a specific entity, hash, account, path, or destination as expected for this rule | Stable authorised behaviour: a named scanner, a backup agent, a deployment role | Adversary mimicry — an attacker using the allowlisted tool or account inherits the pass |
| Detection-logic change | Edits the rule itself: fields, thresholds, correlation window, conditions | Logic defects, overly broad matching, missing context conditions | Breaking the detection — fixing noise can remove the only coverage for a technique |
| Data fix | Repairs parsing, mapping, enrichment, or a broken log source | False positives whose mechanism is wrong data, not wrong logic | None to detection intent, but slow if misrouted to the detection team |
| Retirement | Disables a rule with no remaining decision value | Rules that never produced a true positive, duplicates, superseded detections | A coverage gap nobody notices until an incident |

> [!WARNING]
> Controls ride with the risks: narrowest possible scope, exact-match values only, a named owner, a mandatory
> expiry or review date, peer review and version control on logic changes, and an ATT&CK coverage note on any
> retirement — which technique loses coverage, and what replaces it. Analysts propose; owners dispose. The
> triaging analyst supplies evidence and a recommendation; the detection owner approves and ships. Nobody edits
> production rules from the queue. Just as important is when not to tune. Do not tune a source that is low-
> fidelity by design — some sources are hunting inputs, not queue alerts, and the fix is to re-route them to a
> hunting or risk-scoring queue, not to silence them. Do not tune around a broken sensor or log source; that is
> a platform defect, and tuning hides it while corrupting every other rule drinking from the same data — fix the
> data, and record the affected window as a visibility gap. Do not suppress a pattern that recently produced a
> true positive; add context or lower priority, and keep it visible. Do not tune when volume is high but
> dispositions are mostly true positive — that is not noise, that is workload from real activity, possibly an
> unaddressed root cause, and the pattern itself should be escalated as a problem. And never tune against a
> benign mechanism nobody has actually identified: investigate to a mechanism first, because tuning against an
> unexplained pattern can suppress the one alert that mattered.

## Metrics, failure modes, and the analyst's own traps

> **The big idea:** A metric without a definition is a number waiting to be gamed.

A SOC that cannot measure itself cannot defend its judgements, so the skill defines its metrics precisely —
each with stated start and end points, because the same acronym is measured differently in different SOCs, and
a metric without a definition is a number waiting to be gamed. Mean time to detect runs from the earliest
known event time of confirmed incidents to first detection. Mean time to acknowledge runs from alert creation
to an analyst's claim. Mean time to respond or resolve is ambiguous until defined locally — detection-to-
containment, or alert-to-closure — and must be read alongside reopen rate, because it improves artificially
when cases are closed early and reopened later. False-positive rate is computed per rule, per window: false-
positive closures divided by all closures for that rule, with benign true positives counted separately.
Escalation rate, read with reopen rate and quality review, shows whether tiers are balanced. Reopen rate —
reopened or superseded cases divided by closures — is the closest thing triage has to a correctness signal.
The aging profile counts open cases by age band and severity, and exposes cherry-picking. Report
distributions, not only means — the long tail is where incidents live — segment by severity and rule, state
the window and the case set with every figure, and never set a target on a single metric: a closure-speed
target without a reopen-rate guardrail buys speed with correctness. The failure modes are system-shaped, not
character flaws, and each has a structural counter. **Alert fatigue**: sustained low-fidelity volume degrades
attention until dismissal feels normal; its tell is notes getting shorter as the shift progresses, and its
counter is fixing fidelity at the source, rotating analysts off the noisiest queues, and sampling late-shift
closures. **Automation bias**: over-trusting automated verdicts and enrichment scores; countered by requiring
one independently checked evidence item per disposition. **Anchoring**: the alert title or vendor severity
becomes the story; countered by reading raw fields first and writing one competing hypothesis before deciding.
**Confirmation bias**: searching only for supporting evidence; countered by deliberately asking, before
closing, what evidence would reverse the disposition — and checking for it. **Closing to clear the queue**:
undetermined cases forced into benign closures near shift end, with the reopen rate rising days later;
countered by pairing closure counts with reopen rate in every review. **Base-rate neglect**: a vivid recent
incident makes every similar alert look like its sequel; countered by scoring severity from the case's own
evidence. **Diffusion at handover**: open items assumed to be someone else's problem across a shift boundary;
countered by the written handover artefact with explicit acknowledgement. The self-protection practices double
as quality practices: rotate high-volume queues, take the break structure seriously — fatigue shows up as
closure quality, not as effort — escalate overload as a fact with numbers attached, and debrief hard cases as
a team, focused on system conditions rather than blame.

## Where triage hands off

> **The big idea:** Triage does not declare — it makes the declarer's decision possible.

Triage is a front door, and a front door's quality is measured by what happens on both sides of it. Three
hand-offs matter most, and you have now seen each one's receiving shape. **To incident response**, triage
hands the declaration decision its evidence pack: what happened, what is confirmed versus suspected, scope so
far, data involved, what is still unknown. NIST SP 800-61 — Revision 2 in 2012 setting out the classic
handling lifecycle, Revision 3 in April 2025 reframing incident response within the NIST Cybersecurity
Framework 2.0 — frames the organisation's side: define what constitutes an incident, analyse and prioritise,
move qualifying events into formal handling. Triage does not declare, does not notify, and does not make
external statements. It makes the declarer's decision possible, and it keeps working the queue-side follow-up
alerts while responders work the incident.

**To threat hunting**, the flow runs both ways. Hunting starts from a hypothesis, not an alert — which is why
the skill excludes pure hunting from its own scope. But a hunt finding becomes a case and re-enters triage for
disposition, and triage feeds hunting its richest starting material: the undetermined cases, the patterns that
were real but unexplained, the low-fidelity-by-design sources that belong in a hunting queue rather than an
alert queue. A triage analyst who records open questions well is writing tomorrow's hunt hypotheses. **To
detection engineering**, triage hands the disposition data, the tuning tickets with their case examples and
mechanisms, the platform defects — broken data, missing logs, failed enrichment, filed separately from tuning
— and the detection ideas raised when a case revealed activity that was seen only by chance. Detection
engineering writes and ships the rules; triage is its ground truth about what those rules do in the real
estate. Neither side works without the other: rules without disposition data drift into noise, and triage
without rule improvement drowns in it.

And underneath all three sits the defensive dividend. Triage patterns, accumulated, are a map of where the
organisation is actually weak: valid accounts making malicious activity look ordinary argues for phishing-
resistant multi-factor authentication and rehearsed session revocation; credential-access alerts argue for
verified endpoint coverage; persistence alerts argue for baselining new autostart entries, tasks, and
services; tampering alerts argue for alerting on agent stoppage and log-source silence as first-class
detections; phishing volume argues for a one-step user reporting route; cloud control-plane alerts argue for
change-record correlation on identity and logging changes; and logging gaps — the cases triage could not prove
either way — argue for treating log coverage and retention as detection requirements, not plumbing. The
defence notes in the skill are not an appendix to triage. They are what triage is ultimately for.

## Common mistakes, as a final warning list

> **The big idea:** Each mistake is a phase above, skipped.

The skill closes with mistakes; read them as this walkthrough's negative image. Closing as benign because no
malicious evidence was found — benign requires authorising evidence, or the disposition is undetermined.
Recording benign true positives as false positives, which aims tuning at logic that is not broken. Escalating
on volume or vendor severity alone, which floods responders and drains the paging signal of meaning. Writing
"please investigate" with no work shown, which doubles handling time. Investigating only the alerted event,
and missing the success after the failures. Trusting enrichment and intelligence as verdicts. Retyping
identifiers from memory. Letting cases age without a state. Cherry- picking easy closures. Tuning from memory
without a ticket. Downgrading severity to stop a clock. Putting speculation or blame in the ticket. Contacting
a suspected insider directly. Assuming a closed peer case covers this alert. Skipping handover detail at shift
end. Each one is a phase above, skipped — and now you know which phase to walk back to.

## Sources & further reading

> **The big idea:** NIST anchors the handling, ATT&CK the behaviour, and Heuer the bias checks.

- NIST SP 800-61 Rev. 2, *Computer Security Incident Handling Guide* (2012) — the classic incident-
handling lifecycle; withdrawn 3 April 2025, still the clearest statement of the handling phases triage
feeds.
- NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity Risk
Management: A CSF 2.0 Community Profile* (April 2025) — the current edition, reframing incident response
within the NIST Cybersecurity Framework 2.0. DOI 10.6028/NIST.SP.800-61r3.
- NIST, *Cybersecurity Framework 2.0* (2024) — the function structure, including Detect and Respond, that
Revision 3 maps incident response onto.
- MITRE ATT&CK, Enterprise matrix (attack.mitre.org) — the tactic and technique catalogue used for
behaviour mapping, including T1078 (Valid Accounts), T1003 (OS Credential Dumping), T1110 (Brute Force),
and T1566 (Phishing).
- MITRE, *11 Strategies of a World-Class Cybersecurity Operations Center* (2022) — SOC strategy, metrics,
and analyst-development practice, including the treatment of alert quality.
- SANS Institute, SOC survey series and incident-handler material — tiered SOC operation, analyst
workflow, and SOC metrics practice, cited at survey and course level.
- Regulation (EU) 2016/679 (GDPR), Article 33 — supervisory-authority notification of a personal-data
breach without undue delay and, where feasible, not later than 72 hours after becoming aware of it;
Article 34 covers communication to affected individuals.
- SigmaHQ, Sigma specification and rule repository (github.com/SigmaHQ/sigma) — the vendor-neutral
detection-rule format, including the falsepositives field convention that documents known benign triggers
per rule.
- Richards J. Heuer Jr., *Psychology of Intelligence Analysis* (CIA, 1999) — structured analytic
techniques and the cognitive-bias treatment behind the failure-modes section.

**The full reference:** Everything in this walkthrough is drawn from, and checked against, [the SOC alert
triage skill](../../../Arsenal/security-operations/soc-alert-triage/SKILL.md) — the full reference for the
analyst mandate, all six first-questions checklists in complete table form, the severity and escalation
criteria, the tuning loop, the metric definitions, and the closing self-check to run before any triage shift's
work is called done.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
