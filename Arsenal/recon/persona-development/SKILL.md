---
name: persona-development
description: Resource-development persona tradecraft for authorized red-team and adversary-emulation work — designing, backstopping, aging, operating, and retiring believable operator personas under MITRE ATT&CK TA0042. Use when an engagement needs a durable synthetic identity for social-engineering support or OSINT collection, or when you need to understand how defenders detect one.
---

# Persona Development

> A persona is not an account. It is a small, consistent, verifiable-looking life that an account happens to belong to — and it survives or dies on its weakest detail.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

> **The principle:** Persona development is the resource-development discipline of building a synthetic online identity that can withstand casual and motivated scrutiny for the duration of an authorized engagement.

It sits inside MITRE ATT&CK's Resource Development tactic (TA0042): the work of creating, purchasing, or compromising resources before they are used against a target. Within that tactic, persona work maps most directly to **T1585 Establish Accounts** — creating and cultivating accounts, including the persona development ATT&CK itself describes as "the development of public information, presence, history and appropriate affiliations" — and, at planning level, to **T1586 Compromise Accounts**, where an existing account's history and relationships are the resource instead of a freshly built identity.

This skill covers the full persona lifecycle as a process discipline: design, backstopping, photo sourcing, account establishment and aging,
behavioural consistency, operator OPSEC, active use, burn criteria, and retirement. It also covers the other side of the glass in equal depth — how
platforms and defenders detect synthetic personas — because a persona built without a working model of the detection stack is a persona built blind.

Two honesty notes before anything else:

1. **Platform verification specifics drift fast.** Phone verification, ID checks, liveness challenges, and risk-scoring thresholds change constantly
   and differ by region and account history. This skill describes the *categories* of hurdle and how to plan around them as of December 2026. Any
   specific claim about what a given platform demands today must be re-verified at engagement start; treat anything more granular than the categories
   here as perishable.
2. **Persona work is mostly process, not tooling.** There is no tool that makes a persona believable. Tools help with consistency checking, image
   forensics, and record-keeping. The craft is patience, internal consistency, and restraint.

| Field | Value |
| --- | --- |
| Slug | persona-development |
| Title | Persona Development |
| Level | Advanced |
| ATT&CK tactics | TA0042 Resource Development (primary); supports TA0043 Reconnaissance and TA0001 Initial Access delivery |
| Primary techniques | T1585 Establish Accounts (T1585.001 Social Media Accounts, T1585.002 Email Accounts, T1585.003 Cloud Accounts) |
| Planning-level context | T1586 Compromise Accounts (T1586.001/.002/.003), T1583 Acquire Infrastructure, T1584 Compromise Infrastructure, T1587 Develop Capabilities, T1588 Obtain Capabilities, T1608 Stage Capabilities, T1650 Acquire Access |
| Engagement types | Red team, adversary emulation, social-engineering assessment, OSINT collection support |

## When to use

Use this skill when:

- An authorized engagement's rules of engagement (RoE) permit social-engineering activity and the operation needs an identity that can initiate or
  sustain contact with target personnel — for example a recruiter, journalist, vendor, peer professional, or community member archetype.
- OSINT collection against in-scope targets requires an authenticated vantage point: viewing connection-gated profiles, joining professional groups,
  or following accounts that restrict content to approved followers.
- An adversary-emulation plan calls for emulating a named threat actor or actor class whose documented tradecraft includes cultivated personas (ATT&CK
  records multiple groups using T1585.001 for exactly this), and the emulation must be faithful rather than theatrical.
- A long-running engagement needs identity continuity across weeks or months, where a throwaway account created the same morning would fail the
  target's — or the platform's — most basic plausibility checks.
- You are on the defensive side and need to understand persona construction well enough to detect it: threat hunting for synthetic identities aimed at
  your organization, or assessing your own staff's exposure to persona-based approach.

Do **not** use this skill when:

- The engagement does not explicitly authorize social engineering or persona use. Silence in the RoE is not permission.
- The objective can be met without a persona. Personas are expensive, slow, and fragile; a pretext delivered from an engagement-owned domain or a
  client's own test account is often the better tool.
- The intended use is harassment, stalking, romance or financial fraud, evading a ban imposed on you personally, astroturfing, influence operations
  against the general public, or any contact with people outside engagement scope. Those are not edge cases of this discipline; they are different
  activities entirely, and this library does not cover them.
- The persona would need to impersonate a specific, real, living private individual. Impersonation of real people is a hard boundary in this skill
  (see Authorization & scope). Fictional composites and clearly engagement-owned archetypes are the working material.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Persona work touches real platforms, real communities, and sometimes real people who are not the client. That makes the authorization gate here heavier than for most technical skills in this library. All of the following must be true before any persona is created:

- **Documented engagement authorization.** A signed statement of work or RoE that names social engineering (or adversary emulation including persona
  use) as an in-scope activity, names the target organization and the classes of personnel who may be contacted, and names the platforms or channels
  that may be used. Verbal assurance is not authorization.
- **A defined objective per persona.** Each persona exists to support a specific engagement objective (a collection requirement, a delivery channel,
  an emulation requirement). "Might be useful later" is not an objective and produces unbounded, unauditable identities.
- **Named approver.** A client-side or engagement-lead approver who has seen the persona's design brief — archetype, backstory outline, intended
  targets of contact, and intended actions — and approved it before account creation.
- **Data-handling rules agreed in advance.** What personal data the persona may collect about in-scope individuals, where it is stored, who can access
  it, and when it is destroyed. Persona-driven OSINT collects real people's information; treat it with the same controls as any other engagement data.
- **Stop conditions.** Pre-agreed triggers that end persona activity immediately: contact from law enforcement or platform trust-and-safety teams, a
  target expressing distress, discovery that a contact is a minor, or any request from the client.

Hard boundaries that authorization cannot waive:

- **No harassment, stalking, or intimidation** of any person, in or out of scope.
- **No impersonation of real private individuals.** Do not build a persona that is a specific real person's name, photo, and biography. (Emulating a
  *role* — "a recruiter at a plausible agency" — is different from cloning a person.)
- **No sexual or romantic pretexts involving real emotional manipulation of targets** unless the RoE addresses this explicitly and in detail; most
  professional RoEs exclude it, and this skill assumes exclusion by default.
- **No contact with minors**, and immediate disengagement if a contact turns out to be one.
- **No use of compromised accounts belonging to real people** (the operational side of T1586) outside a tightly scoped emulation where the account is
  engagement-owned or the owner has consented in writing. In real engagements, T1586 is almost always a *detection and emulation-planning* topic, not
  an action: you plan how the emulated actor would use a compromised account, and you simulate the effect with accounts you control.
- **Platform terms of service, stated honestly.** Operating a synthetic persona violates the terms of service of most major social and professional
  platforms, which generally require accounts to represent real people under their real identities. Authorization from your client does not change the
  platform's terms, and this skill will not pretend otherwise. The engagement accepts the consequences: accounts may be suspended at any time, work
  product tied to them may be lost, and the client should be briefed that persona loss to platform enforcement is a normal operational risk, not an
  anomaly. Some platforms offer legitimate alternatives for specific use cases (researcher access, brand or organization pages, test accounts); check
  for them before defaulting to a synthetic identity.
- **Jurisdiction.** Impersonation, fraud, computer-misuse, and privacy law vary by jurisdiction and can apply to the operator personally. The
  engagement's legal review — not this skill — is the authority on what is lawful where you operate.

> [!WARNING]
> If any element of the gate cannot be satisfied, the correct action is to stop and escalate to the engagement lead, not to narrow the persona's ambitions quietly and proceed.

