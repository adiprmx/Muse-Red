---
name: rapid-triage-fast-checking
description: Time-boxed offensive rapid assessment and fast-checking: prioritized quick-win checks across web, network, Active Directory, cloud, and wireless surfaces to convert limited hours into maximum verified findings. Use when an engagement starts, time is short, or a fast exposure picture is needed before deep testing.
---

# Offensive Fast-Checking & Rapid Triage

Most real engagements do not start with unlimited time. They start with a kickoff call, a scope document that arrived late, a client who needs an answer before a board meeting, an acquisition that closes on Friday, or an incident-adjacent question: how exposed are we, right now? Rapid triage is the disciplined answer to that constraint. It is not a shallow penetration test and it is not a vulnerability scan with a new name. It is a deliberate methodology for spending a small number of hours in the order that historically produces the most verified, high-value findings per hour, while honestly recording everything that was not checked.

The core insight is that exposure is not evenly distributed. A small set of recurring failures — an internet-facing admin panel with a default password, an unsigned SMB estate, a storage bucket readable by anyone, a service account with a crackable Kerberos ticket, an end-of-life server answering on the perimeter — accounts for a disproportionate share of real-world initial access. Attackers know this, which is why reconnaissance and initial-access tradecraft concentrates on exactly these cheap, reliable wins. A defender-aligned tester working under time pressure should therefore check in attacker value order, not in asset-list order, and should treat every minute spent confirming a low-value issue while a high-value surface remains unexamined as a methodology failure, not bad luck.

Speed without discipline produces the two failure modes this skill exists to prevent. The first is the rabbit hole: one interesting lead consumes the entire window and the report covers one application deeply and everything else not at all. The second is the scanner dump: thousands of unvalidated alerts, no confirmed findings, and a client who cannot tell what is actually exploitable. Rapid triage avoids both by time-boxing every phase, working breadth-first until a signal justifies depth, capturing minimum viable proof the moment a finding is confirmed, and applying explicit pursue / park / report-now rules instead of gut feeling. Done well, a one-day triage produces a short list of findings a client can act on the same week, plus an honest coverage statement that makes the limits of the work impossible to misread.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Convert a short, fixed time budget into the maximum number of verified, prioritized findings across all in-scope surfaces, with an explicit record of what was and was not checked |
| Primary anchor | NIST SP 800-115, Technical Guide to Information Security Testing and Assessment — the planning, discovery, attack, and reporting phases compressed into an explicit time-box |
| Other anchors | PTES (Penetration Testing Execution Standard) for engagement structure; MITRE ATT&CK Reconnaissance (TA0043) and Resource Development (TA0042) for attacker-value ordering; OWASP Web Security Testing Guide (WSTG) scoping and information-gathering material for the web surface |
| Core tension | Breadth versus depth: every minute of depth on one lead is a minute of breadth lost on every other surface, and neither extreme produces a useful result |
| Core discipline | Time-box everything, work breadth-first until signal justifies depth, capture proof at the moment of confirmation, and never let an unverified alert or an interesting rabbit hole consume the window |

Rapid triage sits at the front of an engagement, not instead of one. NIST SP 800-115 describes security testing as a cycle of planning, discovery, attack, and reporting; a full assessment walks that cycle slowly and completely, while triage walks it quickly and selectively, accepting known gaps in exchange for speed and stating those gaps in writing. PTES makes the same structural point at engagement level: intelligence gathering and threat modelling precede exploitation, and reporting is a phase in its own right, not an afterthought. In a four-hour window those phases still all happen — they are simply allocated minutes instead of days, and the allocation is decided before the first packet is sent, not improvised as interesting results appear.

The attacker-value ordering used throughout this skill follows MITRE ATT&CK. Reconnaissance (TA0043) techniques such as Active Scanning (T1595), Gather Victim Host Information (T1592), Gather Victim Network Information (T1590), and Search Open Websites/Domains (T1593) describe what an adversary does first with limited knowledge, and Resource Development (TA0042) describes how acquired access and infrastructure are staged. Ordering checks by how an attacker would encounter and value them — internet-reachable before internal-only, unauthenticated before authenticated, known-exploitable before theoretical — keeps the triage aligned with real exposure rather than with the order assets happen to appear in a spreadsheet.

Three properties distinguish triage from both a scan and a full test. First, every reported item is verified: a human confirmed it with a reproducible check, or it is explicitly labelled unverified. Second, coverage is a deliverable: the report states which surfaces were checked, to what depth, and which were not reached, so a clean triage result is never misread as a clean bill of health. Third, triage produces routing: each confirmed finding and each strong-but-unfinished lead is handed to the deep method that owns it, with the evidence captured so far attached, so the follow-on work starts from proof rather than from a rumour.

The expected output of a triage window is deliberately small and sharp: a handful of confirmed findings with evidence, a prioritized list of parked leads with the reason each was parked and the time a full investigation would need, a coverage statement, and — when the window is the opening of a longer engagement — a depth plan that spends the remaining time where triage found signal.

> **The principle:** A triage that ends with forty unvalidated findings has failed even if some of them are real, because the client cannot act on unvalidated work and the tester cannot defend it.

## When to use

Use this skill when any of the following applies:

- An engagement is starting and the first hours must produce a reliable exposure picture before deep testing is planned.
- The total available window is hours or a single day rather than days or weeks: executive requests, pre-acquisition snapshots, insurance or audit preparation, post-incident exposure checks.
- A new scope lands mid-engagement — a newly discovered subsidiary, a fresh IP range, a recently launched application — and it needs a fast first pass before it joins the main test plan.
- A previous full assessment exists and the task is to check whether the highest-value exposures have regressed or been fixed, rather than to retest everything.
- An incident, disclosure, or threat report names a specific exposure class — for example a newly exploited edge-device vulnerability — and leadership needs to know quickly whether the estate is affected.
- You inherit partial results from another tester or a scanner and must decide, fast, which leads are real and which deserve the remaining time.
- A red-team or assumed-breach exercise needs a rapid internal exposure picture to choose a starting direction without spending the first week enumerating.

When NOT to use this skill / what to use instead:

- A full, thorough assessment is what was commissioned and time allows it. Triage is the opening pass or the constrained-window method; presenting triage coverage as full-assessment coverage misrepresents the work. Run triage first if useful, then continue into the deep methods.
- A single surface needs exhaustive treatment. For the full method on a confirmed web lead, the specialist web testing skills cover injection, authentication, access control, and business logic in depth; for Active Directory attack paths, the dedicated directory and credential-access skills own that ground; for cloud configuration review, the cloud assessment skills go far beyond the quick checks here.
- The task is continuous monitoring or scheduled vulnerability management. Triage is an episodic, human-led method; recurring exposure tracking belongs to a vulnerability-management programme, with triage reserved for point-in-time questions.
- The task is incident response. If there is evidence of active compromise, preserve evidence and follow the incident process; do not run offensive checks that alter the environment or tip off an intruder.
- There is no written authorization. Speed is never a reason to skip the gate in the next section; an urgent request is still an unauthorized test until permission is recorded.
- The environment is fragile — operational technology, medical, safety-critical, or known-unstable legacy systems — and the rules of engagement prohibit active probing. Use passive review, configuration evidence, and interviews instead, and record the active checks as not performed.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, the permission, and the time-box. Do not send a single probe until this record exists. In rapid work this gate matters more, not less: time pressure is exactly when testers drift onto out-of-scope assets that a quick enumeration surfaced.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Domains, IP ranges, cloud accounts/subscriptions/projects, wireless networks, and facilities in scope |
| Scope | Included surfaces and the depth each surface is authorized to (external only, internal, authenticated, wireless) |
| Exclusions | Assets, subnets, third parties, SaaS tenants, and techniques explicitly out of scope |
| Permission | Engagement name, authorizer name and role, date window, and rules-of-engagement reference |
| Time-box | Total window, phase allocations (see Workflow), hard stop time, and what happens at the stop: report as-is |
| Accounts | Test accounts supplied, their privilege level, and any accounts that must not be locked out |
| Rate limits | Scan-rate ceilings, prohibited aggressive techniques, quiet hours, and fragile-system warnings |
| Stop conditions | Service degradation, lockout storms, suspected real compromise, or business impact that require pausing |
| Contacts | Technical contact and escalation contact reachable during the window, not just during office hours |

Authorization rules specific to fast-checking:

- Authorized use only. Enumerate only what scope names. A subdomain, bucket, or network discovered during triage is a lead to clarify, not an implied extension of permission.
- Record the time-box in the engagement record alongside scope. If the window is extended, record the extension and who approved it; do not silently keep testing past the agreed stop.
- Default-credential checks are authentication attempts. Confirm they are permitted, use only well-known vendor defaults and credentials the client supplied, and stop at the first success per system — never run a password-spray or brute-force list under a triage mandate unless the rules of engagement explicitly authorize it.
- Respect lockout policies absolutely. A triage that locks out a production admin account has caused the incident it was meant to prevent. Know the lockout threshold before any credential check.
- Wireless checks require explicit authorization for the physical location and the named networks. Never test a neighbouring tenant's network because it was audible from the client's office.
- Cloud checks use only the accounts, subscriptions, and projects named in scope. Public-exposure checks against resources must be attributable to the client before any access attempt; a similarly named bucket belonging to a third party is out of scope.
- If a check reveals evidence of prior or ongoing compromise by someone else, stop that line, preserve the evidence, and escalate through the recorded contact. Triage does not become incident response by accident.
- Treat any real personal data or production secret encountered as sensitive evidence: capture the minimum that proves the finding, redact in reporting, and handle per the engagement data rules.

## Workflow

```mermaid
flowchart LR
    A["1 · Set the box (before the clock starts, ~15 minutes of preparation)"] --> B["2 · First 30 minutes: confirm the map and grab the free wins"] --> C["3 · First 2 hours: breadth sweep across every surface"] --> D["4 · Depth on signal (bounded)"] --> E["5 · Verify, score, and complete evidence"] --> F["6 · Report and hand off"]
```

The workflow below is written for a one-day window and scales down proportionally: a two-hour window keeps the same phases with tighter allocations, and a thirty-minute window is Phases 1, 2, and 6 executed against a single surface. The allocations are ceilings, not entitlements — a phase that finishes early returns its time to the pool.

### Phase 0 — Set the box (before the clock starts, ~15 minutes of preparation)

1. Complete the authorization record above, including the hard stop time.
2. Write the phase allocations on one page where they stay visible during the work: for a one-day window, a proven split is 10% setup and asset confirmation, 35% breadth sweep across all surfaces, 30% depth on signal, 15% verification and evidence completion, 10% reporting and handoff. Adjust per scope, but write it down.
3. Prepare the evidence store before testing: a dated folder per surface, a findings log with one row per candidate, and a running notes file with timestamps. Retrofitting evidence at the end is where triage reports lose their credibility.
4. Stage tooling and confirm it works against a known target you control. Discovering a broken tool install inside a four-hour window is an unforced error.
5. Confirm the asset inventory with the client contact: domains, ranges, cloud accounts, and any known fragile systems. Five minutes here prevents the classic triage failure of sweeping the wrong range beautifully.

### Phase 1 — First 30 minutes: confirm the map and grab the free wins

1. Resolve and enumerate the in-scope external footprint: authoritative DNS records, certificate-transparency names, and the client's stated ranges. Reconcile what you find against the scope document and flag discrepancies to the contact immediately — an unlisted production domain is a scope question, not a bonus target.
2. Run a fast, rate-limited port and service sweep of the external range, top ports first, with service and version detection on what answers.
3. Check the results against the quick-win matrix in Techniques: remote-access services on the perimeter (RDP, SSH with password auth, Telnet), exposed management interfaces, database ports reachable from the internet, and end-of-life version banners. These are report-now candidates the moment they are confirmed.
4. For each in-scope web property, fetch headers and the TLS configuration, and note obvious signals: missing or verbose server banners, debug or stack-trace responses, directory listings, and login portals for administrative products.
5. Log every candidate in the findings log with a one-line description and a confidence tag. Nothing in this phase is a finding yet; it is a queue ordered by attacker value.
6. End the phase on time even if enumeration is still producing names. Breadth phases expand to fill available time unless the box is enforced.

### Phase 2 — First 2 hours: breadth sweep across every surface

