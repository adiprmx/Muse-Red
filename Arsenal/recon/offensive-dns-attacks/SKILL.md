---
name: offensive-dns-attacks
description: Offensive DNS methodology for authorised assessments — zone transfer (AXFR/IXFR) exploitation, NSEC walking of DNSSEC-signed zones, dangling-record analysis, and subdomain takeover with claim-verify-release proof discipline across major hosting providers. Use when an engagement scope includes DNS infrastructure testing, zone transfer attempts against authoritative servers, or verifying whether a dangling CNAME, NS, or MX record can be claimed by an attacker.
---

# DNS Attacks: Zone Transfer & Subdomain Takeover

DNS is the oldest directory in the engagement and still one of the most
generous. A single misconfigured authoritative server can hand over the
entire zone — every hostname, every environment label, every forgotten test
system — in one TCP session. A single forgotten CNAME can hand over
something arguably worse: a name the organisation still owns, still trusts,
and still points its users at, whose far end no longer belongs to anyone.

This skill treats those two failures as disciplines in their own right. Zone
transfer exploitation is the art of asking a nameserver for the whole map
and knowing how to read what comes back. Subdomain takeover is the art of
proving that a dangling pointer can be claimed — and proving it in a way
that harms nothing, holds nothing hostage, and leaves the name exactly as
found, only documented.

General subdomain enumeration — harvesting names from certificate logs,
search engines, and public indexes — lives in the OSINT skills. This skill
starts where enumeration ends: what an attacker can do with the DNS layer.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Title | DNS Attacks: Zone Transfer & Subdomain Takeover |
| Category | Recon — DNS exploitation layer |
| Primary techniques | AXFR/IXFR zone transfer, NSEC/NSEC3 walking, dangling CNAME takeover, dangling NS delegation takeover, dangling MX review |
| Secondary techniques | DNS rebinding (bounded treatment), cache snooping (survey depth) |
| Core tool | dig (BIND utilities), supported by dnsrecon and takeover scanners at capability level |
| Governing standards | RFC 5936 (zone transfer), RFC 8499 (DNS terminology), RFC 4033/4034 (DNSSEC, NSEC/NSEC3) |
| Proof discipline | Claim, serve a harmless marker, screenshot, release, disclose — never squat |
| Output | Transfer evidence or takeover proof package, graded findings, remediation guidance |

> **The principle:** That is why this skill spends as much space on proof discipline as on technique.

The two headline techniques differ in temperament. Zone transfer is loud in the logs but quiet on the wire: one TCP connection to port 53, one query type, and either the server refuses or the whole zone arrives. Subdomain takeover is the opposite: the DNS query itself is innocent — every resolver asks it daily — and all the risk sits in what the tester does at the provider end.

Three ideas organise everything that follows:

- **The zone is the map.** A successful transfer reveals naming schemes,
  environment structure, and the organisation's own opinion of what exists
  — including things no public index has ever seen.
- **A record is a promise.** A CNAME, NS, or MX record asserts that some
  external resource is part of the estate. When the resource lapses, the
  promise remains — and anyone can step into it.
- **Proof is a loan, not a capture.** A takeover is demonstrated by briefly
  claiming the resource, showing control with a harmless marker, releasing
  it, and disclosing. Hold a name longer than the proof requires and the
  test has become the incident.

## When to use

Use this skill when:

- An engagement scope names DNS infrastructure testing or includes the
    target's authoritative nameservers.
- A zone transfer check is a required line item in a penetration test or
    compliance assessment.
- Enumeration produced CNAME records pointing at third-party hosting, SaaS,
    or cloud services and the engagement asks whether any of them dangle.
- A client wants its external DNS estate audited for dangling records before
    an attacker finds them.
- A bug bounty programme's scope explicitly includes subdomain takeover on
    the organisation's domains.
- A DNSSEC-signed zone is in scope and the assessment asks what zone
    enumeration the signatures permit.
- A delegation looks abandoned — subdomains delegated to nameservers or
    providers that no longer respond — and the risk needs to be established,
    not guessed.

Do **not** use this skill when:

- The task is bulk subdomain enumeration from public sources. That is
  collection, not exploitation; use the OSINT skills and return here with
  the results.
- The task is DNS tunnelling or data exfiltration over DNS — a different
  discipline with its own skill; nothing here covers covert channels.
- The task is cache poisoning or resolver attacks against shared
  infrastructure. Cache work belongs to the cache attack skill, and
  poisoning a resolver others rely on is out of bounds regardless of scope
  wording.
- The domains are not in written scope. A dangling record on an out-of-scope
  domain is a disclosure question for the authoriser, not a proof
  opportunity.
- The only way to prove a takeover is to hold the name, intercept real
  traffic, or touch real users. If the proof cannot be made harmless, report
  from the fingerprint evidence alone.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the authorisation before the first AXFR attempt and before any provider account is created for a proof. Transfer attempts are active queries against the target's infrastructure; takeover proofs go further, creating resources in third-party systems under a name the client owns. Both need paper.

Minimum authorisation record:

| Field | What to record |
|---|---|
| Client / owner | Legal entity that owns the domains |
| Authoriser | Named person, role, contact |
| Permission basis | Contract, statement of work, or bounty programme scope |
| In-scope zones | Exact apex domains whose zones may be transferred or walked |
| In-scope hostnames | Subdomains whose records may be tested for takeover |
| Nameservers in scope | Authoritative servers that may receive AXFR/IXFR attempts |
| Provider accounts | Which third-party providers a proof claim may be made on, if any |
| Proof window | Dates and hours during which claim-and-release proofs are permitted |
| Marker content | The exact harmless marker text approved for proofs |
| Out-of-scope | Partner domains, shared SaaS tenants, personal domains excluded |
| Disclosure route | Who receives the proof package and how fast |
| Stop conditions | Events that pause or end the DNS work |