## Workflow

```mermaid
flowchart LR
    A["1 · Authorization and design brief"] --> B["2 · Persona design"] --> C["3 · Backstopping"] --> D["4 · Account establishment"] --> E["5 · Aging and warm-up"] --> F["6 · Pre-engagement verification (red-team your own persona)"] --> G["7 · Active use"] --> H["8 · Burn assessment and retirement"]
```

Persona work runs in eight phases. Skipping phases is how personas die young: most platform and target-side detections exploit gaps left by rushing
phases 2–4.

### Phase 0 — Authorization and design brief

Confirm the authorization gate above. Write the design brief: engagement objective, archetype, target audience, platforms required, expected lifetime,
data the persona may collect, approver, stop conditions. No accounts exist yet.

### Phase 1 — Persona design

Define the identity on paper (well, in the persona dossier — see Evidence & reporting): demographics, occupation, geography, backstory, voice,
knowledge boundaries, and the consistency rules every later artefact must obey. Design is covered in depth in the next section.

### Phase 2 — Backstopping

Create the supporting artefacts that make the design discoverable and corroborable: the employment trace, the content history, the social graph seeds,
the small web footprint a person of this archetype would plausibly have. Nothing is public-facing yet beyond what the phase requires.

### Phase 3 — Account establishment

Create accounts in dependency order (anchor email first, then the platforms that verify against it), completing each platform's verification hurdles
as they exist at that moment. Record every artefact created, with dates, in the dossier.

### Phase 4 — Aging and warm-up

Operate the persona at low intensity doing ordinary, archetype-appropriate things: posting, following, joining, reacting — building the age, history,
and graph position that new accounts lack. Duration is set by the engagement timeline and the scrutiny the persona must survive; see the aging
section.

### Phase 5 — Pre-engagement verification (red-team your own persona)

Attack your own persona the way a suspicious target or a defender would: reverse-image-search the photos, search the name, read the timeline for
contradictions, check the graph for synthetic patterns. Fix or retire what fails. This phase is not optional polish; it is the quality gate.

### Phase 6 — Active use

Execute the engagement objective: OSINT collection from the persona's vantage point, and/or social-engineering contact within the RoE. Every action is
logged against the dossier. Behavioural consistency rules apply at full strictness.

### Phase 7 — Burn assessment and retirement

Continuously assess burn indicators (see Lifecycle). On burn, on objective completion, or on engagement end: retire deliberately — preserve evidence
for reporting, then decommission accounts and infrastructure per the data-handling rules agreed in Phase 0.

## Persona design

Design is where believability is decided. A persona fails design when it is built around what the operator finds interesting instead of what the
target audience finds unremarkable.

### Start from the audience, not the operator

The persona exists to be *uninteresting* to a specific audience: the people it must approach or observe. Define that audience first — their industry,
seniority, geography, platform habits — then choose an archetype that audience encounters routinely and ignores reflexively. Recruiter, vendor account
manager, trade journalist, conference organizer, peer practitioner, alumni-network member: the right archetype is the one whose approach requires no
explanation.

### Demographics: plausible, specific, and boring

- **Name.** Common in the persona's stated culture and generation, neither celebrity-adjacent nor vanishingly rare. Check that the name does not
  belong to a findable real person in the same field and city — collision with a real namesake invites the worst kind of scrutiny. Also search the
  exact name in quotes before committing: if the only results are name-generator sites, the combination may read as synthetic to a careful checker.
- **Age and generation markers.** Age determines education dates, career length, cultural references, slang, and technology habits. Derive every date
  in the backstory from one birth year and keep that arithmetic consistent forever.
- **Geography.** One primary location, lived in for a plausible duration, with the local knowledge that implies: weather, transport, local sports and
  news, regional spelling and idiom. A persona that claims a city it cannot discuss fails the first curious conversation.
- **Languages.** Only claim languages the operator can actually sustain in live conversation at the claimed level. A persona that "grew up bilingual"
  but cannot banter in the second language is a contradiction waiting for a witness.

### Occupation: the load-bearing wall

Occupation carries more verification weight than any other attribute, because professional platforms and professional targets check it first.

- Choose a role the operator understands well enough to discuss credibly: current tools, current frustrations, industry gossip, career ladder. Shallow
  occupational knowledge is the most common cause of live-conversation failure.
- Prefer roles at organizations that are real in type but where the specific employment claim is hard to falsify quickly — and never claim employment
  at the *target* organization or at a real named company where a directory check or one message to a real employee exposes the claim. Claiming a real
  employer also drags a non-consenting third party into the engagement; many RoEs forbid it outright. Fictional-but-plausible employers, or genuinely
  engagement-owned entities, are the standard solution.
- Build a career history with realistic pacing: no 24-year-old "VP of Engineering with 15 years of leadership experience." Promotions, gaps, and job
  changes should match the stated age and industry norms.
- Decide what the persona does *not* know. A real person's knowledge has edges. A persona that can discuss everything the operator can discuss —
  across the operator's whole skill set — has the operator's silhouette, not its own.

### Backstory consistency

Write the backstory as a timeline, not a paragraph: birth year, education with dates and institutions of the right type, each job with start/end
dates, moves between cities with reasons, and the handful of life events the persona might mention in conversation. Rules:

- **Every public artefact must be derivable from the timeline.** If a post, profile field, or photo caption contradicts the timeline, the artefact is
  wrong, not the timeline.
- **Depth where scrutiny goes, silence elsewhere.** Targets check employment, education, location, and connections. They rarely check childhood
  details. Overbuilding the un-checked layers wastes effort and adds contradiction surface; underbuilding the checked layers is fatal.
- **Decide the persona's opinions and texture.** Recurring interests, a recognizable posting voice, mild preferences and pet peeves. Texture is what
  makes a timeline read as a person; it is also where operators leak themselves, so texture should be chosen deliberately, not improvised per session.
- **One source of truth.** The dossier holds the canonical facts. Operators never improvise new biographical facts in live interaction; if a target
  asks something the dossier does not cover, the persona answers vaguely, defers, or the operator pauses and extends the dossier before answering.

### What the persona is for shapes what it must be

A collection-only persona (OSINT vantage point) needs graph position and plausibility under profile review, but may never speak. A contact persona
needs conversational depth and occupational credibility. An emulation persona needs fidelity to the emulated actor's documented patterns. Do not build
one persona to all three standards by default — cost and exposure grow with each — and do not let a collection persona drift into contact work it was
not designed or approved for.

## Backstopping

Backstopping is the set of supporting artefacts that make a persona corroborable when someone looks. The term comes from intelligence tradecraft,
where a cover identity is "backstopped" by records and traces that check out. For an online persona, a motivated checker — a suspicious target, a
platform integrity team, a defender — will typically look for four things: an employment trace, a social graph, a content history, and a general web
footprint. The persona needs *something* plausible in each category, at a depth proportionate to the scrutiny it will face.

### Employment traces

- A professional-platform profile whose employment section matches the dossier timeline exactly: titles, organizations, dates, locations.
- Where the archetype implies one, a footprint at the employer's scale: the persona appears in the kinds of places employees appear (professional
  group memberships, event attendee lists the engagement legitimately controls, comment history on industry content). Fabricating presence on a real
  employer's own systems or pages crosses into impersonation of that organization and is out of bounds; keep the trace on surfaces the engagement
  controls or on open professional platforms.
- Consistency between the claimed employer's size, industry, and geography and the persona's graph: a claimed employee of a 40-person firm whose
  connections are all at unrelated multinationals reads wrong.

