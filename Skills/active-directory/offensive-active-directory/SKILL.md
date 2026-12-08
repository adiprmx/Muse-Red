---
name: offensive-active-directory
description: Assess Active Directory and hybrid Entra ID security with graph-first enumeration, Kerberos, ACL, delegation, and relay testing for authorized engagements.
---
# Active Directory Methodology

Map the directory as a graph, prove one privilege-escalation path at a time with the lowest-impact technique that settles it, and stop at proof - domain dominance is demonstrated, not exercised destructively.

## Overview

Active Directory (AD) is an identity system, and most compromises of it are not software exploits. They are the accumulated result of legitimate features configured permissively over years: service accounts with weak passwords, access control entries nobody remembers granting, delegation set up for a project that ended, and synchronization links between on-premises AD and Microsoft Entra ID that quietly bridge two trust worlds.

The attacker's advantage is transitivity. No single misconfiguration needs to hand over the domain; a chain of ordinary rights - read a property, reset a password, write a service principal name, control a group that controls a computer - composes into a path from an unprivileged account to domain administration. Defenders see individual settings. The graph sees the chain.

This skill is graph-first and proof-oriented:

- Enumerate before exploiting. The map decides which technique is worth attempting; guessing wastes the quiet window an assessment has.
- Prefer offline work. Requesting a Kerberos ticket for offline password testing makes one normal-looking request; interactive logon attempts across the estate do not.
- Prove each hop. A path in a graph is a hypothesis until each edge is exercised with a controlled account or object.
- Use test objects where a technique writes. ACL, delegation, and shadow-credential proofs are done on objects created for the test, or reversed immediately on the spot.
- Keep hybrid in view. A path that ends at an on-premises boundary may continue in Entra ID, and the reverse is equally true.

Scope of the families covered:

| Family | One-line essence |
|---|---|
| Enumeration and graph analysis | Collect users, groups, computers, sessions, and rights into paths |
| Kerberos attacks | AS-REP roasting, Kerberoasting, ticket misuse within scope |
| Password attacks | Low-and-slow spraying and offline cracking of captured material |
| ACL abuse | Excessive rights on users, groups, computers, OUs, and the domain object |
| Delegation abuse | Unconstrained, constrained, and resource-based delegation |
| AD CS abuse | Certificate templates that convert a request into privileged identity |
| Relay and coercion | Forced authentication relayed where signing does not block it |
| Lateral movement and persistence proofs | Pass-the-hash, pass-the-ticket, DCSync and ticket proofs, tightly gated |
| Hybrid Entra ID | Sync, federation, pass-through, and cloud-only paths across the bridge |

Impact framing: the deliverable is a proven path with evidence at each hop, plus the single change that breaks the path at its cheapest point. Raw credential counts and domain-admin screenshots without the path are not the product.

## When to use

Use this skill when any of the following are in scope:

- An authorized internal assessment, red-team engagement, or assumed-breach exercise includes a Windows domain.
- A foothold or a low-privilege domain account exists and the question is what it can reach.
- The estate includes Entra ID synchronized, federated, or otherwise linked to on-premises AD.
- AD Certificate Services, delegation, LAPS, or group Managed Service Accounts are deployed and need review.
- A merger, migration, or years of delegated administration make the effective rights in the directory unknown.
- A previous assessment found isolated AD findings and the client needs them composed into realistic paths.

Do not use this skill when:

- No domain identity is in scope - a standalone workgroup or a purely cloud tenant with no AD link needs a different methodology.
- The only available account belongs to a real user who has not consented to its use as a test identity.
- The environment is a fragile legacy estate where the client has excluded authentication stress of any kind; in that case limit work to read-only enumeration and say so.
- Production domain controllers are excluded from all interaction by the rules of engagement. Record that limit and work through member servers and directory reads instead.

## Authorization & scope

Before any active step, record all of the following:

