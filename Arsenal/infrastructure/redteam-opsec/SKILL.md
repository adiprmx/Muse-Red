---
name: redteam-opsec
description: Operational security tradecraft for authorized red team engagements covering attribution management, infrastructure hygiene, and safe engagement conduct from planning to teardown.
---

# Red Team OPSEC
Tradecraft, attribution management, and engagement hygiene that keep an authorized operation deniable to detection, traceable only to its approved infrastructure, and clean to close out.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Operational security (OPSEC) for a red team is not secrecy for its own
sake. It is the disciplined control of every signal an operation emits:
network indicators, host artifacts, timing patterns, operator habits,
infrastructure relationships, and the paperwork that ties them together.
A technically brilliant intrusion that burns its infrastructure in the
first hour, leaks the client's name in a DNS query, or leaves an operator's
home IP address in a server log has failed, even if it reached its objective.

This skill treats OPSEC as an engineering problem with three layers:

- **Strategic OPSEC** — how the operation is designed: infrastructure
  separation, persona and attribution management, legal and contractual
  cover, and the decision of what the operation is allowed to look like
  from the defender's side of the glass.
- **Operational OPSEC** — how the operation is run day to day: traffic
  shaping, working hours, tool selection, communication discipline, and
  the handling of credentials, loot, and evidence.
- **Tactical OPSEC** — what happens on a single host or link in a single
  minute: process names, command lines, file touches, log entries, and
  the order in which actions are taken so that no single action betrays
  the whole.

> **The principle:** If you cannot answer those four questions, you are not running OPSEC — you are hoping.

Good OPSEC is measurable. You should be able to answer, at any moment: what does the defender see, what can they correlate, what can they attribute, and what happens to the operation if this one node, account, or operator is burned?

Core principles that run through everything below:

1. **Compartmentation beats concealment.** Assume any single element
   will be discovered. Design so that discovery of one element reveals
   nothing useful about the others.
2. **Attribution is a budget.** Every action spends some. Spend it on
   the objective, never on convenience.
3. **Consistency is camouflage.** Infrastructure, personas, and traffic
   that behave consistently with their cover story survive scrutiny.
   One inconsistency invites a second look, and a second look is fatal.
4. **The client is never the cover story's casualty.** No tradecraft
   choice may expose the client, third parties, or uninvolved systems
   to harm, legal risk, or reputational damage.
5. **Cleanup is part of the operation, not an afterthought.** An
   operation that cannot be torn down cleanly was never fully planned.

## When to use

Use this skill when:

- Planning any authorized red team, adversary emulation, or assumed-
  breach engagement, before infrastructure is purchased or deployed.
- Designing command-and-control (C2) infrastructure, redirectors,
  staging, or exfiltration paths for an in-scope operation.
- Reviewing an existing operation that has grown organically and needs
  an OPSEC audit: shared infrastructure, reused domains, mixed personas.
- Preparing operator workstations, virtual machines, and accounts, and
  deciding how operators connect to operational infrastructure.
- Responding to a burn: suspected detection, blocked infrastructure, a
  defender inquiry, or an unexpected third-party contact, where the next
  moves decide whether the operation survives or must be aborted.
- Writing rules of engagement (ROE), deconfliction procedures, and
  emergency-stop criteria with a client or a white cell.
- Closing out an engagement: teardown, artifact removal, infrastructure
  retirement, and the OPSEC section of the final report.
- Training new operators, where habits formed early (naming, timing,
  reuse) are the ones that later burn operations.

> [!WARNING]
> Do not use this skill as a substitute for authorization. OPSEC protects an authorized operation; it does not create one. If scope or permission is unclear, stop and resolve that first — see the next section.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No infrastructure purchase, registration, scan, or connection that touches a target or a third party happens before this section is complete in writing.

### Authorization record

Capture, in the engagement record, at minimum:

| Field | What to record |
|---|---|
| Client / sponsor | Legal entity authorizing the work, named contact |
| Written authorization | Contract, statement of work, or signed ROE reference and date |
| Scope — in | Target organizations, domains, IP ranges, cloud accounts, physical sites |
| Scope — out | Explicit exclusions: subsidiaries, third parties, production windows, fragile systems |
| Allowed techniques | Social engineering, physical access, wireless, persistence — each yes/no |
| Prohibited techniques | Anything the client forbids even inside scope (e.g. denial of service, data destruction) |
| Time window | Start/end dates, allowed hours, blackout periods |
| Deconfliction contact | White cell / client contact reachable during operations, with phone and alternate channel |
| Emergency stop | Who can call a stop, the exact stop phrase/procedure, and what operators do on hearing it |
| Data handling | What may be collected, how loot is stored, retention and destruction terms |
| Legal constraints | Jurisdictions involved, cross-border limits, regulated data (health, payment, personal) |
| Attribution posture | Covert, overt-after-detection, or fully overt — and who decides a posture change |

### Scope discipline rules

- **Third parties are out of scope by default.** A supplier, SaaS
  provider, or hosting company used by the target is not in scope
  unless named. Attacking through them without naming them is a scope
  violation regardless of technical reach.
- **Infrastructure providers have their own terms.** Registering
  domains, renting servers, and creating cloud accounts for an operation
  must comply with the provider's acceptable use terms as agreed in the
  engagement plan; where a provider requires disclosure, use the channel
  the client and provider agreed, never a false identity document.
- **No real personal data as cover material.** Personas are fictional
  composites. Never build a persona from a real person's identity,
  photographs, or documents.
- **Deconfliction before deception.** If the operation could be mistaken
  for a real attack by law enforcement, a CERT, or another security
  team working the same estate, the deconfliction contact and procedure
  must exist before the first active step.
- **Scope changes are written changes.** A verbal "go ahead and include
  that too" is noted, confirmed in writing through the agreed channel,
  and only then acted on.

### Pre-flight gate

Before any active step, the operation lead confirms aloud or in the
engagement log:

- [ ] Authorization document is signed and stored in the engagement record.
- [ ] Scope in/out lists are unambiguous and shared with every operator.
- [ ] Deconfliction contact has acknowledged the start window.
- [ ] Emergency stop procedure has been rehearsed, not just written.
- [ ] Data handling and loot storage are set up and encrypted.
- [ ] Infrastructure in this plan touches no out-of-scope third party.

## Workflow

```mermaid
flowchart LR
    A["1 · Threat model the operation itself"] --> B["2 · Design infrastructure in compartments"] --> C["3 · Build and harden"] --> D["4 · Prepare operators"] --> E["5 · Execute with discipline"] --> F["6 · Respond to detection or burn"] --> G["7 · Teardown and closeout"]
```

### Phase 1 — Threat model the operation itself

1. Define what "detected" means for this engagement: a single alert, a
   hunt-team investigation, a full incident declaration, or public
   exposure. Each has a different cost and a different response.
2. Identify who might detect you: the client's SOC, an MSSP, an EDR
   vendor's telemetry, a hosting provider's abuse desk, or an unrelated
   third party. List their likely sensors.
3. Identify what you must protect: operator identities, client identity,
   infrastructure relationships, tooling signatures, and the fact that
   an engagement exists at all.
4. Decide the attribution posture: should activity, if found, look like
   a commodity criminal, a specific emulated actor, an insider, or an
   obvious test? Write it down; every later choice is judged against it.
5. Set burn criteria in advance: what event retires a domain, a server,
   an account, or the whole operation? Deciding under pressure produces
   bad decisions; decide now.

### Phase 2 — Design infrastructure in compartments

1. Draw the infrastructure map: operator access layer, redirector layer,
   C2 layer, staging/payload layer, exfiltration layer, and support
   services (mail, landing pages, lookalike sites). No layer shares a
   host with another.
2. Assign each compartment its own provider, account, payment method
   (as permitted by the engagement), and administrative identity where
   practical. Shared fate is the enemy.
3. Plan for loss: for each node, record what its compromise reveals
   about the rest of the map. If the answer is "everything", redesign.
4. Separate long-haul infrastructure (built to survive the engagement)
   from burnable infrastructure (built to be discarded on first use).
5. Keep a private infrastructure register: asset, purpose, provider,
   creation date, cost centre, owner, planned retirement date.

### Phase 3 — Build and harden

1. Provision from a clean operator environment, never from a personal
   machine profile that carries real identity artifacts.
2. Harden each node to the minimum service set; disable password auth
   where keys are used; log to a place the operation controls.
3. Make each node's outward behaviour match its cover: a plausible
   website, correct TLS configuration, sane headers, believable content.
   A blank server on a fresh domain is itself a signature.
4. Age and warm infrastructure where the timeline allows: domains and
   mail capability that appear on day one and attack on day one look
   exactly like what they are.
5. Test the full chain end to end with harmless traffic before the
   engagement window opens, including failure modes and fallback paths.

### Phase 4 — Prepare operators

1. Issue or verify dedicated operator workstations/VMs: patched, disk-
   encrypted, no personal accounts, no personal browsing, no reuse
   across engagements with different clients.
2. Verify egress discipline: operational traffic leaves only through
   the approved access layer; run a leak check (DNS, IPv6, WebRTC in
   browser contexts, time zone, locale) and record the result.
3. Brief every operator on the ROE, the burn criteria, the stop
   procedure, and the communications plan. No operator improvises these.
4. Establish naming conventions for files, hosts, accounts, and
   operations that contain no client name, no real operator name, and
   no joke names that would embarrass the client in a report or a log.
5. Set working-hours and tempo expectations consistent with the
   attribution posture chosen in Phase 1.

### Phase 5 — Execute with discipline

1. Work through the approved access layer only. Never connect to
   operational infrastructure directly from a home or office IP address
   "just this once".
2. Keep actions on target minimal and purposeful: prefer built-in,
   expected functionality over exotic tooling when both achieve the
   objective.
3. Log your own actions contemporaneously: time, host, action, result.
   Your own log is the raw material of the report and of any later
   deconfliction.
4. Watch for defender behaviour: changed passwords, disabled accounts,
   new logging, sudden patching. Report changes up the chain; do not
   unilaterally escalate tempo in response.
5. Handle loot immediately per the data plan: encrypt, move to the
   designated store, minimize local copies, never carry loot on a
   personal device or account.

### Phase 6 — Respond to detection or burn

1. Classify the event: suspected (odd defender behaviour), probable
   (infrastructure blocked, accounts challenged), or confirmed (client
   or white cell confirms detection).
2. Execute the pre-agreed response for that class: quiet down, rotate,
   sacrifice the burnable layer, or stop. Do not improvise a new plan
   mid-incident.
3. Preserve your own logs and notes about the detection — they are
   among the most valuable findings the client will receive.
4. Notify through the deconfliction channel if the ROE requires it,
   especially if continued activity could be mistaken for a real,
   concurrent attack.
5. Never attempt to "win" against the client's incident response by
   destroying evidence, wiping their logs, or retaliating. The moment
   an operation does that it has left the engagement's authority.

### Phase 7 — Teardown and closeout

1. Remove persistence, implants, accounts, scheduled tasks, and any
   artifact the operation placed, following a written cleanup checklist
   per host. Verify removal; do not assume it.
2. Collect or securely delete loot per the data handling terms; record
   certificates of destruction where the contract requires them.
3. Retire infrastructure in an order that does not correlate the
   compartments: stagger shutdowns, let domains lapse per plan, close
   accounts after logs are archived to the engagement record.
4. Conduct an internal OPSEC retrospective: what was detected, what was
   correlated, what nearly burned, what habit needs to change.
5. Write the OPSEC and cleanup sections of the client report: what was
   left behind (ideally nothing), what was observed about detection,
   and what the client should hunt for to confirm a clean estate.

## Techniques

### Attribution management