### Social graph

A real account's connections accumulate over years, cluster around schools, employers, cities, and interests, and include many people who never
interact publicly. A synthetic graph usually fails on shape, not size:

- **Clustering.** Connections should cluster the way the backstory predicts — around the claimed city, industry, and education — with a realistic
  minority of outliers (the random conference contact, the old school friend in another field).
- **Reciprocity and texture.** Some connections interact with the persona's content; most do not. A graph where every connection engages with every
  post is a signature, not a success.
- **Growth shape.** Real graphs grow in bursts (new job, new city, conference) and plateaus. Perfectly linear growth, or 400 connections in the first
  week, is a platform-detection staple.
- **Second-degree plausibility.** Sophisticated checkers look at who the persona's connections are connected to. A graph of otherwise-unconnected
  accounts that only interconnect through your personas is a cluster waiting to be mapped — this is also an OPSEC failure (see OPSEC separation).

Building graph position honestly takes time, which is why aging (below) is a phase and not a suggestion. Engagement-controlled supporting accounts can
seed a graph, but a graph composed mainly of your own sockpuppets is detectable as a closed cluster and contaminates every persona in it.

### Content history

- A posting history that predates any target contact by a comfortable margin, on topics the archetype would post about, in the persona's voice.
- A realistic ratio: most real users post rarely and react often. A persona whose feed is a polished content calendar reads as a marketing account or
  a fabrication.
- History must age *with* the persona: opinions, employers, and life details in old posts must match what the timeline says was true then, not what is
  true now. Backdating content into a period where the claimed facts differ is a common self-inflicted contradiction.
- Photos, check-ins, and life-event posts are high-value texture and high-risk artefacts: each one is a checkable claim. Use sparingly, keep them
  consistent with the timeline and geography, and see the photo section before using any image of a person.

### General web footprint

People of most professional archetypes leave small traces across the open web: a comment on a trade article, a forum account, a review, a race result,
a mention in a community roundup. A persona with a presence on exactly one platform and zero results everywhere else is thin. A modest footprint on
surfaces the engagement controls — a simple personal or professional site on engagement-owned infrastructure (T1583 territory), a long-lived forum or
community account, a code or portfolio presence if the archetype implies one — adds corroboration depth. Each additional surface is also an additional
consistency obligation and an additional OPSEC surface; add footprints the archetype *requires*, not every footprint you can think of.

### The backstopping budget

Backstopping effort should be proportional to expected scrutiny:

| Expected scrutiny | Typical engagement | Backstopping depth |
| --- | --- | --- |
| Low — profile viewed briefly by busy targets | Short SE assessment, collection vantage | Coherent profile, modest history, small plausible graph |
| Medium — targets may search the name, view history | Longer SE campaign, group infiltration for OSINT | Employment trace, footprint on 2–3 surfaces, months of content |
| High — dedicated defender or platform review likely | Adversary emulation of a persona-driven actor | Full dossier discipline, pre-engagement self-red-team (Phase 5), long aging runway |

Underbuilding for the scrutiny level wastes the engagement; overbuilding for a low-scrutiny task wastes budget and adds exposure. Record the chosen
level in the design brief so the client knows what they paid for and what they did not.

## Photo sourcing and the detection problem

The profile photo is the single most checked artefact a persona owns, and the single most common cause of persona death. Treat it as a forensic
problem, because that is how platforms and defenders treat it. This section is written at methodology level deliberately: it describes the options,
their known failure modes, and the honest trade-offs.

### Option 1 — Stolen or scraped photos of real people: do not use

Taking a real person's photographs — from social media, stock outtakes, dating profiles, or anywhere else — and presenting them as the persona is:

- **Ethically and usually contractually out of bounds.** It conscripts a real, non-consenting person into your engagement; if the persona misbehaves
  or is exposed, the reputational damage lands on them. Most professional RoEs prohibit it, and this skill does.
- **Operationally fragile anyway.** A real person's photos are reverse-image searchable. Reverse image search (Google Lens, TinEye, Yandex's image
  search, and similar services) routinely resolves a scraped photo to the real person's real profiles in seconds, and "your photo is my cousin / a
  model / you, three years ago, in another country" is an unrecoverable contradiction. Cropping, flipping, filtering, and recompressing do not
  reliably defeat modern perceptual matching, and the attempt itself signals intent.

### Option 2 — AI-generated faces

Generative models can produce photorealistic faces of people who do not exist, which removes the real-victim problem and the exact-match
reverse-search problem. This is the approach most current persona tradecraft discussions centre on, and it has its own well-documented detection
surface. Known tells, at the level the detection literature and platform-integrity reporting discuss them:

- **Anatomical and structural artefacts.** Asymmetric or malformed earrings and glasses, irregular teeth, ears that do not match, hair that merges
  into background or clothing, incoherent background figures and text. These artefacts shrink with each model generation but have not vanished, and a
  careful human checker zooms in exactly where models are weakest.
- **Statistical fingerprints.** Generated images carry distributional traces of the generator — in frequency-domain characteristics, noise patterns,
  and metadata absence — that purpose-built detectors are trained to find. A photo with no camera metadata is normal for a platform-processed upload;
  a *set* of photos that all share a generator's fingerprint is a pattern.
- **The one-photo problem.** A persona needs more than one image over its life: different settings, ages, angles. Generating multiple images of the
  *same* non-existent person, consistent across all of them, is substantially harder than generating one good portrait, and inconsistency between a
  persona's photos is itself a tell. Identity-preserving generation helps and also deepens the fingerprint problem.
- **Too-perfect presentation.** Studio-clean, centred, front-facing portraits resemble the training distribution of face generators more than they
  resemble how real people actually appear in profile photos — candid framing, imperfect light, other people cropped out. Experienced OSINT
  practitioners flag "generator-look" portraits on sight; this is now a standard check in open-source investigations of inauthentic accounts.
- **Provenance signals.** The ecosystem is moving toward content credentials and provenance standards (C2PA-style signing) and platform-side labelling
  of AI-generated media. As of December 2026 adoption is uneven, but the direction is fixed: generated imagery will become *easier* to attribute over
  time, not harder. A persona built on generated photos has a detection half-life.

### Option 3 — Licensed stock and model-released imagery

Stock photography with a model release solves the consent problem on the licensor's side, but stock faces are heavily reused and reverse-searchable to
the stock catalogue itself — "your headshot is the third result for 'business woman smiling, stock photo'" is nearly as fatal as a real-person match.
Some engagements accept this for low-scrutiny collection personas; for anything that must survive a deliberate check, stock is weak.

### Option 4 — No face, or the engagement's own face

- **Non-face avatars** (logos, initials, artwork, objects) are normal in some communities and professions and abnormal in others. On professional
  networking platforms a faceless profile draws exactly the scepticism the persona exists to avoid; in some technical and hobbyist communities it
  draws none. Match the community norm.
- **A consenting team member's photos**, used with written consent and full knowledge of the exposure, remain the most robust option where the RoE
  permits: real camera metadata lineage, natural multi-photo consistency, no reverse-search collision with a stranger's life. The cost is real
  personal exposure for that team member if the persona is burned, which is why consent must be informed and the burn plan must consider them.

### Working rules for persona imagery

1. Decide the photo strategy in the design brief, with the approver aware of which option was chosen and why.
2. Run every candidate image through reverse image search *yourself* before use, on more than one engine, and record the results in the dossier.
3. Assume any image will eventually be checked by a better detector than the one that exists today. If the engagement cannot survive the photo being
   identified as synthetic, the persona design — not the photo — is the problem; escalate and redesign.