- Target: forest and domain names, domain controllers, Entra tenant ID and domains, and any trusts in or out of scope.
- Scope: which techniques are permitted - in particular whether password spraying, authentication coercion, relay, credential dumping, and synchronization attacks are allowed, forbidden, or allowed only against named hosts.
- Permission: the written authorization, its owner, its expiry, the testing window, and the named contact for live deconfliction.
- Test identities: every account supplied or created for the test, its privilege level, and which are designated as victims for controlled proofs.
- Test objects: users, groups, computers, and certificate templates created for write-based proofs, registered before use.
- Forbidden actions: for example no changes to real user passwords, no DCSync against production without a separate gate, no persistence mechanisms left installed, no disruption to domain controllers or sync services.
- Data limits: credential material is collected only to prove a path. Hashes of real users are handled as secrets, redacted in reports, and destroyed at close per the agreed handling rule.
- Stop conditions: account lockouts beyond an agreed threshold, authentication failures affecting real users, sync errors, or any sign of production impact.

Rules that apply throughout:

- Authorized use only. No enumeration beyond directory reads, and no active technique at all, before the gate above is recorded and complete.
- One technique, one target, one proof at a time. A successful hop is documented before the next hop is attempted.
- Lockout awareness is mandatory: know the domain lockout policy before any password guessing, and stay far below it.
- Every write to the directory is either on a test object or reversed immediately, with the reversal recorded.
- If a technique would affect real users - a relay that changes a computer account, a coercion storm, a sync disruption - it needs its own explicit gate in the recorded scope, not a general permission.

## Workflow

1. Phase 1 - Confirm the foothold and context.
   - Record who you are in the domain: account, groups, privileges, logon servers, and the host you operate from.
   - Identify domain controllers, the domain and forest functional levels, and the lockout and password policies.
   - Confirm time synchronization; Kerberos work fails confusingly on a skewed clock.

2. Phase 2 - Enumerate the directory.
   - Collect users, groups, computers, OUs, GPOs, trusts, and service principal names using authenticated directory reads.
   - Collect local group membership, session, and logged-on-user data from member hosts where scope permits.
   - Record service accounts, accounts with no pre-authentication, accounts with reversible or never-expiring passwords, and stale privileged accounts.

3. Phase 3 - Build and read the graph.
   - Import collection into BloodHound and run the built-in path queries before writing custom ones.
   - Mark owned principals as you gain control of them, and re-run paths after each hop.
   - Rank paths by hop count, by whether each edge is already proven, and by business impact of the target.

4. Phase 4 - Harvest credentials the quiet way.
   - Request Kerberoast and AS-REP material for offline work; crack offline, never against the domain controller.
   - Run any permitted password spray at the agreed rate, below lockout, with the agreed password list only.
   - Validate each recovered credential once, record its privilege, and feed it back into the graph as owned.

5. Phase 5 - Prove ACL and configuration paths.
   - For the shortest graph path, exercise each ACL or configuration edge on a test object first where the edge type is new to you.
   - Escalate one hop: group membership, password reset right, write right, or shadow credential on the next principal.
   - Stop each branch at the proof the scope requires; do not continue to domain admin on every branch.

6. Phase 6 - Delegation and certificate paths.
   - Test delegation edges the graph shows: unconstrained hosts, constrained targets, and resource-based settings on test computers.
   - Review certificate templates with Certipy-style enumeration and prove one enrolment path on a test template or test identity where permitted.
   - Record which identity each proof yields and mark it owned.

7. Phase 7 - Relay and coercion, only if gated in.
   - Confirm signing and channel-binding posture first by observation; relay against a fully signed target is a wasted, noisy attempt.
   - Run one coercion and one relay against the named test targets only, capture the resulting authenticated context, and stop.
   - Document the exact configuration gap that allowed it.

8. Phase 8 - Lateral movement and target proof.
   - Move to the agreed target host using the proven credential in the least noisy form available.
   - Prove the objective the scope defines: a read of a named test file, a controlled DCSync of a test account, or a ticket proof - not unrestricted control.
   - Avoid credential dumping on production hosts unless that exact action and host are gated in the scope.

9. Phase 9 - Hybrid continuation.
   - From the on-premises position, map the Entra bridge: sync server, sync account, federation or pass-through agents, and cloud roles held by synced identities.
   - Test only the hybrid edges the scope names, with the same one-hop proof discipline in the cloud tenant.
   - Record where the path crosses the bridge; that crossing is usually the report's headline.

10. Phase 10 - Report, clean up, retest.
    - Write each path in Evidence -> Finding -> Path format, hop by hop.
    - Remove test objects, planted credentials, added ACLs, and any tooling; verify removal.
    - After fixes, retest the same path: the cheapest defensive change should break it, and the graph should confirm no equal alternate path remains.

