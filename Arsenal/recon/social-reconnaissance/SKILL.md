---
name: social-reconnaissance
description: People-focused social reconnaissance for authorised engagements, covering username enumeration, platform profiling, metadata and geolocation analysis, email discovery, and person-of-interest dossier reporting.
---
# Social Reconnaissance

Profiling people and organisations from public social and professional sources, under strict
authorisation, privacy, and platform-terms limits.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Social reconnaissance is the people-focused branch of open-source intelligence. Where infrastructure
reconnaissance maps machines, this discipline maps the public footprint of people, roles, teams, and the
organisations behind them.

This skill covers:

- Building a target profile from confirmed seeds rather than from a name alone.
- Enumerating usernames across platforms and resolving which accounts belong to the same person.
- Reading each major platform on its own terms: LinkedIn, GitHub and GitLab, X, Instagram, Facebook, and
  TikTok.
- Extracting signal from image and document metadata, post timing, and location clues.
- Inferring corporate structure and technology stack from hiring posts and staff profiles.
- Discovering and verifying work email patterns without guessing at private addresses.
- Correlating breach exposure within explicit legal and ethical limits.
- Protecting the researcher with sound OPSEC.
- Reporting as a person-of-interest dossier that separates fact, assessment, and speculation.

Two principles govern everything that follows:

- A handle is not a person. Identity is established by converging evidence, never by a matching username
  or a familiar profile photograph alone.
- Public does not mean fair game. A post being reachable does not make collecting, retaining, or
  publishing it proportionate in every case.

> **The principle:** Minimisation is not an afterthought in this skill; it is a technique.

Social reconnaissance touches real people, including people who are not the target.

## When to use

Use this skill when:

- An authorised engagement includes a defined people-focused question: executive exposure, impersonation
  risk, or public footprint review.
- A red-team scope explicitly covers social engineering pretext research, and the rules of engagement
  name the people and roles in scope.
- An organisation needs its leadership and staff public exposure mapped before an incident.
- An impersonation, fraud, or brand-abuse case needs public accounts identified and evidenced.
- A defensive review needs to know what an outsider can learn about a team from public posts, profiles,
  and hiring material alone.
- A known seed - a username, work email pattern, or profile URL - must be resolved and verified as part
  of a wider authorised investigation.

Do not use this skill when:

- There is no written authorisation covering people-focused collection on the named subjects.
- The purpose is to locate, monitor, harass, or build a dossier on a private individual.
- The target is a minor, or collection would predictably sweep in minors' data.
- The requester wants home addresses, private contact details, or real-time whereabouts.
- The work would require deception, impersonation, or false accounts to gain access to content.
- Legal or privacy review has not cleared work that plainly needs clearance.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** People data raises the authorisation bar above ordinary technical reconnaissance. Record the following BEFORE any collection beyond confirming that a seed exists.

| Field | What to record |
|---|---|
| Engagement | Engagement name and reference |
| Authoriser | Named person with authority to approve |
| Permission basis | Contract, consent, or lawful mandate |
| Subjects in scope | Named people, roles, or teams covered |
| Subjects excluded | Family, minors, bystanders, ex-staff |
| Purpose | The decision this profiling supports |
| Platforms in scope | Named platforms approved for review |
| Active steps allowed | Any contact or interaction, or none |
| Data limits | Fields that must not be collected |
| Handling rules | Storage, access, sharing, retention |
| Purge date | Date working people data is destroyed |
| Escalation route | Who decides scope questions |

Binding rules:

- Authorised use only, within the written scope. A scope covering an organisation does not automatically
  cover every employee as a person.
- Named-subject rule: profile only people named in scope or holding a role named in scope. Bystanders in
  a target's posts are context, not new subjects.
- No collection about family members, partners, children, or home life unless a specific, documented
  authorisation covers it - and expect that authorisation to be rare.