| Technique | Purpose | Key detail | Common failure |
|---|---|---|---|
| Infrastructure compartmentation | Limit blast radius of a burn | Separate provider/account per layer | One account reused for C2 and mail |
| Redirector layering | Hide core C2 behind disposable front ends | Redirector knows only the next hop it needs | Redirector logs or proxies reveal origin IP |
| Domain categorization management | Pass proxy and reputation filters legitimately | Register early, host real content, request correct category | Brand-new uncategorized domain used on day one |
| Domain aging | Build neutral history | Registration and benign use well before the window | Aged domain whose history contradicts its new use |
| TLS consistency | Avoid certificate-based correlation | Certificates, chains, and hostnames match the cover story | Same distinctive certificate reused across operations |
| Persona separation | Keep operator and cover identities apart | Fictional personas, dedicated accounts, no real-person data | Persona account recovers to an operator's real mailbox |
| Traffic blending | Make operational traffic resemble its cover | Realistic volumes, timing, and content on cover channels | Beacon traffic on a "website" nobody ever browses |
| Tempo control | Match the emulated actor or a normal user | Working hours, dwell, and action cadence per posture | 24/7 superhuman activity from a "single insider" |

### Operator hygiene

| Technique | Purpose | Key detail | Common failure |
|---|---|---|---|
| Dedicated operator VM | Prevent identity leakage | Fresh per engagement family, encrypted, no personal logins | Operator checks personal mail inside the op VM |
| Egress leak testing | Prove traffic leaves only via approved path | Check IPv4, IPv6, DNS, WebRTC, captive-portal behaviour | VPN/tunnel up for TCP but DNS leaking locally |
| Time zone and locale alignment | Avoid environment fingerprint mismatch | VM clock, language, and formats match the working story | US cover persona with a browser in another language and time zone |
| Clipboard and file discipline | Prevent cross-contamination | No copying between personal and operational environments | Client loot pasted into a personal notes app |
| Account hygiene | Avoid correlation via reused handles | Unique usernames, passwords, and recovery data per persona | Same handle pattern across engagements found by search |
| Communication discipline | Keep planning out of evidence | Approved channels only, minimal metadata, no op talk on personal apps | Screenshots of operations in a personal chat history |
| Physical OPSEC | Protect on-site and travel work | Device encryption, clean travel kit, awareness of cameras and logs | Badge photo or laptop asset tag naming the client |

### Host and session tradecraft (authorized targets only)

| Technique | Purpose | Key detail | Common failure |
|---|---|---|---|
| Living off the land | Reduce tooling signatures | Prefer native, expected binaries and features | Native tools used in a sequence no admin would ever run |
| Command-line awareness | Survive command-line logging | Assume every command line is recorded verbatim | Secrets or target names typed directly in commands |
| Artifact minimalism | Reduce forensic footprint | Fewest files, touches, and persistence mechanisms that meet the objective | Dropping a toolkit directory "temporarily" and forgetting it |
| Log awareness | Act knowing what is recorded | Know which logs exist before acting, not after | Assuming a log is off because it was off on another build |
| Credential handling discipline | Prevent credential sprawl | Touch the fewest credentials; never reuse op credentials elsewhere | Harvested credentials tried against out-of-scope systems |
| Session separation | Prevent cross-host correlation | Separate sessions and tooling per compartment | One session pivoting everywhere becomes a single correlation key |
| Timing of noisy actions | Avoid alert clustering | Space brute-force-like or scan-like behaviour per ROE | A burst that creates the week's only memorable alert |

### Communications and coordination

| Technique | Purpose | Key detail | Common failure |
|---|---|---|---|
| Out-of-band deconfliction channel | Coordinate without touching target systems | Pre-agreed, tested before the window | Channel invented mid-incident |
| Code words for stop/burn | Unambiguous crisis communication | Short, rehearsed, distinct from normal chatter | "Stop" that could mean pause, stop, or abort |
| Need-to-know briefings | Limit exposure inside the team | Operators know their compartment and the ROE, not everything | Full infrastructure map in a shared doc everyone can open |
| Client-facing cover contact | Give the client a safe way to reach the team | Named contact, hours, escalation path | Client emails an operator's operational address |

## Tooling

> [!TIP]
> Tooling here is described by role and concept. Choose specific products with the client and your own lab validation; never assume a tool is safe, quiet, or appropriate because it is popular.

### Operator environment

| Role | Concept | Selection criteria |
|---|---|---|
| Virtualization | Isolated operator VMs with snapshots | Clean revert, encrypted storage, no host leakage |
| Egress control | VPN / tunnel / jump-host chaining to the access layer | Kill-switch behaviour, DNS control, IPv6 handling |
| Leak testing | Browser and OS checks for DNS/IP/WebRTC/locale leaks | Run at start of every operational session |
| Password management | Vault for operational credentials only | Separate vault from personal and from other clients |
| Secure notes / logging | Timestamped operator log | Append-friendly, encrypted at rest, exportable for reporting |
| File encryption | At-rest encryption for loot and logs | Well-reviewed implementation, keys held per engagement |

### Infrastructure

| Role | Concept | Selection criteria |
|---|---|---|
| Redirectors | Reverse proxies / traffic forwarders in front of C2 | Minimal logging of origin, plausible cover service |
| C2 frameworks | Command-and-control platforms (authorized use) | Profile/malleability support, operator access control, audit logging |
| Domain management | Registrar and DNS tooling | Bulk hygiene, DNSSEC where appropriate, change history |
| TLS tooling | Certificate issuance and inspection | Public CT transparency awareness — certificates are public records |
| Mail infrastructure | Sending domains and servers for phishing phases (if in scope) | SPF/DKIM/DMARC correctness, warm-up, complaint handling |
| Monitoring | Uptime and reputation checks on your own infrastructure | Alerts on blocklisting, categorization change, or takedown |

### Verification and analysis

| Role | Concept | Selection criteria |
|---|---|---|
| Traffic capture review | Inspect what your own traffic looks like on the wire | Would a defender's analyst find this plausible? |
| Log review | Read target-visible logs of your own test activity in the lab | Confirm assumptions about what is recorded |
| Reputation lookups | Check domains/IPs against common blocklists and categories | Do this from a non-operational context |
| Sandbox detonation | Run your own payloads/tools against current EDR in a lab | Measure detection before the window, not during it |

Terminal habits that matter more than tool choice:

- Keep a timestamped shell history policy: either deliberately retained
  inside the encrypted op VM for reporting, or deliberately disabled —
  never accidental.
- Script repetitive setup so every node is built identically; hand-built
  snowflake servers carry their builder's habits as fingerprints.
- Treat every public lookup (certificate transparency, passive DNS,
  URL scanners) as a publication: once you submit an operational URL or
  sample to a public scanner, it is public forever.

## Evidence & reporting

OPSEC work produces evidence twice: evidence about the target (the
findings) and evidence about the operation itself (what you did, when,
and what the defender saw). Both belong in the record.

### The Evidence -> Finding -> Path chain

| Stage | Contents | Quality bar |
|---|---|---|
| Evidence | Timestamped operator log entries, traffic captures of your own sessions, infrastructure register, screenshots, defender alerts shared by the client | Original, unedited, time-synchronized (record the time source) |
| Finding | A statement about detection, correlation, or exposure: what was seen, by whom, with what confidence | Separates observation from inference; names the sensor that saw it |
| Path | How the observation connects to operational risk: what it reveals, what it endangers, what to change | Actionable by the client and by your own team next engagement |

### Reporting OPSEC outcomes to the client

Include, in every engagement report:

- **Detection timeline:** each defender detection or near-detection,
  the sensor involved, and how the team learned of it.
- **Attribution review:** what a competent investigator could now
  correlate about the operation, stated honestly — including anything
  that did not go well.
- **Infrastructure disposition:** every domain, server, and account
  created, and its final state (retired, transferred to client, lapsed).
- **Artifact attestation:** the cleanup checklist result per host, with
  verification method, and any artifact intentionally left at the
  client's written request (for example, a training artifact).
- **Data disposition:** what loot was collected, where it lived, and
  its destruction or handover record.
- **Recommendations:** the detection and correlation gaps the operation
  revealed, framed as improvements to the client's visibility — this is
  often the most valuable section of the entire report.

### Internal evidence handling

- One engagement record, access-controlled, is the single home for
  logs, registers, and notes. No shadow copies in personal storage.
- Time synchronization across operator machines and infrastructure is
  set up in Phase 3, so cross-referencing your log with the client's
  logs is arithmetic, not archaeology.
- Retain the internal record per the contract, then destroy it by the
  same standard applied to loot.

## Defence notes

Understanding OPSEC from the defender's side makes both sides better.
Share these notes with clients; they are the detection programme the
operation was testing.

- **Correlate across layers.** Single alerts rarely attribute an
  operation; joins do — DNS, proxy, EDR, identity, and physical logs
  sharing one odd value (a user agent, a time pattern, a certificate)
  are how compartments collapse.
- **Hunt for infrastructure behaviour, not just indicators.** Fresh
  domains with real content, plausible sites that no human browses,
  and mail domains with perfect authentication but no history are
  behavioural signals that outlive any single IOC.
- **Protect your own logs from the operation.** Centralize logs off-host
  in near-real time; an operator who can edit the only copy of a log
  controls the investigation.
- **Watch the joins between IT and physical security.** Badge records,
  visitor logs, and camera retention quietly de-anonymize on-site work.
- **Run deconfliction well.** A white cell that answers quickly prevents
  both wasted incident response and the far worse error of treating a
  real attack as "probably the red team".
- **Measure dwell and detection honestly.** If the red team reports a
  detection the SOC never saw, that gap — not the intrusion — is the
  finding that matters most.
- **Feed every engagement back into detections.** Each OPSEC technique
  in the tables above should map to at least one detection idea, one
  log source, and one hunt hypothesis in the client's programme.

## Common mistakes

| Mistake | Why it burns operations | Do instead |
|---|---|---|
| Reusing infrastructure across clients | One client's burn exposes another's operation | Fresh compartments per engagement family |
| Registering and using a domain the same day | Textbook fresh-infrastructure signature | Register early, host real content, wait |
| Connecting to C2 directly "just once" | One log line ties an operator IP to the operation | Access layer only, no exceptions, ever |
| Personal account inside the op VM | Correlates operator identity with everything in the VM | Dedicated VM, dedicated accounts, verified |
| Skipping the leak check | Silent DNS/IPv6 leak for the whole engagement | Leak test at the start of every session |
| Joke or client-derived naming | Names leak into logs, reports, and screenshots | Neutral naming convention, enforced |
| Over-collecting loot | More data at risk, more handling, more exposure | Collect the minimum that proves the finding |
| Improvising after a burn | Panicked rotation correlates old and new infrastructure | Pre-agreed burn playbook, executed calmly |
| Submitting operational URLs to public scanners | Permanent public record linking infrastructure | Private analysis only; assume submission = publication |
| No teardown checklist | Persistence and accounts discovered months later by the client | Written per-host checklist, verified removal |
| Talking operations on personal channels | Chat history becomes evidence and correlation | Approved channels only |
| Treating OPSEC as the lead's job | One careful operator, three careless ones | OPSEC brief and checks for every operator |
| Confusing covert with unaccountable | Missing logs make deconfliction and reporting impossible | Log everything internally; covert is about the target's view, not your own record |

## Deep dive: infrastructure lifecycle, end to end

Infrastructure OPSEC fails most often at the seams of its lifecycle:
registration, first use, rotation, and retirement. Each phase emits a
different class of signal, and each needs its own control. Treat the
lifecycle below as a checklist that runs for every asset in the
infrastructure register, not as advice for the operation as a whole.

### Registration and provisioning signals

| Signal | Who can see it | Control |
|---|---|---|
| Registrar account identity | Registrar, payment processor, abuse desks | Dedicated account per compartment; accurate-but-minimal registration data as the engagement plan and provider terms allow |
| WHOIS / RDAP record | Anyone | Privacy protection where offered; consistent, plausible registrant pattern across the compartment, never the client or operator |
| Registration timing | Anyone with passive DNS or certificate data | Register in batches well before the window; a domain registered the morning of first use is a signature |
| Name-server choice | Anyone | Name servers that match the cover story's scale; a lone domain on bespoke name servers stands out |
| Initial DNS records | Passive DNS collectors | Publish the full, final record set once; incremental record additions narrate the build process |
| First TLS certificate | Certificate Transparency logs, permanently | Assume the hostname is public from issuance; never put client, target, or operation names in a certificate |
| Cloud account creation | Provider | Separate accounts per compartment; creation bursts across compartments correlate them |
| Payment instrument | Provider, processor | Instruments agreed in the engagement plan; one instrument funding every compartment joins them all |