## Techniques

### Enumeration and graph analysis

Enumeration quality decides everything downstream. Collect broadly by directory read, then enrich with host data.

| Data source | What it yields | Notes |
|---|---|---|
| LDAP directory queries | Users, groups, computers, SPNs, ACLs, GPO links, trusts | Available to any authenticated user by default |
| BloodHound collectors (SharpHound, AzureHound) | The above plus local admins, sessions, and cloud edges | Collector runs are visible; agree timing and host |
| NetExec enumeration | Shares, sessions, logged-on users, policy, per-host access | One authenticated sweep, logged per host |
| DNS and DHCP records | Host inventory, forgotten servers, naming patterns | Passive and quiet; cross-check against the graph |
| Certificate authority queries | Templates, issuers, enrolment rights | Feeds the AD CS family directly |
| Entra ID reads (Graph) | Cloud users, roles, groups, app registrations, sync status | Separate permission from on-premises reads |

Graph reading discipline:

- Start from owned principals and from high-value targets, and meet in the middle; a path found from either end alone is half-checked.
- Distinguish edge types: a membership edge is certain, a session edge is time-dependent, an ACL edge may need a second right to be usable.
- Watch for the quiet high-value nodes: backup operators, server operators, account operators, DNS admins, sync accounts, and groups with write rights over Group Policy.
- Re-collect after gaining a new principal. Rights are evaluated per principal, so each new identity redraws the graph.

### Kerberos attacks

| Variant | Precondition | Signal | Proof standard |
|---|---|---|---|
| AS-REP roasting | Account has pre-authentication disabled | AS-REP contains material crackable offline | One ticket requested for a test or in-scope account; cracking done offline |
| Kerberoasting | Any authenticated user; target account has an SPN | Service ticket encrypted under the service account's key | Tickets requested for in-scope SPNs only; weak service password shown by offline result |
| Silver ticket concept | Service account key known | Forged service ticket accepted by that service | Only where ticket forgery is explicitly gated; prefer describing over forging on production |
| Golden ticket concept | krbtgt key known | Forged ticket-granting ticket accepted domain-wide | Same gate as above; a DCSync proof on a test account usually settles the underlying right |
| Pass-the-ticket | A ticket for a controlled account is held | Target accepts the presented ticket | Use tickets of test or already-owned principals only |
| Ticket renewal abuse | Long ticket lifetimes configured | Stolen-context window extends far beyond policy intent | Record lifetimes from policy; no theft from real users needed |

Kerberoasting method notes:

- Request service tickets for SPN-bearing accounts, prioritizing accounts that are privileged, old, or in privileged groups.
- Crack offline and report the password policy failure, not just the password: age, length, and whether the account is a person or a service.
- Encryption type matters: tickets protected by older encryption are faster to test offline; record the type per account as a hardening signal.
- A failed crack is still data: it bounds the claim. Report requested, cracked, and uncracked counts separately.

AS-REP notes: the vulnerable set is enumerable by directory read, so the finding stands on configuration even before any cracking. Prove crackability on one account, not the whole set.

### Password spraying and offline work

| Rule | Practice |
|---|---|
| Lockout first | Read the policy, count attempts per account, stay well under the threshold |
| Password choice | A small list of season, company, and policy-shaped candidates agreed in scope |
| Pacing | Spread attempts across the window; one password against many users, then pause |
| Channel | Use the channel the scope names (Kerberos, SMB, webmail) and no other |
| Stop rule | Any lockout of a real user stops spraying immediately and is reported the same day |
| Offline preference | Cracked material from roasting is always preferred to live guessing |

Never spray with a password that would lock out shared service accounts, and never spray the sync, krbtgt, or break-glass accounts under any scope.

### ACL abuse

Directory ACLs are the most common escalation substrate. Each right below is proven on a test object first, then applied once on the path target.