4. Keep the number of published photos small. Every additional photo is additional forensic surface and an additional consistency obligation.

## Account establishment and aging

### Establishment order

Accounts depend on each other. A workable dependency order:

1. **Anchor email account** (T1585.002). Everything else verifies against, recovers to, or is discovered through this address, so it is created first,
   on engagement-controlled infrastructure or a mainstream provider as the design requires, with its own recovery options under operator control. The
   address itself should match the persona's naming pattern and contain no operator or engagement identifiers.
2. **Voice/phone capability**, if the design requires one and the RoE permits it, arranged through legitimate engagement channels. Phone numbers are a
   verification anchor and a correlation anchor at the same time; treat the number as part of the persona's identity record in the dossier.
3. **Primary platform accounts** (T1585.001) in order of importance to the objective, created from the persona's dedicated environment (see OPSEC).
4. **Secondary and footprint accounts** (communities, forums, portfolio or cloud services — T1585.003 where relevant) as the backstopping plan
   requires.

Create accounts in a human-plausible sequence over days, not in a single sitting. A burst of same-hour registrations across five platforms, all from
one environment, is both a platform risk-signal and a correlation gift to anyone who later obtains logs from more than one service.

### Verification hurdles — categories, as of December 2026

Platforms verify new accounts with combinations of the following. The categories are stable; the exact triggers, thresholds, and sequences are not,
and change without announcement. Verify the current reality for each platform at engagement start and record what you actually encountered in the
dossier.

- **Email verification.** Near-universal and trivially satisfied by the anchor email. Some providers score the email domain and address age as risk
  inputs.
- **Phone verification (SMS or voice OTP).** Common at registration on social platforms, and commonly re-triggered by "suspicious" activity later:
  rapid friending, first direct messages, login from a new environment. VoIP and virtual numbers are widely screened against number-range databases,
  and numbers flagged as non-mobile or recycled are frequently rejected or treated as a risk signal. Plan for the possibility that the persona needs a
  number that survives re-verification months later, not just day one — losing the number can mean losing the account.
- **Behavioural and environmental risk scoring.** The least visible and most consequential hurdle. Platforms score registration and early activity
  using device and browser fingerprints, IP reputation and type (datacenter and known VPN ranges score poorly), typing and navigation patterns, and
  velocity signals. There is no checklist to pass; the practical implication is that the persona's environment should be stable, residential-looking
  in the ordinary course of the operator's authorized infrastructure arrangements, and behaviourally unhurried. (This skill describes the scoring's
  existence and inputs at the level platforms and researchers publicly document; engineering around a specific platform's anti-abuse internals is
  outside its scope.)
- **CAPTCHA and interactive challenges.** Routine at registration and under risk triggers. Solve them as the operator, normally, in the persona's own
  session — challenge-solving services introduce third parties into the persona's provenance and are a contamination risk.
- **Identity verification (document ID, selfie/liveness).** Increasingly required for specific capabilities rather than basic registration: financial
  features, advertising, marketplace selling, some professional-platform trust badges, age-gated features, and account recovery after a lockout. A
  synthetic persona by definition cannot pass a genuine document check as itself. The planning consequence is hard and simple: **scope the persona's
  mission to capabilities that do not require identity verification**, or use an engagement structure (client-owned test accounts, platform researcher
  programmes) that provides verified status legitimately. Forging or altering identity documents is fraud in most jurisdictions and is categorically
  out of scope for this library.
- **Social verification.** Some platforms unlock trust through graph signals: confirmations by established accounts, membership of verified
  organizations, or vouching mechanics. These cannot be rushed; they are a function of the aging phase.

### Aging and warm-up

Aging is the deliberate passage of operated time between establishment and active use. What aging actually buys:

- **Account age itself**, which is a displayed attribute on many platforms and a risk-model input on nearly all of them. There is no substitute and no
  shortcut; a persona needed in three months must be started now.
- **A content and interaction history** that accumulates naturally instead of being backfilled in a burst.
- **Graph position**: connections, group memberships, and follows acquired at human pace, including the rejections and non-responses real accounts
  get.
- **Platform trust**: the gradual cessation of new-account restrictions (message limits, challenge frequency) that platforms impose early.

Warm-up activity should be *the persona living its ordinary life*: reading and reacting to its feed, posting archetype-typical content at the cadence
set in the design, joining the groups it would join, having the small interactions it would have. Two disciplines matter:

- **Cadence realism.** A few sessions a week at persona-plausible hours beat a daily burst at operator-convenient hours. Warm-up that only happens at
  14:00 operator time on weekdays builds a behavioural fingerprint (see next section).
- **No target contact during warm-up** unless the design brief explicitly plans a long cultivation. Warm-up is for plausibility, not progress; the
  temptation to "get ahead" by early outreach burns personas before they are ready and creates engagement records out of sequence.

Minimum viable aging is a function of scrutiny (see the backstopping budget table). For low-scrutiny collection personas, weeks may suffice. For
personas that must survive a motivated check or carry a live social-engineering approach, plan in months and tell the client so in the design brief —
a client who needs a credible persona next week needs to be told that what they can have next week is a thin one, with the risk stated plainly.

## Behavioural consistency

Platforms and targets rarely catch personas on a single dramatic error. They catch them on accumulated small inconsistencies between what the persona
claims to be and how the account behaves.

### Timezone and activity rhythm

- The persona's activity should cluster in the waking hours of its claimed timezone, with weekends, holidays, and the irregularities of a real
  schedule. Perfect regularity is itself a signal; total disregard for the claimed timezone is a bigger one.
- Public holidays in the persona's claimed country are high-value realism: quiet on the days its city is quiet, present on the days it is not.
- Operators working across timezones should schedule persona sessions against the *persona's* clock, using tooling reminders if needed, and the
  dossier should record the persona's timezone discipline explicitly so any operator can maintain it.

### Language and voice

- Spelling conventions, punctuation habits, formality level, emoji and abbreviation use, and typical post length form a voice. Define it in the
  dossier with a few example posts written at design time, and write *to* it.
- The persona's language proficiency is fixed at design time. An operator having a fluent day must not upgrade the persona's grammar beyond its
  established level, and a tired operator must not let it collapse below it.
- Regional and generational markers (units, date formats, slang, cultural references) must match the claimed origin and age — and must not match the
  *operator's* origin when the two differ.

### Posting cadence and content mix

- Set a baseline cadence at design time (for example: reacts most days it is active, posts original content a few times a month, shares others'
  content in between — adjusted to the archetype; some professions post constantly, most barely post at all).
- Content mix should reflect a life, not a campaign: mostly professional or community material for a professional persona, with the occasional
  personal texture the archetype permits. A feed that is 100% on-mission content is a detection feature.
- Never let engagement urgency deform cadence. Tripling posting volume the week before an approach is visible in the account's own history to anyone
  who scrolls.

### Knowledge and interaction consistency

- The persona knows what its backstory teaches and is ignorant of the rest. In conversation, it should ask the naive question its archetype would ask
  and fail to recognize the insider detail it would not know — including details the operator knows well.
- Opinions expressed must not contradict earlier ones without the kind of explanation real people give. The dossier's record of public statements (see
  Evidence & reporting) exists precisely so a second operator — or the same operator in month three — can check before speaking.
- If multiple operators run one persona (sometimes necessary on long engagements), the dossier and a handover note are mandatory, sessions are logged,
  and voice drift between operators is reviewed periodically. If one operator runs multiple personas, the reverse discipline applies: no shared
  phrases, no shared opinions, no shared schedule (see OPSEC).

## OPSEC separation