> [!NOTE]
> Certificate Transparency is append-only and public. A certificate
> issued for a staging hostname cannot be un-issued. The control is
> naming discipline before issuance, never cleanup afterwards.

### Warming, ageing, and cover content

Age alone is not cover. A two-year-old domain that served nothing and
then begins receiving beacon-shaped traffic is more anomalous, not
less, because its history contradicts its present.

- Cover content must be *maintained*, not merely present: a site whose
  newest page predates the engagement by years reads as a shell.
- Cover traffic should resemble the cover's audience: if the cover is
  a small business site, its traffic is browsers in business hours,
  not a single client polling at fixed intervals around the clock.
- Mail capability needs its own warm-up: SPF, DKIM, and DMARC records
  correct from day one, sending volume ramped, complaint handling in
  place. A domain that sends its first thousand messages on the day
  of a phishing phase will be filtered and remembered.
- Reputation is compartment-local. Check blocklist and categorization
  status per asset, from a non-operational context, on a schedule —
  and record the checks, because "it was clean when we started" is a
  claim the report may need to support.
- Expired-domain reuse is a trap in both directions: the history may
  carry blocklist entries, prior abuse reports, or a previous owner
  who still watches it. If aged domains are used, their history is
  reviewed and recorded like any other asset.

### Rotation without correlation

Rotation is where compartments most often get joined by their own
operators. The failure shape is always the same: old asset stops,
new asset starts, same minute, same traffic shape, same operator
session touching both.

| Rotation step | Correlation risk | Discipline |
|---|---|---|
| Standing up the replacement | Same account, provider, or naming pattern as the original | Replacement comes from a different compartment pool, built earlier |
| Moving traffic | Instant cutover visible in passive DNS and flow data | Overlap period; traffic migrates gradually where the design allows |
| Retiring the original | Shutdown timestamp matches replacement start | Stagger retirements; let assets idle before closing |
| Updating operator tooling | One config change touches every compartment at once | Changes are compartment-scoped and logged per compartment |
| Announcing internally | One message listing old and new assets joins them in writing | Need-to-know: operators learn their new asset, not the mapping table |

### Retirement and residue

Retirement is an evidence-producing activity. Closing accounts,
deleting DNS, and lapsing domains all leave records with providers,
and the engagement record must be able to say, per asset, what was
retired, when, by whom, and what data it held.

- Archive logs before closing anything; provider-side logs vanish
  with the account.
- Revoke credentials and API keys explicitly; deleting a server does
  not revoke the keys it held.
- Decide domain disposition per asset: lapse, hold, or transfer to
  the client. A lapsed operational domain can be re-registered by
  anyone, including someone who later impersonates the operation.
- Confirm no DNS record still points at infrastructure the team no
  longer controls; dangling records are a takeover invitation.
- Record final state in the infrastructure register and carry it
  into the client report's disposition section.

## Deep dive: the operator environment, verified

"Use a clean VM" is a slogan. Verification is a procedure with
recorded output. Run it at the start of every operational session
and after any change to the access layer.

### What must be true

| Property | Failure it prevents |
|---|---|
| Egress IP is the access layer's, for IPv4 and IPv6 | Operator home/office address in provider or target logs |
| DNS resolves through the approved resolver only | Local ISP resolver seeing operational hostnames |
| No WebRTC or browser leak of local addresses | Browser-based tooling revealing the real network |
| Clock, time zone, locale, and language match the working story | Environment fingerprint contradicting the persona |
| No personal account is signed in anywhere in the VM | Identity correlation through a single cookie or sync account |
| Clipboard and shared folders do not bridge to the host | Accidental paste of loot or credentials into personal apps |
| Disk encryption is on and snapshots are treated as evidence | A snapshot quietly containing the whole operation |

### A benign verification script

Run inside the operator VM, against tester-owned or public
diagnostic endpoints only. It prints facts; the operator compares
them with the session plan and records the result in the log.

```bash
#!/usr/bin/env bash
# opsec-session-check.sh - run inside the operator VM before work.
# Uses only public diagnostic endpoints and local system state.
set -u

echo "== time =="
date -u +"%Y-%m-%dT%H:%M:%SZ"
timedatectl show -p Timezone --value 2>/dev/null || cat /etc/timezone 2>/dev/null

echo "== locale =="
locale | grep -E '^(LANG|LC_TIME)='

echo "== routes =="
ip -brief route show default
ip -brief -6 route show default 2>/dev/null || echo "no IPv6 default route"

echo "== resolvers =="
grep -E '^nameserver' /etc/resolv.conf

echo "== egress identity (public diagnostic endpoints) =="
curl -s --max-time 10 https://api.ipify.org; echo "  <- IPv4 egress"
curl -s --max-time 10 -6 https://api64.ipify.org; echo "  <- IPv6 egress (empty is a finding to record)"

echo "== DNS path for a tester-owned marker name =="
# Replace with a domain the team controls; the authoritative server
# log shows which resolver actually asked.
dig +short TXT marker-check.example.invalid || true

echo "== signed-in account hints (must be operational only) =="
whoami; hostname
```

Interpretation rules:

- Any value that surprises you stops the session until explained.
  "Probably fine" is how leaks survive a whole engagement.
- An absent IPv6 route is a valid posture; an unexpected IPv6 egress
  address is not. Record which posture the plan chose.
- The marker-name lookup is the strongest DNS test because the
  authoritative log proves the resolver path instead of trusting
  local configuration. Use a name under a domain the team owns.
- Browser leaks need a browser-context check as well; the shell
  script cannot see WebRTC behaviour. Use a leak-test page from the
  operational browser profile and record the result the same way.

### Session start and end rituals