Rules that bind every run in this skill:

- **Authorised use only.** No transfer attempt and no claim without the
  record above, completed first.
- **The takeover gate.** A dangling record may be *fingerprinted* from public
  DNS and provider responses on ordinary scope. It may be *claimed* only when
  the authorisation explicitly covers claim-and-release proofs on that
  provider. Gate not met: report the fingerprint evidence and stop.
- **Claim, prove, release, disclose.** Every proof runs the full sequence in
  one sitting: claim, serve the approved harmless marker, capture evidence,
  release, hand the package to the disclosure route. Never squat a
  production-adjacent name, never leave a claim in place "until the client
  replies", never hold a name as bounty leverage.
- **No real traffic.** A proof marker is a static, harmless page or file.
  Never configure a claimed resource to proxy, redirect, log, or interact
  with real visitors, and never read access logs beyond confirming your own
  request arrived.
- **No mail interference.** A dangling MX is reported, never claimed, unless
  the authorisation separately covers mail routing — receiving an
  organisation's mail is interception, not proof.
- **Third-party terms apply.** Proof accounts are real accounts under the
  tester's own identity, within the provider's terms.
- **Transfers are client data.** An AXFR-obtained zone is sensitive
  engagement material: store it with the evidence, never in personal
  tooling, purge on schedule.

## Workflow

```mermaid
flowchart LR
    A["1 · Intake and record model"] --> B["2 · Zone transfer attempts"] --> C["3 · Zone content analysis"] --> D["4 · DNSSEC zone walking (signed zones)"] --> E["5 · Dangling-record fingerprinting"] --> F["6 · Takeover proof (gated)"] --> G["7 · Reporting and hand-off"]
```

### Phase 0 — Intake and record model

1. Complete the authorisation record above.
2. List the in-scope apex domains and known subdomains from the enumeration
      hand-off.
3. For each apex, identify the authoritative nameservers from the parent
      zone's NS records.
4. Pull each zone's SOA and note the primary master, responsible party,
      serial, and timers.
5. Record each zone's DNSSEC posture: unsigned, NSEC, or NSEC3.
6. Agree the proof window, marker content, and disclosure route before any
      active step.

### Phase 1 — Zone transfer attempts

7. Attempt AXFR against every authoritative server for every in-scope zone,
      one server at a time.
8. Record the exact outcome per server: full zone, refused, not
      authoritative, timeout, or error code.
9. Where a transfer succeeds, save the raw output as evidence immediately,
      before any analysis.
10. Attempt IXFR only where a plausible serial is known and the scope covers
       it; record the same way.
11. Note inconsistencies between servers — a transfer granted by one
       secondary and refused by the primary is itself a provisioning
       finding.

### Phase 2 — Zone content analysis

12. Parse each obtained zone into a working inventory: hosts by record type,
       environment label, function.
13. Flag records never visible in public enumeration: internal naming, test
       and staging systems, management interfaces, legacy hosts.
14. Extract every external pointer — CNAME, NS, MX, SRV, TXT targets — into
       the dangling candidate list.
15. Grade the transfer finding by content, not by the fact of transfer
       alone: a zone of public web hosts is not a zone mapping the internal
       estate.

### Phase 3 — DNSSEC zone walking (signed zones)

16. For NSEC zones, walk the chain from the apex and reconstruct the signed
       name list.
17. For NSEC3 zones, collect the hashed names and assess offline-cracking
       feasibility honestly: record iteration count and salt posture.
18. Feed every recovered name back into the inventory and the dangling-record candidate list.
19. Record what the walk did *not* recover; NSEC3 with sound parameters is a
       partial control, and the report should say exactly how partial.

### Phase 4 — Dangling-record fingerprinting

20. For each external pointer, resolve the chain to its end and record the
       terminal response.
21. Match the terminal response against the provider fingerprint matrix in
       this skill.
22. Classify each candidate: claimable, conditionally claimable, provider-protected, alive, or unknown.
23. Eliminate false positives: wildcard configurations, provider domain
       verification, parked-but-owned resources, tenants that still exist.
24. Present candidates if per-claim approval is required.

### Phase 5 — Takeover proof (gated)

25. Confirm the takeover gate is met for this hostname and provider before
       creating anything.
26. Claim the resource under the tester's own account.
27. Serve only the approved harmless marker.
28. Request the target hostname, capture the marker as a screenshot, and
       save the DNS and HTTP evidence.
29. Release the claim completely — delete the resource or unbind the name —
       and verify the release by re-resolving and re-requesting the
       hostname.
30. Record claim time, release time, and account used.

### Phase 6 — Reporting and hand-off

31. Write findings in the Evidence → Finding → Path form described later in
       this skill.
32. Pair every finding with its defence: ACL and TSIG for transfers, record
       hygiene for dangling pointers.
33. Hand proof packages to the disclosure route within the agreed window —
       takeover findings age badly, because anyone else can claim the name
       too.
34. Purge zone copies and working data on schedule.

## Techniques

### The DNS record model the attacks need

Zone transfer and takeover both exploit the gap between what a record *says*
and what is *true now*. This refresher covers only the machinery the
techniques depend on. RFC 8499 is the terminology reference when a report
needs precise language.

**Zones and authority.** A zone is the portion of the namespace one operator
administers as a unit. The apex carries an SOA record and NS records;
everything below the apex is data its authoritative servers answer for
without referral. A hostname can be *delegated* out of the zone by NS
records at a non-apex name, creating a child zone with its own authority —
the mechanism behind dangling NS takeover.

**SOA — Start of Authority.** One per zone, at the apex. Its fields matter
operationally:

| Field | Meaning | Why the tester cares |
|---|---|---|
| MNAME | Primary master server | The first AXFR target; the zone's source of truth |
| RNAME | Responsible party mailbox | Often a real contact; encodes the first dot as `@` |
| Serial | Zone version number | Drives IXFR; conventionally `YYYYMMDDNN`, revealing edit cadence |
| Refresh / Retry | How often secondaries poll the primary, and the retry interval after failure | Shows how fast a fix — or a poisoning — propagates |
| Expire | How long a secondary serves stale data | A long expire hides primary failures for weeks |
| Minimum | Negative-caching TTL (RFC 2308) | Bounds how long "this name does not exist" is cached |

**NS — nameserver records.** At the apex they name the authoritative
servers. In the parent zone, the same names form the delegation. The two
sets should match; mismatch produces lame delegations and confusing transfer
results, and is itself evidence of unmanaged DNS change.

**AXFR and IXFR — query types, not records.** AXFR (QTYPE 252) requests the
entire zone. IXFR (QTYPE 251) requests only the changes between a
client-supplied serial and the current serial (RFC 1995, within RFC 5936's
transfer protocol). Neither appears *in* a zone; both are asked *of* a
server. That distinction matters in reports: a server does not "have AXFR
enabled in its records" — it answers transfer queries from unauthorised
sources.

**CNAME chains.** A CNAME aliases one name to another, and resolvers follow
the chain across zones and providers until they reach address records. Three
properties drive takeover work:

- The alias owner controls nothing about the target; the target's owner may
  not know the alias exists.
- A CNAME at a name forbids other record types at that name (verification
  TXT records sit at a prefixed name instead — a useful signal in a zone).
- Chains break silently. When the terminal resource is deleted, the alias
  still resolves and the failure only appears at the final hop — precisely
  the dangling state.

**TTL behaviour.** Every record carries a time to live; caches honour it,
and so does the attacker's clock:

- A low TTL on a dangling CNAME means a fix propagates fast — and so would
  an attacker's claim.
- A long TTL means a cached answer can mask both the dangling state and its
  remediation for hours; verify at the authoritative server, not a resolver.
- Negative answers are cached for the SOA minimum TTL. A provider error page
  over HTTP is not a DNS answer and is not cached as one — fingerprint check
  and proof check are different requests.

### Zone transfer methodology

**Step 1 — Find the authoritative servers.** Query the zone's NS records,
and confirm them from the parent side where the registry exposes them:

```
dig +noall +answer example.com NS
dig +noall +answer example.com SOA
```

Every listed server is a separate attempt. Operators routinely restrict
transfers on the primary and forget a secondary, or restrict the
registrar-hosted servers and forget the one they self-host.

**Step 2 — Attempt the transfer.** The canonical form names the server with
`@`, the zone, and the type:

```
dig @ns1.example.com example.com AXFR

# TCP is the transfer transport; force it explicitly when
# behaviour is unclear (dig uses TCP for AXFR by default)
dig +tcp @ns1.example.com example.com AXFR

# Save the raw transfer as evidence in zone-file form
dig @ns1.example.com example.com AXFR > example.com-axfr.txt
```

Outcomes and what they mean:

| Outcome | Server behaviour | Interpretation |
|---|---|---|
| Full zone returned, ends with the SOA repeated | Transfer granted | Finding: unauthenticated zone disclosure |
| `Transfer failed.` | Server refused or is not authoritative for the requester | Control working on this server; try the others |
| `communications error ... connection reset` | TCP blocked or ACL drop | Network-layer restriction; record, do not hammer |
| Partial zone, then error | Transfer aborted mid-stream | Provisioning or firewall fault; preserve the partial output as evidence |
| Server answers ordinary queries but not AXFR | Normal authoritative service | Expected posture; the attempt is complete for this server |

**Step 3 — Read what a successful transfer reveals.** The zone file is an
intelligence product:

- **Naming schemes.** Patterned hostnames (`web01`–`web12`, `db-fra-02`)
  tell an attacker how to guess the names *not* in the zone.
- **Environment labels.** `dev`, `staging`, `uat`, `test`, `old`, `legacy`,
  `backup` — staging systems routinely run weaker authentication and older
  code, and the zone announces them.
- **Forgotten hosts.** Names whose services died years ago but whose records
  persist; each is a soft target or a dangling pointer waiting to be found.
- **Internal leakage.** RFC 1918 addresses in a public zone, internal names
  in CNAME and SRV targets, TXT records carrying verification tokens, SPF
  includes mapping the mail estate, occasionally pasted credentials.
- **Mail and trust structure.** MX priorities, SRV records for directory and
  collaboration services, CAA records naming permitted CAs — the zone
  describes the organisation's trust decisions in its own words.

**Step 4 — IXFR notes.** IXFR asks for the delta between two serials. It
matters because servers that refuse AXFR sometimes answer IXFR, and a delta
history reveals recent change — a hostname added last week and removed this
week still appears in a lagging secondary's delta window.

```
dig @ns1.example.com example.com IXFR=2024010101
```

Expect most public servers to answer IXFR with the full zone (AXFR-style
fallback is permitted) or refuse both. Record each server's behaviour;
inconsistency between secondaries is provisioning evidence.

**Step 5 — Secondary provisioning mistakes.** Beyond the classic "AXFR open
to the world", watch for:

- Transfers permitted to large public resolvers' networks because an ACL was
  written against the wrong list.
- A replacement secondary provisioned from a permissive template, never
  hardened afterwards.
- Transfer allowed over IPv6 while the ACL covers only the IPv4 listener
  (test both stacks: `dig -6 @ns1.example.com example.com AXFR`).
- Cloud DNS secondaries whose transfer-peer setting was left permissive
  during a migration.

## Deep dive: NSEC walking and DNSSEC zone enumeration

DNSSEC signs records so resolvers can verify them. It was never designed to
hide the zone's contents, and its original mechanism makes enumeration a
protocol feature. RFC 4033 introduces the security model; RFC 4034 defines
the resource records, including NSEC and NSEC3.