| Right on target | What it allows | Typical target |
|---|---|---|
| GenericAll | Full control: reset password, change membership, write any property | User, group, computer |
| GenericWrite | Write most properties, including SPN or script path in some cases | User, computer |
| WriteDacl | Rewrite the ACL, granting yourself GenericAll | Any object |
| WriteOwner | Take ownership, then rewrite the ACL | Any object |
| ForceChangePassword (Reset Password extended right) | Set a new password without knowing the old | User |
| AddMember (write member property) | Add a controlled account to the group | Group |
| Write SPN | Point a service name at a controlled account, then Kerberoast it | User, computer |
| Write ms-DS-Key-Credential-Link | Add a shadow credential and authenticate as the object | User, computer |
| Read LAPS password property | Read the local admin password managed by LAPS | Computer |
| Read gMSA password attributes | Retrieve the managed service account password material | gMSA object |
| GPO write or link rights | Push settings or code to every computer in the linked OU's scope | GPO, OU, site |
| DCSync rights (replication extended rights) | Replicate password data from a domain controller | Domain object |

Edge cases and signals:

- Rights are often inherited: an ACE on an OU quietly covers every object under it. Always check the effective, inherited view, not just explicit ACEs.
- AdminSDHolder propagation overwrites ACLs on protected accounts hourly; a right that vanishes is a clue, not a contradiction.
- Some rights need a second step to be useful: WriteOwner alone changes nothing until the ACL is rewritten. Report the chain honestly as two hops.
- Deny ACEs and explicit ownership change the picture; test the effective right with the controlled account rather than assuming from the ACE list.

### Delegation abuse

Delegation lets a service act for a user. Each flavour grants a different amount of that trust.

| Flavour | Configuration marker | Abuse essence | Constraint that should exist |
|---|---|---|---|
| Unconstrained | Computer or user trusted for delegation to any service | A privileged user connecting to the host leaves reusable ticket material on it | Should exist almost nowhere; remove or replace |
| Constrained (S4U) | List of services a principal may delegate to | The principal can obtain service tickets for users to the listed services | Narrow service list; mark sensitive accounts as not delegable |
| Protocol transition | Constrained with transition allowed | Tickets can be minted for a user who never connected | Restrict to the few services that truly need it |
| Resource-based (RBCD) | Attribute on the target computer listing who may delegate to it | Whoever writes that attribute on a computer they influence gains delegation into it | Write access to computer objects tightly held |
| Web enrolment / service chaining | Delegation combined with other write rights | Delegation becomes the second hop after an ACL hop | Fix the first hop; delegation alone may be by design |

Proof discipline: demonstrate delegation with a test user connecting to a test-configured host, or with accounts already owned. Do not lure or coerce a real privileged user to connect to a host you control unless that exact social step is written into the scope - it almost never is.

Signals to enumerate: hosts with unconstrained delegation that are not domain controllers, accounts marked sensitive but still delegable, RBCD attributes set by non-administrators, and delegation paths that end at services running as privileged accounts.

### AD Certificate Services

| Pattern | Essence | Signal in enumeration |
|---|---|---|
| Enrollee-supplied subject (ESC1-style) | Template lets the requester name another identity in the certificate | Template flags plus enrolment rights for low-privilege users |
| Misconfigured enrolment rights | Broad groups can enrol in a privileged template | Authenticated Users or Domain Users on a powerful template |
| NTLM relay to enrolment web endpoint (ESC8-style) | Relayed authentication requests a certificate | Web enrolment without signing or channel binding |
| Weak template ACL (ESC4-style) | A controlled principal can rewrite the template itself | Write rights for non-CA-administrators |
| Certificate mapping gaps | Certificates accepted for authentication without strong mapping | Legacy mapping settings on domain controllers |

Method: enumerate templates and rights first, prove one enrolment with a test identity, and present the resulting authentication as the finding. Certificate abuse converts directly into identity, so treat issued test certificates as credentials: record, use once for proof, and revoke or let them expire per the clean-up plan.

### Relay and coercion

| Element | Variants | Gate |
|---|---|---|
| Name-resolution poisoning | LLMNR, NBT-NS, mDNS responses on a segment | Only on segments and windows named in scope; poisoning affects real users by design |
| Coercion | Printer, WebDAV, RPC, and file-service authentication triggers | One trigger, one named target |
| Relay targets | SMB, LDAP, HTTP enrolment, database services | Only where signing or channel binding is observed absent |
| Result handling | Session used to prove one action (read a test share, enrol a test certificate) | No configuration change on a real target without its own gate |