1. Work the per-surface checklists in Techniques in attacker-value order: external web, external network, cloud public exposure, then — if in scope — internal network, Active Directory, and wireless.
2. Spend minutes, not tens of minutes, per check. Each checklist item is designed to resolve to yes, no, or signal within its budget. A check that cannot resolve in budget becomes a parked lead with a note, not an open-ended investigation.
3. Apply automated assistance where it is strong — template-based checks for known misconfigurations and exposures, subdomain enumeration, storage-permission checks — and read every positive result yourself before it enters the log as confirmed. Scanner output is a lead generator, never a finding.
4. The moment a check confirms a high-severity, high-confidence issue, capture minimum viable proof (see Evidence & reporting) and apply the decision rules: report-now items are escalated to the contact the same hour, not saved for the final report.
5. Keep a visible running tally: surfaces checked, surfaces remaining, time remaining. If the sweep will not finish, deliberately choose which surfaces to complete rather than leaving all of them half-done; a finished surface with a coverage statement beats five partial ones.
6. Reserve the final portion of the window now, in the plan, for verification and reporting. Triage that consumes 100% of the window testing produces memory and chat messages instead of a deliverable.

### Phase 3 — Depth on signal (bounded)

1. Promote a parked lead to depth work only when it meets the pursue criteria in the decision rules: in scope, plausibly high impact, supported by a concrete signal, and estimable inside the remaining depth allocation.
2. Give each promoted lead its own sub-box — typically 20 to 40 minutes — written in the log before work starts. When the sub-box expires, the lead returns to parked with whatever was learned, unless it has crossed the confirmation threshold.
3. During depth work, follow the specialist method for that surface as far as the sub-box allows, and capture the exact point where the specialist method would continue. That continuation point is the handoff.
4. Never let depth work silently consume the verification and reporting reserve. If a lead is important enough to threaten the reserve, escalate: the contact decides whether the window extends or the lead ships as a strongly-evidenced parked item.

### Phase 4 — Verify, score, and complete evidence

1. Re-run the confirming check for every candidate that will be reported as a finding. A finding that cannot be reproduced on demand is downgraded to a lead and labelled as such.
2. Score each confirmed finding for severity and confidence using the scheme in Techniques. Score what was proved, not what might follow from it; note plausible follow-on impact as reasoning, not as the rating.
3. Complete the minimum evidence set per finding: the exact request, command, or observation; the response or output; timestamps; the affected asset identifier; and the scope line that authorized the check.
4. Sweep the findings log for duplicates and merge by root cause: five hosts with the same missing patch are one finding with five instances, not five findings.

### Phase 5 — Report and hand off

1. Issue report-now escalations for anything critical that has not already been escalated; do not let a confirmed critical wait for document formatting.
2. Write the coverage statement before the findings polish: surfaces checked and depth reached, surfaces not checked and why, checks skipped due to fragility or permission limits.
3. Produce the triage report in the structure given in Evidence & reporting, including the parked-leads table with time estimates for full investigation.
4. Hand off each promoted or parked lead to its deep method with the evidence bundle and continuation point attached. A handoff that consists of a verbal "there's something odd on that host" is not a handoff.
5. Close the window at the hard stop. Note the actual stop time in the record. If follow-on work is agreed, it starts as a new, separately recorded allocation.

## Techniques

### The quick-win matrix: what to check first and why

A quick win is a check that is fast to run, cheap to verify, and — when positive — represents exposure an attacker can convert to access or data with commodity tooling. The matrix below orders the classic quick wins by the ratio that governs triage: (likelihood of being present × impact if present) ÷ time to check and verify. Work it top-down within each surface.

| # | Quick win | Why it ranks here | Typical check time |
|---|---|---|---|
| 1 | Internet-facing remote access (RDP, SSH, VPN portals) with weak or default authentication | Direct initial access; the single most common ransomware entry pattern | 5–15 min |
| 2 | Exposed admin panels and management consoles reachable without network restriction | Concentrated privilege behind one login page | 5 min per panel |
| 3 | Public cloud storage readable or writable by unauthenticated users | Immediate data exposure, verifiable in one request | 2–5 min per bucket |
| 4 | Default credentials on network devices, appliances, printers, and applications | Commodity knowledge, full device control | 2 min per device class |
| 5 | End-of-life or known-exploited software versions on the perimeter | Public exploits exist; verification is a banner or version check plus advisory match | 5–10 min |
| 6 | SMB signing disabled / LDAP signing and channel binding not enforced (internal) | Enables relay attacks that convert network presence to authenticated access | 10–15 min |
| 7 | Kerberoastable service accounts with weak passwords (internal AD) | Offline cracking with no lockout risk to the attacker | 10–20 min |
| 8 | Unauthenticated internal services: databases, queues, dashboards, backup consoles | Data or control without any credential barrier | 10 min sweep |
| 9 | Cloud instance metadata reachable from a web flaw or SSRF-prone endpoint | Converts a minor web bug into cloud credentials | 5 min per candidate endpoint |
| 10 | Open or weakly protected wireless, rogue access points | Physical-proximity initial access bypassing the perimeter entirely | 15–30 min |

The matrix is a starting order, not a religion. Scope and signals reorder it: if the client just migrated to a new cloud tenant, cloud checks move up; if the window follows a phishing incident, identity and directory checks move up. Record the order you actually used — the coverage statement depends on it.

### Breadth-first scanning discipline

Breadth-first means every in-scope surface receives its checklist pass before any surface receives a second, deeper pass. The discipline has three mechanical rules. First, one pass, one log: candidates go into the single findings log with surface, check, result, and confidence, so progress is visible at a glance. Second, no silent upgrades: a checklist check that turns interesting is still bounded by its budget until the Phase 3 promotion decision is made explicitly. Third, finish surfaces: a surface is either completed (every checklist item resolved to yes / no / signal), or its incompleteness is written down the moment time runs out — never left ambiguous for the report writer to discover later.

### Severity and confidence scoring for rapid findings

Triage findings carry two independent ratings, because under time pressure the most dangerous reporting error is presenting a low-confidence item at high severity, or burying a certain finding because its severity needs context.

**Severity** rates the impact actually proved, using the engagement's normal scale (Critical / High / Medium / Low / Informational). Anchor examples for triage: unauthenticated access to production data or a working default credential on a privileged interface is Critical or High depending on reach; a known-exploited version on an internet-facing service is High; a missing hardening control with no demonstrated path (for example SMB signing disabled on an isolated segment) is Medium with the reasoning stated.

**Confidence** rates how completely the item was verified inside the window:

| Confidence | Meaning | Report treatment |
|---|---|---|
| Confirmed | Reproduced at least twice, evidence captured, negative control behaves as expected | Reported as a finding at full severity |
| Strong | Reproduced once with clear evidence, or confirmed by two independent signals, but full reproduction was cut short by the box | Reported as a finding, confidence stated, one-line note on what full confirmation adds |
| Indicated | Single signal, plausible, not yet reproduced (for example a scanner result plus a matching banner) | Reported in the leads section, never in the findings count |
| Unverified | Tool output only, not yet human-checked | Not reported as a result; may appear in the coverage statement as an area needing follow-up |

Never average the two ratings into one number, and never inflate severity to compensate for low confidence. A Confirmed Medium is more valuable to a client than an Indicated Critical, because the client can act on it today.

### Triage decision rules: pursue, park, report-now

Every candidate in the log is in exactly one of three states at all times, and transitions are deliberate:

- **Report-now** applies when a finding is Confirmed (or Strong with severe impact), high severity, and actionable by the client without further testing: a public bucket, a working default credential, an exploited-in-the-wild version on the perimeter. Action: capture minimum viable proof, escalate to the contact within the hour, continue triage. Do not deepen the proof at the expense of the sweep.
- **Pursue** applies when a lead is in scope, has a concrete signal (not a hunch), plausibly reaches high impact, and can be estimated: the tester can state, before starting, roughly what the next 20–40 minutes would prove. Action: promote in Phase 3 with a written sub-box.
- **Park** is the default for everything else: interesting but unsignalled, out of the depth allocation, dependent on access or clarification not yet available, or lower value than the remaining sweep. Action: log it with the signal observed, the reason parked, the estimated time a full investigation needs, and the specialist method that owns it. Parking is a decision with a paper trail, not a failure to notice.

Two anti-rules guard the system. First, sunk cost is not a pursue criterion: forty minutes already spent on a lead argues for parking it with good notes, not for forty more. Second, novelty is not a pursue criterion: an unusual, fascinating, low-impact behaviour is exactly the rabbit hole the box exists to prevent.

## Deep dive: external web quick-win checklist

The external web surface is usually the largest and the fastest to sweep. Work each in-scope property through the same fixed sequence so results are comparable and nothing depends on memory. Budget roughly five to ten minutes per property for the checklist pass; anything that signals goes to the log, not into an immediate investigation.

**Exposure and discovery checks**

1. Forgotten and shadow properties: enumerate subdomains from certificate transparency and passive DNS, then resolve and probe each live host. Development, staging, test, old, backup, and vpn-style names deserve priority — they routinely run older code, weaker authentication, and verbose errors, and they are the properties the client's own inventory most often misses. Verify each candidate belongs to the client and is in scope before testing beyond a liveness check.
2. Dangling DNS: a CNAME pointing at a deprovisioned third-party service is a subdomain-takeover candidate. Record the record and the target service; confirm takeover feasibility only as far as the rules of engagement allow, and treat a confirmed dangling record pointing at a claimable service as report-now, because anyone can claim it.
3. Directory and file exposure: request the small set of paths that leak disproportionately — `/.git/HEAD`, `/.env`, `/robots.txt`, `/sitemap.xml`, backup and archive patterns (`backup.zip`, `site.tar.gz`, `.sql` dumps named after the site), `/server-status`, and application-specific configuration paths. A single 200 response with real content on any of these is a finding; capture headers and a minimal body sample as proof and stop — do not download an entire exposed repository or database dump under a triage mandate.
4. Exposed administrative surfaces: identify login portals for CMS admin (for example WordPress `/wp-admin/`, Joomla `/administrator`), application admin consoles, database administration tools (phpMyAdmin, Adminer), server management (cPanel, Plesk, Webmin), CI/CD dashboards, and monitoring or metrics endpoints (Grafana, Kibana, Prometheus `/metrics`, Spring Boot Actuator under `/actuator`). For each, record whether it is reachable from the internet at all, whether any network restriction or SSO gate fronts it, and whether it discloses a product and version. Reachability plus version disclosure is a lead; reachability with a default or supplied credential succeeding is a confirmed finding.

**Authentication quick wins**

5. Default and vendor credentials: for identified products, test only the documented vendor default pair and any credentials the client supplied, one attempt per system, inside the lockout budget recorded at the gate. A success is confirmed, report-now, and the last credential test against that system.
6. Login-surface signals: note whether the login allows unlimited attempts (no visible rate limiting or lockout messaging), whether error messages distinguish unknown user from wrong password (account enumeration), and whether password reset flows leak account existence. Under triage, observe and record these from normal interaction; do not run enumeration lists or credential attacks to prove them unless explicitly authorized.
7. Transport and session basics visible without depth: login offered over plain HTTP, session cookies missing `Secure`, `HttpOnly`, or an appropriate `SameSite` attribute, and authentication tokens appearing in URLs. These are fast header-and-interaction observations, scored honestly — usually Low or Medium unless chained with a demonstrated weakness.

**Configuration and information disclosure**

8. TLS posture: check the certificate (expiry, hostname match, issuer), the protocol versions offered (TLS 1.0/1.1 still enabled), and obviously weak cipher suites. An expired certificate on a production property and TLS 1.0 on a payment or login property are findings; a merely imperfect cipher list on a brochure site is a lead at most. Record the tool output rather than paraphrasing it.
9. Version banners and fingerprinting: collect `Server`, `X-Powered-By`, framework cookies, error-page signatures, and generator meta tags. Match each disclosed version against vendor end-of-life statements and known-exploited-vulnerability catalogues. A banner alone is Indicated; a banner plus a version-specific, safely checkable behaviour is Strong.
10. HTTP security headers — check for their presence but score with restraint: missing `Strict-Transport-Security` on an HTTPS login property matters; a missing `X-Content-Type-Options` on a static site is Informational. Triage credibility dies when header trivia is scored like exploitation.
11. CORS and cross-origin posture on APIs: send a request with a foreign `Origin` and observe whether the response reflects it with credentials allowed. A reflected origin plus `Access-Control-Allow-Credentials: true` on an authenticated API is a genuine quick win; a wildcard origin on a public, unauthenticated API is usually not a finding at all.
12. Error behaviour: request a non-existent path and a malformed parameter and observe whether the application returns stack traces, framework debug pages (for example a debug error page listing environment variables), SQL errors, or internal paths. A debug page disclosing secrets or environment configuration is High and report-now; a generic verbose error is a lead for the specialist web skills.