**NSEC — the linked list.** To prove a name does not exist, a signed zone
publishes NSEC records that chain every owner name to the next in canonical
order. Walking the chain is therefore a complete enumeration: query the apex
NSEC, read the "next domain" field, query that name's NSEC, and continue
until the chain closes.

```
# Read the first link in the chain
dig @ns1.example.com example.com NSEC +noall +answer

# ldns provides a dedicated walker for NSEC zones
ldns-walk example.com @ns1.example.com
```

The walk is authoritative, complete, and quiet — each query is an ordinary
DNS request. Feed recovered names into the same inventory and dangling
analysis as a transferred zone. The finding is rarely "DNSSEC is broken" —
it is "the signed zone publishes its full name list, including these internal
and staging names, despite the transfer control working." AXFR ACLs do not
mitigate an NSEC walk; the two disclosures are independent.

**NSEC3 — hashed names, honest limits.** NSEC3 (RFC 5155, within the RFC
4034 family) replaces names in the chain with salted, iterated hashes. The
chain is still walkable — the hashes are public — but recovering names
requires offline dictionary cracking. Tools in the nsec3walker class collect
the complete NSEC3 chain from a zone's servers; hashcat-class cracking then
tests candidate names against the collected hashes.

Assessment discipline for NSEC3:

- Record the parameters: iteration count and salt are visible in the apex
  NSEC3PARAM record (`dig example.com NSEC3PARAM`). Low iterations and a
  static salt make dictionary recovery cheap.
- Predictable hostnames fall first. Host naming is low-entropy; a wordlist
  built from the organisation's own public names recovers much of a typical
  zone, and the report should show the fraction actually recovered.
- State the residual honestly: NSEC3 raises the cost of enumeration, it does
  not prevent it. Modern guidance (RFC 9276) recommends zero iterations and
  treats NSEC3 as a mild speed bump; durable defences are minimal zone
  contents and, where supported, online signing.

## Deep dive: subdomain takeover

### The dangling-CNAME model

A subdomain takeover needs exactly three conditions:

1. **A record the organisation controls** — typically a CNAME — points at a
      third-party service.
2. **The resource at the far end is gone** — the app deleted, the bucket
      removed, the site unpublished — while the record remains. The record
      is *dangling*.
3. **The provider lets a stranger claim the name** — the resource identifier
      (app name, bucket name, site name) is available for anyone to
      register, and the provider routes by the hostname or the identifier
      without verifying domain ownership.

Remove any one condition and there is no takeover. Most false positives come
from misreading condition 2 or 3: the resource still exists but errors for
another reason, or the provider now verifies domain ownership before
routing. Fingerprinting exists to establish conditions 2 and 3 from evidence
before the gated claim tests them.

### Fingerprinting discipline

Resolve the chain, request the service, and record both answers verbatim:

```
# Where does the name point?
dig +noall +answer status.example.com CNAME

# Follow the whole chain to the terminal name
dig +trace status.example.com

# What does the service at the end say?
curl -s -i https://status.example.com/ | head -n 30
```

The provider's unclaimed-resource error — its exact wording — is the
fingerprint. Public research, above all EdOverflow's `can-i-take-over-xyz`
repository, catalogues these fingerprints and each provider's claim
behaviour; consult it as a living reference and verify against the live
response, because providers change error pages and verification behaviour
without notice.

### Provider fingerprinting matrix

"Claimable" below means *was claimable as documented in public research* —
the live proof, under the gate, settles a specific hostname.

| Provider / service | Typical CNAME target | Unclaimed fingerprint | Claim behaviour (public research) |
|---|---|---|---|
| GitHub Pages | `<user>.github.io` | "There isn't a GitHub Pages site here." | Claimable by publishing a site for the name; configured domain verification blocks the claim — check for a verification TXT |
| Amazon S3 (website hosting) | `<bucket>.s3-website-<region>.amazonaws.com` | `NoSuchBucket` error document | Claimable by creating a bucket with the exact name **in the same region**; wrong region fails and misleads testers |
| Azure App Service | `<app>.azurewebsites.net` | "404 Web Site not found" | Claimable by creating an app with the same globally-unique name; domain verification (asuid TXT) blocks where configured |
| Azure Traffic Manager / other Azure endpoints | `*.trafficmanager.net`, service-specific hosts | Service-specific NXDOMAIN or error | Mixed; several Azure services historically claimable, verification adoption varies |
| Heroku | `<app>.herokuapp.com`, `*.herokudns.com` | "No such app" / "There's nothing here, yet." | Claimable by creating an app with the same name and adding the custom domain |
| Shopify | `shops.myshopify.com` | "Sorry, this shop is currently unavailable." | Generally **not** claimable per public research: the store identifier cannot be re-registered to impersonate; treat as provider-protected unless a live gated proof says otherwise |
| Fastly | Service-specific CNAME (e.g. `*.global.prod.fastly.net` family) | "Fastly error: unknown domain" | Claimable by adding the domain to a service on the tester's own account where the original is deleted; Fastly has added ownership controls — verify live |
| Ghost (hosted blog) | `<blog>.ghost.io` family | "The thing you were looking for is no longer here..." style error | Historically claimable; verify live |
| Surge | `<project>.surge.sh` | "project not found" style response | Claimable by publishing a project with the same name |
| Bitbucket Cloud pages | `<workspace>.bitbucket.io` | "Repository not found" style 404 | Historically claimable; verify live |
| WordPress.com | `<site>.wordpress.com` | Site-unavailable messaging | Identifier reuse restricted; generally provider-protected — verify, do not assume |
| Zendesk | `<org>.zendesk.com` | "Help Center closed" / no-such-account responses | Mixed historical reports; unknown until a gated proof |

Reading the matrix honestly:

- **Fingerprint ≠ proof.** The error page establishes the resource is
  absent. Only the gated claim establishes that *you* could take it —
  providers close claim paths regularly, so last year's research is a
  hypothesis.
- **Verification features change everything.** GitHub's verified domains,
  Azure's `asuid` TXT, and similar controls mean two hostnames at the same
  provider can have opposite outcomes. Check verification records first.
- **Region and namespace details decide S3 and Azure.** A failed claim
  usually means the bucket was created in the wrong region or the name
  differs by one character — re-read the CNAME target exactly.
- **Some fingerprints are shared.** CDNs and resellers front many backends;
  confirm which provider terminates the chain before attributing claimability.

### The takeover proof, step by step

Within the gate, the proof is deliberately boring:

1. Re-resolve the hostname and save the dangling chain evidence, timestamped.
2. Capture the provider fingerprint response and save it raw.
3. In the tester's own provider account, claim the resource identifier
   exactly as the CNAME names it.
4. Bind the target hostname if the provider separates claiming the
   identifier from adding the domain.
5. Publish only the approved marker: a plain page or file carrying text such
   as the engagement reference and "subdomain takeover proof — authorised
   test". No scripts, no redirects, no styling imitating the real service.
6. Request the hostname over HTTPS and HTTP, screenshot the marker under the
   client's hostname, and save the response headers.
7. Release: delete the resource or unbind and delete, so the identifier
   returns to the unclaimed state.
8. Verify the release: the fingerprint response must be back, and the marker
   must be gone.
9. Assemble the package — DNS chain, fingerprint, claim screenshot, release
   verification, timestamps, account used — and disclose the same day.

### Takeover impact, stated precisely

Report the impact the specific hostname supports, not the generic worst case:

- **Content control under a trusted name.** The attacker serves arbitrary
  content as `something.client.example`. Users, partners, and search indexes
  extend the parent brand's trust to it.
- **Cookie scope.** Cookies set with `Domain=example.com` are sent to every
  subdomain. A claimed host receives them, and — where the parent application
  accepts subdomain-set cookies — can set cookies the parent will read,
  enabling session-fixation style attacks. State which direction the
  evidence supports for this target.
- **CORS and trust inheritance.** APIs that whitelist `*.example.com`
  origins, SSO redirect allowlists, CSP wildcards, and services that treat
  any subdomain as the customer all inherit the claimed host.
- **Phishing realism.** A valid HTTPS certificate is obtainable for a claimed
  host through ordinary ACME issuance once content control is proven — the
  padlock tells the victim nothing.
- **Email-adjacent exposure.** A claimed host that also appears in SPF
  includes, or a dangling MX (below), moves impact from web trust to mail
  trust. Check every role the name plays before writing the impact paragraph.

### Dangling NS delegations — lame delegation takeover

A subdomain can be delegated wholesale: NS records in the parent zone hand a
child zone to external nameservers. When the operator abandons that child
zone — the DNS hosting account lapses, the zone is deleted at the provider —
the delegation dangles, and whoever re-registers the zone at that provider
controls *every* record under the subdomain: A, MX, TXT, verification
tokens, all of it.

Detection:

```
# Delegation for the child zone, from the parent side
dig +noall +answer app.example.com NS

# Do those servers answer authoritatively for the zone?
dig @ns.provider.example app.example.com SOA
```

Signals: the delegated servers return REFUSED or SERVFAIL for the child
zone, the provider reports no such zone, or the zone resolves nowhere while
the delegation persists. This is strictly more powerful than a CNAME
takeover and is reported at higher severity — the gated claim step is
creating the zone at the provider and adding one harmless marker record,
followed by the same release discipline. Where the provider assigns server
names per account, re-registration may be impossible; say so from evidence
rather than assuming either way.

### Dangling MX

An MX record pointing at a decommissioned mail host or a lapsed hosted-mail
tenant yields no content control — it yields the organisation's inbound mail
for that domain if the far end can be re-registered. Detection is reading
the MX set and resolving each exchanger:

```
dig +noall +answer example.com MX
dig +noall +answer mail-provider-host.example A
```

Per this skill's authorisation rules, dangling MX findings are reported from
evidence and **not** proved by claiming, absent explicit separate
authorisation covering mail interception. The report should still be urgent:
password resets and confidential correspondence route by MX.

## Deep dive: DNS rebinding (bounded treatment)

Rebinding is a browser-side attack that abuses DNS answers changing over
time: a name first resolves to the attacker's public server, which serves a
page; the name is then re-resolved — after a near-zero TTL expires — to a
private address such as `169.254.169.254` or a LAN host, and the attacker's
script, running under the name's origin, reads the internal service as same-origin traffic.

This skill covers rebinding only at model level:

- **Where it is tested.** Web assessments of URL-fetching services, admin
  interfaces on internal addresses, and local agents with HTTP APIs. Full
  browser exploitation belongs to the web testing skills; DNS work here is
  limited to confirming the resolver behaviour the attack needs.
- **What the DNS layer contributes.** TTL honesty (some resolvers pin or
  floor TTLs), multi-answer rotation, and whether the target's resolver
  filters private addresses in responses (rebinding protection such as
  `stop-dns-rebind` class resolver options).
- **The honest boundary.** Demonstrating rebinding against a client's own
  browser fleet or internal service requires its own scope line. Do not
  improvise it as a side effect of zone work.

## Deep dive: cache snooping (survey depth)

Cache snooping asks a recursive resolver what it has recently resolved,
revealing which names the resolver's user population has visited. The
classic technique sends a query with the recursion-desired (RD) bit cleared:
the resolver answers only from cache, and a hit — especially its remaining
TTL — betrays a recent lookup.

```
# Non-recursive query: answer only if already cached
dig @resolver.example target.example.com A +norecurse
```