- No real-time location tracking. Historical, self-published location clues may be recorded where a
  finding requires it; live whereabouts are never a deliverable.
- No deception: no fake profiles, no friending or following under a false identity to unlock content, no
  pretext messages, no impersonation. If content is not public to an unauthenticated or honestly
  identified viewer, it is out of reach.
- Respect platform terms of service. If a platform forbids automated collection, collection there is
  manual and logged, or it does not happen.
- Respect privacy law in the subject's and the client's jurisdictions: lawful basis, purpose limitation,
  minimisation, accuracy, retention.
- Breach data: see the breach limits in Techniques. Never collect credentials, never attempt a credential
  against any service.
- Stop conditions: discovering data about a minor, medical or similarly sensitive data, or content that
  appears non-consensually shared halts that branch immediately and is escalated, not filed.
- Record refusals and self-imposed limits in the engagement log; they are part of the audit trail.

Privacy gate - answer before Phase 1:

- Is each subject named or role-scoped in writing?
- Is the purpose specific enough to test every collected field against it?
- Can each platform be used within its terms?
- Is the purge date set, and is storage approved for people data?
- If any answer is no, collection does not start.

## Workflow

```mermaid
flowchart LR
    A["1 · Seeds and scope confirmation"] --> B["2 · Username enumeration"] --> C["3 · Identity resolution"] --> D["4 · Platform profiling"] --> E["5 · Metadata, location, and organisation"] --> F["6 · Email and exposure correlation"] --> G["7 · Analysis and dossier"]
```

### Phase 0 - Seeds and scope confirmation

1. Record authorisation and the privacy gate.
2. List confirmed seeds only: a known username, a profile URL supplied by the client, a work email
   pattern, or an organisational role.
3. Mark every seed as client-supplied, publicly verified, or unverified lead.
4. Define what identity proof will require: the markers needed before an account is attributed.
5. Set the collection window and purge date.

### Phase 1 - Username enumeration

6. Run the seed username through enumeration tooling to list candidate accounts.
7. Record every candidate as unconfirmed, with platform, URL, and capture timestamp.
8. Check name variants the subject themselves uses publicly: initials, known handles from confirmed
   profiles.
9. Do not brute-force invented variants at scale; enumerate from evidence, not imagination.
10. Log platforms checked with no result.

### Phase 2 - Identity resolution

11. Score each candidate against the marker table in Techniques.
12. Promote to attributed only on converging markers from at least two independent types.
13. Keep rejected candidates in the log with the rejection reason; they prevent repeat errors.
14. Record unproven links as leads, visibly separate from attributed accounts.

### Phase 3 - Platform profiling

15. Work platform by platform for attributed accounts only, following Techniques.
16. Capture profile fields and public posts in scope with provenance: URL, timestamp, and a screenshot or
    saved copy.
17. Note what each platform cannot show - privacy settings and deleted content are gaps, and absence here
    is not evidence of non-existence.

### Phase 4 - Metadata, location, and organisation

18. Extract metadata from in-scope public images and documents the subject or organisation published.
19. Build a location and timeline picture only from self-published clues, graded by confidence.
20. Map organisational structure from staff profiles and hiring posts; separate confirmed reporting lines
    from inferred ones.
21. Infer technology stack from job descriptions, staff skills, and public code, with sources.

### Phase 5 - Email and exposure correlation

22. Derive the organisation's email pattern from published addresses, then verify format only.
23. Check in-scope work addresses against breach notification services under the limits below.
24. Record exposure as service, date, and data classes - never as recovered credentials.

### Phase 6 - Analysis and dossier

25. Assemble the dossier from the template in Evidence & reporting.
26. Grade every load-bearing claim; corroborate identity and role claims independently.
27. Minimise: remove any field the stated purpose does not require, including bystander detail.
28. Peer-review identity attributions before the dossier leaves the team.
29. Deliver to the agreed audience only, then purge working data on the agreed date.

## Techniques

### Target-profiling framework