The finding in a relay proof is the missing protection - signing required, channel binding enforced, poisoning surface reduced - demonstrated once. Repeating the relay across the estate adds noise, not evidence.

### Lateral movement and privileged proofs

| Technique | When it is the right proof | Caution |
|---|---|---|
| Remote service / WMI / WinRM with an owned credential | Shows a credential's real reach | Use the least noisy channel the scope allows |
| Pass-the-hash | Proves a recovered hash is directly usable | Hash came from an in-scope, gated source only |
| Pass-the-ticket / overpass-the-hash | Bridges Kerberos-only services | Ticket belongs to an owned or test principal |
| DCSync proof | Proves replication rights or domain-level compromise | Against a test account's data, or read-only confirmation, per the gate |
| Credential dumping on a host | Proves local admin converts to further credentials | Named host, named method, gated separately; never a default step |
| Group Policy push proof | Proves GPO rights reach many machines | Test GPO, test OU, test computer only |

Movement discipline: one host at a time, named in the notes before touching it, with the credential used and the proof obtained recorded per host. Sweeping logon attempts across the estate to "see where it works" is both noisy and usually outside scope.

### Hybrid Entra ID paths

The bridge between AD and Entra ID creates principals and rights that neither side's administrators fully see.

| Bridge element | Risk essence | What to check |
|---|---|---|
| Entra Connect sync server | Whoever controls it controls the sync account and can influence both worlds | Local admins on the server, service configuration, network exposure |
| Sync account (MSOL-style) | Holds replication rights on-premises and broad cloud write rights | Where its credentials are reachable; whether it is treated as tier-zero |
| Password hash sync | Hash material flows to the cloud; cloud compromise pressure flows back through synced accounts | Which accounts sync, especially privileged ones that should be cloud-only or unsynced |
| Pass-through authentication agents | Agents validate on-premises passwords for cloud sign-in | Agent hosts' administrators and patch state |
| Federation (AD FS or similar) | Token-signing material can mint cloud tokens for any synced user | Signing certificate protection; federation server admins |
| Seamless SSO computer account | Its key can be abused to forge sign-in material for synced users in some configurations | Key age and rotation; account treated as sensitive |
| Cloud Kerberos trust / hybrid join | Device and trust objects bridge machine identity both ways | Trust object admins, device registration rights |
| Synced privileged users | An on-premises compromise inherits the cloud roles of synced admins | Privileged cloud roles should be cloud-only accounts; check for synced role-holders |
| Application registrations and consent | Over-privileged apps and broad consent create cloud-side paths back down | App permissions, owners, and consent grants |

Proof discipline in the cloud mirrors on-premises: one edge, one test identity, one recorded result. Cloud audit logs are the client's detection surface, so agree which tenant actions are expected before running them, and never alter sync configuration as a "proof" - reading and demonstrating with test objects is sufficient.

### Trusts and forest boundaries

Trusts decide whether a path stops at a domain edge or continues into another security boundary.

| Trust property | What to establish | Risk signal |
|---|---|---|
| Direction | Inbound, outbound, or bidirectional, and which side can authenticate where | A bidirectional trust treated as a hard boundary when it is not one |
| Transitivity | Whether child-domain trusts chain to the forest root | Assuming a child domain is isolated from its parent |
| SID filtering | Whether foreign SIDs are filtered on cross-trust authentication | Disabled filtering plus a controlled account with SID history potential |
| Selective authentication | Whether only named computers accept cross-trust logons | Trust-wide authentication left on by default |
| External vs forest trust | Different filtering and transitivity defaults | An external trust documented as if it were a forest trust |
| Trust account hygiene | Age and handling of the trust password | Never-rotated trust material on a sensitive boundary |

Key facts to apply carefully:

- Within one forest, the boundary is the forest, not the domain: a path to enterprise-level privilege in a child domain is a forest finding, and the report must say so plainly.
- SID history is the classic cross-boundary mechanism: an account migrated with the SID of a privileged group from a trusted domain can carry that privilege across if filtering allows it. Prove the configuration from trust properties and a test account, not by migrating a real user.
- Record trusts in the graph as edges with direction. An undirected note about "a trust exists" cannot support a path claim in either direction.

### Group Policy and OU design