Survey-depth rules: the technique is described so the tester recognises it
and can check whether a client's own resolvers expose it. It is not a
data-collection method for engagements — enumerating what a shared
resolver's users looked up is surveillance of third parties and outside
ordinary scope. Full cache attack work, including poisoning, belongs to
the cache attack skill.

## Tooling

> [!TIP]
> Capability first, tools second. Any tool that provides the capabilities below honestly is acceptable, and no tool's output is a finding until verified against authoritative DNS.

| Capability | Why it matters |
|---|---|
| Authoritative query control | Ask a *named* server, over TCP or UDP, with chosen flags (RD on/off) — most DNS testing errors come from unknowingly asking a cache |
| Transfer client | Issue AXFR/IXFR and save the complete raw result |
| Chain resolution | Show the full CNAME chain and terminal answer, not just the first hop |
| Bulk record collection | Gather CNAME/NS/MX targets estate-wide so dangling analysis is exhaustive, not sampled |
| Fingerprint matching | Compare terminal responses against known unclaimed-resource fingerprints |
| Zone walking | Follow NSEC chains; collect NSEC3 hash sets completely |
| Evidence capture | Timestamped raw output and screenshots, stored together |

**dig (BIND utilities)** is the reference tool for this skill; it is
scriptable, exact about which server it asked, and prints what actually came
back. Working command set:

```
# Authoritative servers and zone metadata
dig +noall +answer example.com NS
dig +noall +answer example.com SOA
# Zone transfer attempts (per server)
dig @ns1.example.com example.com AXFR
dig @ns1.example.com example.com IXFR=2024010101
# Record-level checks for dangling analysis
dig +noall +answer status.example.com CNAME
dig +noall +answer example.com MX
dig +noall +answer app.example.com NS
# DNSSEC posture and walking inputs
dig +noall +answer example.com DNSKEY
dig +noall +answer example.com NSEC3PARAM
dig @ns1.example.com example.com NSEC +noall +answer
# Cache snooping posture check (own resolvers only)
dig @resolver.example target.example.com A +norecurse
# Always verify a "fix" at the authority, bypassing caches
dig @ns1.example.com status.example.com CNAME +noall +answer
```

**dnsrecon** automates the standard record sweep and the transfer attempt
across all authoritative servers — a good completeness check on manual work:

```
dnsrecon -d example.com
dnsrecon -d example.com -t axfr
```

**Subjack-class takeover scanners** take a hostname list, resolve CNAMEs,
request the services, and match responses against fingerprint databases.
Their role here is triage: candidates for the manual Phase 4 verification,
never findings. A representative invocation (flags vary by tool/version):

```
subjack -w subdomains.txt -t 100 -timeout 30 -ssl -o candidates.txt
```

**NSEC tooling.** `ldns-walk` (ldns examples) walks NSEC zones against a
named server. nsec3walker-class tools collect complete NSEC3 chains; offline
cracking of the hashes is ordinary cracking work with a hostname wordlist,
recorded with the zone's NSEC3 parameters beside it.

**Browser and `curl`** are evidence tools: the fingerprint response and the
proof marker must be captured as a user would see them, headers included.

Tooling rules:

- Pin the server in every command that supports a finding. "dig said so"
  without an `@server` is a cache's opinion.
- Save raw output before formatting it; raw output is the evidence.
- Treat scanner fingerprint databases as dated research. A mismatch means
  verify by hand, not that the tool broke.
- Never let a bulk scanner claim resources. Claiming is manual and gated.

## Evidence & reporting

### The evidence package

For each zone transfer success:

- The exact command, server, timestamp, and source address.
- The complete raw zone output, hashed and stored with the engagement
  evidence.
- The per-server outcome table, including refusals — the contrast between
  servers is part of the finding.

For each takeover proof:

- The dangling chain: timestamped CNAME resolution from the authoritative
  server.
- The provider fingerprint response, raw.
- The claim: account used, resource identifier, timestamp.
- The proof: screenshot of the harmless marker served under the client's
  hostname, plus response headers.
- The release: timestamp and post-release resolution showing the fingerprint
  state restored.
- For unclaimed candidates: chain and fingerprint evidence, with the explicit
  note that claimability is assessed, not demonstrated.

### Finding structure

Write every finding as Evidence → Finding → Path:

- **Evidence** — query outputs, transfer excerpts, fingerprints, and
  screenshots, each timestamped.
- **Finding** — the graded statement: what is exposed or claimable, on which
  hostname, since when (where records or history show it), at what
  confidence.
- **Path** — what an attacker does with it next: the staging host found in
  the zone becomes the phishing lure; the claimed subdomain inherits the
  wildcard CORS policy. Paths come from this estate's evidence, not generic
  text.

### Severity calibration

| Finding | Typical grading | Calibration note |
|---|---|---|
| AXFR open, zone maps internal/staging estate | High | Content drives the grade; internal naming and management hosts are the multiplier |
| AXFR open, zone is public web hosts only | Medium | Still a control failure and a reconnaissance gift; grade the content honestly |
| NSEC walk exposes sensitive names | Medium | Independent of the AXFR result; the names exposed set the grade |
| Takeover proved on a host with cookie/CORS inheritance | High | Demonstrated claim plus a named trust relationship |
| Takeover proved on an isolated marketing host | Medium | Real brand and phishing risk; no session or API inheritance shown |
| Dangling record fingerprinted, claim not gated/proved | Low–Medium, as "potential" | Never reported as a confirmed takeover |
| Dangling NS delegation, zone re-registerable | High | Whole-subdomain control including MX and TXT |
| Dangling MX, evidence only | Medium–High | Mail interception potential; urgency comes from reset traffic |

### Disclosure timing

Takeover findings are perishable: the released name stays claimable by the
next person who fingerprints it. Deliver packages the day the proof
completes, and state plainly that release does not remediate — only removing
or repointing the record, or the client claiming the resource, closes it.

## Defence notes

**Zone transfer.**