A persona is only as separate from its operator as the operator's discipline makes it. Cross-contamination — any observable link between persona and
operator, or between two personas — is the failure mode that ends engagements and, in the worst case, attributes an operation to a real person or
firm.

### Infrastructure separation

- **Dedicated environment per persona**: a separate browser profile at minimum, and for anything beyond low-scrutiny work a dedicated virtual machine
  or device profile, with its own cookies, cache, fonts, and fingerprint surface. Personas never share a browser profile with the operator's real
  identity or with each other.
- **Network separation**: the persona's traffic exits through infrastructure assigned to that persona and used by nothing else, geographically
  coherent with the persona's claimed location. The operator's home or office connection never touches a persona account; a persona's connection never
  touches operator accounts. One slip — one login from the wrong network — is permanently recorded in platform logs and cannot be undone.
- **Contact-point separation**: the persona's email, phone, and recovery options belong to the persona alone. A recovery email or phone that links
  back to the operator or to another persona collapses the separation at the exact moment it is used.
- **Financial separation**: any paid artefact (a domain, a premium tier) is paid through engagement channels designated for that persona, never the
  operator's personal payment instruments.
- **Artefact separation**: files, images, and documents posted by the persona are created or sanitized inside the persona's environment. Document
  metadata (author names, software IDs, device names in image EXIF) is a classic contamination channel: a photo posted by the persona that carries the
  operator's phone model and GPS coordinates is a self-own of the first order. Strip and inspect metadata before anything crosses into the persona
  environment.

### Behavioural separation

- Personas operated by the same person must not like, follow, share, or amplify each other unless the design brief deliberately builds a connected
  cluster and accepts its detection profile (see the social graph section).
- Identical or near-identical content posted by two personas — same link, same comment, same minute — is a coordination signature that platform
  integrity teams and open-source investigators both look for.
- Operator knowledge must not leak through the persona: the persona does not know the operator's employer, clients, city, or other personas, and
  cannot be led into revealing them in conversation.
- Keep persona work inside persona sessions. Research for the persona done from the operator's real accounts (searching the target's name while logged
  in as yourself, viewing their profile from your own account) creates "people also viewed" and suggestion-graph links that quietly connect the
  operator to the operation.

### Compartmentation records

Separation is maintained in the dossier: for each persona, the environments, networks, accounts, numbers, and payment channels assigned to it, and a
list of confirmed or suspected contamination events with dates. A contamination event does not automatically kill a persona, but an *unrecorded* one
removes the ability to judge whether the persona is still safe to use.

## Techniques

The techniques below are the reusable moves of the discipline. They compose the workflow phases above; none of them is a standalone trick.

### T1 — Archetype-first design

Choose the persona's archetype from the target audience's everyday environment before choosing any attribute of the persona itself. Write down the
three questions the audience will subconsciously ask — *Do I know this kind of person? Does their story hang together? Do I care?* — and design until
the answers are "yes, yes, and no."

### T2 — Single-timeline derivation

Derive every dated claim (education, employment, moves, account creation order) from one master timeline in the dossier. Any artefact that cannot be
derived from the timeline is not created. The checker in the deep-dive below mechanizes the arithmetic half of this rule.

### T3 — Layered backstopping

Build corroboration in the order a checker looks for it: employment trace, then social graph, then content history, then general footprint. Stop when
the expected-scrutiny level for the engagement is met; additional layers past that point add exposure faster than they add credibility.

### T4 — Reverse-search self-audit

Before any image, name, username, or distinctive phrase goes public, search for it yourself: reverse image search on multiple engines, exact-match web
search on the name and username, and a search for the persona's claimed employer plus name. Record results in the dossier with dates. Repeat after any
major artefact change and before active use (Phase 5).

### T5 — Dependency-ordered establishment

Create accounts in dependency order (anchor email → verification anchors → primary platforms → footprint accounts), spaced over days, each from the
persona's dedicated environment, logging every creation in the dossier with the verification hurdles actually encountered.

### T6 — Low-and-slow warm-up

Operate the persona at ordinary cadence doing ordinary things for the full aging period set in the design brief. Measure warm-up by the absence of
platform friction (challenges, limits, warnings trending down) and by graph growth shape, not by volume of activity.

### T7 — Voice-locked operation

Write only from the dossier's voice profile. Before sending anything consequential, re-read the persona's last several public posts and the dossier's
record of prior statements. If the draft sounds like the operator, rewrite it until it sounds like the persona.

### T8 — Burn-signal monitoring

During active use, watch continuously for the burn indicators listed in the lifecycle section. Assign the assessment to a named operator; "we would
have noticed" is not a monitoring plan.

### T9 — Deliberate retirement

End personas on purpose: final evidence capture, then account and infrastructure decommissioning per the Phase 0 data-handling rules, then a dossier
closure entry recording lifetime, objectives served, burn status, and lessons. A persona abandoned mid-air remains a live, unattributable-to-you
identity that can be hijacked, rediscovered, or misattributed later.

## Deep dive: the persona dossier and consistency checking

The dossier is the persona's single source of truth and the engagement's audit record. A complete dossier contains:

- Design brief and authorization reference (engagement ID, approver, RoE clauses relied on).
- Master timeline and all canonical facts (name, birth year, locations, education, employment history, languages, voice profile with examples).
- Artefact register: every account, with platform, handle, creation date, verification hurdles encountered, and assigned environment/network.
- Photo register: every image used, its source category (see photo section), reverse-search audit results and dates.
- Statement log: consequential public statements and claims made in interaction, dated, so later statements can be checked against them.
- Contact log: every target interaction, with date, channel, and outcome.
- Contamination and incident log.
- Burn assessment notes and, at closure, the retirement record.

Consistency checking is partly judgement and partly arithmetic, and the arithmetic half can and should be mechanized. The following is a real, working
Python checker (standard library only) that validates a dossier timeline expressed as JSON: it derives ages at each life event from the birth year and
flags the classic impossibilities — a degree finished before the plausible age, a job that starts before the previous one ends without an overlap
note, a career that begins before adulthood.

```python
#!/usr/bin/env python3
"""Persona timeline consistency checker (stdlib only).

Reads a dossier timeline as JSON and flags date arithmetic problems.
Expected input shape:
{
  "birth_year": 1990,
  "events": [
    {"label": "BSc completed", "type": "education", "start": 2008, "end": 2012},
    {"label": "Analyst, Firm A", "type": "job", "start": 2012, "end": 2016},
    {"label": "Senior Analyst, Firm B", "type": "job", "start": 2016, "end": null}
  ]
}
Usage: python3 persona_timeline_check.py dossier_timeline.json
Exit code 0 = no findings, 1 = findings present.
"""
import json
import sys

MIN_AGE = {"education": 16, "job": 14, "move": 0, "other": 0}


def check(timeline):
    findings = []
    birth = timeline["birth_year"]
    events = sorted(timeline["events"], key=lambda e: e["start"])
    jobs = [e for e in events if e["type"] == "job"]

    for e in events:
        age_at_start = e["start"] - birth
        minimum = MIN_AGE.get(e["type"], 0)
        if age_at_start < minimum:
            findings.append(
                f"{e['label']}: starts at age {age_at_start}, "
                f"below minimum {minimum} for type '{e['type']}'"
            )
        if e.get("end") is not None and e["end"] < e["start"]:
            findings.append(f"{e['label']}: end year precedes start year")

    for prev, cur in zip(jobs, jobs[1:]):
        if prev.get("end") is not None and cur["start"] < prev["end"]:
            findings.append(
                f"Job overlap: '{cur['label']}' starts {cur['start']} "
                f"before '{prev['label']}' ends {prev['end']} "
                f"(plausible only if an overlap is part of the backstory)"
            )
        if prev.get("end") is not None and cur["start"] - prev["end"] > 3:
            findings.append(
                f"Career gap: {cur['start'] - prev['end']} years between "
                f"'{prev['label']}' and '{cur['label']}' "
                f"(a gap is fine; the backstory must be able to explain it)"
            )
    return findings


def main():
    with open(sys.argv[1], encoding="utf-8") as fh:
        timeline = json.load(fh)
    findings = check(timeline)
    for f in findings:
        print("FINDING:", f)
    print(f"{len(findings)} finding(s)")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
```