1. Start: boot the VM, connect the access layer, run the check,
   compare with the plan, log the result with a timestamp.
2. During: any access-layer drop is treated as a potential leak
   event. Work stops until egress is re-verified; the drop and its
   duration go in the log.
3. End: log actions taken, sync the operator log to the engagement
   record, shut down or snapshot per policy — never leave a live
   session running unattended "for later".

## Deep dive: personas and the attribution budget

A persona is not a name and an avatar. It is a consistent set of
answers to every question a system or a human might ask, maintained
over time, that never touches a real person's identity.

### Persona record fields

| Field | Why it exists |
|---|---|
| Name and handle set | Consistency across accounts; handles must not pattern-match other personas |
| Claimed role and employer type | Explains behaviour, hours, and vocabulary |
| Time zone and working hours | Activity timestamps must agree with the story |
| Language and register | Writing style is a fingerprint; keep it in character |
| Account inventory | Every account the persona owns, with recovery data inside the compartment |
| History notes | What the persona has done publicly, so later actions do not contradict it |
| Retirement plan | How the persona ends without a suspicious cliff |

Rules that keep personas separate:

- Recovery addresses and phone numbers stay inside the compartment.
  A persona account that recovers to an operator's real mailbox is a
  signed confession waiting for a password reset.
- Personas never interact with each other publicly. Two cover
  identities liking, following, or emailing each other draw the
  graph edge an investigator needs.
- Persona content is fictional and composite. Real photographs,
  real documents, and real people's details are prohibited — both
  ethically and because the real person can surface and collapse
  the story.
- Operator writing habits leak through personas: distinctive
  phrases, punctuation, and formatting survive a name change.
  Brief operators on this; review outbound persona text for the
  first engagements until the habit forms.

### Spending the attribution budget deliberately

Every observable action spends attribution. The budget question is
never "is this detectable?" but "what does this buy, and what does
it cost if correlated?"

| Spend | Buys | Costs if correlated |
|---|---|---|
| A noisy scan from a burnable node | Fast target picture | That node, and anything sharing its compartment |
| Reusing a working implant build | Reliability | A signature joining every host it touched |
| Operating outside cover hours | Speed | The persona's story, and a short suspect list |
| Touching a high-value system early | Objective progress | Early incident declaration before the operation matures |
| Asking the white cell a question | Certainty about scope | Nothing operational — the cheapest spend available |

The last row is the discipline: uncertainty is resolved through
deconfliction, not through bolder action.

## Deep dive: burn playbooks

Decide responses before the engagement, per burn class. The table
below is a starting template; the engagement's own playbook names
assets, owners, and time limits.

| Burn class | Typical signal | Pre-agreed response |
|---|---|---|
| Single asset flagged | Domain categorized malicious; server blocklisted | Retire the asset quietly; replacement from a separate pool; no traffic-shape clone |
| Redirector identified | Defender blocks or sinks the front end | Sacrifice the redirector layer; core stays dark; assess what the redirector knew |
| Operator session exposed | Real IP or identity artifact in a log | Stop that operator's activity; lead assesses correlation reach; deconfliction notified per ROE |
| Persona challenged | A human questions the cover story | Persona withdraws gracefully; no improvisation, no escalation, no second persona sent to rescue the first |
| Detection confirmed by client | White cell confirms SOC investigation | Execute the ROE branch chosen in advance: quiet down, continue overtly, or stop |
| Third-party attention | Provider abuse inquiry, registrar complaint, press or researcher contact | Route to the named contact only; operators do not answer; legal/contractual channel decides |
| Suspected real attack overlap | Defender reports activity the team did not perform | Immediate deconfliction disclosure of team activity windows; the operation yields to the real incident |

> [!WARNING]
> The one response that is never in the playbook is retaliation
> against the defender: wiping their logs, attacking their tooling,
> or escalating to "win". That converts an authorized engagement
> into unauthorized harm and ends careers, not just operations.

After any burn, the retrospective questions are fixed: what signal
gave it away, when did it first exist, which compartment boundary
held, which one leaked, and what habit changes before the next
engagement. Answers go into the internal record while memory is
fresh, not at report-writing time weeks later.

## Deep dive: deconfliction and safety as OPSEC controls

Deconfliction is usually filed under administration. It is an OPSEC
control: it is what prevents the operation from being mistaken for
a real attack by people with the power to respond as if it were.

- The deconfliction contact must be reachable during every
  operational window, with an alternate. A contact who is on leave
  during the window is a planning defect, found in Phase 1, not
  during an incident.
- The white cell needs enough to recognize the team (windows,
  source ranges or asset identifiers as agreed) and no more than
  the ROE specifies; over-sharing destroys the test, under-sharing
  destroys safety.
- Emergency-stop rehearsal means an actual drill: the phrase is
  spoken, operators stop, confirmation flows back. A stop procedure
  that has only been read will be debated when it matters.
- Safety overrides cover, always. If continuing an action risks
  harm to people, production systems outside scope, or third
  parties, the action stops and the cover takes the damage. This
  ordering is briefed before the window and is not renegotiated
  mid-operation.
- Legal exposure is an OPSEC input, not an afterthought:
  jurisdictions touched by infrastructure, operators, and targets
  are recorded in the authorization record because they decide
  which mistakes are embarrassing and which are criminal.

## Deep dive: measuring OPSEC instead of asserting it

An OPSEC plan that cannot be scored cannot be improved. Score the
operation at three moments: before the window (design review),
mid-window (health check), and at closeout (retrospective).

### Design-review rubric

| Dimension | 0 — absent | 1 — partial | 2 — sound |
|---|---|---|---|
| Compartmentation | Shared accounts/hosts across layers | Layers separated, accounts shared | Provider, account, and identity separated per layer |
| Attribution posture | Undecided | Decided, not briefed | Written, briefed, used to judge choices |
| Burn criteria | "We will know it when we see it" | Criteria for assets only | Criteria and playbook per burn class |
| Operator environment | Personal machines | Dedicated VMs, unverified | Dedicated, encrypted, leak-checked per session |
| Infrastructure cover | Fresh assets, blank content | Aged or contented, not both | Aged, maintained cover, reputation checked |
| Logging | Operator memory | Notes without timestamps | Contemporaneous, time-synchronized log |
| Teardown | Improvised at the end | Checklist exists | Per-host checklist with verification method |
| Deconfliction | Contact named | Contact reachable | Reachable, alternated, stop drilled |