- Restrict AXFR/IXFR by ACL to the exact secondaries that need transfers, on
  every authoritative server, both address families.
- Require TSIG (RFC 8945) authentication in addition to address ACLs, so a
  spoofed or reassigned address is not enough.
- Audit transfer configuration after every DNS migration and provider
  change — the permissive template appears during moves, not steady state.
- Alert on transfer queries from non-secondary sources; a refused AXFR is
  reconnaissance worth a log line someone reads.

**DNSSEC enumeration.**

- Prefer NSEC3 with current guidance parameters (RFC 9276: iterations 0,
  salt discouraged), understood as cost-raising, not prevention.
- Where supported, evaluate online signing (compact / NSEC white lies) that
  avoids publishing the name list at all.
- Keep internal and staging names out of the public zone — split-horizon
  DNS exists so public enumeration finds nothing worth finding.

**Dangling records.**

- Scan external records continuously: resolve every CNAME/NS/MX target,
  match provider fingerprints, alert on unclaimed responses. Run the same
  check in CI for infrastructure-as-code, so a record pointing at a
  to-be-deleted resource fails the pipeline.
- Make resource deletion two-step: remove or repoint the DNS record *first*,
  wait out the TTL, then delete the provider resource.
- Enable provider domain verification (GitHub verified domains, Azure
  `asuid`, equivalents) on every custom domain; verification converts a
  takeover into a non-event.
- Monitor certificate transparency logs: an unexpected certificate for a
  subdomain is often the first visible sign someone claimed it.
- Watch registry and provider account renewals: dangling delegations
  usually trace back to a lapsed DNS hosting account.
- Keep an owned inventory join between DNS records and cloud resources; a
  record whose resource owner has left is a takeover on a timer.

## Common mistakes

- Attempting AXFR against only the primary and reporting "transfers
    restricted" while a forgotten secondary answers anyone.
- Querying a public resolver instead of the authoritative server and
  reporting a cached answer as the zone's current state.
- Reading an HTTP error page as a DNS result, or calling a fingerprint a
  takeover. The error page shows absence; only a gated claim shows
  claimability.
- Claiming a resource and leaving it in place while waiting for the client
  to respond — that is squatting, and it converts the tester into the
  exposure.
- Serving a proof page that mimics the client's real service, runs scripts,
  or collects visitor data; or forgetting release verification — the claim
  is not closed until the fingerprint state is confirmed restored.
- Creating an S3 bucket in the wrong region, watching the claim "fail", and
    reporting a claimable name as safe.
- Ignoring verification records (verified domains, `asuid` TXT) and
    predicting a takeover the provider would have blocked.
- Treating NSEC walking as a DNSSEC failure rather than a design property,
    or claiming NSEC3 "solves" enumeration.
- Reporting dangling MX as low severity because "it is only mail", when
    password resets route by mail.
- Checking only CNAMEs and missing the dangling NS delegation that hands
    over the entire subdomain.
- Grading every open transfer High regardless of content, which teaches the
    client to ignore the grade when the zone really does map the estate.

## Worked walkthrough

Proving and closing a dangling-CNAME subdomain takeover in a
tester-owned lab zone. The zone `lab.example.org` and the provider
name below are fictional; the marker is `LAB-MARKER-DNS-01`. The
sequence mirrors a real engagement exactly, minus the real names:
find, prove claimability, claim only in your own account, verify
with a harmless marker, hand back, and fix the lifecycle gap.

> [!CAUTION]
> Claiming a name is an active, state-changing step. It happens only
> where the authorisation record names the zone, the provider, and
> the account you will claim in — and only with a benign marker page.
> Never serve content that collects credentials or imitates the
> owner's service.

### Step 1 — Inventory the zone and spot the dangling record

From the authorised zone export (or AXFR, if the scope permits it):

```bash
dig +noall +answer AXFR lab.example.org @ns1.lab.example.org \
  | tee lab-dns/zone-export.txt
grep -E '\sCNAME\s' lab-dns/zone-export.txt
```

Suppose the export contains:

```text
promo.lab.example.org. 3600 IN CNAME promo-lab.provider-example.net.
```

The marketing site behind it was decommissioned last quarter. The
question is whether `promo-lab.provider-example.net` still exists
in the provider account it was created in.

### Step 2 — Resolve the chain and read the failure mode

```bash
dig +short CNAME promo.lab.example.org
dig +short promo-lab.provider-example.net
dig promo-lab.provider-example.net
```

Three outcomes matter. A live answer means the target exists — stop,
it is not dangling. `NXDOMAIN` on the target means the provider name
is unclaimed and the subdomain is takeover-shaped. A provider error
page over HTTPS (the classic "no such app/site" fingerprint) is the
third shape: DNS resolves to shared provider infrastructure, but no
tenant owns the name. Record the full resolver output with a
timestamp; provider fingerprints change, so the evidence is the
response you actually observed, not a list you remembered.

### Step 3 — Check claimability without claiming

Before any active step, confirm from the provider's own
documentation how names are claimed and whether domain verification
(such as a TXT ownership record) prevents another account from
binding the custom domain. Microsoft's dangling-DNS guidance and
GitHub's custom-domain verification for Pages are the pattern:
where verification exists and is enforced, a dangling record may be
unclaimable, and the finding is "dangling but protected" — still
worth removing, differently severe. This check is what separates a
proven finding from a scanner's guess.

### Step 4 — Claim in your own account and serve the marker

With the claim step named in scope, register
`promo-lab.provider-example.net` in the tester-owned provider
account and bind `promo.lab.example.org` as its custom domain.
Serve exactly one page:

```html
<!doctype html>
<title>LAB-MARKER-DNS-01</title>
<p>Authorised takeover proof for promo.lab.example.org.
   No data is collected. Contact: security@example.org</p>
```

Then verify from outside your own resolver path:

```bash
dig +short promo.lab.example.org
curl -s https://promo.lab.example.org/ | grep LAB-MARKER-DNS-01
```

A marker served under the owner's subdomain, from your account, is
the proof. Screenshot it with the URL visible, keep the `dig` and
`curl` transcripts, and note the exact times.

### Step 5 — Hand back and fix the lifecycle

1. Notify the owner through the agreed channel with the evidence
   pack: zone record, NXDOMAIN transcript, claim timestamp, marker
   screenshot.
2. Owner removes the CNAME (the actual fix) or reclaims the name;
   you then delete the provider resource and confirm the subdomain
   no longer serves the marker:

   ```bash
   curl -s https://promo.lab.example.org/ | grep LAB-MARKER-DNS-01 \
     || echo "marker gone"
   ```

3. The durable recommendation is lifecycle, not the single record:
   decommissioning a service deletes its DNS in the same change;
   periodic dangling-record scans compare zone exports against
   provider inventories; custom-domain verification TXT records are
   added wherever the provider supports them, so even a dangling
   record cannot be bound by another account.
4. Severity is argued from what the subdomain could have done —
   cookie scope, trust in mail authentication alignment, user
   belief — not from the marker page, which deliberately did
   nothing.

Evidence -> Finding -> Path closes the report: the transcripts are
the evidence, the claimable dangling CNAME is the finding, and the
path is the decommissioning gap that will recreate it unless the
lifecycle changes.


## Self-check

Before closing any run with this skill, confirm:

- [ ] Authorisation record complete, with zones, hostnames, and nameservers
        in scope
- [ ] Takeover gate confirmed before every claim, per hostname and per
        provider
- [ ] AXFR attempted against every authoritative server, both address
      families where present, every outcome recorded including refusals
- [ ] Successful transfers saved raw, hashed, and stored as engagement
      evidence
- [ ] Zone contents analysed for naming schemes, environments, forgotten
        hosts, and leakage
- [ ] IXFR behaviour checked where a serial was known
- [ ] Signed zones assessed: NSEC walked or NSEC3 parameters and recovery
        fraction stated honestly
- [ ] Every external pointer (CNAME, NS, MX, SRV) carried into dangling
        analysis
- [ ] Fingerprints captured raw and matched against current public research,
        then verified live
- [ ] Provider verification controls checked before any claimability
        prediction
- [ ] Each proof followed claim → marker → screenshot → release → release-verification in one sitting
- [ ] No claimed resource left in place, no real traffic touched, no mail
        claimed without its own authorisation
- [ ] Dangling NS and MX findings reported at their real severity, MX from
        evidence only
- [ ] Findings written as Evidence → Finding → Path with content-based
      grading; takeover packages disclosed the same day; zone copies purged

## Sources & references

- RFC 5936 — DNS Zone Transfer Protocol (AXFR). https://www.rfc-editor.org/rfc/rfc5936
- RFC 8499 — DNS Terminology. https://www.rfc-editor.org/rfc/rfc8499
- RFC 4033 — DNS Security Introduction and Requirements (DNSSEC).
    https://www.rfc-editor.org/rfc/rfc4033
- RFC 4034 — Resource Records for the DNS Security Extensions (NSEC, DNSKEY,
    RRSIG). https://www.rfc-editor.org/rfc/rfc4034
- RFC 5155 — DNS Security (DNSSEC) Hashed Authenticated Denial of Existence
    (NSEC3). https://www.rfc-editor.org/rfc/rfc5155
- RFC 9276 — Guidance for NSEC3 Parameter Settings. https://www.rfc-editor.org/rfc/rfc9276
- RFC 1995 — Incremental Zone Transfer in DNS (IXFR). https://www.rfc-editor.org/rfc/rfc1995
- RFC 8945 — Secret Key Transaction Authentication for DNS (TSIG).
    https://www.rfc-editor.org/rfc/rfc8945
- EdOverflow — can-i-take-over-xyz: public research repository of takeover
  fingerprints and per-provider claim behaviour.
  https://github.com/EdOverflow/can-i-take-over-xyz
- OWASP — Subdomain Takeover (Web Security Testing Guide).
  https://owasp.org/www-community/attacks/Subdomain_Takeover
- HackerOne — public disclosed subdomain takeover reports (Hacktivity).
  https://hackerone.com/hacktivity
- PortSwigger Web Security Academy — DNS and rebinding background.
  https://portswigger.net/web-security
- BIND 9 Administrator Reference Manual — dig, TSIG, transfer ACLs.
  https://bind9.readthedocs.io/

- Microsoft Learn — Prevent dangling DNS entries and avoid subdomain
  takeover: dangling CNAME risk, `asuid` TXT domain verification,
  alias records, and dangling-DNS detection in Azure.
  https://learn.microsoft.com/en-us/azure/security/fundamentals/subdomain-takeover
- GitHub Docs — Verifying your custom domain for GitHub Pages:
  domain verification stops other users taking over the domain or its
  immediate subdomains; wildcard DNS is strongly discouraged.
  https://docs.github.com/en/enterprise-cloud@latest/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages

> [!IMPORTANT]
> Provider fingerprints and claim behaviour are volatile. A source
> above tells you how claiming is supposed to work; the finding
> still rests on the response you observed, timestamped, in the
> authorised zone.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-dns-attacks - DNS as an attack surface.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_dns_attacks.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py dns-attacks --help
```

Sinopsis: `usage: offensive_dns_attacks [-h] [--axfr DOMAIN] [--nsec DOMAIN] [--takeover HOSTFILE] [--ns NS] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py dns-attacks --axfr target.tld
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py dns-attacks --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--axfr DOMAIN` | — |
| `--nsec DOMAIN` | — |
| `--takeover HOSTFILE` | — |
| `--ns NS` | nameserver IP (opsional) |
| `--timeout TIMEOUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