The checker catches arithmetic, not truth: a timeline can pass every rule and still describe an implausible life. The human half of Phase 5 — reading
the whole dossier as a sceptical stranger — remains mandatory.

## Deep dive: persona lifecycle and burn criteria

### Lifecycle states

| State | Meaning | Permitted activity |
| --- | --- | --- |
| Designed | Dossier approved, no accounts | Planning only |
| Established | Accounts created, verification cleared | Warm-up only |
| Aging | Warm-up in progress | Ordinary activity, no target contact |
| Verified | Phase 5 self-red-team passed | Cleared for active use |
| Active | Executing engagement objective | In-scope contact/collection, full logging |
| Suspect | One or more soft burn indicators | Pause contact, assess, remediate or retire |
| Burned | Persona is identified or unusable | No further use; evidence capture and retirement |
| Retired | Decommissioned and dossier closed | None |

### Soft burn indicators (assess, do not ignore)

- Platform friction rising instead of falling: new challenges, verification re-prompts, reduced reach or visibility of the persona's content.
- Targets or community members asking pointed provenance questions ("Do I know you from…?", "Your photo looks familiar") or joking about the account
  being fake.
- Connection requests from accounts that look like other personas or researchers — someone may be mapping your graph.
- The persona appearing in third-party content: posts, lists, or articles about inauthentic accounts.

### Hard burn criteria (retire immediately)

- Platform suspension, or an identity-verification demand the persona cannot legitimately satisfy.
- A target or third party publicly identifying the persona as synthetic, or confronting it with forensic evidence (a reverse-search match, a metadata
  find).
- Confirmed contamination linking the persona to the operator, the client, or another persona.
- Client instruction, legal inquiry, or any Phase 0 stop condition triggering.

### Retirement procedure

1. Stop all activity; do not post explanations or farewells (a farewell post is a final, datable artefact that helps anyone investigating later).
2. Capture evidence needed for reporting before touching anything.
3. Change credentials to engagement-controlled escrow values, then delete or deactivate accounts where the platform permits, in reverse dependency
   order.
4. Release or decommission dedicated infrastructure per the data-handling rules; destroy persona data that the rules say to destroy, on schedule, and
   record the destruction.
5. Close the dossier with the retirement record.

## Deep dive: using personas in active engagements

### Social-engineering support

Within scope and authorization, personas support social engineering in three ways:

- **Approach channel.** The persona makes the initial contact its archetype makes plausible: a recruiter's outreach, a journalist's interview request,
  a vendor's introduction, a peer's community question. The pretext is the persona's ordinary professional behaviour, which is why occupational
  credibility is load-bearing.
- **Credibility reference.** Targets verify approaches by viewing the sender's profile. The persona's backstopping is what the target is actually
  evaluating during the seconds they decide whether to reply; the message itself is only the trigger.
- **Sustained dialogue.** Multi-week conversations (the realistic shape of recruiter and journalist pretexts) are where voice discipline, knowledge
  boundaries, and the statement log earn their cost.

ATT&CK's group records show this pattern in real operations: Star Blizzard (G1033), for example, is recorded using T1585.001 and T1585.002 —
established social-media and email accounts — to build fraudulent profiles and impersonation accounts for reconnaissance and spearphishing support.
Emulating such an actor means reproducing the *structure* of that tradecraft against in-scope targets with engagement-owned personas, not copying any
real operation's victims or content.

### OSINT collection support

- Connection-gated and follower-gated content becomes visible to an accepted persona: professional profiles, group discussions, event attendee lists.
- The persona's graph position determines what platform recommendation and "people also viewed" surfaces reveal — collection value that a logged-out
  scrape does not have.
- Collection personas collect only what the RoE's data-handling rules cover, and the contact log distinguishes *observed* from *contacted*
  individuals. Observing a person's public-to-the-persona content inside scope is collection; engaging them is contact, and may need separate
  approval.

### The T1586 question, at planning level

ATT&CK T1586 (Compromise Accounts) describes adversaries using *existing* accounts — with real history and real relationships — instead of built
personas, because inherited trust outperforms manufactured trust. In authorized engagements this technique is relevant in exactly three ways:

1. **Emulation planning**: an adversary-emulation plan may need to represent a T1586 step. The standard representation is a client-owned or
   engagement-created account, pre-aged and pre-connected by the client, standing in for the "compromised" account — never an actual third party's
   account taken over.
2. **Detection engineering**: defenders use T1586 to model what a hijacked supplier or executive account would look like arriving at their own staff,
   and build the anomaly detection described in Defence notes.
3. **Risk briefing**: explaining to the client why their real accounts are someone else's resource-development target is often the most valuable
   persona-adjacent deliverable of the whole engagement.

Anything beyond those three — actually compromising a real person's account to use as a persona — is outside this skill and outside any RoE this
library would recognize.

## Tooling

> [!TIP]
> Persona work is a process discipline. The tools below are real, established, and limited to the supporting roles they actually perform: checking your own artefacts before someone else does, inspecting metadata, and keeping records. No tool on this list creates believability.

| Tool | Real role in persona work |
| --- | --- |
| Reverse image search — Google Lens, TinEye, Yandex Images | Phase 5 self-audit of persona photos; also the defender's first move |
| ExifTool (Phil Harvey) | Inspecting and stripping metadata on images and documents before they enter the persona environment |
| MITRE ATT&CK Navigator | Mapping persona activity to T1585/T1586 and adjacent techniques for emulation plans and reporting |
| Maltego | Graph visualization for OSINT collection analysis and for reviewing the persona's own visible graph shape |
| A spreadsheet or structured dossier template | The dossier itself: timeline, artefact register, statement and contact logs |
| The timeline checker in this skill | Arithmetic consistency validation of the dossier timeline (stdlib Python) |

Notes on tool honesty:

- **Face-generation services exist and are widely known** (for example thispersondoesnotexist.com, built on StyleGAN-class models). This skill
  discusses generated faces at methodology level in the photo section, including their detection surface; choosing to use generated imagery is a
  design-brief decision with the trade-offs stated there, not a tooling default.
- **"Persona manager" and bulk-account tools** marketed for growth hacking and ban evasion are not listed: they are built for spam and astroturfing
  use cases outside this library's scope, and their operational patterns (bulk creation, shared fingerprints) are precisely what platform detection is
  tuned to catch.
- Browser-profile and virtualization tooling for environment separation is standard operator infrastructure; the requirement is the *separation
  discipline* in the OPSEC section, not any specific product.

## Evidence & reporting

Persona engagements produce evidence in three forms, all anchored to the dossier:

- **The dossier itself** is the primary evidence that the work was authorized, scoped, and controlled: design brief, approvals, artefact register,
  contact log, contamination log, burn assessments, retirement record. If it is not in the dossier, the engagement cannot prove it happened properly —
  or at all.
- **Collection evidence**: material the persona gathered, stored per the data-handling rules, each item attributable to a date, a persona state, and a
  collection method (observed vs. contacted).