Group Policy converts a single write right into code or settings on every machine in a scope, which makes it a multiplier on any ACL finding.

| Surface | Check | Escalation essence |
|---|---|---|
| GPO edit rights | Who can edit each GPO beyond the policy administrators | Editing a widely linked GPO reaches all its targets |
| GPO link rights | Who can link an existing GPO to an OU, site, or domain | Linking a controlled GPO to a privileged OU |
| OU create and link rights delegated to helpdesks | Delegation scope versus intention | A helpdesk right scoped to one OU quietly covering server OUs |
| Script and preference items | Logon scripts, scheduled tasks, and preference passwords in policy | Items that run as privileged accounts or contain stored secrets |
| WMI filters and security filtering | Whether a powerful GPO is actually scoped narrowly | A filter that looks restrictive but matches broadly |
| Blocked inheritance and enforcement | Whether target OUs resist or accept the policy | Assuming a block exists where enforcement overrides it |

Proof discipline: create a test GPO linked to a test OU containing a test computer, and demonstrate the setting or marker arriving there. Never edit or relink a production GPO to prove that its rights are excessive - the ACL evidence plus the test-GPO proof settles the point.

### Privileged groups and tiering signals

Not all memberships are equal. During enumeration, flag these before path analysis:

| Group or role | Why it is flagged |
|---|---|
| Domain and Enterprise Admins | Direct domain or forest control |
| Schema Admins | Forest-wide structural change; should normally be empty |
| Backup and Server Operators | Backup, restore, and service control paths on controllers |
| Account Operators | Account creation and modification outside protected groups |
| DNS Admins | Historically abusable to load configuration on controller services |
| Print Operators | Driver and service paths on controllers; should be rare |
| Group Policy Creator Owners | GPO creation that becomes dangerous combined with link rights |
| Hyper-V, backup, and management-platform admins | Control of the virtualization or backup layer that hosts controllers |
| Sync, federation, and CA administrators | Tier-zero bridge roles, often managed outside the AD team's view |

For each flagged group, record membership count, synced status, stale members, and whether members log on to lower-tier machines - credential exposure across tiers is what turns a membership list into a path.

## Tooling

Use ordinary, realistic tooling; no specialized local setup is assumed.

- BloodHound with SharpHound and AzureHound collectors: graph collection and path analysis for both on-premises and cloud edges.
- NetExec: authenticated enumeration, access checks, and module-based proofs across hosts.
- Impacket suite: Kerberos requests, ticket work, secrets handling, relay, and remote execution proofs from the terminal.
- Certipy: AD CS enumeration and template proof enrolments.
- Rubeus (Windows) and equivalent terminal Kerberos tools: ticket requests, inspection, and pass-the-ticket proofs.
- Responder and ntlmrelayx-class tooling: only for the gated relay and coercion phase, on named segments and targets.
- Terminal and LDAP query tools: direct directory reads to verify anything the graph claims before acting on it.
- Notes register: owned principals, test objects, credentials recovered (stored as secrets, never in plain notes), and a per-hop log.

Tooling rules:

- Verify a graph edge with a direct query before spending an active technique on it; collectors go stale.
- Keep collector and tool output labelled by date, principal, and host; an unlabelled dump is not evidence.
- Crack offline on your own hardware, at your own pace; the domain controller is never the cracking oracle.
- Never leave collectors, relay listeners, or test tooling running after the window closes.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format, per path.

Evidence (raw, attributable):

- The graph export or screenshot showing the path, with owned and target nodes marked and the collection date visible.
- Per hop: the direct query or command output showing the right, membership, or configuration that forms the edge.
- For credential proofs: the request that produced crackable material and the offline result, with hashes and passwords redacted.
- For write proofs: the test object's state before, the action, and the state after - plus the reversal at clean-up.
- For hybrid paths: the object or role on each side of the bridge and the artefact that links them.

Finding (interpretation):

- The path stated as a sentence: starting principal, each hop's mechanism, and the resulting privilege.
- Which single change breaks the path most cheaply, and whether an alternate path survives that change.
- The population affected: how many principals hold the same first-hop right, counted from the graph, not guessed.

Path (how the result was reached and what follows):