> [!TIP]
> Build a profile in layers, in this order. Do not skip to a deeper layer on weak attribution.

| Layer | Content | Gate to proceed |
|---|---|---|
| 1. Identity | Name, attributed accounts | Converging markers proven |
| 2. Role | Employer, title, tenure | Organisational source confirms |
| 3. Footprint | Platforms, activity pattern | Attributed accounts only |
| 4. Exposure | Published contact routes, leaks | In scope and purpose-tested |
| 5. Network | Public professional links | Professional context only |
| 6. Risk | Impersonation and pretext surface | Assessment, clearly labelled |

Profile fields worth collecting, when in scope:

- Display name and self-stated biography.
- Self-stated role, employer, and location at city or region granularity, as published.
- Public professional links the subject publishes.
- Posting cadence and time zone inference from timestamps, stated as an inference.
- Languages used publicly, where relevant to impersonation or pretext risk assessment.

Fields that are not collected by default:

- Home address or precise residential location.
- Personal phone numbers and personal email addresses not published for contact.
- Family relationships beyond what a finding strictly requires - which is almost never.
- Health, political, religious, or similar sensitive attributes, even if publicly posted, unless scope
  and law clearly require it.

### Username enumeration

Enumeration produces candidates, not conclusions.

| Method | How it works | Strength | Limit |
|---|---|---|---|
| Sherlock-class search | Checks a username against a large site list | Fast breadth | False positives on parked names |
| WhatsMyName data | Curated site list with detection strings | Better precision | Coverage depends on list upkeep |
| Search-engine queries | Quoted handle in a search engine | Finds unlisted profiles | Ranking hides deep results |
| Cross-link tracing | Follows links a confirmed profile publishes | Highest trust | Only reaches linked accounts |
| Gravatar-style lookups | Public profile keyed to an email hash | Confirms a published identity | Only where the subject used it |

Rules:

- A site reporting a name as taken proves only that the name is taken, not by whom.
- Deleted, suspended, and parked accounts produce misleading positives; open every load-bearing candidate
  and read it before logging it.
- Record the tool, list version, and date; site lists change and results must be reproducible.
- Enumeration output is a Phase 1 lead. Nothing enters a dossier as attributed without Phase 2.

### Identity resolution markers

| Marker | Strength | Typical failure |
|---|---|---|
| Subject's own site links the account | Strong | Site itself impersonated |
| Mutual links between two accounts | Strong | Coordinated fan or parody accounts |
| Employer page lists the profile | Strong | Stale listing after role change |
| Same unique avatar, uncommon image | Medium | Avatar copied by impersonators |
| Biography details match in detail | Medium | Details copied from public bio |
| Username match alone | Weak | Different people share handles |
| Posting style similarity | Very weak | Imitation and coincidence |

> [!WARNING]
> Attribution standard: at least two marker types, at least one of them strong, recorded in the log. Anything below that standard is reported as a lead with its confidence, never as the person.

### Platform method - LinkedIn

- Map the organisation first: company page, stated headcount, locations, and linked staff.
- For in-scope people, record self-stated title, tenure, location, and published skills.
- Build the organisational chart only from stated roles and reporting clues; mark inferred lines.
- Note mutual-connection counts as a network signal, not a list to harvest. Do not enumerate a subject's
  connections wholesale.
- Hiring posts on the company page feed the corporate-inference method below.
- Limits: no connection requests under pretext, no messages, no scraping against LinkedIn's terms;
  manual, logged review only.

### Platform method - GitHub and GitLab

- Search the organisation, then attributed staff accounts linked from it or from profiles.
- Read public commit history for working patterns: commit email domains, time zones in timestamps, and
  projects the organisation actually maintains.
- Check repositories for leaked material as an exposure finding: committed configuration, internal
  hostnames, or documents. Report the exposure; do not use any credential found - escalate it as a secret
  exposure instead.