A score of 0 in any dimension is a stop-and-fix before the window,
not a note for the report. Two or more 1s in adjacent dimensions
(for example compartmentation and cover) usually indicate one
underlying design shortcut; fix the shortcut, not the scores.

### Mid-window health indicators

- Leak-check results: every session, pass or explained failure.
- Reputation checks: blocklist or categorization change on any
  asset is a burn-class event, handled by the playbook.
- Defender behaviour log: password resets, new logging, patching
  bursts, or account challenges, each timestamped. A change in
  defender behaviour is data, not noise.
- Tempo audit: actions per day against the posture's working
  hours. Drift toward 24/7 activity is the most common silent
  posture violation.
- Loot inventory: what is held, where, and whether it still needs
  to be held. Minimization is continuous, not a closeout task.

### Closeout measures that belong in the report

| Measure | Source |
|---|---|
| Time from first action to first defender detection | Operator log joined with client detection timeline |
| Number of detections, by sensor | Client SOC record shared at debrief |
| Compartments burned versus compartments built | Infrastructure register |
| Artifacts placed versus artifacts verified removed | Per-host cleanup checklists |
| Data collected versus data dispositioned | Loot inventory and destruction/handover record |
| OPSEC incidents (leaks, near-burns, improvisations) | Internal retrospective, reported honestly in summary |

## Worked walkthrough

A two-compartment lab operation. A composite, benign example using only tester-owned assets. The
objective: prove that a detection exercise's traffic can be run
from compartment A while compartment B, built for a later phase,
remains uncorrelated even if A is fully exposed.

1. Design. Compartment A: one redirector and one staging host,
   provider one, account one. Compartment B: one redirector,
   provider two, account two, built a week earlier and left idle
   with maintained cover content. No shared naming pattern, no
   shared certificate, no shared operator session touches both on
   the same day.
2. Verify. Operator VM leak check passes: egress is the access
   layer, DNS marker lookup arrives from the approved resolver,
   locale and clock match the working story. Result logged.
3. Execute. Harmless marker traffic flows through A on the agreed
   schedule, inside cover hours. Every action is logged with
   timestamps; the defender-behaviour log stays empty.
4. Burn drill. The white cell declares A "detected". The playbook
   runs: A goes quiet, its assets are retired on a staggered
   schedule, B is not touched, not mentioned on operational
   channels, and not used to "check whether it still works".
5. Verify separation. From a non-operational context, review what
   an investigator holding all of A's records could learn: A's
   provider account, A's domains, A's traffic shape. Nothing names
   B, its provider, or its operator session. The one near-miss —
   both compartments' cover sites were built from the same template
   with identical footer text — is recorded as the retrospective's
   habit to change.
6. Closeout. A's disposition is recorded per asset; B either
   enters its own phase under a fresh authorization check or is
   retired the same way. The report carries the detection
   timeline, the separation verdict, and the template finding.

> **The principle:** Separation is a property you test by handing
> one compartment to an imaginary investigator, not a property you
> assert because the diagram has two boxes.

The register check from step 5, run mechanically on the lab
register before the burn drill. The sample register deliberately
contains the template overlap the drill is meant to catch, so a
clean run must flag exactly that one shared value:

```bash
mkdir -p lab-opsec && cd lab-opsec
cat > register.csv <<'EOF'
asset,compartment,provider,account,template,owner
redir-a,A,provider-one,acct-a1,cover-v1,op-1
stage-a,A,provider-one,acct-a1,cover-v1,op-1
redir-b,B,provider-two,acct-b9,cover-v1,op-2
EOF
cat > overlap_check.py <<'PY'
import csv, collections, sys
rows = list(csv.DictReader(open("register.csv", newline="")))
shared = []
for field in ("provider", "account", "template", "owner"):
    seen = collections.defaultdict(set)
    for r in rows:
        seen[r[field]].add(r["compartment"])
    for value, comps in sorted(seen.items()):
        if len(comps) > 1:
            shared.append((field, value, sorted(comps)))
for field, value, comps in shared:
    print(f"SHARED {field}={value} across compartments {comps}")
print(f"{len(shared)} shared value(s); each needs a written reason")
sys.exit(0 if shared == [("template", "cover-v1", ["A", "B"])] else 1)
PY
python3 overlap_check.py
# Session leak check, logged with the drill timestamps (local only):
date -u +%Y-%m-%dT%H:%M:%SZ | tee -a drill.log
python3 -c "import socket; print('operator hostname:', socket.gethostname())" | tee -a drill.log
```

Expected output: one `SHARED template=cover-v1` line and exit
status 0. Any additional shared provider, account, or owner is a
separation defect to fix before the window, not a note for later.

## Composite anti-patterns

Each pattern below is a composite of recurring failure shapes, not a
report of a specific engagement. Recognizing the shape early is the
control.

| Anti-pattern | Shape | Early warning |
|---|---|---|
| The helpful shortcut | One direct connection "just to check" bypasses the access layer | Any sentence containing "just this once" |
| The snowflake server | One hand-built node differs from every scripted build | Its configuration cannot be reproduced from the build script |
| The immortal migration | Burnable infrastructure quietly becomes permanent | Asset age exceeds its planned retirement date in the register |
| The chatty persona | Cover identity accumulates real opinions, photos, friends | Persona history notes stop being fictional |
| The merged graph | Two compartments share one small thing: a recovery mailbox, a template, a handle pattern | The register shows any field value appearing in two compartments |
| The silent drop | Access layer fails and work continues through the gap | Session logs show actions with no preceding leak check |
| The trophy loot | Data kept because it is interesting, not because the objective needs it | Loot inventory grows after the objective is met |
| The undrilled stop | Emergency procedure exists on paper only | No operator can state the stop phrase from memory |