- **Interaction evidence**: records of social-engineering approaches made through the persona — who was contacted, with what pretext, what resulted —
  sufficient for the client to reconstruct every contact made in their name.

Reporting to the client should include:

1. **Objectives and authorization**: what the personas were built to do and under what approval.
2. **Persona summaries**: archetype, lifetime, state at report time — at a level of detail the report's classification permits. Full dossiers are
   working papers; reports usually carry summaries plus the evidence the client needs.
3. **Findings framed as the client's exposure**: the deliverable is rarely "our persona worked." It is "a persona of this quality, built in this time,
   reached these people and learned these things — here is what that means about your staff's exposure to the real version of this." Include the
   effort ledger (design hours, aging time, backstopping depth) so the client can calibrate the threat realistically.
4. **Detection opportunities**: every place the client's people or tooling *could* have caught the persona and did or did not — this is the bridge to
   the Defence notes and often the most actionable part of the report.
5. **Disposition**: the state of every persona at engagement end (retired, transferred to client control under agreement, or — exceptionally and with
   documented approval — retained for a follow-on phase), and the data destruction record.

Handle reporting data as the sensitive material it is: a report that names which employees engaged with a fake recruiter is itself a target list if it
leaks. Classify, distribute, and retain it accordingly.

## Defence notes

Understanding how synthetic personas are detected is both the persona operator's quality bar and the defender's actual job. Detection happens at three
layers.

### Platform-side detection

- **Graph analysis.** Integrity teams cluster accounts by shared infrastructure and behaviour: registration patterns, device and network fingerprints,
  synchronized activity, and connection graphs that form closed or star-shaped clusters unlike organic communities. Coordinated inauthentic behaviour
  takedowns — which major platforms report publicly on a recurring basis — are primarily graph-and-behaviour operations, not content reviews.
- **Image forensics.** Reverse-search matching against known photos, generator-fingerprint classifiers, and provenance signals. Platforms see the
  original upload, before their own processing strips metadata, which gives them evidence a public checker never gets.
- **Behavioural signals.** Registration velocity, session timing regularity, interaction patterns that deviate from human distributions (uniform
  session lengths, inhuman consistency of active hours), and challenge response patterns.
- **Verification escalation.** The risk-scored challenges in the hurdles section are detection surfacing as friction: a platform that keeps asking an
  account to prove itself is an account under suspicion.

### Defender-side detection (organization level)

- **Impersonation and approach monitoring.** Watch for profiles claiming affiliation with your organization, and for approach patterns against your
  staff: new accounts with thin history connecting to many employees in a short window, recruiter or journalist approaches that cannot be corroborated
  through the claimed organization's real channels. ATT&CK's own detection guidance for T1585 points defenders at exactly this: monitoring for
  personas claiming to work for your organization and for recently created accounts making numerous connection requests to affiliated accounts.