- Review gists, forks, and issues for internal process detail the organisation published.
- Personal projects reveal skills and tooling; they do not make personal code an engagement target, and
  home infrastructure detail found there is minimised like any personal data.

### Platform method - X

- Record the attributed handle, biography, linked site, and self-stated location field as published.
- Review public posts in scope for role detail, event attendance, technology opinions, and organisational
  announcements the subject amplified.
- Use advanced search operators (from:, since:, until:, filter:) to bound review by date and topic
  instead of reading an entire history.
- Lists and follows are network context; sample for professional relevance, do not harvest.
- Treat deleted-post claims from third parties as unverified unless archived evidence with provenance is
  available.

### Platform method - Instagram

- Confirm attribution carefully: impersonation and fan accounts are common on this platform.
- Record biography and linked accounts, and whether the account is public; a private account ends
  collection there - no follow requests under any false identity, ever.
- Public posts and reels in scope can carry strong location and event signals; grade them under the
  geolocation method below.
- Highlights and tagged photos involve bystanders by default; minimise and do not profile them.
- Business and creator accounts may publish contact buttons; record only work contact routes published
  for that purpose.

### Platform method - Facebook

- Public Pages for the organisation are in scope as organisational sources: about fields, posts, events,
  and reviews.
- Personal profiles are reviewed only when named in scope and public; friend lists are not collected.
- Public groups the organisation runs can reveal support processes and staff roles; membership of a group
  is not inferred for any individual from a single comment.
- Marketplace and event listings are organisational signals only where the organisation itself posts.
- Platform search is inconsistent; absence from Facebook search is never reported as absence from
  Facebook.

### Platform method - TikTok

- Confirm attribution via links from already attributed accounts or the organisation's site; sound-alike
  handles are common.
- Record self-stated biography, linked accounts, and public video topics in scope.
- Video backgrounds can reveal workplace layout and location clues; record only what a finding requires
  and grade confidence honestly.
- Comment sections are bystander-heavy; do not profile commenters.
- Live content is not monitored or recorded unless scope explicitly covers a named public event.

### Image and document metadata

| Source | Useful fields | Caveat |
|---|---|---|
| EXIF in original images | Device, timestamps, sometimes GPS | Platforms usually strip EXIF |
| XMP and IPTC fields | Author, description, rights | Often added by editing tools |
| PDF properties | Author, creator tool, dates | Author may be a template default |
| Office document properties | Author, company, revision data | Shared machines blur attribution |
| File names and paths | Naming habits, internal shares | Weak alone; corroborate |
| Reverse image search | Earlier publication, original context | Matches may be stock or reposts |

Method:

- Work on preserved originals; record hashes.
- Prefer files from the organisation's own site over platform uploads, because social platforms commonly
  strip metadata on upload - a clean file from Instagram proves nothing about the original.
- Treat GPS coordinates, when lawfully obtained from an in-scope published file, as sensitive: report at
  the granularity the purpose needs, not at maximum precision by default.
- Metadata can be forged or inherited from a template; corroborate load-bearing claims.

### Geolocation inference from posts

| Clue type | Signal | Confidence |
|---|---|---|
| Self-stated check-in or tag | Subject claims the place | Medium - tags can be delayed |
| Recognisable landmark | Place identifiable in frame | Medium to high if unique |
| Signage, plates, language | Region-level inference | Medium |
| Weather and light vs timestamp | Consistency check | Low to medium |
| Posting-time pattern | Probable time zone | Low - travel and scheduling |
| Background detail in video | Workplace or city clue | Low until corroborated |

Rules:

- Inference is reported as inference, with the clue set named. Never present a derived location as
  observed fact.
- Aggregate patterns (usual city, travel to a named conference) may serve a finding; precise or real-time
  whereabouts do not.
- Check posting delay: event posts are often published after the subject has left, which is also a
  defensive point worth reporting.

### Corporate structure and tech-stack inference