Run the register against the merged-graph test mechanically before
the window: export the infrastructure register and look for any
repeated value across compartments — provider account, naming
fragment, certificate issuer pattern, creation date cluster,
operator owner. Repetition is not automatically a defect, but every
repetition needs a written reason.

```bash
#!/usr/bin/env bash
# register-overlap-check.sh - find values shared across compartments
# in a CSV register with columns: asset,compartment,provider,account,created,owner
# Benign, local, read-only. Usage: ./register-overlap-check.sh register.csv
set -u
file="${1:?usage: register-overlap-check.sh register.csv}"
for col in 3 4 5 6; do
  echo "== column $col values appearing in more than one compartment =="
  awk -F, -v c="$col" 'NR>1 {print $c","$2}' "$file" | sort -u \
    | cut -d, -f1 | sort | uniq -d
done
echo "Review each repeated value: shared fate needs a written reason."
```

The script is deliberately dumb. Its job is to force the review
conversation, not to certify separation — only the investigator
test in the worked example does that.

## Deep dive: communications metadata

Content encryption protects what was said. Metadata — who talked to
whom, when, how often, from where, on what device — is usually what
correlates an operation, and it survives encryption untouched.

| Metadata surface | Correlation it enables | Discipline |
|---|---|---|
| Contact graph | Operators, personas, and infrastructure joined by who messages whom | Approved channels only; personas never contact operators or each other |
| Timing pattern | Activity bursts aligned with target events or operator hours | Communication tempo matches the working story; crisis traffic uses the rehearsed channel, not a new one |
| Device and client fingerprint | Same client version, language, or device across identities | Dedicated devices or profiles per compartment; no personal device carries operational accounts |
| Account recovery data | Persona account tied to a real mailbox or number | Recovery stays inside the compartment, inventoried in the persona record |
| File metadata | Author names, edit history, and timestamps inside shared documents | Strip and verify metadata on anything leaving the compartment; screenshots reviewed for clocks, names, and notifications |
| Notification previews | Lock-screen text naming the operation in a photograph or a shared screen | Notifications off on operational devices; screen-sharing from the operational environment is prohibited by default |
| Calendar and presence | Availability patterns matching operational windows | Operational calendars live inside the compartment; personal calendars never carry operational entries, even coded ones |

Two habits cover most of the table. First, one compartment, one
device-or-profile, one account set — mixing is the defect, and every
exception is recorded with a reason. Second, assume any message can
be forwarded, screenshotted, or subpoenaed into a context the team
does not control, and write accordingly: factual, minimal, and free
of client names, target names, and jokes that read badly in a report
or a courtroom. The operator log is the place for detail; chat is
the place for coordination, and confusing the two creates evidence
without creating record.

## Self-check

Before marking any OPSEC plan or operation complete, confirm:

- [ ] Authorization, scope in/out, ROE, and emergency stop are written,
      signed, and recorded before any active step was taken.
- [ ] Deconfliction contact acknowledged the window and was reachable
      throughout.
- [ ] Every infrastructure compartment is mapped, registered, and
      separable — burning any one reveals nothing critical about others.
- [ ] Attribution posture is written down and every major choice was
      judged against it.
- [ ] Burn criteria and the burn playbook were decided in advance, not
      improvised.
- [ ] Operator VMs passed a leak check (IP, DNS, IPv6, WebRTC, locale)
      at the start of each operational session.
- [ ] No operator ever connected to operational infrastructure outside
      the approved access layer.
- [ ] No personal account, file, or identity artifact entered the
      operational environment.
- [ ] Naming contains no client name, operator name, or joke reference.
- [ ] Loot was minimized, encrypted, stored only in the designated
      location, and dispositioned per contract.
- [ ] Operator logs are complete, timestamped, and time-synchronized
      enough to rebuild the detection timeline.
- [ ] Detection and near-detection events are reported honestly,
      including the uncomfortable ones.
- [ ] Teardown checklist was executed and verified per host; no
      persistence, account, or artifact remains unaccounted for.
- [ ] Infrastructure disposition and data disposition are recorded for
      every asset created.
- [ ] The client report includes detection timeline, attribution
      review, and cleanup attestation.
- [ ] An internal retrospective captured at least one habit to change
      before the next engagement.


## Sources & references

- NIST SP 800-115, *Technical Guide to Information Security
  Testing and Assessment* — planning, conduct, and reporting
  discipline for authorized assessments.
  https://doi.org/10.6028/NIST.SP.800-115
- MITRE ATT&CK — adversary technique taxonomy used to name what
  the operation must be able to do and what defenders can see.
  https://attack.mitre.org
- MITRE CALDERA — adversary-emulation platform; profile and
  ability structure for repeatable lab operations.
  https://caldera.mitre.org
- Red Canary, Atomic Red Team — small, mapped tests used to
  check whether an action was observable.
  https://github.com/redcanaryco/atomic-red-team
- Penetration Testing Execution Standard (PTES) — engagement
  phases from pre-engagement interaction to reporting.
  http://www.pentest-standard.org
- Cobalt Strike, *Malleable C2* documentation — how traffic
  shape is configured, and therefore what must be varied and
  recorded per compartment. https://www.cobaltstrike.com/help-malleable-c2
- OWASP Web Security Testing Guide — authorized testing
  methodology and reporting expectations for web surfaces.
  https://owasp.org/www-project-web-security-testing-guide/
- MITRE D3FEND — defensive-technique catalogue for stating
  which countermeasure each OPSEC control is meant to defeat.
  https://d3fend.mitre.org
- FIRST, Traffic Light Protocol (TLP) — handling labels for
  operational material shared with the client and white cell.
  https://www.first.org/tlp/
- CISA, *Cybersecurity Assessments* — how a national red-team
  assessment service scopes and deconflicts engagements.
  https://www.cisa.gov/cyber-assessments

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

redteam-opsec - verify the operator's own exposure before the operation.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/redteam_opsec.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py redteam-opsec --help
```

Sinopsis: `usage: redteam_opsec [-h] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py redteam-opsec --out 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py redteam-opsec --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--out OUT` | — |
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