- **Corroboration culture.** The cheapest control is procedural: staff verify unexpected approaches through a second, known channel (the agency's real
  switchboard, the publication's real newsroom line) before engaging. A persona survives profile inspection far more easily than it survives an
  out-of-band phone call.
- **Photo and artefact checks as triage.** Reverse image search on an approacher's photo, a timeline read for contradictions, and a check of whether
  the claimed employer's real staff recognize the person resolve most low- and medium-effort personas in minutes. Train the people who get approached
  — executives, recruiters' targets, IT and finance staff — to run or request these checks.
- **Account-protection against T1586.** Because a compromised real account outperforms any synthetic persona, protecting your own people's accounts
  *is* persona defence: phishing-resistant MFA on email and social accounts, verified organization pages, and anomaly detection on trusted senders (a
  real partner mailbox behaving strangely is a T1586 indicator, not a persona indicator).
- **The only ATT&CK mitigation mapped to Resource Development is M1056 Pre-compromise**: these techniques happen outside the target's visibility and
  cannot be prevented directly, so defence concentrates on making your assets hard to borrow, detecting approaches early, and pursuing takedown of
  impersonating assets through platform reporting channels.

### What good detection evidence looks like

When your organization identifies a suspected persona, preserve before you report or confront: profile captures with dates, the artefact that
triggered suspicion (photo match, contradiction, graph shape), and the interaction record. Platform trust-and-safety teams act faster on evidence
packages than on suspicions, and your own incident record will need the same material.

## Common mistakes

- **Building the account before the authorization.** A persona created "to be ready" without a signed scope and a named approver is an uncontrolled
  identity with the operator's fingerprints on it. Phase 0 is first for a reason.
- **Designing the persona the operator wishes they were.** Operator-flavoured demographics, hobbies, and opinions make the persona recognizable as the
  operator and boring or implausible to the audience. Design from the audience inward.
- **The same-morning persona.** Account created today, approaching targets tomorrow. Age, history, and graph cannot be compressed; promising a client
  otherwise is how engagements produce screenshots in someone else's detection write-up.
- **Stolen photos.** Ethically out of bounds and operationally the fastest known route to a hard burn (see the photo section).
- **One great photo, no others.** A single polished portrait and an otherwise photo-free existence reads as synthetic on platforms where the archetype
  normally has an album's worth of images.
- **Cross-contamination by convenience.** One login from the wrong network, one recovery email shared with another identity, one file uploaded with
  operator metadata intact. Convenience is the leading cause of persona death after photo failure.
- **Two personas, one voice.** Shared phrases, opinions, posting hours, and reaction patterns link personas operated by the same person — and link
  them to the operator.
- **Improvised biography.** Answering a target's unexpected question with a new fact invented on the spot, which then contradicts the dossier or a
  future answer. Vague and consistent beats specific and new.
- **Mission creep from collection to contact.** A collection persona that starts chatting targets has left its design, its backstopping standard, and
  often its authorization.
- **Ignoring soft burn signals.** Continuing to operate a persona that platforms are challenging and targets are questioning converts a recoverable
  retirement into a public attribution.
- **Abandoning instead of retiring.** Walking away from a persona leaves a live synthetic identity, holding engagement data, that anyone can find,
  hijack, or misattribute.
- **Reporting activity instead of exposure.** "We made 40 connections" is not a finding. What the client needs is what that access proved about their
  people's susceptibility and their detection gaps.

## Worked walkthrough

A complete Phase 5 pre-engagement verification — red-teaming your own
persona — run entirely on paper and in the dossier, before any
account is used for contact. The persona is fictional and
engagement-owned: "Maya R.", a 34-year-old conference-operations
coordinator, built for a collection-only objective under a signed
RoE. No real person is impersonated, no target is contacted in this
walkthrough, and every artefact checked is one the engagement
created.

**Step 1 — freeze the dossier.** Export the master timeline as JSON
exactly as the dossier states it. Verification runs against the
frozen export, so fixes are made in the dossier first and re-exported,
never patched in the checker input to make it pass.

```json
{
  "birth_year": 1992,
  "events": [
    {"label": "BA completed", "type": "education", "start": 2010, "end": 2014},
    {"label": "Events assistant, venue group", "type": "job", "start": 2014, "end": 2018},
    {"label": "Conference coordinator, trade association", "type": "job", "start": 2018, "end": 2023},
    {"label": "Senior coordinator, events agency", "type": "job", "start": 2023, "end": null}
  ]
}
```

```bash
python3 persona_timeline_check.py dossier_timeline.json
echo "exit=$?   # 0 = arithmetic clean, 1 = findings to resolve"
```

The checker from the dossier deep-dive derives ages from the birth
year (BA at 18–22, first job at 22, senior role at 31) and flags
overlaps or unexplained gaps. A clean run proves arithmetic only.
The human read that follows is where this persona actually fails or
passes: does a trade-association coordinator plausibly move to an
agency at 31, in the claimed city, with the claimed connection
clusters? Judgement, recorded in writing, not vibes.

**Step 2 — artefact-by-artefact audit.** Each public artefact is
checked against the timeline and against itself, by an operator who
did not build the persona:

| Artefact | Check | Pass condition | Failure action |
|---|---|---|---|
| Profile photo set | Reverse image search on two engines; zoom inspection for generator artefacts | No match to a real person or stock catalogue; no anatomical tells | Replace photo strategy per design brief; re-audit |
| Name + claimed employer | Exact-match web search, quoted | No real namesake in same field/city; no collision with a real employee | Rename before any further aging |
| Employment section | Dates/titles vs frozen timeline, character for character | Exact match | Fix artefact or dossier — one source of truth, then re-export |
| Content history | Oldest posts vs what was true then (employer, city, opinions) | No post contradicts its own period | Remove or rewrite the post; log the contradiction |
| Social graph | Cluster shape, growth shape, reciprocity | Clusters match backstory; growth in bursts/plateaus, not linear | Extend aging; do not buy or bulk-add connections |
| Metadata | ExifTool on every image/document to be posted | No operator device, GPS, author, or software IDs | Strip and re-inspect before anything is uploaded |

```bash
# Metadata gate: nothing crosses into the persona environment unchecked.
exiftool -time:all -GPSPosition -Author -Creator -Software persona_photo.jpg
# After stripping in the persona environment, re-inspect the copy:
exiftool -all= -o persona_photo_clean.jpg persona_photo.jpg
exiftool persona_photo_clean.jpg | grep -Ei 'gps|author|creator|software' \
  || echo "metadata gate: clean"
```

**Step 3 — voice and knowledge read.** The verifying operator reads
the last twenty public posts cold and answers three questions in the
dossier: Could I pick this voice out of a line-up of the operator's
other personas? Does the persona know anything its backstory cannot
teach? Does it claim a language, city, or employer it cannot sustain
in live conversation? Any "yes" is a finding with a named fix, not a
discussion.

**Step 4 — burn-signal baseline.** Before active use, record the
healthy baseline so later drift is measurable: platform friction
(challenges per week, trending down), graph growth rate, reach of
ordinary posts, and zero provenance questions from community members.
Soft-burn assessment during active use compares against this
baseline; without it, "friction feels higher" is unfalsifiable.

**Step 5 — verdict.** The verifier signs one of three outcomes in
the dossier: *Verified* (cleared for the collection objective as
designed), *Verified with fixes* (named artefacts corrected and
re-audited, with dates), or *Retire and rebuild* (a hard failure —
photo collision, real-namesake collision, timeline that cannot be
made plausible — where patching would leave a datable seam). For
Maya R. the worked result is *Verified with fixes*: arithmetic
clean, photo set clean on both engines, one 2019 post naming the
wrong employer for that period removed and logged, metadata gate
passed after stripping. Aging continues for the period in the design
brief; collection begins only after the fixes are re-audited by the
same verifier. The effort ledger — design hours, aging weeks,
backstopping depth — is recorded beside the verdict, because that
ledger is what lets the client calibrate the threat honestly in the
final report.

## Self-check

Before a persona moves from Verified to Active, the operator confirms every item, in writing, in the dossier:

- [ ] Authorization documents name persona use, this archetype, these platforms, and these target classes; approver has signed the design brief.
- [ ] Stop conditions and data-handling rules are recorded and understood by every operator on the persona.
- [ ] Master timeline passes the arithmetic checker and a full human re-read; every public artefact derives from it.
- [ ] Photo strategy is the one approved in the design brief; every image has a recorded multi-engine reverse-search audit; no real non-consenting
      person's photos are in use.
- [ ] Backstopping depth matches the expected-scrutiny level recorded in the brief (employment trace, graph shape, content history, footprint).
- [ ] Accounts were created in dependency order, from the persona's dedicated environment, and are fully recorded in the artefact register.
- [ ] Aging period met the design brief's minimum; platform friction is trending down, not up.
- [ ] Voice profile, timezone discipline, and cadence baseline are written in the dossier; statement and contact logs are current.
- [ ] OPSEC separation verified: environment, network, contact points, and payment channels are persona-dedicated; no contamination events are
      unrecorded.
- [ ] Burn indicators assigned to a named monitor; retirement procedure and evidence-capture steps are understood.
- [ ] Phase 5 self-red-team completed by someone other than the persona's primary operator, with findings recorded and resolved or accepted.

## Sources & references

- MITRE ATT&CK — Resource Development tactic (TA0042), including the technique set T1583–T1588, T1608, T1650: https://attack.mitre.org/tactics/TA0042/
- MITRE ATT&CK — Establish Accounts (T1585) and sub-techniques T1585.001 Social Media Accounts, T1585.002 Email Accounts, T1585.003 Cloud Accounts:
  https://attack.mitre.org/techniques/T1585/
- MITRE ATT&CK — Compromise Accounts (T1586) and sub-techniques T1586.001/.002/.003: https://attack.mitre.org/techniques/T1586/
- MITRE ATT&CK — Star Blizzard (G1033), recorded use of T1585.001 and T1585.002 for fraudulent profiles and impersonation accounts:
  https://attack.mitre.org/groups/G1033/
- MITRE ATT&CK — Mitigation M1056 Pre-compromise, the mitigation mapped to Resource Development techniques:
  https://attack.mitre.org/mitigations/M1056/
- ExifTool by Phil Harvey — metadata inspection and editing: https://exiftool.org/
- TinEye reverse image search: https://tineye.com/
- This Person Does Not Exist (StyleGAN-generated faces), referenced in the photo-sourcing discussion: https://thispersondoesnotexist.com/
- C2PA (Coalition for Content Provenance and Authenticity) — content credentials standard referenced in the provenance discussion: https://c2pa.org/

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| MITRE ATT&CK® — Resource Development (TA0042) | https://attack.mitre.org/tactics/TA0042/ | Tactic placement for persona/resource-development work |
| MITRE ATT&CK® — Establish Accounts (T1585) | https://attack.mitre.org/techniques/T1585/ | ATT&CK's own persona-development definition: public information, presence, history, affiliations |
| MITRE ATT&CK® — Establish Accounts: Social Media Accounts (T1585.001) | https://attack.mitre.org/techniques/T1585/001/ | Social-media persona cultivation and procedure examples |
| MITRE ATT&CK® — Compromise Accounts (T1586) | https://attack.mitre.org/techniques/T1586/ | Planning-level contrast: inherited trust vs built persona |
| MITRE ATT&CK® — Star Blizzard (G1033) | https://attack.mitre.org/groups/G1033/ | Recorded T1585.001/T1585.002 use for fraudulent profiles |
| MITRE ATT&CK® — Pre-compromise (M1056) | https://attack.mitre.org/mitigations/M1056/ | Why defence concentrates on detection, corroboration and takedown |
| ExifTool by Phil Harvey | https://exiftool.org/ | Metadata inspection/stripping before artefacts enter a persona environment |
| TinEye Reverse Image Search | https://tineye.com/ | One of the reverse-search engines for the Phase 5 self-audit |
| C2PA — Coalition for Content Provenance and Authenticity | https://c2pa.org/ | Content-credentials direction that shortens generated-photo half-life |
| This Person Does Not Exist | https://thispersondoesnotexist.com/ | Generated-face example discussed only for its detection surface |

*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