Hiring material is one of the richest lawful organisational sources available.

| Source | What it reveals |
|---|---|
| Job descriptions | Stack, tools, team structure, gaps |
| Required certifications | Vendors, compliance regimes |
| Staff skill endorsements | Tools in actual use, not just wanted |
| Conference talks by staff | Architecture and process detail |
| Public code and docs | Languages, frameworks, hosting clues |
| "Life at" and culture posts | Office locations, team events, rituals |

Method:

- Collect current and archived postings for the same role; changes over time show migrations.
- Cross-check a job-ad stack claim against staff profiles and public code before reporting it; ads are
  aspirational and sometimes copied.
- Map teams from role clusters: reporting-line hints and hiring managers named in posts.
- Report as an organisational assessment with sources per claim, not as an internal chart presented as
  fact.

### Email discovery and verification

- Derive the organisational pattern first from addresses the organisation itself publishes (press
  contacts, document properties, code commits): for example first.last@, flast@, or first@ at the
  corporate domain.
- Apply the pattern only to people in scope and only at their work domain. Personal domains are out of
  scope for pattern guessing.
- Verify format and deliverability signals with standard checks: MX records for the domain and SMTP-level
  verification where terms and law allow. Verification confirms an address shape, not that a message
  would be welcome.
- Tools such as Hunter or RocketReach aggregate published addresses; treat aggregator output as a lead
  and confirm against a primary source.
- Never send mail to verify an address during reconnaissance. A delivered probe message is contact, and
  contact needs explicit cover.
- Report work addresses only where the finding requires them, for example an impersonation or
  phishing-exposure assessment.

### Breach-data correlation - limits

Purpose: establish whether in-scope work accounts were exposed, so the client can force resets and warn
staff. Nothing more.

- Use notification services such as Have I Been Pwned to check in-scope work addresses or the corporate
  domain, where the engagement covers it.
- Record: service name, breach date, and classes of data exposed, as the service reports them.
- Never obtain, download, or trade breach dumps.
- Never collect passwords or password hashes, cracked or otherwise, into engagement records.
- Never test a breached credential against any service, including the client's own, without a separate
  written authorisation for credential testing - reconnaissance scope is not that.
- Some jurisdictions restrict even possessing certain breach corpora; when in doubt, use the notification
  service's summary and stop there.
- Exposure of a work address in an old breach is a hygiene finding, not evidence about the person.

### Researcher OPSEC

| Risk | Control |
|---|---|
| Platform links research to client | Dedicated research accounts, honestly held |
| Search history leaks targets | Per-engagement browser profile and logs |
| Home or office IP attribution | Approved network route per engagement policy |
| Cross-contamination between cases | Separate profiles, storage, and registers |
| Researcher profiled in return | Minimal personal detail on research accounts |
| Evidence tied to a person, not case | Collector IDs and case references, not names |

Rules:

- Use research identities that are truthful where a platform requires identity; a documented research
  account is OPSEC, a deceptive persona used to befriend a subject is a scope breach.
- Keep engagement data off personal devices and personal cloud accounts.
- Assume any interaction - a profile view on a platform that notifies views, a follow, a like - may be
  visible to the subject. Prefer zero interaction. Log any accidental interaction.
- OPSEC never justifies breaking platform terms or the law; if the approved method cannot be run safely,
  escalate rather than improvising.

### Worked walkthrough

Scenario: an authorised executive-exposure review. Scope names the chief executive of a client firm, work
footprint only, no family, no contact.

1. Seeds: the client supplies the executive's LinkedIn URL and the corporate email pattern.
2. Enumeration: the LinkedIn handle is checked with a Sherlock-class tool and the WhatsMyName list.
   Candidates appear on GitHub, X, Instagram, and two unrelated forums.
3. Resolution: GitHub is attributed - the profile links the company site and commits use the corporate
   domain. X is attributed - the company account links it in a published post. Instagram is rejected:
   same handle, different person, logged with that reason. Forums stay leads.
