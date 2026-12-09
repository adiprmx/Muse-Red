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

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