- The phase-by-phase sequence actually followed, including dead ends that were excluded and why.
- Impact at the level proven: a path proven to a test target proves the class for the real target on the same path, and is worded exactly that way.
- Retest instructions: re-collect the graph, confirm the edge is gone, and confirm no equal alternate path appeared.

Severity guidance:

- A proven short path from any domain user to domain-level privilege is typically critical.
- Kerberoastable privileged service accounts with crackable passwords are typically high, raised by password age and privilege.
- Relay and coercion proofs are graded on the protection gap and the privilege of the context obtained.
- Hybrid bridge findings are graded on the highest privilege reachable across the bridge, in either direction.
- Enumeration-only weaknesses (excessive read, stale accounts) are supporting findings unless they form a hop in a proven path.

Never include real users' passwords or full hashes in a report. Counts, ages, policy failures, and redacted samples carry the finding.

## Defence notes

For the report's remediation section and for retest criteria:

- Tier administration: separate accounts and hosts by tier, and never let a lower-tier compromise hold credentials usable at a higher tier.
- Fix paths at their cheapest edge: remove the excessive ACL, the delegable setting, or the group membership the path depends on, then re-collect the graph to prove no alternate path remains.
- Service accounts: use group Managed Service Accounts, long random passwords, least SPNs, and modern encryption types; rotate on a schedule.
- Disable pre-authentication nowhere; find and remediate every account that has it off.
- Constrain delegation aggressively: remove unconstrained delegation, narrow constrained lists, protect sensitive accounts from delegation, and audit RBCD attributes.
- Harden AD CS: remove enrollee-supplied subjects from sensitive templates, tighten enrolment rights and template ACLs, and require signing and channel binding on enrolment endpoints.
- Require SMB and LDAP signing and channel binding, disable legacy name resolution, and segment segments where poisoning is possible.
- Treat the sync server, sync account, federation servers, and token-signing material as tier-zero; privileged cloud roles belong to cloud-only accounts.
- Detect the techniques: alert on unusual service-ticket requests, directory replication from non-controllers, ACL changes on privileged objects, and new delegation or shadow-credential writes.
- Retest by graph, not by checklist: a fix is complete when the collected graph no longer contains the path class, not when the single reported edge is patched.

## Common mistakes

- Exploiting before enumerating, and burning the quiet window on a technique the graph would have ruled out.
- Spraying without reading the lockout policy, or continuing after the first real-user lockout.
- Reporting graph paths as proven findings when no hop was actually exercised.
- Cracking everything collected and reporting password lists instead of the policy and configuration failures behind them.
- Doing ACL or delegation proofs on real users and computers when a test object would prove the same edge.
- Forgetting AdminSDHolder, inheritance, and deny ACEs, and misreading why a right did or did not work.
- Treating domain admin as the only goal and missing the sync server, a backup system, or a cloud role that matters more.
- Ignoring the hybrid bridge: delivering an on-premises-only report for an estate whose worst path crosses into Entra ID.
- Leaving test accounts, added group memberships, planted shadow credentials, or issued certificates behind at close.
- Dumping credentials on production hosts by habit when the path was already proven without it.
- Storing recovered hashes and passwords in plain notes or in the report itself.
- Re-collecting nothing after fixes and declaring remediation on the client's word alone.

## Self-check

- [ ] Target, scope, permission, permitted and forbidden techniques, test identities, test objects, data limits, and stop conditions were recorded before any active step.
- [ ] Lockout and password policies were read before any guessing, and spraying stayed far below thresholds.
- [ ] Enumeration preceded exploitation, and the graph drove technique choice.
- [ ] Every graph edge used in a finding was verified by direct query and exercised at proof level.
- [ ] Kerberos material was requested only for in-scope accounts and cracked offline.
- [ ] ACL, delegation, and certificate proofs used test objects first and were reversed where required.
- [ ] Relay and coercion ran only if separately gated, against named targets, once each.
- [ ] Credential dumping and DCSync proofs ran only on gated hosts and accounts.
- [ ] Hybrid bridge elements were mapped, and any cross-bridge path was proven one hop at a time.
- [ ] Findings are written as Evidence -> Finding -> Path, hop by hop, with secrets redacted.
- [ ] Test objects, memberships, ACL changes, certificates, and tooling were removed and verified at close.
- [ ] Retest criteria are graph-based: the path class, not just the reported edge, must be gone.