4. Platform work: LinkedIn confirms title and tenure. GitHub shows a public repository with an internal
   hostname in a committed document - an exposure finding, escalated as documentation leakage, with no
   credential involved.
5. Location: X posts place the executive at a named industry conference, posted a day after the event -
   reported as historical attendance, medium confidence, no whereabouts claim.
6. Email and breach: the work address format is confirmed from published sources; a breach notification
   check shows the address in one historic third-party breach, with a password data class listed by the
   service. Finding: enforce a reset and phishing warning. No dump sought, no credential handled.
7. Dossier: assembled from the template below, bystanders removed, confidence graded, purge date set. Two
   findings, three leads, one gap: a private Instagram presence was not assessed, because it is not
   public, by design.

## Tooling

Username and discovery tools:

- Sherlock - username search across a large, maintained list of sites.
- WhatsMyName - curated enumeration data and its web checker, with detection strings per site.
- Search engines with quoted-handle and site: queries for profiles the lists do not cover.
- Holehe-class tools check where an email was used for account registration; use only on in-scope work
  addresses and within terms, and treat output as leads - registration signals are noisy and the
  technique touches services' recovery flows, so many operators skip it entirely.

Platform and content tools:

- Native platform search and advanced operators, used manually and logged, as the default method.
- ExifTool by Phil Harvey - reads EXIF, XMP, and document metadata from preserved originals.
- Browser page-save and screenshot capture that records URL and timestamp for evidence.
- Archive services for historical profile and posting state, cited with snapshot dates.
- Link-analysis tooling (for example Maltego) for entity graphs, with observed and inferred links kept
  visually distinct.

Verification and exposure services:

- Have I Been Pwned - breach notification lookup for addresses and domains, summary data only.
- Hunter and similar aggregators - published work email patterns and addresses, leads to confirm.
- DNS and SMTP checks with standard network tools for domain mail configuration.

Tooling rules:

- Record tool, version, site-list date, and query for every automated run.
- Automated collection runs only where the platform's terms allow it; otherwise manual.
- Tool output is a lead until a human opens and reads the underlying profile.
- Never invent local paths, scripts, or installs; use tools by their published documentation.

## Evidence & reporting

The reporting chain is fixed:

Evidence -> Finding -> Path

- Evidence: preserved profile capture or post, with platform, URL, timestamp, collector ID, and the
  attribution markers relied on.
- Finding: the verified statement about the subject or organisation, with confidence.
- Path: why it matters - impersonation surface, pretext material, exposure to fix - stated in proportion
  to the evidence.

Evidence handling for people data:

| Element | Standard |
|---|---|
| Originals | Screenshots and saves preserved unedited |
| Attribution log | Markers and basis for every account |
| Minimisation | Bystander detail removed at reporting |
| Storage | Approved location, access limited to team |
| Sharing | Named audience and channel only |
| Retention | Purge on the agreed date, logged |

Person-of-interest dossier template:

1. Subject: name, role, organisation, scope ref.
2. Attribution summary: accounts table with the markers and confidence for each account.
3. Role and organisational position, with sources.
4. Public footprint overview: platforms, cadence, self-published contact routes in scope.
5. Exposure findings, each Evidence -> Finding -> Path, with severity and confidence.
6. Organisational inference: structure and stack claims, each sourced, inferences labelled.
7. Breach exposure summary: service, date, data classes - no credential material, ever.
8. Leads and gaps: unconfirmed accounts, private surfaces not assessed, and why.
9. Defensive recommendations for the subject and the organisation.
10. Handling note: classification, audience, and purge date for the dossier itself.

Writing standards:

- Fact, assessment, and speculation are labelled and never blended in one sentence.
- Every identity claim names its marker basis.
- Locations are reported at the granularity the finding needs, never finer.
- A subject's own published words are quoted sparingly and in context; paraphrase the rest.
- Nothing about family or bystanders appears unless a finding cannot be stated without it, and then only
  the minimum, flagged for review.

