# Walking Through a Reconnaissance Workflow: From a Question to Evidence

*You are here: Library ▸ Reconnaissance ▸ OSINT — up to the [OSINT index](README.md) · [Recon branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"]
    B["Reconnaissance"]
    C["OSINT"]
    D["Recon workflow walkthrough"]
    A --> B
    B --> C
    C --> D
```

Reconnaissance — recon for short — is the careful work of learning what an organisation shows to the outside
world before anyone tries to test, defend, or change anything. This chapter walks you through one complete,
authorised recon workflow at thinking pace: not which button to press, but what question you are asking at
each step, why that question comes in that order, and how each answer changes the next question. By the end
you will understand why good recon looks slow from the outside and is actually the fastest honest route to
findings a client, a manager, or a court of peer review can trust. **Before you start:** Read the trunk
foundations first — [how the web works](../../01-foundations-how-the-web-works.md), [networks, systems and
identity](../../02-foundations-networks-systems-and-identity.md), and [how security work is
framed](../../03-foundations-how-security-work-is-framed.md). Two ideas from those chapters carry this
whole walkthrough: first, the internet is built from named, numbered, publicly registered pieces, so a
surprising amount can be learned without touching a target at all; second, security work is only legitimate
inside a written <mark>scope</mark> — a document that says who authorised the work, what is included, and what is off
limits. If those two ideas feel shaky, pause here and re-read the foundations. Everything below builds on
them.

**The full reference:** This chapter is the guided walk. The complete, checklisted reference is the pair of
skills it teaches from — start with [the OSINT methodology skill](../../../Arsenal/recon/offensive-osint-methodology/SKILL.md) for the method itself, and use the companion tooling skill for the four tools named
below.

> [!NOTE]
> **At a glance:** Recon is the careful work of learning what an organisation shows the outside world, inside a <mark>written scope</mark>, before anyone tests, defends, or changes anything.
> The workflow runs direction before collection: one <mark>intelligence requirement</mark> tied to one decision, then a collection plan, verified seeds, and passive sources first.
> Claims are verified and graded before they may be reported, and every reported item follows Evidence → Finding → Path.
> People data is minimised, <mark>provenance</mark> is attached at capture time, and working data is purged on schedule.

## Where you are standing when recon begins

> **The big idea:** Recon starts on paper — the authorisation record comes before any collection.

Picture the start of an authorised engagement. A client — say, the person responsible for an organisation's
security — has signed an agreement for a security assessment.

> [!CAUTION]
> **The gate:** That agreement is not decoration. It is the reason you are allowed to look at all.

Before any tool runs, before any search is typed, there is a piece of paper, or its digital equivalent, that
answers a handful of plain questions:

- Who asked for this work?
- What decision will the answer support?
- Who gave permission, by name and role?
- Which domains, brands, and companies are in scope?
- Which ones are explicitly out of scope?
- When does the collection window start and end?
- What may be collected about people, and what must not be?
- Where will the working data live, and when will it be deleted?
- Who decides when a scope question comes up?
- What event would stop the work immediately?

Why insist on all of this before you have learned a single interesting fact? Because recon is powerful
precisely because it is broad.

A search that starts with one company domain can surface subsidiaries, suppliers, staff names, old systems,
and lookalike domains within an hour. Without a written boundary, every interesting lead becomes a temptation
to wander onto ground nobody authorised you to examine.

The methodology skill calls this the <mark>authorisation record</mark>, and it treats it as Phase 0 work — direction before
collection. Hold that order in mind.

> [!IMPORTANT]
> Direction first. Collection second. Always.

### A word you will meet constantly: OSINT

OSINT stands for open-source intelligence. In ordinary words: information gathered from sources that are open
to the public — registries, published web pages, public records, search results, and similar material that
anyone may lawfully look at.

Three related words matter, and the methodology skill keeps them strictly separate:

- **Data** is what a source returned. A list. A record. A screenshot. Raw material.
- **Information** is data placed in context. This domain belongs to that company. This record is from last year, not today.
- **Intelligence** is analysed information that supports a decision. Twelve current subdomains expose a legacy login page, so the client
  should retire or protect it.

Why be fussy about three words for what looks like one pile of results? Because engagements fail by confusing
them.

Collecting ten thousand records and answering no question is, in the methodology skill's own framing, a failed
task — however busy it felt. Your job is not to gather the biggest pile.

Your job is to answer the agreed questions so well that someone can act on the answers.

### The requirement: one question, one decision

Every recon workflow in this chapter starts from an <mark>intelligence requirement</mark>. That is a formal-sounding name
for a simple thing: a single, answerable question, tied to a decision, with a deadline.

Good requirements sound like this in plain language:

- Which domains do we expose to the internet?
- Who controls this asset that looks like ours?
- What can an outsider learn about our systems without logging in to anything?
- Is this social account actually ours, or an impersonation?
- When did this public record change?

Bad requirements sound like this:

- Find out everything about the company.
- Check the domains and the people and the history and whether anything looks risky.

Why does the difference matter so much? A compound question hides two or more answers.

If the report says "yes", which half was yes? A vague question has no finish line, so collection never knows
when to stop, and analysis never knows what would count as a good answer.

So Phase 0 of the methodology does unglamorous, decisive work:

1. Interview the person who asked for the work.
2. Turn their request into single, answerable questions.
3. Rank those questions by how much the decision matters.
4. Agree what a good answer looks like for each one.
5. Write down the authorisation and scope in full.
6. Set review points and stop conditions.

Only then does planning begin. If you remember one sentence from this chapter, make it this one:

> start from a
> decision the collection must support, not from a tool that happens to be installed.

## Planning the collection before collecting anything

> **The big idea:** Plan the sources, their order, and their cost before collecting anything.

Suppose the agreed requirement is the footprint question: which domains and hosts does this organisation
expose? A beginner's instinct is to open a favourite tool and run it at full power.

The methodology asks you to do something quieter first: write a collection plan. For the footprint question,
the plan lists candidate sources — places the answer might live.

The methodology skill groups sources into families. Here they are in plain words, with the honest trade-off of
each:

| Source family | What it is, in plain words | Strength | Weakness |
|---|---|---|---|
| Official registries | The formal records of who registered a domain or a network block | Authoritative and dated | Narrow coverage |
| Certificate transparency | The public log of every TLS certificate issued — TLS is the technology behind the padlock in a browser address bar | Complete for issued certificates | Shows nothing about services that never used a certificate |
| Passive DNS | Records other people collected of which names pointed to which addresses over time — DNS is the internet's name-to-number directory | Historical depth | Deep history is often a paid service |
| Search engines | The indexes built by web search providers | Breadth; finds documents nobody linked neatly | Ranking hides results; absence proves little |
| Public social platforms | Public posts and profiles, viewed without logging in | Current, human context | Platform terms, bias, and manipulation |
| Code repositories | Public places where programmers publish code | Technical truth about what was committed | Only shows what someone chose to commit |
| Archives and caches | Saved copies of pages as they looked in the past | Historical pages | Incomplete snapshots |
| Commercial aggregators | Paid services that gather many sources into one | Correlation at scale | You often cannot see where a claim came from |
| Direct target contact | Actually connecting to the target's own systems | Ground truth | This is active work and needs explicit approval |

Read that table slowly, because the plan lives inside it. For each source you ask four planning questions:

- Is it passive or active? (The next section explains this line in full — it is the most important line in recon.)
- Is it a primary source — the original record — or an aggregator repeating someone else's record?
- Is it free, or does it need an account key with a quota?
- Is its material dated, so you can tell current from historical?

Then you sequence the sources: cheapest, most passive, most authoritative first. Why that order?

Cheap and passive first means you learn the easy, safe lessons before spending quota or touching anything.
Authoritative first means later, noisier results get judged against the strongest records, not the other way
round.

You also estimate volume before you start. A footprint run can return hundreds of hostnames.

If nobody planned where those records will live, who will review them, and how they will be merged, the
engagement drowns in its own first afternoon. The plan is written down and reviewed by someone else.

That review is not bureaucracy. It is the last cheap moment to catch a source that breaks platform terms, a
seed that is out of <mark>scope</mark>, or a question nobody actually asked.

## The line that governs everything: passive and active

> **The big idea:** Passive first, always — contact is a different activity and needs explicit cover.

Here is the distinction the whole workflow turns on. **<mark>Passive recon</mark>** learns from sources other people
maintain, without contacting the target's systems and without interacting with any person.

Reading a registry record is passive. Reading a certificate transparency log is passive.

Reading passive DNS history is passive. Searching a public index is passive.

**<mark>Active recon</mark>** touches the target or a person. Connecting to the target's server to see what answers.

Resolving a name directly against the target's own systems in a way the <mark>scope</mark> treats as contact. Creating an
account to see more.

Following, friending, or messaging a person to gain access. Brute-forcing possible subdomains — trying name
after guessed name against the target — is active, even though it feels like "just DNS".

Why does the line sit exactly there? Two reasons, one legal and one practical.

The legal reason: your authorisation covers named activity. Passive reading of public records is the activity
almost every OSINT engagement authorises by default. Contact is a different activity, and the methodology rule
is blunt — any step that contacts a target system, creates an account, or interacts with a person is active
and needs explicit cover. The practical reason: active steps are visible.

They appear in the target's logs. They can trigger alerts, rate limits, and incident response. Done without
approval, a curious probe can look exactly like the opening move of an attack — because, from the defender's
chair, it is indistinguishable from one. So the working rule, repeated in both source skills, is:

> [!WARNING]
> Passive collection first. Always. And a second rule rides with it: no deception to gain access. No
> impersonation, no false pretexts, no friending under cover. If a source forbids the planned access method in
> its terms, that source is not a source.

Notice what this does to your thinking. The question is never "can I reach this?"

> [!IMPORTANT]
> Public reachability is not permission. The question is always "is this step inside the written scope, at the
> activity level the scope allows?"

When the answer is unclear, you pause that branch — not the whole engagement, just that branch — and the
escalation route in the <mark>authorisation record</mark> tells you who decides, and how fast. You never resolve a scope
question by assumption.


```diff
- Public reachability is permission to collect.
+ Public reachability is not permission — the question is always whether the step is inside the written scope.
```

## Seeds: the small, verified starting set

> **The big idea:** Unknown seeds are never queried — a lookup is already collection.

Every collection starts from seeds. A <mark>seed</mark> is a starting entity you are sure about: a root domain, a legal
company name, a brand name, a known email domain.

Phase 0 of the tooling workflow does three things with seeds, in order:

1. List them.
2. Mark each one in scope, out of scope, or unknown.
3. Refuse to query the unknown ones.

Why refuse? Surely one quick lookup would settle it? Because a lookup is already collection.

If that seed turns out to belong to a different company — a namesake, a former subsidiary now sold, a partner
— you have just collected on a third party nobody authorised, and your notes now contain their data. Unknown
seeds get settled by asking the authoriser, or by registry-grade evidence reviewed at planning time.

Not by poking them. With verified seeds in hand, collection can begin — requirement by requirement, not source
by source across everything at once.

That phrasing matters. Working requirement by requirement keeps every record tied to the question it was
gathered to answer.

Working source by source — run this tool on everything, then that tool on everything — produces piles
organised by tool, and nobody can later say which pile answers what.

```mermaid
flowchart TD
    A["Phase 0 · Requirement and authorisation"]
    B["Plan the collection"]
    C["Verify the seeds"]
    D["First pass · theHarvester and SpiderFoot, passive only"]
    E["Merge, deduplicate, tag"]
    F["Second pass · recon-ng enrichment"]
    G["Third pass · Maltego relationships"]
    H["Verification, analysis, report"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

## First pass: passive seed expansion with two tools

> **The big idea:** Breadth first — one tool seeds the next, and no tool runs blindly.

The tooling skill names four tools, and it is strict about how they combine: one tool seeds the next, and you
never run all four blindly. The four, in the order this workflow meets them:

- **theHarvester** — a tool that queries search engines and public data sources for email addresses, subdomains, hosts, and names associated
  with a domain. Fast, broad, and deliberately shallow: a first sweep.
- **SpiderFoot** — an automated footprinting tool that runs many selectable modules against a target and correlates the results into one
  browsable data set. Broad in a different way: many source types at once.
- **recon-ng** — a modular reconnaissance framework. Think of it as a workbench with a built-in database: small single-purpose modules read
  from and write to one shared workspace, so enrichment happens in stages you can review.
- **Maltego** — a visual link-analysis tool. It draws entities — domains, companies, addresses, people — as a graph of connected nodes, so
  relationships you would miss in a list become visible as clusters.

This section uses the first two. The next uses the other two. That staging is the lesson: breadth first, then
structure, then visual reasoning.

### Step 1: run theHarvester, passive sources only

You run <kbd>theHarvester</kbd> against the in-scope domains, with passive sources only. Why passive sources only, when
the tool offers more?

Because this is the first pass of an OSINT workflow, and the scope's default is passive. The tooling skill is
explicit that theHarvester's DNS brute-force mode — guessing subdomains directly — is active work needing
explicit approval, however the menu labels it. A few working habits from the skill, each with its reason:

- Calibrate per source first on a new target. Run one source, look at what comes back, then widen. A single clean result set teaches you the
  target's shape; an all-sources blast teaches you only that duplication exists.
- Save output in a structured format for import, so the next stage can merge it mechanically instead of by eye.
- Treat every returned email address as unverified. It is a lead. Its format and domain still need confirmation from another source.
- Treat returned employee names as leads for role-based analysis — understanding the organisation's shape — not as a licence to profile
  those people beyond the engagement's purpose.

> [!WARNING]
> One more caution the skill insists on: search-engine sources change without notice. A source that returned
> rich results last month may return nothing today. That absence proves nothing.

Write it down as an empty result, not as a conclusion.

### Step 2: run SpiderFoot in passive mode on the same seeds

Next, <kbd>SpiderFoot</kbd> runs in passive mode on the same verified seed set. Why a second broad tool at all? Did
theHarvester not already sweep?

Because the two tools sweep different ground. theHarvester is strong on addresses, hosts, and names tied to a
domain. SpiderFoot's module set reaches across more source families — DNS relationships, certificate data,
public mentions, and more, depending on which modules the plan approved.

Where their results overlap, you gain <mark>corroboration</mark>. Where they differ, you gain coverage.

Both gains are real, and both are lost if you run only one tool and call its output "the footprint".
SpiderFoot carries its own disciplines:

- Choose the scan type deliberately. The tool offers profiles beyond passive — footprint and investigate among them — and some profiles
  include steps a given scope classifies as active. The default in the interface is not the default for your scope. You pick the profile the
  plan approved, and you disable any module that resolves, probes, or connects to the target unless that activity is approved.
- Watch quota consumption during long scans. Modules query third-party services, and a broad scan at volume can burn an API key's allowance
  — an API key being the credential a service issues so a tool may query it, usually with a usage limit attached.
- Export in a structured format, and keep the scan identifier with the export, so anyone can later tie this exact data set back to this
  exact run.
- Treat a re-run as a new collection event, with its own date and configuration recorded. Footprints drift; last month's scan is history,
  not a refresh button.

### Step 3: merge, deduplicate, tag — before analysing anything

Now you hold two result sets. They overlap heavily. They disagree in places. They use different spellings and
capitalisation for the same things. Resist the urge to start drawing conclusions.

The methodology inserts a whole phase here — processing — and it comes before analysis for a reason:
conclusions built on unmerged duplicates are wrong in a specific, embarrassing way. The same host counted
three times looks like three hosts. A stale record beside a current one looks like a contradiction about
today. Processing, in plain steps:

1. **Normalise.** Put values into one canonical form: lower-case domains, consistent date formats, consistent name spellings, transliteration noted where a name appears in
   more than one script. Normalising means making like things look alike so a machine — or a tired analyst — can match them reliably.
2. **Deduplicate.** Merge records that are the same thing, but keep every source tag on the merged record. "Seen by both tools" is evidence. Deleting one copy deletes that
   evidence.
3. **Resolve entities.** Decide which records refer to the same real-world thing, and record the basis for each decision. More on this below; it deserves its own section.
4. **Flag contradictions.** Where sources disagree, mark the disagreement. Never silently pick a winner.
5. **Quarantine.** Set aside any record that fails a provenance or legality check, so it cannot leak into analysis while its status is unresolved.

And through all of it, provenance. <mark>Provenance</mark> means the record of where an item came from: source, query,
timestamp, collector, and a grade for the source.

Attach it at capture time, in the moment, for every item. Why so insistent? Because provenance attached later,
from memory, is unreliable — the methodology skill says so in almost those words. A week from now you will not
remember which tool, which query, on which day produced a given hostname. If the record does not carry it, the
finding built on it cannot be defended.

Two more capture habits belong here:

- Capture originals before summarising anything. Keep the export, the page, the screenshot as it came. Your summary is an opinion about the
  original; the original is what a reviewer checks.
- Log dead ends and empty results. When a source that was expected to know something returns nothing, that absence is data — it bounds what
  an outsider can learn, which is often exactly the client's question.

## Entity resolution: deciding what is the same thing

> **The big idea:** A handle match alone is not identity, and a shared address is not common ownership.

<mark>Entity resolution</mark> sounds abstract. It is painfully concrete. Your merged list contains, let us say, a company
name spelled two ways, a domain registered through a privacy shield, three hostnames on one shared address,
and two public profiles using the same handle.

Which of these are the same thing? Which are different things wearing similar names? The methodology grades
match evidence like this:

| Match basis | Strength | Typical failure |
|---|---|---|
| Exact unique identifier | Strong | The identifier was reused or resold |
| Registry record | Strong | The record is stale, or shielded by privacy protection |
| Multiple weak markers together | Medium | Coincidence across common names |
| A single handle or name | Weak | Different people use the same handle |
| Stylistic similarity | Very weak | Imitation is cheap |
| Shared infrastructure | Weak to medium | Shared hosting puts strangers on one address |

Rules that keep you honest:

- Record the basis for every merge decision.
- Keep unmerging cheap: never destroy the source records when you merge them into an entity. If the merge turns out wrong, you must be able
  to take it apart.
- A person merge needs more than a name.
- When in doubt, keep entities separate and note the suspected link as unconfirmed.

Why does this deserve a whole section in a walkthrough? Because the two classic recon embarrassments both live
here.

The first is the false merge: two different people, or two unrelated tenants on shared hosting, fused into one
"entity" that then accumulates alarming-looking findings belonging to neither. A shared IP address — the
number a host answers to — is weak evidence of common ownership precisely because shared hosting puts
strangers together. The second is the false certainty about a person: treating a handle match as proof of
identity. Handles are reused, copied, and impersonated. The tooling skill's <mark>corroboration</mark> table is blunt — a
handle match alone is not identity; a public profile claim needs a direct view of the public page and matching
markers beyond the name.

Every discovery changes the next question — but only if the discoveries are about real entities. Entity
resolution is how you keep them real.


```diff
- A shared IP address proves common ownership.
+ A shared IP address is weak evidence of common ownership, because shared hosting puts strangers on one address.
```

## Second pass: structured enrichment with recon-ng

> **The big idea:** Depth in stages — run a module, review its table, then run the next.

Breadth gave you a merged, tagged, <mark>deduplicate</mark>d list. Now you need depth, in stages you can review.

That is <kbd>recon-ng</kbd>'s role. You create one workspace for this engagement — one, never shared across clients — and
add the companies and domains from the verified seeds.

Then you run modules in families, reviewing after each family before running the next:

- Domain-to-company modules answer "whose is this?" from a bare domain. Expect resellers and privacy shields to mask some owners; a masked
  answer is an answer about visibility, recorded as such.
- Company-to-domain modules answer "what else is registered to this legal entity?" Each new candidate domain is a scope question before it
  is a seed: subsidiaries may be out of scope.
- Host-harvesting modules gather subdomains with source tags attached.
- Contact-harvesting modules gather addresses and roles, where email discovery is approved. Expect generic mailboxes mixed in with personal
  ones, and sort them by relevance to the requirement — not by how interesting a person looks.
- Profile-harvesting modules surface usernames reused across public sites, where public profiles are in scope. Carry the entity-resolution
  warning with you: same handle, different person is common.
- Reporting modules export consistent tables at the end of a stage.

Why staged, reviewed execution instead of one big run? Because blind chains propagate one bad seed everywhere.

> [!TIP]
> Run a module, review its table, then run the next. A wrong company match caught after one module costs
> minutes. The same match discovered after six modules have built on it costs the whole branch.

Practical disciplines from the skill:

- Install and enable only the modules you will run. A smaller workbench is an auditable workbench.
- Add API keys through the framework's key store, and record which key belongs to whom and what its quota is. Keys never sit in plain text
  inside the project folder, and never appear in screenshots.
- Use the query interface to audit what the database actually holds before exporting anything. What you think you collected and what the
  workspace contains are two different claims; check the second.
- Back up the workspace before large module batches.
- Export after each stage, not only at the end, and note modules that failed, were rate-limited, or returned empty — with the reason where
  known.

Notice the pattern across both passes so far. Each stage ends with a reviewable artefact and a log of what did
not work. That is not overhead. That is what will let someone else replay your reasoning — and replayable
reasoning is the difference between evidence and trivia.

## Third pass: seeing relationships with Maltego

> **The big idea:** The graph serves the requirement — when a layer stops answering it, expansion stops.

Lists hide relationships. Graphs show them. You import verified entities — verified, not raw — into <kbd>Maltego</kbd>,
and expand the graph in small layers using transforms.

A transform is Maltego's name for a single step from one entity to related entities: from a domain to its DNS
records, from a domain to its registrant, from a company to its domains, from an email address to the public
affiliations attached to it. The discipline is in the pacing:

1. Start from verified seeds only.
2. Run transforms selectively on small entity sets — never on the whole graph at once.
3. Inspect each new layer before expanding further.
4. Prune dead ends, duplicates, and out-of-scope branches visibly, keeping a note of what was cut and why.
5. Highlight clusters: shared infrastructure, shared registrants, shared analytics identifiers — the small codes websites embed to measure their traffic, which, when shared
   across domains, can suggest common operation.
6. Export both the graph and the underlying entity list.
7. Save a graph version at each phase boundary.

Why prune visibly instead of deleting quietly? Because the cut branches are part of the reasoning.

A reviewer who can see "this branch was a namesake company, cut at this point for this reason" can trust the
branches that remain. A graph with no history of cuts claims a certainty nobody earned. Two warnings govern
all graph work.

First, distinguish observed links from inferred links — visually on the graph, and in the exported list. An
observed link is something a source stated. An inferred link is something you concluded.

Blending them turns your hypothesis into apparent fact for every later reader. Second, a dense graph is not a
strong graph.

Expanding until the picture is unreadable, then presenting its density as thoroughness, is named in the
tooling skill as a common mistake — because it is one. The graph serves the requirement. When a layer stops
answering the requirement, expansion stops. What the graph gives you, used this way, is the moment recon
becomes intelligence-shaped: the forgotten legacy domain sharing infrastructure with the main estate, the
cluster of lookalike registrations around a brand, the supplier whose public records name your client's
systems. Each cluster is a new, sharper question — and each must still survive verification before it may be
called a finding.

## Verification: where leads earn the name "finding"

> **The big idea:** Verification is what separates a claim you may report from a lead you may only mention as a lead.

By now you hold a processed, enriched, graphed set of candidate claims. Candidate is the operative word.

Verification is the phase that separates a claim you may report from a lead you may only mention as a lead.
The methodology's verification techniques, in plain words:

| Technique | Use it when | What success looks like | Watch out for |
|---|---|---|---|
| Independent corroboration | Any claim the report will lean on | Two unrelated sources agree | Sources copying each other is not corroboration |
| Primary source check | An aggregator's claim matters | The original record confirms it | The original may itself need interpretation |
| Timestamp triangulation | Currency is disputed | Records from different times bracket the event | Time zones and cached copies confuse sequences |
| Reverse lookup | An image or document's origin matters | An earlier occurrence is found | Metadata can be stripped or forged |
| Internal consistency | Only one source exists | The details cohere | Skilled fabrication also coheres |
| Adversarial check | A claim is conveniently good news | You can state what would disprove it, and you looked | Analysts resist disproving their own work |
| Circular reporting check | Many sources agree suspiciously neatly | You traced who cited whom | The origin may be one weak source, repeated |

The cross-tool corroboration table in the tooling skill makes the same point concretely:

| Claim | First source | Second source | Confidence rule |
|---|---|---|---|
| A subdomain exists | theHarvester | SpiderFoot or passive DNS | Two sources: medium confidence or higher |
| An email format pattern | recon-ng contacts | Published documents | A pattern needs three examples |
| Domain ownership | A Maltego transform | The registry record | The registry outranks aggregators |
| Shared infrastructure | The Maltego graph | Passive DNS history | A shared address alone is weak evidence |
| A public profile match | recon-ng profiles | A direct view of the public page | A handle match alone is not identity |
| A historical host | SpiderFoot | An archive or passive DNS | Label it historical, never current |

Three verification habits deserve emphasis. **Check currency on everything load-bearing.** Is this record
current, historical, or a stale cache entry? Reporting a decommissioned host as live exposure is one of the
commonest recon errors, and it is entirely a verification failure: the record was real, its date was ignored.

**Grade two things separately.** Source reliability — how much this kind of source can be trusted — and claim
<mark>confidence</mark> — how much this specific claim is supported — are different judgements. The tooling skill grades
sources from A, a <mark>primary</mark> current attributable source that can support a finding alone, down through B and C
to D, unclear origin, quarantined and never reported as fact, and F, contradicted by a better source,
discarded with the contradiction logged.

The methodology grades <mark>confidence</mark> in words:

| Level | Meaning | Report wording |
|---|---|---|
| High | Multiple strong sources, no contradiction | "We assess with high confidence…" |
| Medium | Plausible, partly corroborated | "We assess with medium confidence…" |
| Low | Single source or indirect inference | "Low confidence; treat as a lead…" |
| Unknown | Cannot be graded honestly | "We cannot assess…" |

> [!IMPORTANT]
> Never upgrade <mark>confidence</mark> to make a report sound stronger. That sentence is in the methodology skill, and it is
> the ethical centre of the whole workflow. A low- confidence statement that is honest is worth more than a firm
> claim that collapses under the client's first question.

**Downgrade or discard what cannot be verified — and record the downgrade.** The discarded leads go in the
report's limitations, with the searches that were run. Absence claims must name the search: "not found" states
which sources were checked, and when.


```mermaid
flowchart TD
    A["Lead from collection"]
    B["Check currency"]
    C["Corroborate with an independent source"]
    D{"Claim survives verification"}
    E["Grade confidence and report as a finding"]
    F["Downgrade to a lead, or discard and log it"]
    A --> B
    B --> C
    C --> D
    D -->|"Yes"| E
    D -->|"No"| F
```

### A short thinking exercise: watch a question evolve

The brief for this chapter promised you would see how each discovery changes the next question. Trace it once,
end to end, in the abstract:

1. The requirement asks: which domains do we expose?
2. Passive expansion returns a legacy-sounding subdomain among the routine ones. The question sharpens: is it current, or a historical record?
3. Timestamp checks show a certificate was issued recently. The question sharpens again: current, then — but is it ours, or a namesake on shared infrastructure?
4. Entity resolution, anchored on the registry record, confirms common ownership; shared hosting explains the unrelated neighbours. Next question: what does this host expose
   to an unauthenticated observer?
5. Passive sources describe the service; any step beyond description — connecting to it — is active, so the workflow pauses that branch for explicit approval or answers from
   passive evidence alone.
6. Verification corroborates the claim from a second, independent source, and grades it.
7. Only now does the claim enter analysis as a finding candidate, carrying its provenance with it.

No step in that chain is a tool feature. Every step is a question, asked in an order that keeps the answer
lawful, current, and defensible.

That order — not any tool — is the workflow.

## Analysis: answering the requirement, not admiring the data

> **The big idea:** A finding answers a question at a graded confidence — a tool count does not.

Analysis is where verified records become answers. The methodology's rules for this phase are strict, and each
exists because a real failure taught it:

- Answer each requirement from verified records only, citing the record set used.
- Apply at least one structured analysis technique to any high-impact judgement.
- State alternative explanations, and why they were set aside.
- Keep fact, assessment, and speculation visibly separate in your working notes.
- Have judgements peer-reviewed before reporting.

Structured techniques sound academic until you feel the failure they prevent. Two, briefly, in plain words:
**Competing hypotheses** means writing down more than one story that could explain the evidence, then scoring
each story against every record — including the records that embarrass your favourite story. It exists because
the first story an analyst invents tends to become the only story they test.

**Key assumptions check** means listing what your judgement silently depends on — "we assume this subsidiary
is in scope", "we assume this record is current" — and testing each assumption, because a judgement is only as
strong as its weakest unexamined assumption. The methodology also names the pitfalls to watch in your own
work, as signals with corrections:

| Pitfall | Signal in your work | Correction |
|---|---|---|
| Confirmation bias | Only supporting records are kept | Log disconfirming records too |
| Mirror imaging | The target is assumed to think like you | Use the target's own stated context |
| Availability bias | Recent items dominate | Weight by relevance, not recency |
| Anchoring | The first figure is never revised | Re-grade after the verification phase |
| Volume fallacy | A big count is treated as importance | Rank by decision impact |
| Persona certainty | A handle is treated as a person | Return to the entity-resolution rules |

Read the volume fallacy twice. "SpiderFoot found 400 events" is not a finding.

"Twelve current subdomains expose a legacy login page, corroborated by two sources" is a finding. The first
sentence reports that a tool ran. The second answers a question, at a graded confidence, in a form a decision
can rest on.

```diff
- "SpiderFoot found 400 events" is not a finding.
+ "Twelve current subdomains expose a legacy login page, corroborated by two sources" is a finding.
```

## Recording findings: Evidence → Finding → Path

> **The big idea:** Evidence without a finding is trivia, and a finding without evidence is an assertion.

Every reported item in both source skills follows one fixed chain. Learn it as a single unit: **Evidence →
Finding → Path**

- **Evidence** is the original record with its provenance: source, query, timestamp, collector, grade, and the preserved file, export, or
  screenshot.
- **Finding** is the verified statement the evidence supports, with its confidence and its corroboration.
- **Path** is the consequence: how this finding affects the decision, the exposure, or the risk in question — stated in proportion to the
  evidence, without exaggeration, and without performing the harm.

Why chain them together so rigidly? Because each link disciplines the next.

Evidence without a finding is trivia — a pile of true facts nobody can act on. A finding without evidence is
an assertion — it asks the reader to trust you instead of checking you.

A path without proportion becomes theatre — every forgotten subdomain narrated as an imminent breach, until
the client stops believing any of it. Evidence handling follows the same discipline:

| Element | Standard |
|---|---|
| Originals | Preserved unedited; analysis works on copies |
| Provenance | Source, query, time, and collector on every item |
| Grading | Source reliability and claim confidence kept separate |
| Storage | The agreed location only, access controlled |
| Sharing | The agreed audience, through the agreed channel only |
| Retention | A purge date set at planning, honoured at close |
| Chain log | Every transfer or export recorded |

Delivered exports are hashed — a hash being a short fingerprint computed from a file's contents, so any later
copy can be checked as identical or altered — and the hashes are listed in the report appendix. The report
itself follows a fixed shape in the methodology skill:

1. The requirement, restated exactly as approved.
2. The answer first: the judgement, with its confidence.
3. Findings, each with its Evidence → Finding → Path chain.
4. A method summary: sources, phases, tools, dates.
5. Gaps and limitations, stated plainly.
6. Alternative explanations considered.
7. Recommendations, or decision options.
8. An appendix: the evidence inventory, grades, hashes.

Writing standards ride on top: fact, assessment, and speculation are labelled and never blended in one
sentence; every number carries its source and date; personal data appears only where a finding requires it,
minimised to role and relevance. And then the unglamorous ending that proves the discipline was real:
dissemination only to the agreed audience through the agreed channel, retention and purge of working data on
schedule — with both actions logged. Data kept "just in case" past its purge date is not thoroughness. It is a
liability the client never agreed to carry.

## Handling people data: the minimisation rule

> **The big idea:** Public reachability is not a legal or ethical basis for collecting people data.

Recon about organisations inevitably brushes against recon about people, so both skills draw hard lines. The
defaults, from the tooling skill:

| Data item | Default handling |
|---|---|
| A published work email | Collect if in scope |
| A published role and title | Collect if relevant |
| A personal email | Do not collect, unless written authorisation names it |
| A personal social profile | Do not expand, unless in-scope public-persona work covers it |
| A home address or phone number | Never collect for reporting; if found, minimise it and flag it |
| Family or associate data | Never collect |

If a tool returns sensitive personal data outside the agreed purpose, the instruction is operational, not
aspirational: stop that module, minimise the record, and notify the engagement lead the same day. Why so
strict, when the data was "public anyway"?

> [!IMPORTANT]
> Because public reachability answers a technical question, not a legal or ethical one. Privacy law in most
> jurisdictions asks about lawful basis, purpose limitation, <mark>minimisation</mark>, accuracy, and retention — whether you
> had a reason, collected only what the reason needed, kept it accurate, and deleted it on schedule. "It was on
> the internet" is none of those. The methodology adds a matching restraint: the fact that something can be
> collected does not make its collection proportionate, lawful, or wise. Methodology includes deciding not to
> collect — and recording why. Refusals and self-imposed limits are part of the audit trail, not gaps in it.

## How recon output feeds the rest of an operation

> **The big idea:** Only the verified inventory flows downstream — never raw tool output.

A recon workflow does not end at its own report. Its verified footprint becomes the working map for everything
authorised to follow:

- **Scope for later testing phases** is drawn from the verified entity inventory — the domains, hosts, and contacts that survived
  deduplication, <mark>entity resolution</mark>, and verification — not from raw tool output.
- **Priorities** come from the findings' paths: the exposures with a realistic route to harm, on current records, at stated confidence, get
  attention before historical noise.
- **Questions nobody could answer** become the gap list: named unknowns, each with an owner and a note of what evidence would close it. Gap
  analysis is a methodology technique precisely because "what we still do not know" is an operational input, not an admission of failure.
- **The tooling appendix** — tools, versions, modules, sources, dates, quotas consumed — lets a later phase reproduce or extend a run
  instead of starting over, and lets a reviewer audit how any claim was produced.

Notice what does not flow downstream: uncorroborated leads dressed as findings, personal data beyond the
requirement, and any branch that paused on a scope question. The hand-off is clean because the workflow was
disciplined at every earlier gate.

## The same footprint, seen by a defender

> **The big idea:** A footprint is a surface that changes — defensive review is a workflow, not a one-off search.

Turn the picture around. Everything this workflow collected about the client, an unauthenticated stranger can
also collect — that is the definition of the material. So the methodology doubles as a defensive mirror, and
the defence notes in both skills read as a remediation programme:

- Run the same requirements method defensively. The output is a backlog: exposures to remove, restrict, monitor, or consciously accept, each
  with an owner.
- Publish with intent. Every public document, record, and profile should have an owner and a reason to exist.
- Publish less where people are concerned: role-based contact addresses instead of named personal mailboxes, no staff directories or
  internal naming hints on public pages.
- Keep registries accurate. Stale ownership data creates both risk and false intelligence — it misleads attackers less than it misleads
  everyone else.
- Keep DNS tidy. Records for dead services advertise abandoned attack surface.
- Watch certificate transparency for your own domains. Anything issued is publicly visible — including the subdomain someone spun up for a
  test and forgot.
- Register and monitor lookalike and legacy domains; forgotten domains are the most common surprise a Maltego graph produces.
- Monitor the primary sources about yourself — certificate logs, passive DNS, code indexes — rather than reacting to aggregator noise.
- Prepare staff guidance on public sharing, conference material, and social profiles; train people that posts, slides, and code commits are
  intelligence sources.
- Maintain an impersonation response process, and keep methodology-grade evidence for it; good provenance speeds up takedowns.
- Review third parties. Partners and suppliers publish information about you as well.
- Apply retention discipline internally: data you no longer publish is data no one can collect.
- Treat every defensive review as a new collection event with its own date. Footprints drift.

That last line is the defender's version of the whole chapter. A footprint is not a fact you learn once. It is
a surface that changes every time someone registers, publishes, deploys, or forgets something — which is why
both attacker-side recon and defender-side review are workflows, not one-off searches.

## Common mistakes, as a final checklist of warnings

> **The big idea:** Every mistake on this list is a step above, skipped.

The source skills end with mistake lists. Read them as the walkthrough's negative image — each one is a step
above, skipped:

- Starting collection before the requirement is written, then inventing a question to fit the data.
- Confusing a tool's maximum settings with a plan.
- Running every tool at full scope on day one and drowning the engagement in unreviewed data.
- Collecting because a source exists, not because a requirement needs it.
- Attaching provenance later, from memory.
- Merging entities on a name or handle alone.
- Treating a shared address as proof of common ownership.
- Letting two sources that copied each other count as corroboration.
- Forgetting that brute-force modes and some scan profiles are active, not passive.
- Mixing two engagements in one workspace or graph.
- Storing API keys in plain text, or in screenshots.
- Reporting raw counts instead of verified findings.
- Reporting historical records as current exposure.
- Expanding a graph until it is unreadable, then presenting density as thoroughness.
- Collecting personal data because a module returned it.
- Breaching a platform's terms because a tool made it one click away.
- Skipping peer review on the highest-impact judgement.
- Losing the negative results, so the next analyst repeats the same dead ends.
- Skipping the purge, and keeping working data indefinitely.

If you catch yourself mid-workflow doing any of these, you now know which phase to walk back to. That is what
a methodology is for: not to make the work slower, but to make its failures findable while they are still
cheap.

## Sources & further reading

> **The big idea:** The sources are this chapter's evidence trail — check them before trusting any claim in it.

- NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community
  Profile* (April 2025) — for how recon findings hand off into formal incident handling. DOI 10.6028/NIST.SP.800-61r3.
- Richards J. Heuer Jr., *Psychology of Intelligence Analysis* (CIA, 1999) — the origin of the structured techniques used here, including
  Analysis of Competing Hypotheses, and the classic treatment of confirmation bias and anchoring.
- Michael Bazzell, *Open Source Intelligence Techniques* — a widely used practitioner reference for OSINT source families and collection
  discipline; check the current edition, as sources and platform rules change frequently.
- The recon-ng project documentation (github.com/lanmaster53/recon-ng) — module system, workspace, and key-store behaviour for the framework
  used in the second pass.
- The theHarvester project documentation (github.com/laramies/theHarvester) — sources, modes, and output formats for the first-pass
  discovery tool.
- The SpiderFoot project documentation (github.com/smicallef/spiderfoot) — scan profiles, module selection, and correlation behaviour for
  the automated footprinting tool.
- Maltego documentation (Maltego Technologies) — entities, transforms, and graph handling for the link-analysis pass.
- Certificate Transparency — RFC 6962 and the public log ecosystem at crt.sh — the primary-source log family used for certificate-based
  discovery.
- Regulation (EU) 2016/679 (GDPR), Articles 5 and 6 — purpose limitation, data minimisation, and lawful basis, the privacy principles behind
  the people-data rules in this chapter.

**The full reference:** Everything in this walkthrough is drawn from, and checked against, [the OSINT
methodology skill](../../../Arsenal/recon/offensive-osint-methodology/SKILL.md) and its companion tooling skill
— the methodology skill is the full reference for requirements, verification, confidence language, and
reporting, including the complete self-check list to run before any methodological OSINT work is closed.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