**What ends the web pass:** every property has a row in the log covering reachability, admin surfaces, file exposure, TLS, banner/version, and header observations, or an explicit note of why an item was skipped (for example a WAF block that the rules of engagement say not to evade). WAF presence is recorded as a fact affecting depth, never as a finding by itself.

## Deep dive: internal network quick-win checklist

Internal triage assumes a network position the client provided — a VPN account, a test workstation, or an assumed-breach foothold defined in the rules of engagement. The internal window is usually shorter than testers expect and the network is large, so the sweep is sampling-driven: cover the highest-density segments (servers, management VLANs, the paths toward domain controllers) rather than crawling every host.

**Discovery and unauthenticated services**

1. Live-host and service sweep of the agreed segments, top-ports first, rate-limited to the ceiling in the engagement record. Prioritize by port, not by host: databases (MSSQL 1433, MySQL 3306, PostgreSQL 5432, Oracle 1521, MongoDB 27017, Redis 6379, Elasticsearch 9200), management (SSH 22, RDP 3389, WinRM 5985/5986, IPMI 623, iLO/iDRAC web interfaces), file services (SMB 445, NFS 2049, FTP 21), and infrastructure dashboards.
2. Unauthenticated-service probes, one safe check each: connect to Redis and issue `PING`/`INFO`; query Elasticsearch `/_cluster/health`; list SMB shares with a null or guest session where policy permits the attempt; check NFS exports with `showmount -e`; request the web interface of backup, monitoring, and virtualization consoles and note whether any data is visible before login. Any service returning real data without authentication is Confirmed the moment the output is captured.
3. Anonymous and guest access to file shares is a classic fast win: enumerate readable shares on file servers and sample only directory listings and filenames, not file contents, unless a filename itself proves sensitivity (for example a share literally containing credential or backup files — record the names, open at most one client-approved sample if proof requires it).
4. Printers and multifunction devices: check the web interface for default credentials, address-book or scan-destination disclosure, and stored-document access. Printers are routinely excluded from patch and password programmes and hold LDAP bind credentials in their configuration — a fact worth one checklist line, verified only as far as the gate allows.

**Patch-gap and version checks**

5. For each identified service version, match against known-exploited and remotely exploitable vulnerabilities. Under triage, prefer safe version-based determination and vendor diagnostic checks over exploit execution; if the rules of engagement authorize a specific safe validation check for a critical item, record that authorization next to the result.
6. Legacy protocols still enabled: SMBv1, LLMNR and NBT-NS (see the poisoning check below), Telnet, SSLv3-era services, and SNMP with the community strings `public`/`private` — test SNMP read with those two well-known strings only, one request per device class sample, and record a responding device as Confirmed exposure of whatever the sampled OID returns (use the system description OID, not a full walk, as triage proof).

**Broadcast poisoning viability**

7. LLMNR (UDP 5355), NBT-NS (UDP 137), and mDNS (UDP 5353) determine whether a name-resolution poisoning attack is viable from the test position. The triage check is passive-first: listen for broadcast name queries during normal network activity and note which protocols are in use. An active check — running a poisoning tool in analysis-only mode (for example Responder's `--analyze` mode, which does not answer queries) — confirms the protocols are live without capturing any credentials. Actually answering queries and capturing hashes is an exploitation step: perform it only if the rules of engagement explicitly authorize credential capture, and if authorized, capture at most one hash as proof, stop, and report-now, because real user credentials are now in your evidence.
8. Record the mitigations visible alongside: whether SMB signing is enforced (below) determines how far a captured or relayed authentication could go, and the two results belong in the same finding family rather than as isolated trivia.

**What ends the internal pass:** the sampled segments have service coverage recorded, every unauthenticated-service probe is resolved, the SNMP and legacy-protocol checks are done, and poisoning viability is stated as viable / not viable / not tested with the method named. Sampling limits are written into the coverage statement — "2 of 9 internal segments sampled" is honest; silence is not.

## Deep dive: Active Directory quick-win checklist

Directory checks produce some of the highest-value triage findings per minute anywhere in the library, because a small set of queries against a domain controller answers most of them. They require a domain context: either a supplied domain user account (the normal case) or, for the unauthenticated subset, network reachability to a domain controller. Record which context each result came from — findings from an authenticated query must never be reported as if they were available to an unauthenticated attacker.

**Password and account policy (minutes, one query each)**

1. Domain password policy: minimum length, complexity, history, maximum age, and — most valuable — the lockout threshold and observation window. A minimum length under 8, no lockout, or a fine-grained policy that quietly exempts privileged groups are all reportable posture findings, and the lockout values are also operational data your own credential checks elsewhere must respect.
2. Account hygiene outliers: accounts with `Password never expires` set, accounts unchanged for years (old `pwdLastSet`) that are still enabled, enabled accounts that have never logged on, and stale enabled admin accounts. Pull the attributes and sort; the outliers are the finding, stated with counts.
3. Privileged-group membership: enumerate Domain Admins, Enterprise Admins, Schema Admins, Backup Operators, and Account Operators. Excess membership — service accounts, daily-use accounts, or a headcount the client cannot explain — is a finding with the list as evidence. Note nested groups; membership hidden one level down is still membership.

**Kerberos exposure**

4. Kerberoastable accounts: query for user accounts with a Service Principal Name set. Any such account can be asked for a service ticket that is crackable offline, with no lockout risk — that exposure is itself the triage finding, provable by requesting one ticket for one account and recording its encryption type. Tickets encrypted with RC4 (etype 23) indicate the account's password is hashed with the weakest algorithm and crack fastest; AES etypes indicate a stronger posture. Actually cracking the ticket is a separate, explicitly authorized step: under triage, request and classify, and crack only if the gate allows it and time is deliberately allocated — a cracked weak service-account password is report-now.
5. AS-REP roastable accounts: query for accounts with `Do not require Kerberos preauthentication` set. Each is crackable offline from an unauthenticated position. The attribute query is the triage check; the finding is the list of accounts, with any disabled or test accounts noted as such rather than silently dropped or silently counted.
6. Delegation: query for unconstrained delegation on computer and user objects (trusted for delegation), excluding domain controllers where it is expected. A non-DC server with unconstrained delegation is a High finding on the attribute alone. Then note constrained delegation configurations and resource-based constrained delegation on sensitive services as leads for the specialist directory skills — under triage they are recorded precisely, not exploited.

**Local admin and endpoint posture**

7. LAPS presence: check whether the LAPS schema attributes / Windows LAPS policy exist and whether sampled workstations actually carry a managed local-admin password value. Absence of LAPS (or its successor configuration) means local admin passwords are likely shared or unmanaged — verify by asking the client how local admin is managed and, only if explicitly authorized, testing one supplied sample. Report the mechanism gap with the evidence gathered; never attempt lateral movement under triage to "prove" password reuse.
8. Domain controller posture: confirm DCs are reachable only on expected ports from the test position, check whether the print spooler service is exposed on DCs (a long-standing privilege-escalation and coercion concern — record service presence via the specialist method if authorized, otherwise as a configuration question for the client), and note DC operating-system versions against support lifecycle.
9. Trusts and functional levels: record domain/forest functional levels and external trusts. Old functional levels and an unexplained external trust are posture findings or leads respectively; a trust is a scope boundary too — never follow it into another domain without written authorization naming that domain.

**What ends the AD pass:** policy values recorded, the three Kerberos/delegation queries run, privileged groups listed, LAPS status stated, each with the query context (authenticated as which account, or unauthenticated) written next to it.

## Deep dive: cloud quick-win checklist

Cloud triage splits into two halves with different permission shapes: outside-in checks against public exposure, which need only the scope record, and inside-out configuration checks, which need read-only access to the in-scope accounts, subscriptions, or projects. Do whichever half the engagement provides; state plainly in the coverage statement if only one half was possible.

**Public exposure (outside-in)**

1. Storage enumeration and permission checks: for each provider in scope, test the client's known and name-derived storage endpoints — S3 buckets (and S3-compatible endpoints), Azure Blob containers, and Google Cloud Storage buckets. The triage check is a single unauthenticated list or read attempt per resource. Public list or public read of non-trivial content is Confirmed and report-now; public write is Critical. Beware name collisions: prove the bucket belongs to the client (content, naming convention confirmed by the contact, or the client's own records) before accessing beyond the permission check itself — testing a stranger's bucket is an out-of-scope act even if the name looks right.
2. Exposed dashboards and services: search the client's domains and cloud IP ranges for the usual unauthenticated-or-default suspects — Kubernetes dashboards, Docker Registry endpoints (`/v2/` answering unauthenticated), Elasticsearch and Kibana, Jupyter notebooks, CI runners, and cloud-hosted admin consoles. One safe request each; data returned without authentication is the proof.
3. Public snapshots, images, and repositories: check whether the client publishes public machine images, disk snapshots, container images, or code repositories, and whether any contain secrets. A targeted secret-scanning pass over the client's public repositories (see Tooling) is one of the highest-yield fifteen minutes in cloud triage: leaked cloud keys and private keys in public code are Confirmed the moment the scanner hit is human-verified as a live-format credential — and verification stops at format and context; do not use a found credential unless the rules of engagement explicitly authorize it, in which case a single identity call (`sts get-caller-identity` or equivalent) is the proof and the escalation is immediate.
4. Metadata reachability: the cloud instance metadata service (169.254.169.254) is checked in two ways. From a confirmed or suspected server-side request forgery candidate or a web shell-like flaw, a single request to the metadata path proves whether credentials are reachable — and on modern AWS the check includes whether IMDSv2 (token-required) is enforced, since IMDSv1 answering a plain GET is the exposure. From inside an instance the client provides, query the metadata endpoint directly and record what credential material it returns. Never exfiltrate real metadata credentials into the report; record the role name and the fact of reachability.

**Configuration quick wins (inside-out, read-only)**

5. Root / management account hygiene: is MFA enabled on the AWS root user, the Azure subscription owners, the GCP organization admins? Are there access keys attached to root? These are single console/API reads with Critical weight when negative.
6. Identity quick wins: list human users without MFA, access keys older than the client's own policy (90 days is a common internal standard — use the client's stated number, not an invented one), dormant accounts with active credentials, and overly broad managed policies attached directly to users (`AdministratorAccess` and equivalents) outside break-glass accounts.
7. Network quick wins: security groups / firewall rules allowing `0.0.0.0/0` (or `::/0`) ingress to SSH, RDP, database, and management ports. One query per provider; the resulting list, filtered to sensitive ports, is the finding.
8. Logging and visibility: is the audit trail on — CloudTrail in all regions, Azure Activity Log / diagnostic settings, GCP Audit Logs — and is it delivered somewhere tamper-resistant? "No audit logging in account X" is a finding a triage can state with certainty from one API call, and it changes how every other finding in that account should be read.
9. Public-by-policy resources: enumerate resources shared publicly or cross-account by policy — S3 bucket policies, Azure resource shares, GCP allUsers/allAuthenticatedUsers bindings, public RDS snapshots, unencrypted volumes and snapshots as a secondary observation. Automated policy-analysis tooling (see Tooling) compresses this into minutes; every positive is still human-verified before it is a finding.

**What ends the cloud pass:** each in-scope account has a stated result for storage, identity/MFA, world-open sensitive ports, and audit logging, or an explicit "no access provided — outside-in only" note; every public-exposure candidate is resolved to Confirmed, not-the-client's, or parked.

## Deep dive: wireless quick-win checklist