## Defence notes

Counter-OSINT: help subjects shrink the surface this skill measures.

- Separate work and personal accounts, and keep personal accounts private by default.
- Use distinct usernames across personal services so one handle does not enumerate a whole life.
- Use unique profile photographs for sensitive accounts; a single avatar links accounts for both friends
  and investigators.
- Strip metadata before publishing: most phones and platforms offer location removal - use it, and
  publish originals only deliberately.
- Delay event and travel posts until after departure; real-time posting advertises absence from home and
  office alike.
- Review tagged-photo and follower settings, and brief staff that their public posts describe the
  organisation, not just themselves.
- Keep hiring posts accurate but lean: publish the stack a role needs, not internal architecture, vendor
  contracts, and gaps.
- Monitor your own footprint: run the enumeration and breach checks in this skill on executives and the
  corporate domain on a schedule.
- Maintain an impersonation response process; platforms act faster on well-evidenced reports with
  canonical account references.
- Offer staff a reporting route when they are approached under pretext, and treat reports as
  intelligence, not embarrassment.

## Common mistakes

- Attributing an account on a username match alone, then profiling the wrong person.
- Treating enumeration output as confirmed fact.
- Expanding from a named subject to family, friends, and colleagues without scope.
- Friending or following a private account under a false identity to see protected content.
- Scraping a platform against its terms because the data was technically reachable.
- Reporting an inferred location as observed fact.
- Publishing precise location detail a finding never needed.
- Downloading breach dumps or recording any credential material "for completeness".
- Testing a found or breached credential.
- Sending probe messages or emails during what was supposed to be passive reconnaissance.
- Harvesting a subject's whole connection list instead of the professional context in scope.
- Keeping people data past its purge date.
- Writing a dossier that blends the subject's facts with the analyst's speculation.
- Forgetting the researcher's own footprint: noisy viewing, liking, or following mid-case.

## Sources & references

- Sherlock project - open-source username search tool and its maintained site list.
- WhatsMyName project - curated username-checking data with per-site detection strings.
- Have I Been Pwned (Troy Hunt) - breach notification service and its published API.
- ExifTool by Phil Harvey - metadata reading and writing tool documentation.
- Platform terms and help centres: LinkedIn User Agreement, GitHub Terms of Service, X Terms of Service,
  Meta Terms of Service for Instagram and Facebook, and TikTok Terms of Service - consult the current
  version before collection.
- Bellingcat's Online Investigation Toolkit - documented, source-linked investigation methods.
- OSINT Framework - a public index of OSINT resource categories for source discovery.
- Applicable privacy law for the engagement's jurisdictions, for example the GDPR in Europe or
  Indonesia's Personal Data Protection Law (UU PDP), read with client legal guidance.

## Self-check

Before any social reconnaissance work is closed:

- [ ] Authorisation names the subjects, purpose, platforms, and purge date
- [ ] Privacy gate questions all answered yes
- [ ] Authorised use only, throughout the work
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] Enumeration output was treated as leads, never as attribution
- [ ] Every attributed account meets the marker standard, with the basis logged
- [ ] No deceptive accounts, friending, or contact were used at any point
- [ ] Platform terms were checked per platform and automated collection stayed within them
- [ ] Family, minors, and bystanders were excluded or minimised, and stop conditions honoured
- [ ] Metadata and location claims are graded as inference where they are inference
- [ ] Email work covered work domains only, with no probe messages sent
- [ ] Breach correlation used notification summaries only - no dumps, no credentials, no credential
      testing
- [ ] Researcher OPSEC controls were in place and accidental interactions logged
- [ ] Dossier separates fact, assessment, and speculation, with confidence graded
- [ ] Bystander and personal detail was minimised before delivery
- [ ] Delivery matched the agreed audience and purge of working data is scheduled or done

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