Wireless triage is the only surface where physical position is part of the method. Record where observations were made from (building, floor, inside/outside the client's space) — a network that is weak but unreachable beyond the car park is a different finding from one audible from the public street, and the report must let the reader tell which.

1. Survey first, passively: list every SSID audible from the client area with BSSID, channel, band, and encryption (open, WEP, WPA/WPA2-Personal, WPA2/WPA3 transition, WPA-Enterprise). The survey itself is the evidence for most wireless findings; save the capture or scanner output with timestamps.
2. Open networks: any open SSID that bridges to the corporate network is a High finding. Determine what an unauthenticated client actually reaches — associate only if the rules of engagement authorize association, then record the network segment obtained (IP range, gateway, whether internal resources answer) with the minimum probing needed to characterize it. An open guest network properly isolated from corporate resources is a correctly working control; say so and move on.
3. Weak cryptography: WEP anywhere is a finding on observation alone. WPA/WPA2-Personal with an obviously weak passphrase cannot be proved weak by looking — the authorized proof is capturing a handshake (or a PMKID, which needs no client) and attempting an offline crack against a modest, agreed wordlist inside the window. A crack success is Confirmed and report-now; a crack failure is reported honestly as "handshake captured, not cracked within the agreed attempt", which is an Indicated lead, not a clean pass.
4. Rogue and evil-twin exposure: compare the audible BSSIDs against the client's authorized AP inventory. Unknown APs broadcasting the corporate SSID, or any AP broadcasting the corporate SSID with weaker security than the genuine network, are report-now candidates — they may be an attacker's, an employee's home router plugged into the LAN, or a shadow-IT range extender, and all three need the client's eyes the same day. Also note authorized-SSID networks running open or personal-security clones (the classic personal-hotspot-with-the-corp-name problem).
5. Enterprise configuration signals: for WPA-Enterprise networks, record the EAP method in use where observable and whether client devices are likely to validate the authentication server certificate. A test association with a controlled rogue RADIUS setup to harvest credentials is an exploitation technique, not a triage check: it belongs to the specialist wireless method and requires explicit authorization naming it. Under triage, record the configuration evidence and park the exploitation lead with its estimate.
6. Supporting observations: wireless intrusion prevention presence (deauthentication activity against test clients only if authorized — never deauthenticate production clients under triage), default credentials on AP management interfaces found during the internal pass, and IoT/OT SSIDs (printers, cameras, building systems) sharing the corporate WLAN instead of a segmented network.

**What ends the wireless pass:** a saved survey, every audible SSID classified as authorized / guest / unknown / rogue-candidate with its encryption, the network-reach question answered for open and guest networks, and any handshake work stated with its exact outcome.

## Deep dive: evidence capture under time pressure

Time pressure degrades evidence in predictable ways: screenshots without context, terminal output scrolled away, findings remembered instead of recorded. The countermeasure is to define, before the window opens, the minimum viable proof (MVP) for a finding and to capture it at the moment of confirmation, because returning later costs more time than capturing now and sometimes proves impossible when access changes.

Minimum viable proof for any triage finding is five elements:

1. **What**: the asset identifier (host, URL, bucket, account, SSID) exactly as tested.
2. **How**: the exact command, request, or interaction, copy-paste reproducible by another tester.
3. **Result**: the raw output, response, or observation — not a summary of it.
4. **When**: a timestamp from the testing system, with its timezone known.
5. **Authority**: the scope line or rule that permitted the check.

Capture mechanics that hold up under pressure: keep one terminal session per surface logging to a file (for example `script` on Linux or the tool's own `-o` output options) rather than relying on scrollback; save raw HTTP with the tool's output flags instead of photographing a browser; name files by finding-log ID from the first minute so the report assembly is a filing task, not an archaeology task; and write the one-line finding summary into the log immediately — a perfect capture with no summary still forces the report phase to re-derive the conclusion. Redaction happens at report time on copies, never by editing the raw capture.

The honest limit: MVP proves the condition existed at that time on that asset. It does not prove duration, prior exploitation by others, or business impact beyond what the output shows, and the report language must not claim those things. Where impact language is needed, phrase it as consequence reasoning ("this configuration would allow…") clearly separated from the observed fact.

## Deep dive: the three clocks — 30 minutes, 2 hours, 1 day

The same methodology runs at three standard sizes. What changes is not the order of checks but how many surfaces are reachable and how much depth any signal may claim. Decide which clock you are on at the gate and write it in the record; drifting from a 2-hour plan into a 1-day appetite is how windows overrun.

**The 30-minute clock — single question, single surface.** This size answers one named question: "is the new portal exposed?", "did the bucket fix work?", "are we affected by this edge-device advisory?" Structure: 5 minutes confirming scope and the exact asset list, 15 minutes running the relevant checklist section against those assets only, 5 minutes verifying the positives, 5 minutes reporting — including the coverage sentence, which at this size is mostly a list of what was not looked at. The 30-minute clock never expands its asset list mid-run; a discovery that widens the question is parked and quoted as a follow-on window.

**The 2-hour clock — one estate, external-first.** A proven allocation:

| Block | Time | Content |
|---|---|---|
| Gate and asset confirmation | 10 min | Record, reconcile inventory, set allocations |
| External sweep | 40 min | Port/service sweep, web checklist on live properties, TLS and banner pass |
| Cloud outside-in | 20 min | Storage checks, public dashboards, public-repo secret scan |
| Depth on the single best signal | 25 min | One promoted lead, one sub-box |
| Verify and report | 25 min | Reproduction pass, coverage statement, findings and parked table, escalations |

Internal, AD, and wireless surfaces appear on the 2-hour clock only when one of them is the named reason for the window; otherwise they are explicitly not checked, and the report says so.

**The 1-day clock — the full method.** The Workflow phase percentages apply as written: all in-scope surfaces receive their checklist pass, two or three leads may earn sub-boxes, and the day still ends with the verification and reporting reserve intact. The most common 1-day failure is treating the morning's breadth success as permission to spend the afternoon in one hole; the phase allocations, not enthusiasm, govern the afternoon.

**Scaling rules that hold at every size.** Reporting is never the residual — it is allocated first when the plan is written and spent last. Verification is never borrowed against: a window too small to verify is a window that produces leads, and it must be sold and reported as a leads exercise, not a findings exercise. And the clock that was agreed is the clock that is reported: if a 2-hour window actually ran 3.5 hours, the report records 3.5 hours, because the next estimate the client trusts is built from this one's honesty.

## Deep dive: perimeter services and email posture — the checks between the surfaces

Several high-yield checks belong to no single surface checklist and are routinely orphaned because of it. Assign them explicitly — in this skill they belong to the external pass, immediately after the port sweep.

**Remote-access perimeter.** Every internet-reachable RDP (3389), SSH (22), Telnet (23), and VNC (5900) endpoint is inventoried with its banner and authentication behaviour. RDP exposed to the internet is a finding in its own right in most engagement scales when it lacks Network Level Authentication and any MFA or gateway in front of it; verify NLA from the service response rather than assuming it. VPN and remote-access portals (GlobalProtect, FortiGate SSL-VPN, Cisco AnyConnect / ASA, Citrix NetScaler / Gateway, Pulse/Ivanti) are checked for product and version first, because this product class carries a recurring history of critical, exploited vulnerabilities — a version match against the CISA KEV catalog is a Strong lead, and where the vendor publishes a safe version-check or integrity-check tool, running it converts the lead to Confirmed. Telnet answering on the perimeter is a finding on observation alone.

**Email authentication posture.** Three DNS reads take under two minutes and answer a question leadership asks after every phishing incident: can outsiders convincingly send as us? Check for an SPF record (`TXT` on the domain), DKIM selectors for the known sending platforms, and above all the DMARC record and its policy: `p=none` monitors without protecting, `p=quarantine` partially protects, `p=reject` enforces. Absent DMARC, or DMARC stuck at `p=none` years after deployment, is a legitimate triage finding scored Medium in most scales — it is proved entirely by the DNS answers, which are saved as evidence. Also note lookalike exposure cheaply: the certificate-transparency names gathered in Phase 1 sometimes reveal client-registered defensive domains, and their absence is a lead for the brand-protection conversation, not a triage finding.

**Exposed infrastructure services on the perimeter.** The sweep results are re-read once with a single question — what is answering that should never answer the internet? The recurring answers: database ports (1433, 3306, 5432, 1521, 6379, 9200, 27017), SMB (445), LDAP (389/636) and Kerberos (88) outside a deliberate design, SNMP (161), IPMI (623), Docker API (2375/2376 — an unauthenticated answer on 2375 is Critical and report-now, provable with a single `GET /version`), Kubernetes API (6443), and etcd (2379). Each gets one safe identifying request; a real service banner or data response is the proof, and the finding is written against the exposure, with exploitation explicitly out of the triage claim.

**Security.txt and disclosure readiness.** One request to `/.well-known/security.txt` (RFC 9116) records whether a finder — including the next researcher, who may not be friendly — can reach the client at all. Absence is Informational at most, but in an incident-adjacent window it is operationally relevant and costs ten seconds.

## Deep dive: authenticated quick checks — the second login's worth of signal

When the client supplies test accounts, a small set of authenticated checks returns disproportionate signal for minutes of work, because entire classes of failure are invisible from outside. These run after the unauthenticated sweep, inside the same surface budgets.

For web applications: log in as the lowest-privilege supplied account and record what it can reach that the product's own model says it should not — administrative menus rendered, API endpoints answering with data belonging to a second supplied test account (test with client-supplied accounts only, never real users), export functions, and user-management visibility. The triage proof for an access-control quick win is a pair of requests: account A's session successfully reading account B's test object, with both accounts' roles documented. Anything requiring parameter fuzzing or workflow abuse to reach belongs to the specialist web skills and is parked with the observation that prompted it.

For infrastructure: one standard-user VPN or jump-host login answers whether internal segmentation is real — from that foothold position, can the test account's host reach the database tier, the backup console, and a domain controller's management ports? Record reachability as a matrix of the five to ten destinations that matter, not a full internal scan; the matrix is the finding's evidence when segmentation fails, and a clean matrix is a genuinely useful negative result to report.

For cloud consoles: with the read-only role, open the user and key lists sorted by last activity. Dormant-but-active credentials and human users without MFA surface in one view in every major provider, and this single screen has produced the top finding of more than one real triage. Screenshot-equivalent API output (see Tooling) is the evidence; the console view is only the discovery path.

Authenticated checks carry one extra discipline: the accounts are the client's, the data touched is real even when the accounts are test accounts, and every authenticated observation is labelled with the role that achieved it. An issue reachable only by an administrator is a hardening note; the same issue reachable by the lowest role is a finding — the label is what separates those verdicts.

## Deep dive: handoff into deep specialist skills

Triage earns its keep twice: once in the findings it confirms, and once in the depth work it makes faster. A handoff is complete only when the receiving work — whether that is the same tester tomorrow or a different specialist — can start at the continuation point without re-running the sweep. Each handoff bundle contains:

| Element | Content |
|---|---|
| Lead reference | Finding-log ID and the parked/pursue decision record |
| Asset and access | Exact target identifiers, the account or network position used, and what access a deeper test still needs arranged |
| Signal evidence | The MVP capture set, unedited, with timestamps |
| Work already done | The checks already run and their negative results, so depth does not re-pay for breadth |
| Continuation point | The precise next step the specialist method would take, stated as an action ("test the export endpoint's object references with the second test tenant") rather than a topic ("look at access control") |
| Estimate and priority | The tester's time estimate for the full investigation and where it ranks against the other handed-off leads, with the reasoning |
| Risk note | Anything the deeper work must respect: fragility, lockout budgets already partly consumed, data sensitivity encountered |

Routing follows the surface and the confirmed signal, not the tester's preference: web leads go to the specialist web skills (injection, authentication, access control, business logic, API security as the signal dictates); directory leads to the Active Directory and credential-access skills; cloud leads to the cloud assessment skills for the provider in question; internal network leads to the network and post-exploitation skills only under an engagement that authorizes that depth; wireless leads to the wireless assessment skill. Where a lead spans surfaces — the classic case is a web flaw whose continuation is cloud metadata theft — the bundle names a primary owner and a supporting surface explicitly, because cross-surface leads are the ones that die in the gap between two specialists each assuming the other owns them.

The handoff conversation also runs the other way: the triage report's depth plan is the input to engagement planning, and its estimates should be challenged there, not silently accepted. A specialist who reads a bundle and judges the signal weaker than the triage tester did says so and re-ranks; the log records the re-ranking. What never happens is a quiet drop: a lead leaves the active list only by a recorded decision — investigated, deprioritized with a reason, or accepted as risk by the client.

## Deep dive: a worked one-day timeline

The following is a composite of the method running as designed, included so the phase discipline is visible as a day rather than as rules. Times are illustrative of proportion, not a promise about any real estate.

- **08:30–08:45 — Gate.** Scope confirmed: 2 domains, a /24, one AWS account (read-only role promised), internal access via VPN with a standard domain user, wireless at head office. Time-box agreed: hard stop 17:00, reporting reserve from 16:00. Lockout threshold confirmed as 5. Fragile system noted: a legacy warehouse host excluded from active checks.
- **08:45–09:15 — Phase 1.** DNS and certificate-transparency enumeration reconcile against inventory except one name, `portal-old.example.com`, which the contact confirms is live and in scope. Port sweep finds RDP on a jump host, a Grafana login, and an end-of-life web server banner. All logged as candidates.
- **09:15–11:30 — Breadth, external and cloud.** The Grafana instance accepts the vendor default credential on the first permitted attempt: Confirmed, report-now, escalated at 09:40 with the recommendation to restrict and rotate; credential testing against that system stops. The AWS outside-in pass finds one bucket listing publicly; contents sampled at listing level only, ownership confirmed with the contact, escalated at 10:25. Inside-out cloud reads (role delivered late, at 10:50) show three human users without MFA and no root access keys. DMARC is present at `p=none`. The old portal runs the end-of-life stack and discloses its version; matched to a KEV-listed vulnerability, carried as Strong pending the vendor's safe check, which is parked because the tool requires a maintenance window the client must approve.
- **11:30–13:00 — Breadth, internal and AD.** VPN position obtained. Sampled sweep of the server segment finds Redis answering `INFO` without authentication on a build server: Confirmed, escalated in the end-of-day batch (internal, lower urgency than the morning's two). SMB signing is not required on the sampled workstations; LDAP signing is enforced on DCs — the mixed result is recorded per-control, not averaged. AD queries return a 7-character minimum password policy, two enabled preauthentication-disabled accounts (one a former test account, still enabled), nine kerberoastable user accounts, two with RC4-etype tickets on request, and no LAPS attributes on sampled workstations. One service ticket is classified, none are cracked — cracking was not in the gate.
- **13:00–13:30 — Wireless.** Survey from the 4th floor: corporate SSID on WPA2-Enterprise as expected, an isolated guest network verified isolated by an authorized association test, and one unknown AP broadcasting the corporate SSID with WPA2-Personal security from the direction of the car park. Treated as a rogue candidate: photographed evidence (survey output), location estimate, escalated the same hour; the client identifies it by 15:00 as a contractor's range extender, removes it, and the lead closes as a shadow-IT finding with the timeline recorded.
- **13:30–15:45 — Depth on signal.** Two sub-boxes spent. First (40 min): the old portal — the vendor check still cannot run, but version-specific behaviour safely confirms the vulnerable component is present and reachable; the finding is upgraded to Confirmed at High with the exact remaining proof step documented for the maintenance window. Second (35 min): the unauthenticated Redis — characterized to the extent the gate allows (version, bound interface, dataset size metadata) without reading stored keys beyond a single client-approved sample, which turns out to hold build artefacts, not secrets; severity set at High on exposure, with impact language kept to what was observed. A third candidate — an odd response from a reporting endpoint suggesting injection — consumes 20 minutes, produces an unreproduced anomaly, and is parked honestly as Indicated with the specialist continuation point written.
- **15:45–16:00 — Verification sweep.** Every finding re-run or re-read from raw captures; two candidates merge into one root-cause finding (the MFA-less users and a stale-key user are one identity-hygiene finding with instances); severities and confidences finalized.
- **16:00–17:00 — Report and handoff.** Coverage statement written first: wireless surveyed from one floor only, warehouse host excluded per scope, no cracking performed, internal sampling 2 of 6 segments. Six confirmed findings, four parked leads with estimates totalling roughly three days of specialist work, depth plan ordered: portal remediation verification, identity hygiene, AD service-account programme, then the injection lead. Hard stop met; the record shows actual times matching the plan within fifteen minutes per phase.

Read the timeline for its decisions, not its findings: two escalations happened inside the morning, one attractive lead was parked on a timer, one negative result (guest isolation, LDAP signing) was reported as a result, and the day's most valuable sentence may be the coverage statement's list of what was not done — because that list is what the follow-on engagement is built from.

## Deep dive: per-surface time budgets and exit criteria

Budgets make the breadth-first promise enforceable. The tables below give the standard per-item budgets inside a 1-day window; halve them for a 2-hour window and treat any item that exceeds its budget as an automatic park decision, recorded on the spot.

**External web — per property**

| Check | Budget | Resolves to |
|---|---|---|
| Reachability, redirect chain, technology fingerprint | 2 min | Live / dead / parked (blocked) |
| TLS assessment (automated scan) | 3 min | Pass / finding / lead |
| Header and cookie observations | 2 min | Recorded |
| Admin and management surface identification | 3 min | None found / list with reachability |
| File and directory exposure spot checks | 4 min | Clean / finding |
| Default credential test (per identified product, if permitted) | 2 min | Fail (expected) / Confirmed finding |
| Error-behaviour probes | 2 min | Generic / verbose / debug disclosure |
| CORS check on identified API endpoints | 2 min | Recorded / lead / finding |

Exit criterion: every row resolved or explicitly skipped with a reason. A property may not consume a second pass until all properties have had a first.

**Internal network — per segment sample**

| Check | Budget | Resolves to |
|---|---|---|
| Live-host and top-port sweep | 10 min | Host/service inventory for the sample |
| Unauthenticated service probes (per service found) | 2 min | Auth required / Confirmed exposure |
| SMB guest/null share sample | 5 min | Denied / share list recorded |
| SNMP community check (sampled devices) | 3 min | No response / Confirmed |
| Legacy protocol observation (SMBv1, Telnet) | 3 min | Absent / present list |
| Poisoning viability (passive listen + analyze mode) | 10 min | Viable / not viable / not tested |

Exit criterion: the sample is defined in writing (which hosts, chosen why) before results are generalized — and results are never generalized beyond the sample in the report's wording.

**Active Directory — per domain**

| Check | Budget | Resolves to |
|---|---|---|
| Password and lockout policy read | 3 min | Values recorded |
| Privileged group enumeration | 5 min | Membership list with count |
| Kerberoastable account query + one ticket classification | 10 min | Account list, etype per sampled account |
| Preauthentication-disabled account query | 3 min | Account list |
| Delegation query (unconstrained, then constrained) | 5 min | Object list |
| LAPS / local-admin mechanism check | 5 min | Present-and-populated / absent / present-but-empty |
| Account hygiene outliers (pwdLastSet, never-expires, stale admins) | 7 min | Outlier list with counts |

Exit criterion: every query's bind context (account used, or unauthenticated) is written next to its result.

**Cloud — per account / subscription / project**

| Check | Budget | Resolves to |
|---|---|---|
| Known storage public-permission checks | 10 min | Per-resource result |
| Public dashboard / exposed service sweep | 8 min | None found / list with auth behaviour |
| Public repository secret scan (automated + verification) | 15 min | No hits / verified hits escalated |
| Root and MFA posture reads | 5 min | Values recorded |
| Human users: MFA, key age, dormancy | 7 min | Exception list |
| World-open sensitive-port rules | 5 min | Rule list filtered to sensitive ports |
| Audit logging status | 3 min | On with retention / on minimal / off |

Exit criterion: if read access was never delivered, the account is closed out as outside-in only, in writing, the moment the breadth phase ends — not left as a silent gap for the report phase.

**Wireless — per site**

| Check | Budget | Resolves to |
|---|---|---|
| Passive survey and inventory reconciliation | 15 min | SSID table classified |
| Open / guest network reach test (if authorized) | 10 min | Isolated / finding with reach matrix |
| Handshake or PMKID capture + agreed crack attempt | 20 min | Cracked (report-now) / not cracked in attempt |
| Rogue-candidate documentation | 5 min each | Evidence pack for client identification |

Exit criterion: the survey file is saved and every audible SSID carries a classification; an unclassified SSID at report time is a defect in the work, not a footnote.

## Deep dive: scoring worked examples

Scoring disputes burn triage time; settle them against anchored examples like these, which follow the severity/confidence scheme in Techniques.

| Observation | Severity | Confidence | Reasoning |
|---|---|---|---|
| Storage bucket lists and serves client documents to unauthenticated requests; ownership confirmed with the contact | Critical | Confirmed | Data exposure proved end-to-end; no further step needed or taken |
| Application server accepts the vendor default admin credential; session reaches the admin console | Critical | Confirmed | Working credential on a privileged interface, reproduced once more for the evidence capture, then stopped |
| Internet-facing RDP without evidence of NLA or gateway/MFA controls | High | Strong | Exposure and service proved; authentication strength not fully characterized inside the window |
| Perimeter appliance version matches a CISA KEV entry; vendor safe-check not yet run | High | Indicated→Strong | Version evidence only; the report carries it as a lead until the vendor check converts it — it does not enter the confirmed count |
| Nine kerberoastable accounts; sampled tickets are RC4-etype; no cracking authorized | High | Confirmed (exposure) | The exposure is the query result itself; impact language states that tickets are offline-crackable, not that any password fell |
| SMB signing not required on sampled workstations; LDAP signing enforced on DCs | Medium | Confirmed | Relay preconditions partially present; scored on the proved precondition, with the enforced control recorded in the same finding |
| DMARC present at `p=none`, SPF present, DKIM unverified in the window | Medium | Confirmed (for DMARC/SPF) | Proved entirely from DNS answers; the DKIM gap is named as unchecked rather than guessed |
| Handshake captured for the corporate PSK network; agreed wordlist attempt fails | Low (lead) | Indicated | Reported in leads with exact wording: captured, not cracked within the agreed attempt; explicitly not a pass |
| Missing `X-Frame-Options` on a static marketing page | Informational | Confirmed | Recorded for completeness; never allowed to inflate the findings narrative |
| Scanner reports a critical template hit on a host that returns a generic block page on manual check | Not a finding | Unverified | The manual check contradicts the template; logged as a false positive so the next tester does not re-chase it |

Two patterns in the table generalize. First, exposure findings (a queryable attribute, a DNS answer, a service banner) can be Confirmed at the moment of observation because the observation is the vulnerability; exploitation findings need the exploitation step, authorized and bounded, before they claim Confirmed. Second, a partial control picture is scored per control, never blended: "LDAP signing enforced, SMB signing not required" is two facts, and averaging them into a vague Medium about "relay risk" without the split would misdirect the fix.

## Deep dive: team triage — splitting one window across testers

With two or three testers the window buys parallelism, and parallelism buys new failure modes: duplicated sweeps, two testers credential-testing the same appliance, and three private notebooks that never merge. The countermeasures are structural and cheap.

**Split by surface, not by phase.** One tester owns external web and perimeter, one owns internal and AD, one owns cloud and wireless, adjusted to the scope's weight. Surface ownership means one person runs that surface's checklist end-to-end and is accountable for its exit criteria. Splitting by phase (one person scans, another verifies) serializes the team back into one tester with helpers and loses the point.

**One log, live.** The findings log is a shared document from minute zero, with states visible to everyone. A candidate entered by one tester is claimable by another only by changing its state in the log — this is what prevents both testers from spending sub-boxes on the same lead and what makes the mid-window stand-up a two-minute read instead of a status meeting.

**Credential checks are coordinated centrally.** Lockout budgets are shared resources. Every credential attempt against a shared system is announced in the log before it happens, with the running count; the gate's lockout threshold is written at the top of the log where nobody can claim not to have seen it.

**One voice escalates.** Report-now items go to the client contact from the team lead only, however many testers found them, so the client receives coherent escalations instead of overlapping fragments. The finder drafts the escalation content; the lead sends it and owns the follow-up questions.

**Merge points are scheduled, not spontaneous.** Fifteen minutes at the window's midpoint: surfaces report completion percentages, parked leads are re-ranked once with full information, and the depth allocations for the second half are assigned. Fifteen minutes at the verification reserve: the merge-by-root-cause pass and the coverage statement are assembled jointly, because coverage gaps live exactly at the seams between surface owners.

**Handoff quality is the lead's last job.** The lead confirms every bundle meets the handoff table in the earlier deep dive before the window closes. In team triage the most common defect is a bundle that references evidence on one tester's laptop; evidence lives in the shared store from the moment of capture, or it does not count as captured.

## Deep dive: triage under special pressure — incidents, acquisitions, and disclosures

Three situations bend the standard method and deserve their own rules, because each changes what a finding means and who is waiting for it.

**Incident-adjacent triage.** The question is "how else could they get in, and is anything else already open?" while a separate incident process handles the known compromise. Rules that change: coordination with the incident lead precedes the gate — some checks (credential tests, anything that touches a possibly watched system) may be forbidden because they alert an intruder or disturb evidence. Evidence handling tightens to incident standards: captures are hashed and logged as potential evidence, not working notes. Findings are escalated immediately regardless of the normal batching rhythm, because an open path found at hour two may be the path being used at hour two. And the coverage statement is written for investigators as much as for leadership: what was touched, when, and by whom matters forensically.

**Pre-acquisition triage.** The tester often has no internal access, a target that has consented through the acquirer rather than directly, and a deadline fixed by the transaction. Outside-in checks dominate; the cloud inside-out half and the AD half usually reduce to document requests and management interviews whose answers are recorded as unverified representations, clearly labelled as such. The report's audience reads severity commercially — a Confirmed Critical is a price, remediation, or walk-away input — which makes the confidence discipline more important, not less: an Indicated item must never be written in language a deal team can mistake for a proved liability, and a proved liability must never be softened because the deal team likes the target.

**Disclosure-driven triage.** A public advisory or a researcher's report names a product or configuration; the task is estate-wide affectedness. The method compresses to three steps: derive the precise affectedness test from the advisory (version range, configuration condition, or the vendor's own check), run exactly that test across the whole in-scope estate — this is the one triage variant where a single check legitimately takes the whole window — and report affected / not affected / undeterminable per asset, with undeterminable assets (no version visibility, agent gaps) listed as their own category with a remediation for the visibility gap itself. Scope creep into general testing during a disclosure window is parked; the deliverable is the affectedness table.

## Deep dive: what fast-checking must never become

The methodology has failure modes that are not mistakes in execution but corruptions of purpose. Naming them is part of the skill, because each one arrives dressed as efficiency.

**It must never become a substitute for a full assessment.** Triage answers "what is obviously and importantly wrong, found fast?" A full assessment additionally answers questions triage structurally cannot: business-logic flaws, chained low-severity issues, authenticated depth across every role, source-assisted review, and the long tail of application-specific behaviour. Any document, sales conversation, or compliance claim that presents triage coverage as assessment coverage is a misrepresentation regardless of how good the triage was. The coverage statement is the control; weakening its language under client or commercial pressure is the precise moment the corruption happens.

**It must never become a compliance checkbox.** If the window exists so that a form can say "penetration test: done", the honest deliverable is a letter stating what the window actually was. Testers who lend the word "assessment" to a two-hour sweep without its coverage statement are manufacturing assurance, and the first incident in an unchecked area will correctly be laid at that wording.

**It must never become a scanner subscription with a human attached.** If the human's contribution is forwarding tool output, the client bought the wrong thing and the tester knows it. The human contribution is verification, judgement about order, the park/pursue decisions, and the honest sentence about what was not done. A triage whose findings log contains no human-verified item and no parked lead has not been performed, whatever the tooling produced.

**It must never become theatre for either side.** Not for the tester — dramatic findings language, exploitation beyond proof, war-story reporting — and not for the client, where a triage is commissioned to produce a clean result for an audience. The defence against both is the same boring machinery used throughout this skill: MVP evidence, separate severity and confidence, and coverage stated before findings.

**It must never quietly expand.** A successful two-hour window creates appetite: "while you're in there…" Each expansion is a new gate decision with its own record. The tester who treats goodwill as scope will eventually test something uninsured, unowned, or unlawful, and the earlier successes will not mitigate it.

## Deep dive: the one-page run sheet

The whole method, compressed to the sheet that sits next to the keyboard during a window. It summarizes the sections above; it does not replace them.

**Before the clock**
- [ ] Gate record complete: target, scope, exclusions, permission, time-box with hard stop, accounts, lockout thresholds, rate ceilings, fragile systems, contacts.
- [ ] Phase allocations written and visible. Reporting reserve protected.
- [ ] Evidence store and findings log open. Tooling smoke-tested.

**First pass (breadth)**
- [ ] Asset inventory reconciled; discrepancies raised with the contact, not silently absorbed.
- [ ] External sweep done; perimeter re-read for services that should never answer the internet.
- [ ] Web checklist per property: admin surfaces, file exposure, defaults (if permitted), TLS, banners vs KEV/EOL, error behaviour.
- [ ] Cloud outside-in: storage, dashboards, public-repo secrets. Inside-out if access delivered: root/MFA, dormant keys, world-open ports, audit logging.
- [ ] Internal sample (if in scope): unauthenticated services, guest shares, SNMP, legacy protocols, poisoning viability in analyze mode.
- [ ] AD (if in scope): policy, privileged groups, SPN accounts, preauth-disabled accounts, delegation, LAPS.
- [ ] Wireless (if in scope): survey saved, every SSID classified, open/guest reach answered.
- [ ] Email posture: SPF, DKIM, DMARC policy read from DNS and saved.

**Decisions, continuously**
- [ ] Every candidate logged with state: report-now / pursue (sub-box written) / park (reason + estimate + owning specialist method).
- [ ] Report-now items escalated within the hour, MVP attached.
- [ ] No sub-box overrun without a recorded decision.

**Close-out**
- [ ] Every finding re-verified; duplicates merged by root cause; severity = proved impact; confidence stated separately.
- [ ] Coverage statement written first in the report: checked / sampled (with fractions) / not checked, with reasons.
- [ ] Parked leads table complete with estimates; handoff bundles assembled by log ID.
- [ ] Actual stop time recorded. Secrets and personal data handled per the engagement rules.

## Deep dive: retest triage — verifying fixes at speed

A common short window is the retest: a previous assessment's findings were remediated and someone must verify that before a deadline. Retest triage is narrower and stricter than discovery triage, and confusing the two wastes the window.

**The unit of work is the original finding, not the surface.** Build the run list from the original report's finding IDs before the window opens, with the original MVP evidence attached to each. For every finding the retest produces exactly one verdict:

| Verdict | Meaning | Evidence required |
|---|---|---|
| Fixed | The original proof no longer succeeds and the underlying condition is absent | The original check re-run, its negative result captured, plus one variation (a sibling host, an alternate path) where the fix could plausibly be partial |
| Partially fixed | The reported instance is fixed but the root cause persists elsewhere — another host, another account, another bucket with the same policy | The original instance's negative result plus the new instance's positive MVP |
| Not fixed | The original proof still succeeds | The re-run proof, captured fresh — never a copy of the original evidence |
| Not retestable | The asset is gone, access was not provided, or the condition cannot be re-exercised safely | The reason, recorded; this verdict is a deliverable, not an omission |

**Fix-verification traps that fast retests fall into.** A login page that now returns 403 from the tester's IP may be a WAF rule written for the test, not a fix — retest from the position the original finding specified. A bucket that no longer lists may have been renamed, not secured — check the policy, not just the old name. A patched version banner may be a backported fix on an old version string (common on enterprise Linux distributions, where vendors patch without changing the upstream version number) — in that case version evidence alone can neither convict nor clear, and the verdict rests on the vendor's safe check or a behavioural test, with the ambiguity stated. A credential that no longer works may have been rotated into the same password on a sibling system — the variation check in the table exists for exactly this.

**Regression sampling.** Beyond the original findings, spend a bounded slice — a fifth of the window is a proven proportion — re-running the original assessment's highest-value *negative* checks on a sample of the same surfaces. Fixes occasionally open new exposure (a management interface restricted by exposing a new one, a storage migration that lands in a public bucket), and a retest that only looks where the old findings were will certify the neighbourhood while the new problem stands next door. Regression positives are reported as new findings with their own IDs, never folded into a retest verdict.

**Retest reporting** is a verdict table first and prose second: finding ID, original severity, verdict, evidence reference, and — for anything not Fixed — the continuation owner. The coverage statement shrinks to naming the findings retested, the regression sample taken, and any finding that could not be retested and why.

## Deep dive: reading negative results honestly

Half of triage output is negative: checks that found nothing. Negative results have real value — they close questions leadership is asking — but only when their strength is stated correctly, because a negative is always bounded by the check, the sample, the position, and the moment.

Grade negatives with the same care as positives:

- **Strong negative**: the check directly exercises the condition from the position an attacker would hold, on the full in-scope population, and the mechanism that would reveal the condition is known to work (validated against a positive control where one exists). Example: every in-scope bucket's policy read via the provider API shows public access blocked at account level. This may be reported as "not present in the checked population at the time of testing".
- **Bounded negative**: the check is sound but the population or position was sampled. Reported with its bounds in the same sentence: "SMB signing was required on all 12 sampled hosts in the server segment; workstation segments were not sampled."
- **Weak negative**: the check could not fully exercise the condition — a tool's coverage limit, a WAF shaping responses, version-only determination on a platform with backported patches. Reported as "not identified by the checks performed", never as "not present", with the limitation named.
- **No-result**: the check was not run or was inconclusive. This is a coverage-statement entry, not a result of any kind, and it must never be silently upgraded by report formatting into sitting alongside real negatives.

Two habits protect negative reporting. First, positive controls: where a check matters and a safe known-positive exists (a test bucket with a deliberately public test object in a sandbox account, a lab host with signing disabled), run the check against it once so a negative on production means the condition is absent, not that the check is broken. Second, tense discipline: negatives are stated in the past tense about the window ("was not observed during testing on 14 May"), because configurations drift and a present-tense claim ("the estate does not expose…") promises more than any test can know.

## Deep dive: SaaS and identity-tenant quick wins

The cloud checklist covers infrastructure tenants; the productivity and SaaS layer above it is where a short window often finds the widest doors, because these tenants accumulate administrators, integrations, and sharing defaults for years without an owner. All checks are read-only queries against the tenant the client provides access to, or questions answered from the admin console with the client watching — triage does not need to modify a single setting to score this surface.

| Check | Fast method | Why it scores |
|---|---|---|
| Dormant and orphaned administrators | List tenant admins; flag accounts with no sign-in in an agreed window (90 days is a useful default) and accounts belonging to leavers or vendors | A dormant admin is a standing invitation that no monitoring watches, because nothing about it ever changes |
| MFA coverage by privilege, not by population | Report MFA enrolment for admins and for remote-access users separately from the all-staff percentage | "97% MFA" that excludes the three global admins is a different estate from the headline number |
| Legacy authentication still enabled | Check whether basic/legacy protocols (IMAP, POP, SMTP AUTH, older Office clients) bypass MFA policy | Legacy paths are the standard bypass around an otherwise sound MFA rollout |
| OAuth consent grants | List third-party apps users have consented to, with scopes; flag mail/file read scopes granted to unverified publishers | A consented app survives password resets and keeps reading mail until someone revokes the grant |
| External sharing defaults | Read the tenant sharing policy: anonymous links, anyone-with-link editing, guest invitation rights | One default decides whether every document is one misclick from public |
| Auto-forwarding and inbox rules | Query for mailbox rules forwarding externally, tenant-wide where the tooling allows | Standing forwarding is silent, continuous exfiltration that needs no further attacker action |
| Guest and external accounts | Count guests, their age, and their privilege; flag guests with administrative roles | Guests are the accounts nobody's joiner/mover/leaver process owns |
| Service principals and API keys | List app registrations with powerful permissions and secrets near or past expiry, owners included | Ownerless powerful service principals are persistence that survives every human password change |

Evidence is the console export or query output with counts and the named exceptions, redacted to account names the client already knows. Severity follows privilege and reach: a dormant global admin or an unverified app holding mail-read over the whole tenant is a report-now item in most windows, while a sharing default that requires a user error to exploit is scored as the systemic condition it is, with the one-click path described. Park the deep work — full consent-grant review, per-mailbox rule audit — as leads with the counts that justify them.

## Deep dive: chaining findings and blast-radius scoring

Triage scores findings one at a time, but attackers spend them in combination. A window that reports six Mediums and misses that three of them compose into domain compromise has mispriced the estate. Reserve a bounded slice near the end of the depth phase for an explicit chaining pass over the confirmed log.

Method:
1. **List preconditions and yields.** For each confirmed finding, write what an attacker needs to use it (network position, a standard account, physical proximity) and what it yields (credentials, a session, code execution, data access, a new network position).
2. **Draw the joins.** A finding whose yield satisfies another's precondition is an edge. The classic triage chains are short: an exposed service yields a credential, the credential yields internal access, internal access yields the signing or delegation weakness that yields privilege.
3. **Score the chain, keep the parts.** The chain gets its own severity based on end-state impact and total effort, reported alongside — never instead of — the component findings, because remediation may break the chain at its cheapest link and the client deserves to know which link that is.
4. **Name the cheapest break.** For each chain, identify the single fix that collapses it and whether that fix is already in the report for other reasons. This is often the highest-value sentence in the whole triage report.
5. **Do not chain speculation.** Every edge must rest on a confirmed or strong finding. A chain containing an indicated-but-unverified link is a parked lead describing the hypothesis and the test that would settle it, labelled as such.

Blast radius is the companion question for single findings: if this one condition is exercised, how much falls? Score it from evidence gathered in the window — the account's actual group memberships, the bucket's actual contents class, the segment's actual neighbours — not from the finding's category. A default credential on an isolated lab printer and the same credential on a domain-joined management server are one checklist line and two different findings. Where blast radius could not be determined inside the window, say which query would determine it and park that query as a lead rather than guessing a radius.

Worked shape (illustrative): LLMNR answering on the workstation segment (Medium alone), a captured hash for a service account whose password is also the local admin password pattern (Medium), and SMB signing not required on file servers (Medium) compose into relay-to-admin on the file estate. Reported separately, each waits in a queue; reported as a chain with "disable LLMNR" named as the cheapest break, it becomes this week's fix. That repricing is the entire purpose of the pass.

## Deep dive: detection and response readiness quick checks

A triage window usually prices prevention. Thirty bounded minutes can also price detection — whether the organisation would notice the findings being exercised — which changes the severity conversation for everything else in the report. These checks are cooperative: they need a named defender contact and, for anything that generates events, advance agreement so the exercise is not mistaken for an incident.

| Check | Fast method | Signal |
|---|---|---|
| Endpoint agent coverage | Compare the EDR/console asset list against the reconciled inventory from Phase 1; sample-check a few hosts for agent health and last-seen time | Coverage gaps concentrate exactly where triage found exposure: servers, legacy systems, and the segment nobody owns |
| Log retention, verified not configured | Ask the defender to query the oldest event actually retrievable for authentication and for endpoint telemetry | Retention as configured and retention as retrievable differ often enough that only the query counts as evidence |
| One benign canary event | With agreement, perform one harmless, distinctive action (a logon with a named test account from an unusual host, a canary file touch) and time how long until it is visible and whether it alerts | Measures the pipeline end to end: collection, ingestion delay, analytic, and human notification |
| Alert routing reality | Ask who receives the highest-severity alert at 03:00 and when that path was last exercised | An unstaffed queue converts every detection investment into forensic material |
| Backup restorability signal | Read the last restore-test record (not the last backup-success record) for one critical system | Backup success without restore evidence is the most common false assurance in the estate |
| Privileged-action auditing | Confirm that domain-admin group changes and tenant-admin grants generate a record someone reviews | The actions triage findings would enable should be the actions already watched |

Report detection results as their own short section, scored separately from the vulnerabilities: an estate with serious findings and fast, staffed detection is a different risk from the same findings with no telemetry, and merging the two into one number hides the cheapest improvement available. Where the client cannot staff the cooperative checks inside the window, record that as a coverage limitation with the same honesty as an unchecked surface — and note that the inability to produce a defender contact during business hours is itself a data point, phrased neutrally and factually.

## Deep dive: sampling arithmetic — what a clean sample actually proves

Triage samples constantly: twelve hosts for signing, three segments of nine, a fraction of buckets. The negative-results discipline grades the strength of a negative; this arithmetic puts a number on it so a clean sample is never read as a clean estate.

When a check of *n* independently chosen items finds zero defects, the rule of three gives an approximate 95% upper bound on the true defect rate of *3/n* (exact bound: `1 - 0.05**(1/n)`). The bound is the honest headline:
| Sample checked, zero defects | 95% upper bound on defect rate | Plain-language reading |
|---|---|---|
| 12 hosts | ~25% (exact ~22%) | Up to roughly one in four or five hosts could still have the defect |
| 30 hosts | ~10% | One in ten remains compatible with the clean sample |
| 100 hosts | ~3% | The sample starts to mean something estate-wide |
| 300 hosts | ~1% | Strong evidence, if the sample was representative |

```python
#!/usr/bin/env python3
"""Upper bound on defect rate after a clean sample (rule of three).

Usage: clean_sample_bound.py <sample_size> [population_size]
Prints the exact 95% one-sided upper bound and the 3/n approximation.
If a population size is given, also prints how many defective items
that bound still allows in the full population.
"""
import math
import sys


def main() -> int:
    n = int(sys.argv[1])
    if n <= 0:
        print("sample size must be positive")
        return 1
    exact = 1.0 - 0.05 ** (1.0 / n)
    approx = min(3.0 / n, 1.0)
    print(f"sample={n} clean: exact 95% upper bound = {exact:.1%}, rule-of-three = {approx:.1%}")
    if len(sys.argv) > 2:
        population = int(sys.argv[2])
        print(f"population={population}: bound still allows up to "
              f"{math.ceil(exact * population)} defective items")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Three conditions make the arithmetic valid, and triage must state them when it uses the number. First, the sample must be representative — twelve hosts from one well-managed segment bound that segment, not the estate; stratify by segment, build, and owner where those differ. Second, items must be roughly independent — hosts cloned from one image share defects, so a clean sample of clones is closer to a sample of one. Third, the check itself must be capable of finding the defect, which is the positive-control habit from the negative-results section. Where any condition fails, report the sample and the result without the bound, and say why. Used properly, the bound also sizes follow-up work: it converts "check more hosts" into "checking 88 more hosts with zero defects would bring the bound under 3%", which is a decision a client can actually make.

## Tooling

> [!TIP]
> Capability first: triage needs (a) asset and subdomain discovery, (b) fast port/service enumeration, (c) template-driven exposure checks, (d) web/TLS inspection, (e) internal directory and protocol queries, (f) cloud posture queries, (g) secret scanning of public code, and (h) a wireless survey. The tools below are examples that provide those capabilities; any equivalent the tester already operates fluently beats a theoretically better tool they are learning inside the window.

**Discovery and enumeration**

```bash
# Subdomain enumeration from certificate transparency and passive sources
subfinder -d example.com -silent -o subdomains.txt

# Confirm which candidate hosts are live web properties
httpx -l subdomains.txt -status-code -title -tech-detect -o live-web.txt

# Fast top-port sweep of an external range (rate-limited; adjust to the RoE ceiling)
nmap -sV --top-ports 1000 -T3 --max-rate 500 -iL external-range.txt -oA sweep-external

# Focused service/version scan of one internal segment sample
nmap -sV -sC -p 21,22,80,135,139,443,445,1433,3306,3389,5432,5985,8080,9200,27017 10.10.20.0/24 -oA sweep-internal
```

Masscan is the alternative when ranges are very large and the RoE permits its rate; if used, keep the rate explicit and low enough for the environment, for example `masscan -p 80,443,3389,22,445 --rate 500 -iL ranges.txt -oL masscan-out.txt`, and always follow with a service-detection pass on the open ports — a masscan result alone proves a port answered, nothing about the service.

**Template-based exposure checks and web/TLS inspection**

```bash
# Nuclei: exposure and misconfiguration templates only during the sweep phase
nuclei -l live-web-urls.txt -t exposures/ -t misconfiguration/ -severity medium,high,critical -o nuclei-sweep.txt

# Header and technology inspection for one property
curl -sI https://example.com
whatweb https://example.com

# TLS configuration assessment (testssl.sh) and a fast sslscan alternative
testssl.sh --sweet32 --headers https://example.com
sslscan --no-colour example.com:443

# Directory/file exposure spot checks (small, targeted wordlist — not a full brute force)
ffuf -w quick-exposure.txt -u https://example.com/FUZZ -mc 200,301,302,403 -o ffuf-exposure.json
```

A practical `quick-exposure.txt` contains a few dozen high-value entries only (`.git/HEAD`, `.env`, `robots.txt`, `backup.zip`, `server-status`, `actuator`, `wp-login.php`, and the application-specific paths for the products identified). Full content-discovery wordlists belong to the deep web method, not the triage pass.

**Internal network and Active Directory**

```bash
# SMB share enumeration with a guest session, and SMB signing status across a range
smbclient -L //10.10.20.15 -N
nmap --script smb2-security-mode -p 445 10.10.20.0/24

# LDAP anonymous-bind and root DSE check against a domain controller
ldapsearch -x -H ldap://10.10.20.10 -s base namingContexts

# Authenticated LDAP queries (domain user context) for the AD checklist:
# password policy, SPN accounts (kerberoastable), preauth-disabled accounts,
# unconstrained delegation — run via the directory query tooling you operate,
# e.g. ldapsearch with a bind, or PowerShell Get-AD* cmdlets from a joined host:
#   Get-ADDefaultDomainPasswordPolicy
#   Get-ADUser -Filter {ServicePrincipalName -ne "$null"} -Properties ServicePrincipalName
#   Get-ADUser -Filter {DoesNotRequirePreAuth -eq $true} -Properties DoesNotRequirePreAuth
#   Get-ADComputer -Filter {TrustedForDelegation -eq $true} -Properties TrustedForDelegation

# Request one service ticket to classify its encryption type (proof of roastability)
# From a domain-joined Windows host: Rubeus kerberoast /user:svc-account /simple
# From Linux with valid domain credentials:
GetUserSPNs.py example.local/testuser -dc-ip 10.10.20.10 -request-user svc-account

# NetExec (successor to CrackMapExec): signing, shares, and policy across hosts
netexec smb 10.10.20.0/24 --shares
netexec ldap 10.10.20.10 -u testuser -p 'PASSWORD' --kerberoasting kerberoast.txt --asreproast asrep.txt

# Responder in analyze mode ONLY for the triage poisoning-viability check
# (does not poison or capture): 
Responder -I eth0 --analyze

# SNMP check with the two well-known community strings, system description only
snmpwalk -v2c -c public 10.10.20.30 1.3.6.1.2.1.1.1.0
onesixtyone -c community-list.txt 10.10.20.30
```

BloodHound collection (SharpHound on Windows, `bloodhound-python` from Linux) is powerful but is a depth tool: a full collection inside a triage window usually costs more time than it returns unless the directory is small or the collection is already scoped to a few queries. Prefer the targeted queries above during triage and hand the full graph collection to the specialist directory work.

**Cloud**

```bash
# AWS: identity, root/MFA and posture quick reads (read-only profile)
aws sts get-caller-identity --profile triage-ro
aws iam get-account-summary --profile triage-ro
aws s3api get-bucket-policy --bucket client-bucket --profile triage-ro
aws ec2 describe-security-groups --filters Name=ip-permission.cidr,Values=0.0.0.0/0 --profile triage-ro
aws cloudtrail describe-trails --profile triage-ro

# Unauthenticated storage permission check (outside-in, one request)
aws s3 ls s3://client-bucket --no-sign-request
curl -sI https://client-bucket.s3.amazonaws.com/
curl -s "https://storage.googleapis.com/storage/v1/b/client-bucket/o"
curl -sI "https://clientaccount.blob.core.windows.net/public-container"

# Azure and GCP equivalents (read-only context)
az account show
az storage account list --query "[].{name:name,allowBlobPublicAccess:allowBlobPublicAccess}"
gcloud projects list
gcloud storage buckets list --format="table(name,location)"

# Instance metadata reachability from a provided instance (record role name only)
curl -s http://169.254.169.254/latest/meta-data/iam/security-credentials/
# IMDSv2 test: a token request should be REQUIRED; a plain GET answering is the exposure
curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 60"
```

Multi-cloud posture scanners such as Prowler, ScoutSuite, and CloudSploit automate the inside-out half; run them with read-only credentials, scoped checks, and machine-readable output, for example `prowler aws --severity critical high -M json -o prowler-out` or `scout --provider aws`. Their findings enter the log as Indicated until a human verifies the specific resource.

**Secret scanning of public code**

```bash
# Scan the client's public repositories for committed credentials
gitleaks detect --source ./client-repo --report-format json --report-path gitleaks.json
trufflehog git https://github.com/client-org/client-repo --only-verified=false
```

TruffleHog's verified mode attempts live validation of found credentials; use it only where the rules of engagement authorize touching third-party services with found material, and prefer unverified mode plus manual format review during triage.

**Wireless**

```bash
# Passive survey with a monitor-mode adapter (Kismet or airodump-ng)
airodump-ng --output-format csv -w wireless-survey wlan0mon
kismet -c wlan0

# PMKID capture attempt against one authorized BSSID (no client needed)
hcxdumptool -i wlan0mon -o pmkid.pcapng --filterlist_ap=target-bssid.txt --filtermode=2

# Offline crack of a captured handshake/PMKID against the agreed wordlist only
hcxpcapngtool -o hash.22000 pmkid.pcapng
hashcat -m 22000 hash.22000 agreed-wordlist.txt
aircrack-ng -w agreed-wordlist.txt -b AA:BB:CC:DD:EE:FF capture.cap
```

Tooling rules for the whole section: pin versions where output format matters to evidence; save raw output files, not terminal screenshots, wherever the tool offers an output flag; and never let a tool's default aggressiveness override the RoE — defaults for scanners and fuzzers are tuned for labs, not for a client's production Friday afternoon.

## Evidence & reporting

**During the window.** The findings log is the single source of truth and is updated in real time: ID, surface, asset, check, result, confidence, severity (once confirmed), evidence file reference, state (pursue / park / report-now), and timestamps. Report-now items are escalated as they confirm — a short message to the recorded contact containing the asset, the condition, the MVP evidence, and the immediate recommended action (for example: restrict the bucket policy, disable the default account, remove the dangling DNS record). Escalation is a communication, not a deliverable format; the full finding still appears in the report.

**The triage report** is short by design and contains, in this order:

1. **Header block**: engagement name, authorizer, dates and actual start/stop times, tester, scope reference, and the time-box as agreed and as executed.
2. **Coverage statement** (before findings — deliberately): a table of surfaces × depth reached (checked / sampled / not checked), the sampling fractions where sampling was used, checks skipped with reasons (permission, fragility, tooling, time), and the explicit sentence that unchecked areas carry no assurance. Example phrasing: "External web properties (14 of 14) received the checklist pass. Internal network coverage sampled 3 of 9 segments (server, management, workstation pilot). Active Directory checks were performed with a standard domain user account. Wireless was surveyed from the 4th-floor office only. No authenticated web testing, no exploitation beyond the proofs recorded, and no social engineering were performed in this window."
3. **Confirmed findings**: each with the full anatomy — title, severity and confidence, affected assets, the MVP evidence (command/request and result), impact reasoning separated from observed fact, and a remediation the client can start immediately.
4. **Parked leads**: each with the signal observed, why it was parked, the estimated time a full investigation requires, and the owning specialist method. This table is the sales-proof of the methodology: it shows the window was spent by decision, not by drift.
5. **Handoff plan**: the recommended depth order for follow-on work, derived from where triage found signal, with the evidence bundles referenced by finding-log ID.
6. **Appendix**: the raw evidence index (file names, hashes where the engagement requires them), tool versions, and the asset inventory as reconciled during Phase 1.

**Honesty rules for rapid reporting.** Never convert "not checked" into implied "not present": absence language ("no issues found") is only ever attached to a named check on a named asset at a named depth. Never report scanner counts as finding counts. Never drop the confidence column to make the report look stronger. If the window overran or a phase was skipped, the report says so in the coverage statement — a triage report that conceals its own limits teaches the client to distrust the next one, and worse, to trust this one too much.

**Handling sensitive evidence.** Credentials proved during triage (a working default, a cracked service-account password) are reported by reference — account name, where it works, that proof was achieved — with the secret itself transmitted only through the channel the engagement specifies, never pasted into a general-distribution report. Personal data sampled as proof is minimized, redacted in the report body, and retained only per the engagement data rules.

## Defence notes

Rapid triage is a gift to defenders who read it as an attacker shopping list: every quick win here is cheap to remove, and most removals are configuration, not procurement. The defensive reading, surface by surface:

- **External web**: maintain a real asset inventory including DNS and certificate-transparency monitoring so shadow and forgotten properties are found by the owner before anyone else; alert on dangling CNAMEs; restrict admin and management interfaces by network policy or SSO with MFA, never by obscurity; automate secret and exposure checks (`.git`, `.env`, backups) in deployment pipelines; keep perimeter software inside vendor support and subscribe to known-exploited-vulnerability feeds for anything internet-facing.
- **Internal network**: require authentication on every service, including "internal-only" databases, queues, and dashboards — internal is not a control; disable SMBv1, LLMNR, and NBT-NS via policy; enforce SMB signing and LDAP signing with channel binding; treat SNMPv2c community strings as passwords and migrate to SNMPv3; patch and credential-manage printers and appliances on the same cycle as servers.
- **Active Directory**: enforce a strong domain password policy with lockout; remove SPNs from accounts that do not need them, use group Managed Service Accounts, and give unavoidable service accounts long random passwords with AES Kerberos encryption; eliminate preauthentication-disabled accounts; remove unconstrained delegation everywhere except domain controllers; deploy Windows LAPS across all workstations and servers; tier administration so domain-admin credentials never appear on workstations.
- **Cloud**: block public storage access at the account level (for example S3 Block Public Access, Azure storage `allowBlobPublicAccess` disabled, GCP uniform bucket-level access with public-prevention policies) so a single bucket policy cannot create exposure; require IMDSv2; enforce MFA for all human access and prohibit root access keys; alert on security groups opened to the world on sensitive ports; enable organization-wide audit logging with protected retention; scan public repositories continuously for secrets and rotate on detection.
- **Wireless**: prefer WPA3 or WPA2-Enterprise with enforced server-certificate validation on clients; isolate guest and IoT networks by design and verify the isolation, not just the intention; run wireless intrusion detection and reconcile audible APs against inventory on a schedule; never deploy WEP or open corporate SSIDs.
- **Process**: run this triage against yourself on a cadence. The checks take hours; an organization that runs them quarterly with its own staff removes the easy findings before any external tester — or attacker — is paid to find them, and converts external assessments into the deep work triage deliberately is not.

## Common mistakes

- **Rabbit-holing the first interesting lead.** One fascinating application consumes the day; four surfaces go unchecked. The sub-box rule in Phase 3 exists precisely because willpower does not survive contact with an interesting bug.
- **Reporting scanner output as findings.** Unvalidated alerts destroy credibility in both directions: false positives make the client ignore the report, and real issues buried in noise get ignored with it. Verify or label Indicated — there is no third option.
- **No coverage statement.** A triage report without explicit checked / not-checked language will be read as a full assessment by someone, eventually, usually after an incident in an unchecked area.
- **Skipping the gate because the request was urgent.** Urgency is the most common social-engineering pretext against testers themselves. Record permission and the time-box first; it takes minutes.
- **Letting credential checks become password attacks.** Testing documented defaults within the lockout budget is triage; spraying lists is a different engagement with different authorization. Conflating them risks lockouts and exceeds scope.
- **Capturing evidence "later".** Later never comes inside a short window, and re-testing to rebuild evidence doubles the cost of every finding. Capture MVP at confirmation.
- **Depth-first ordering by personal interest.** Testers sweep what they enjoy (usually web) and starve what they avoid (usually AD or cloud). The checklist order is attacker-value order; follow it especially where it is not your favourite surface.
- **Sampling without saying so.** Checking three hosts and writing as if the estate was covered. Sampling is legitimate triage; silent sampling is misrepresentation.
- **Consuming the reporting reserve.** Testing until the stop time and delivering chat messages. The reserve is part of the box; a finding that never reaches the report did not happen.
- **Treating parked leads as failures and hiding them.** The parked table is evidence of judgement. Hiding it makes the next engagement re-discover the same leads from zero.
- **Confusing "not cracked / not exploited in the window" with "secure".** A handshake that survived a 20-minute wordlist attempt, a version that resisted a safe check — these are bounded statements about the window, and the report must phrase them that way.
- **Following discoveries out of scope.** The dangling subdomain of a subsidiary, the trust into a partner domain, the similarly named bucket: discovery is not authorization. Clarify in writing or park it.
- **Scoring header trivia as High.** Inflated severities on minor configuration items train clients to discount the genuinely critical item on page one.

## Self-check

Before closing any triage window, confirm each item honestly:

- [ ] The authorization record exists and includes target, scope, permission, and the recorded time-box with a hard stop.
- [ ] The phase allocations were written before testing and the actual stop time is recorded.
- [ ] Every in-scope surface was either checklist-completed, deliberately sampled with the fraction recorded, or listed as not checked with a reason.
- [ ] Every reported finding is Confirmed or Strong, reproduced, and carries all five MVP evidence elements (what, how, result, when, authority).
- [ ] No scanner-only result appears in the findings count; unverified items are labelled Indicated or held in leads.
- [ ] Severity reflects proved impact only; confidence is stated separately for every finding.
- [ ] Every candidate in the log is in exactly one state — pursue (with a sub-box), park (with a reason and estimate), or report-now (with the escalation timestamp).
- [ ] All report-now items were escalated during the window, not held for the report.
- [ ] Credential checks stayed within documented defaults / supplied credentials and the recorded lockout budget; the first success per system ended testing of that system.
- [ ] No out-of-scope asset was tested on the strength of discovery alone; scope clarifications are in writing.
- [ ] The coverage statement is written, appears before the findings, and names unchecked areas with no implied assurance.
- [ ] Parked leads each name the owning specialist method and an estimated investigation time, and the handoff bundles are assembled by log ID.
- [ ] Secrets and personal data in evidence are minimized, redacted in the report body, and routed per the engagement data rules.
- [ ] The report nowhere presents triage coverage as full-assessment coverage.

## Sources & references

- NIST SP 800-115, *Technical Guide to Information Security Testing and Assessment* — planning, discovery, attack, and reporting phases that this skill compresses into a time-box. https://csrc.nist.gov/pubs/sp/800/115/final
- Penetration Testing Execution Standard (PTES) — engagement structure, intelligence gathering, threat modelling, and reporting sections. http://www.pentest-standard.org/index.php/Main_Page
- MITRE ATT&CK — Reconnaissance (TA0043), including Active Scanning (T1595), Gather Victim Host Information (T1592), Gather Victim Network Information (T1590), and Search Open Websites/Domains (T1593). https://attack.mitre.org/tactics/TA0043/
- MITRE ATT&CK — Resource Development (TA0042). https://attack.mitre.org/tactics/TA0042/
- OWASP Web Security Testing Guide (WSTG) — information gathering and configuration testing categories used in the web checklist, and the guide's scoping material. https://owasp.org/www-project-web-security-testing-guide/
- CISA Known Exploited Vulnerabilities Catalog — the reference for "known-exploited" version determinations in the quick-win matrix. https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- Microsoft Learn — Windows LAPS documentation; SMB signing and LDAP signing / channel binding guidance. https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/windows-laps/windows-laps-overview
- AWS Documentation — S3 Block Public Access; EC2 Instance Metadata Service (IMDSv2) configuration; IAM best practices. https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html and https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html
- Impacket project (GetUserSPNs.py and related tooling referenced in Tooling). https://github.com/fortra/impacket
- NetExec documentation (SMB/LDAP enumeration and Kerberos checks referenced in Tooling). https://www.netexec.wiki/
- ProjectDiscovery Nuclei and Subfinder documentation (template-based exposure checks and subdomain enumeration referenced in Tooling). https://docs.projectdiscovery.io/
- testssl.sh documentation (TLS assessment referenced in Tooling). https://testssl.sh/
- RFC 9116, *A File Format to Aid in Security Vulnerability Disclosure* — the security.txt mechanism checked in the perimeter deep dive. https://www.rfc-editor.org/rfc/rfc9116
- Responder documentation — the `--analyze` mode used for the non-poisoning LLMNR/NBT-NS/mDNS viability check. https://github.com/lgandx/Responder

*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
