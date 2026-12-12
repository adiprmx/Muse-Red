---
name: offensive-active-directory
description: Assess Active Directory and hybrid Entra ID security with graph-first enumeration, Kerberos, ACL, delegation, and relay testing for authorized engagements.
---
# Active Directory Methodology

Map the directory as a graph, prove one privilege-escalation path at a time with the lowest-impact technique that settles it, and stop at proof - domain dominance is demonstrated, not exercised destructively.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts:

- Prerequisites: a recorded authorization gate (see Authorization & scope); one low-privilege domain identity or a foothold host; working DNS resolution to a domain controller; clock skew within Kerberos tolerance (five minutes by default in Microsoft Kerberos policy); and a notes register for owned principals, test objects, and per-hop evidence. No technique in this file assumes local administrator on any host at the start.
- Core concept - directory as database: AD DS stores objects (users, computers, groups, OUs, GPOs, trusts, service accounts) in a hierarchical LDAP directory (Microsoft Learn, Active Directory Domain Services overview). Every object carries a security descriptor; effective rights are the computed result of explicit ACEs, inherited ACEs, deny ACEs, ownership, and group nesting.
- Core concept - authentication vs authorization: Kerberos (RFC 4120, implemented by the KDC on each DC) and NTLM answer "who are you"; ACLs, group membership, and privileges answer "what may you do". Most AD escalation crosses from the second answer back into the first: an authorization flaw (a write right) is converted into an authentication asset (a password, hash, ticket, or certificate).
- Core concept - identifiers: a Security Identifier (SID) names a principal; the final component is the Relative Identifier (RID). Well-known RIDs include 500 (built-in Administrator), 512 (Domain Admins), 519 (Enterprise Admins), and 525 (Protected Users). SPN (Service Principal Name), UPN (User Principal Name), sAMAccountName, and distinguished name are different lookup keys for the same object and are not interchangeable in attacks or detections.
- Core concept - the forest is the security boundary: Microsoft documentation treats the forest, not the domain, as the AD security boundary. A domain is a management and replication boundary. Every path claim in a report must state which boundary it crosses.
- Core concept - tickets, hashes, and keys are equivalent assets at different lifetimes: a password can be changed, an NT hash survives until the password changes, a Kerberos key survives until the account key rotates, and the krbtgt key survives until it is reset twice. Record which asset a proof actually obtained; do not upgrade its lifetime in the report.
- Core concept - default posture has moved: Windows Server 2025 new deployments require LDAP signing by default and default LDAP channel binding to "when supported" (Microsoft Learn, LDAP Signing Overview). Techniques described as working "by default" against Windows Server 2022 and earlier must be re-verified, host by host, on Server 2025 estates, and the report must record the DC operating system and deployment type (new vs upgraded).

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

> **The principle:** Raw credential counts and domain-admin screenshots without the path are not the product.

Impact framing: the deliverable is a proven path with evidence at each hop, plus the single change that breaks the path at its cheapest point.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following:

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


### Worked walkthrough - graph path proved hop by hop (illustrative, test identities only)

This walkthrough shows the expected depth of proof for one ordinary path. All names are test identities created for the engagement; no real user is a hop.

| Step | Action (methodology level) | Evidence captured | Graph effect |
|---|---|---|---|
| 1 | Authenticate as the supplied low-privilege test user; record groups, password policy, lockout policy, DC list, functional levels | Identity output, policy query output, DC inventory | Starting node marked owned |
| 2 | Run a DCOnly collection first (LDAP only, no host contact), import, run built-in shortest-path queries to high-value targets | Collection timestamp, collector version, query result | Candidate paths listed, none yet claimed as findings |
| 3 | Shortest candidate: test user -> GenericWrite on a service account (via a nested helpdesk group) -> Kerberoast that service account -> service account is local admin on a server -> a Tier 0 operator has a session on that server | Direct LDAP query resolving group nesting and the ACE, not only the collector edge | First edge verified independently of the graph |
| 4 | On a test user object, first prove the same GenericWrite class (write an SPN, request a service ticket, remove the SPN) to confirm the mechanism works as understood | Before/after attribute values, ticket request event on the DC | Mechanism proven without touching the real service account |
| 5 | Apply the proven mechanism once to the in-scope service account; request its service ticket; crack offline | Ticket encryption type recorded; offline result; password age and length from directory attributes | Service account marked owned only after the offline result, not at ticket request |
| 6 | Validate the recovered credential once against the named server; confirm local administrator membership from that server's local group enumeration | Single successful logon record, local group listing | Server marked reachable; no sweep of other servers |
| 7 | Stop. The session edge to the Tier 0 operator is time-dependent and was not exercised; it is reported as an unproven next hop, not as domain compromise | Path statement wording: proven to local admin on the named server; the final hop is a hypothesis with its precondition named | Report separates proved path from hypothesis |
| 8 | After the client removes the nested-group GenericWrite ACE, re-collect DCOnly and re-run the same query | New collection timestamp; query returns no path of that class | Retest is graph-based, not a single-ACE screenshot |

Lessons this walkthrough enforces:

- The collector proposed the path; a direct directory query verified each edge; an offline crack, not a ticket request, marked the account owned.
- A time-dependent session edge was never upgraded to a proven hop. Session edges expire; ACL and membership edges persist until changed.
- The cheapest break point was the first hop (one inherited ACE), not the last. Reporting the break point is part of the finding.
- Dead ends belong in the notes: two longer paths through a GPO edge were excluded because the GPO was security-filtered to a group the test user could not influence, which the graph alone did not show.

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

> [!WARNING]
> Never spray with a password that would lock out shared service accounts, and never spray the sync, krbtgt, or break-glass accounts under any scope.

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

### Enumeration methodology in depth - collection design

Collection is a design decision, not a single command. Choose the collection type per question, per window, and per detection agreement with the client.

| Collection method (BloodHound / SharpHound terminology) | Data obtained | Host contact | Main blind spot | When it is the right first move |
|---|---|---|---|---|
| DCOnly | Users, groups, computers, ACLs, GPO links, trusts, delegation, domain policy from LDAP on a DC | DC only | No sessions, no local groups | Almost always first; it answers most path questions quietly |
| ACL (as an add-on focus) | Security descriptors across objects | DC only | Effective rights still need inheritance and deny-ACE reasoning | When the first DCOnly pass shows ACL edges worth ranking |
| Group | Group membership including nesting | DC only | Local groups on member hosts | Scoping who really holds a privileged group |
| LocalAdmin / LocalGroup | Local Administrators, Remote Desktop Users, DCOM and PSRemote users per host | Every reachable host | Hosts that are off, firewalled, or non-Windows | Proving lateral reach of an owned credential |
| Session | Logged-on users per host | Every reachable host | Point-in-time only; service sessions and disconnected RDP sessions mislead | Only when a session edge is the deciding hop, and timing is agreed |
| LoggedOn | Higher-privilege method for logged-on users on a host | Host, higher privilege needed | Requires rights the tester may not yet have | After a local-admin proof, to validate one named host |
| Trusts | Trust objects, direction, transitivity, attributes | DC only | Trust password age and partner-side configuration | Forest-boundary questions |
| GPOLocalGroup | Local group policy preferences that grant local admin | DC plus SYSVOL read | Preferences may be superseded by later policy | When local-admin answers from hosts disagree with policy |
| ComputerOnly / All | Union of the above | Broad | Noise, time, and detection surface | Rarely as a first pass; justify it in the notes if used |
| AzureHound (Entra side) | Cloud users, roles, groups, apps, devices | Microsoft Graph endpoints | On-premises edges are absent by design | Hybrid estates, collected and merged deliberately, not assumed |

Collection rules that prevent false paths:

| Rule | Why it matters |
|---|---|
| Record collector name, version, collection types, start/finish time, and the identity used | Rights are per-principal; a collection run as a different user is a different graph |
| Collect twice for contested findings: once as the starting principal, once after a new principal is owned | Edges appear and disappear with the collecting identity's read rights and confidential-attribute access |
| Treat confidential attributes as a separate read class | LAPS and gMSA password attributes are confidential by schema flag; a normal LDAP read returning nothing does not prove the attribute is empty |
| Cross-check one edge per class by raw LDAP before acting | Collector parsing of ACLs, sessions, and delegation has version-specific quirks; a direct query is the ground truth for the hop you are about to spend |
| Note stale objects explicitly | Computers and users that have not logged on in a long policy window inflate path counts; report active and stale populations separately |
| Keep the raw collection immutable | Re-imports and re-queries must be reproducible; annotate in the graph (owned flags, notes), never by editing the raw collection |
| Watch for ingestion mismatches | Legacy and Community Edition BloodHound use different collectors and data formats; mixing them silently drops edge types |

Graph analysis methodology:

| Analysis move | Question it answers |
|---|---|
| Shortest path from owned to Tier 0 | What is the cheapest proven route right now? |
| Shortest path from all enabled users to Tier 0, aggregated | How many principals share the same first hop? (the population at risk) |
| Inbound control analysis on a target | Is the reported edge the only way in, or one of many? |
| Outbound control analysis from an owned node | What does this new identity actually buy, beyond one host? |
| Node chokepoint analysis | Which single group, OU, or GPO appears in the most paths? That is usually the cheapest estate-wide fix |
| Path filtering by edge certainty | Separate deterministic edges (membership, ACL, delegation configuration) from probabilistic edges (sessions, user-logged-on) and never average them into one confidence claim |
| Differential re-collection after a fix | Did the fix remove the path class, or only the reported instance? |

Custom query discipline: write the query for the decision at hand (for example, all principals with a write-class edge to a Tier 0 object, excluding already-Tier 0 principals), save the query text with the evidence, and state its limits. A query that returns no path proves only that the collected data contains no such path under that query - not that the estate is safe.

### Enumeration without BloodHound - native and protocol surfaces

| Surface | What it yields | Notes and limits |
|---|---|---|
| LDAP / LDAPS (389/636, Global Catalog 3268/3269) | Full directory reads, ACLs, policy, trusts | Default read access for authenticated users is broad by design; LDAPS and signing posture recorded per DC |
| ADWS (TCP 9389) | Directory access used by the AD PowerShell module | An alternate enumeration channel; its presence does not change rights, only the transport |
| SMB enumeration of SYSVOL and NETLOGON | GPO files, logon scripts, Group Policy Preferences, migration leftovers | SYSVOL is readable by domain users by design; secrets found here are findings, not tooling artefacts |
| DNS (AD-integrated) | SRV records locate DCs, KDCs, GCs; zone data maps hosts and forgotten services | Zone transfer is not expected from a DC; if it succeeds, that is a configuration finding |
| MS-RPC / SAMR / LSARPC | Local and domain account and policy enumeration on a host | Increasingly filtered; record what was refused as well as what answered |
| Kerberos AS-REQ principal behaviour | Valid vs invalid principal responses where pre-authentication behaviour differs | Conditional and version-dependent; treat any result as a hint to verify by LDAP, never as an account-existence proof on its own |
| Null / guest sessions | Historically enumerated users and shares | Largely blocked by modern defaults (RestrictAnonymousSAM and related policy); report a success as a legacy-posture finding, do not assume it |
| Entra ID via Microsoft Graph | Cloud-side principals, roles, app registrations, device objects, sync metadata | Separate authorization; cloud read rights do not imply on-premises read rights or the reverse |

### Credential access in depth - methodology level

Credential access is reported by asset class and source host, never as an undifferentiated dump. Each row below is a methodology family to assess where gated, with its precondition and its detection surface.

| Family (ATT&CK) | Precondition | Asset obtained | Detection surface |
|---|---|---|---|
| LSASS memory access (T1003.001) | Local administrator / SYSTEM and a debug-class privilege on the host; the protections below decide feasibility | Logon session material: hashes, keys, tickets for users logged on to that host | Sysmon process-access events to lsass.exe (Event ID 10), Credential Guard and LSA protection state, EDR telemetry |
| SAM and local hive access (T1003.002) | Local admin on the host; hive files or shadow copies readable | Local account hashes, including the local administrator whose reuse the assessment is testing | Shadow-copy creation events, registry hive save activity, EDR file-access alerts |
| NTDS.dit extraction (T1003.004 family) | DC compromise or backup access; offline copy of the database plus SYSTEM hive material | All domain hashes and Kerberos keys in that database | Volume shadow copy use on a DC outside backup windows, ntdsutil use, backup product logs |
| DCSync (T1003.006) | Replication extended rights on the domain object (see ACL catalogue) | Selected accounts' hash and key material via MS-DRSR replication | DC event 4662 with replication GUIDs from a non-DC source, Microsoft Defender for Identity DCSync alerts |
| DPAPI-protected secrets (T1555 family) | The user's logon context, the user's DPAPI master key (recoverable with the user's password or a domain DPAPI backup key held by DCs), or local admin plus SYSTEM context for machine secrets | Browser and application credentials, saved RDP credentials, vault items, certificate private keys protected by DPAPI | DPAPI master-key use is largely unlogged by default; detection leans on the preceding access (LSASS, hive, profile file reads) and on EDR behaviour analytics |
| LSA secrets and cached logons (T1003.004 / T1003.005 family) | Local admin / SYSTEM on the host | Service account passwords stored by the Service Control Manager, cached domain logon verifiers, autologon values if set | Registry access to the SECURITY hive, shadow copies, EDR alerts; cached-verifier count policy is the hardening signal |
| Unsecured credentials in files and SYSVOL (T1552.001 / T1552.002) | Read access to shares, scripts, or Group Policy Preferences | Plaintext or reversibly encoded passwords, including the historically documented Group Policy Preferences cpassword (the AES key was published by Microsoft; MS14-025 blocked creating new ones, but old XML files persist) | File-share access auditing, defender SYSVOL scans, honey files |
| Credentials in the directory itself (T1552 / T1087.002) | Authenticated directory read | Passwords written into description, info, or comment attributes; accounts flagged for reversible encryption | Directory attribute scans; event 5136 on writes to those attributes |
| Kerberos ticket material in memory or files (T1558 / T1550.003) | Logon session access on a host, or a readable ticket cache file | TGTs and service tickets for pass-the-ticket within their lifetimes | Ticket lifetime policy, unusual ticket use from a second host, KDC events 4768/4769/4770 patterns |

Modern protections that change feasibility - verify, do not assume:

| Protection | What it actually does | What it does not do |
|---|---|---|
| Credential Guard (Virtualization-Based Security) | Isolates LSASS secrets in a virtual trust level so the normal OS LSASS process no longer holds them | Does not protect DPAPI user secrets, or hashes obtained by replication (DCSync) |
| LSA protection (RunAsPPL for LSASS) | Blocks unsigned code from opening LSASS with the access credential tools expect | Is not a hypervisor boundary; driver-level access is a different threat class - state the class tested |
| Protected Users group (RID 525) | For members: no NTLM, no DES/RC4 Kerberos, no delegation, no offline cached logon, TGT lifetime capped at four hours by policy (Microsoft Learn, Protected Users) | Does not help accounts that cannot join because a legacy application needs NTLM or delegation - those exceptions are the finding |
| Authentication Policies and Silos | KDC-side restriction of which hosts an account may authenticate from, and with what methods | Only as strong as silo assignment hygiene; an unassigned Tier 0 account is unrestricted |
| Windows LAPS vs legacy LAPS | Windows LAPS stores msLAPS-Password or the encrypted msLAPS-EncryptedPassword (and DSRM variants) on the computer object; legacy LAPS stored ms-Mcs-AdmPwd in clear text. Reading requires the confidential-attribute right; decrypting encrypted values additionally requires membership of the configured authorized decryptor principal | LAPS does not fix over-delegation: every principal with the read/decrypt right holds every in-scope local admin password. Extended-rights reviews per OU are the verification |
| gMSA password retrieval | A gMSA password is derived from the KDS root key and retrievable only by principals listed in msDS-GroupMSAMembership; the msDS-ManagedPassword blob yields current and previous password material to an authorized reader | A gMSA is not passwordless: whoever is on the retrieve list, and whoever controls a host on that list, effectively holds the service identity. Over-broad retrieve lists are a finding |
| dMSA and BadSuccessor context | Windows Server 2025 introduced delegated Managed Service Accounts (dMSA) with a migration link (msDS-ManagedAccountPrecededByLink) and state attribute. Akamai's 2025 BadSuccessor research (patched as CVE-2025-53779, August 2025) showed an unpatched Server 2025 DC would honour a link written by a principal who could merely create a dMSA in an OU, inheriting the predecessor's privileges. Patched DCs require the link to be mutual | After patching, create-child rights on OUs and write rights on the two dMSA attributes remain Tier 0-equivalent sensitivities; audit object creation (5137) and attribute writes (5136) |

### Kerberos in depth - variants, conditions, and modern caveats

| Variant | ATT&CK | Precondition / mechanism | Caveat that decides the claim |
|---|---|---|---|
| Kerberoasting (RC4-focused) | T1558.003 | An SPN account whose service ticket is encrypted with an RC4 (NT-hash-derived) key cracks far faster than AES | If the account supports only AES and has a long managed password, the same request is not a practical finding; report encryption type per account |
| Kerberoasting (AES) | T1558.003 | AES128/AES256 service tickets are crackable offline too, at materially higher cost | Do not report "AES means safe"; report cost class plus password age and whether the account is a gMSA |
| Targeted Kerberoasting | T1558.003 via an ACL hop | A write right lets the tester set an SPN on a target that had none, then roast it | The finding is the write right; the roast is the proof mechanism. Remove the test SPN at cleanup |
| AS-REP roasting | T1558.004 | DONT_REQ_PREAUTH (userAccountControl 0x400000) set; AS-REP material is encrypted under the account's key | Accounts that legitimately need it are rare; each instance needs an owner and a reason, or remediation |
| Timeroasting | MS-SNTP abuse; Secura research, Tom Tervoort, 2023 | Unauthenticated NTP requests to a DC (UDP 123) naming a computer or trust account RID return an MS-SNTP response keyed with that account's password-derived material, crackable offline (hashcat mode 31300 for the legacy MD5 form) | Default machine passwords are long random values and are not crackable; the real targets are pre-Windows-2000 computer accounts, pre-staged accounts with human-set passwords, and trust accounts with human-chosen passwords. A sweep that cracks nothing still proves the unauthenticated oracle exists |
| Trustroasting / computer spraying (related Secura work) | - | The same RID oracle aimed at trust accounts; and spraying a computer account with its own lowercased name as password | Trust password age and provenance is the deciding fact; record it |
| UnPAC-the-hash | T1558 family | With a certificate for an account (PKINIT), data in the returned PAC can be used to recover the account's NT hash, converting certificate access back into hash access | Links the AD CS and Kerberos families; relevant when a certificate path exists but a target service does not accept certificates |
| Overpass-the-hash / pass-the-key | T1550.002 family | An NT hash or AES key is used to request a TGT, bridging NTLM material into Kerberos-only services | AES keys change the detection picture versus RC4 requests; an anomalous encryption-type downgrade in event 4768 is a detection |
| Golden ticket | T1558.001 | krbtgt key known; forged TGT with arbitrary PAC | krbtgt must be reset twice to invalidate forged tickets; a single reset is a classic failed remediation - verify both resets in retest |
| Silver ticket | T1558.002 | A service account's key known; forged service ticket for that service only | No KDC contact is needed to use it, so KDC logs will not show issuance; detection is at the service, and scope is one service, not the domain |
| Diamond / sapphire ticket concepts | T1558.001 family | Diamond modifies a legitimate ticket's PAC and re-protects it with the krbtgt key; sapphire obtains a legitimate ticket for another user via S4U and swaps identity elements, per public tooling research | Documented in research and tooling; in-the-wild prevalence is far lower than golden tickets. Label them as such |
| Skeleton key concept | T1556 family | Code patched into a DC's LSASS accepts an additional master password | Requires DC code execution first; it is a persistence consequence of DC compromise, not an entry technique |
| Bronze Bit / S4U forgery | CVE-2020-17049 | A flaw in KDC validation of the S4U2Self forwardable flag allowed delegation abuse beyond the intended service | Patched; test only as a patch-verification item on legacy estates, citing the CVE and patch state |
| noPac (sAMAccountName spoofing) | CVE-2021-42278 + CVE-2021-42287 | A machine account creator renamed a controlled computer account to a DC's name (without the trailing $), obtained a ticket, then renamed back, confusing PAC validation | Patched by the November 2021 PAC hardening (KB5008380). On a patched DC this must fail; a success is a patch-gap finding with the CVE pair named |
| Certifried | CVE-2022-26923 | A machine account creator supplied a certificate request whose dNSHostName matched a DC, exploiting certificate request validation for machine accounts | Patched May 2022 (same release wave as KB5014754); success indicates missing updates or a CA configuration that still allows the request pattern |
| Kerberos relay (KrbRelay family) | T1557 family | A local privilege context relays Kerberos authentication to local services rather than NTLM to a remote host | Primarily a local privilege-escalation family on a host, not a domain-wide relay; scope claims accordingly |

Kerberos detection engineering per variant:

| Signal | Source | False-positive discipline |
|---|---|---|
| Burst of 4769 service-ticket requests for many distinct SPNs from one workstation, especially requesting RC4 (ticket encryption type 0x17) | DC Security log | Service discovery and some applications request many tickets; baseline per host and account, alert on RC4 downgrade plus breadth |
| 4768 AS-REQ without pre-authentication for an account that normally pre-authenticates | DC Security log | Rare in healthy estates; almost any occurrence deserves review |
| 4768 with encryption types inconsistent with policy (DES/RC4 where AES is mandated) | DC Security log | Legacy devices exist; inventory them rather than suppressing the rule |
| Ticket lifetimes exceeding policy, or one TGT used from two hosts at once | KDC logs correlated with logon events | Roaming users explain some cases; machine accounts doing this explain almost none |
| S4U2Self / S4U2Proxy requests for users who never use the delegating service | DC Security log (4769/4770 family) | The delegating service's own baseline defines normal |
| UDP 123 requests to a DC sweeping many RIDs (Timeroasting) | Network telemetry; there is no native Windows event recording each MS-SNTP RID request | Normal NTP is low-volume per client; RID sweeps are volumetric - detection is a counter, per published Huntress detection research on the extended authenticator form |

### ACL abuse catalogue - expanded

Rights are listed by the mechanism behind the friendly name. BloodHound edge names are shown where they exist because reports are often cross-checked against the graph.

| Right / edge | Underlying mechanism | On a user | On a group | On a computer | On an OU / domain / GPO |
|---|---|---|---|---|---|
| GenericAll | Full control mask on the object | Reset password, set SPN, add shadow credential, change any attribute | Add/remove any member | All user effects plus set the RBCD attribute and read LAPS where the mask covers it | Domain: includes replication rights in effect; GPO: edit policy content |
| GenericWrite | Generic write mask | Set SPN (targeted Kerberoast), write msDS-KeyCredentialLink (shadow credential), write altSecurityIdentities where permitted | Add member (write to the member attribute is the operative right) | Write msDS-AllowedToActOnBehalfOfOtherIdentity (RBCD), set SPN, shadow credential | OU: write properties on the container that cascade by inheritance design |
| WriteDacl | WRITE_DAC on the object | Grant self GenericAll, then proceed as GenericAll | Same | Same | Domain object: grant self replication rights (DCSync) - a two-step chain, reported as two hops |
| WriteOwner | WRITE_OWNER; take ownership, and an owner can then rewrite the DACL | Same chain as WriteDacl with an ownership step first | Same | Same | Same; the ownership change itself is auditable (events 4670 / 5136) and should be in evidence |
| Owns (BloodHound) | Object owner field | An owner can implicitly modify the DACL | Same | Same | Same |
| ForceChangePassword | Extended right "Reset Password" (GUID 00299570-246d-11d0-a768-00aa006e0529) | Set a new password without the old one; does not by itself reveal the old password | n/a | Resetting a real machine account password breaks its secure channel until it resyncs - destructive on a real computer; test objects only | n/a |
| AddMember / WriteMember | Write to the member attribute | n/a | Add a controlled principal; the classic group hop | n/a (local groups are a host surface, not this edge) | n/a |
| AddSelf | Self-membership write variant | n/a | Add only oneself - narrower than AddMember but sufficient for a one-account path | n/a | n/a |
| AddKeyCredentialLink | Write to msDS-KeyCredentialLink | Shadow credential: add a key credential generated by the tester and PKINIT-authenticate as the object, also recovering its hash via UnPAC | n/a | Same for the computer identity - a machine takeover without resetting its password and without breaking its channel | n/a |
| ReadLAPSPassword | Confidential-attribute read on the LAPS attributes (legacy vs Windows LAPS names are in the credential section) | n/a | n/a | Read the local admin password; for encrypted Windows LAPS, being an authorized decryptor is a separate question | Inherited from an OU ACE, one right can cover every computer in the OU - count the population |
| ReadGMSAPassword | Read on msDS-ManagedPassword, gated by msDS-GroupMSAMembership | Applies to the gMSA object itself | n/a | n/a | Report the retrieve-list population, not only the ACE holder |
| DCSync (BloodHound composite) | Both DS-Replication-Get-Changes (1131f6aa-9c07-11d1-f79f-00c04fc2dcd2) and DS-Replication-Get-Changes-All (1131f6ad-9c07-11d1-f79f-00c04fc2dcd2) on the domain root; the Filtered-Set right (1131f6a9-9c07-11d1-f79f-00c04fc2dcd2) matters for filtered attributes | n/a | n/a | n/a | Domain root only. Holding only one of the two main rights is not DCSync; verify both before claiming the edge |
| WriteSPN | Write to servicePrincipalName | Targeted Kerberoasting enabler | n/a | Same, for the machine identity | n/a |
| AllExtendedRights | Mask covering all extended rights on the object | Includes password reset and other extended operations depending on object class | Includes membership-related extended rights where defined | Includes LAPS read in many delegations, because legacy LAPS read is modelled as an extended right | A common over-delegation artefact from OU delegation wizards |
| CreateChild / DeleteChild on an OU | Create or delete objects of a class under the OU | Create a user where policy allows | - | Create a computer account in a privileged OU (GPO inheritance follows the OU) | Create a dMSA object (the BadSuccessor precondition on unpatched Server 2025 DCs) or a child OU |
| Write to msDS-GroupMSAMembership | Write on a gMSA object | Add a controlled host or principal to the retrieve list, then read the managed password | - | - | Applies to the gMSA object |
| Write to userAccountControl | Generic write in practice | Re-enable a disabled privileged account; change delegation and pre-auth flags within the limits the DC enforces | n/a | Set delegation flags on the computer account | n/a |
| Write logon script / scriptPath | Generic write in practice | Point logon-time execution at tester-controlled content if the victim logs on where scripts run | n/a | n/a | A user-interaction-dependent hop; label it as such, never as immediate control |
| Write directory attributes used by downstream apps | Generic write in practice | Applications that trust directory attributes (mail routing, SSO claims sourced from attributes) can convert a "harmless" attribute write into an application takeover | - | - | Scope the claim to the named downstream application and prove it there, or list it as a hypothesis |

ACL edge cases that change conclusions:

| Case | Effect |
|---|---|
| AdminSDHolder and AdminCount | Objects protected by AdminSDHolder have their ACLs reset from the AdminSDHolder template roughly hourly by the SDProp process on the PDC emulator. A right granted directly on a protected account disappears; a right on AdminSDHolder itself persists and propagates - always check whether the ACE lives on the object or on AdminSDHolder |
| AdminCount = 1 left behind | Accounts removed from privileged groups keep AdminCount and the protected ACL until an administrator clears it; flag stale AdminCount as hygiene, not as privilege |
| Inheritance disabled | An object with inheritance blocked does not receive the OU ACE the graph may assume; verify the effective ACL on the object itself |
| Deny ACE precedence | An explicit deny can defeat an inherited allow; collectors differ in how completely they model deny ACEs - verify contested edges by an attempted read or write with the test principal at proof level |
| Confidential attribute flag | Attributes with the confidential bit in the schema (searchFlags 0x80) require a control-access right in addition to read; this is why "can read the computer object" does not imply "can read its LAPS password" |
| Ownership by a non-admin group | The owner can rewrite the DACL regardless of the current ACEs; an old project group left as owner of a GPO or template is a dormant path |
| Nested group depth | Effective rights resolve through nesting that may pass through groups in other domains of the forest; resolve the full chain and record it, because the fix is usually to remove one nesting link |
| Primary group | Membership via the primary group does not appear in the member attribute; rare, but it explains an occasional "impossible" effective right |

### Delegation in depth - S4U mechanics and cross-domain rules

| Element | Detail that matters in assessment |
|---|---|
| S4U2Self | A service with an SPN and the TRUSTED_TO_AUTH_FOR_DELEGATION flag (protocol transition) can request a service ticket to itself for an arbitrary user. If that ticket is forwardable, S4U2Proxy can exchange it onward |
| S4U2Proxy | The service presents the S4U2Self ticket and requests a ticket to a service listed in msDS-AllowedToDelegateTo. The KDC checks the list and, for constrained delegation without protocol transition, that the incoming ticket was obtained by Kerberos authentication |
| Evidence ticket | In Kerberos-only constrained delegation, the user's ticket to the front-end service is the evidence; in protocol transition, no user contact is needed at all - which is why protocol transition is the higher-risk flag |
| NOT_DELEGABLE flag | Accounts marked "sensitive and cannot be delegated" (userAccountControl 0x100000) are protected from unconstrained and constrained delegation impersonation. Verify Tier 0 accounts carry it; its absence on a Tier 0 account reachable by any delegation path is a finding |
| Protected Users interaction | Protected Users members cannot be delegated at all, a stronger, policy-enforced version of the same protection |
| RBCD mechanics | The resource's msDS-AllowedToActOnBehalfOfOtherIdentity holds a security descriptor listing front-end principals allowed to delegate to it. The KDC allows protocol transition for RBCD regardless of the front-end's own flags. Any principal that can create a machine account plus write that attribute on a target can manufacture the classic RBCD chain |
| RBCD cross-domain | Unlike classic constrained delegation (same-domain only for the delegation list), RBCD can work across domains within a forest because the setting lives on the resource. Cross-forest behaviour is more limited; verify per trust rather than assuming |
| MachineAccountQuota | ms-DS-MachineAccountQuota defaults to 10: any domain user can create up to ten computer accounts. Those controlled accounts are the usual front-end for RBCD and the vehicle for the noPac and Certifried classes (both patched). Setting the quota to 0 is the standard hardening, with legitimate join workflows moved to delegated, scoped permissions |
| Delegation to a DC | A constrained list that includes services on a DC (for example CIFS or LDAP on a DC) is effectively Tier 0 delegation regardless of how innocuous the front-end looks; read the SPN list literally |
| Unconstrained delegation plus coercion pairing | The historical chain pairs a host with unconstrained delegation with a coercion primitive (Printer Bug MS-RPRN, PetitPotam MS-EFSRPC) so a DC's machine account authenticates to the host, leaving its TGT available. Modern caveats: coercing a DC in a test needs its own gate; several coercion interfaces have been patched or can be restricted, so record which interface answered |
| gMSA / dMSA as delegation principals | A managed service account configured for delegation inherits all of the above; its retrieve-list population becomes the population that can wield the delegation |

### Trusts in depth - intra-forest, cross-forest, PAM and shadow concepts

| Trust / mechanism | Technical anchor | Assessment consequence |
|---|---|---|
| Parent-child and tree-root trusts (intra-forest) | Automatic, two-way, transitive; no SID filtering inside a forest | Child-domain compromise to forest compromise is a design consequence, classically via a forged ticket carrying the Enterprise Admins SID (root domain SID + 519) in SID history / ExtraSids, or via the inter-realm trust key obtained from the child DC. Report it as a forest finding, not a domain finding |
| Inter-realm trust key | Each trust has a shared key held by the trust account (for example CHILD$ in the parent). A child DC compromise exposes the key material for the referral ticket to the parent | Rotating a child krbtgt does not rotate the trust key; remediation after a child compromise must include trust password resets |
| External trust | Non-transitive, between domains in different forests; SID filtering (quarantine) is on by default | Verify the trustAttributes flags rather than trusting the label in a diagram |
| Forest trust | Transitive between forests, with name-suffix routing; SID filtering on by default; selective authentication is a separate, additional control | Name-suffix routing conflicts and disabled filtering are the two configuration facts to record |
| SID filtering / quarantine | When enabled, the trusting DC strips SIDs from the foreign forest that do not belong to that forest's domains from authorization data | Disabling it (historically done for migrations) re-opens SID-history injection across the boundary. TREAT_AS_EXTERNAL (trustAttributes 0x40) on a forest trust makes it behave like an external trust for filtering purposes - a subtle, high-impact flag |
| Selective authentication | Foreign principals need the "Allowed to Authenticate" right on each computer they may log on to | Trust-wide authentication plus a broad group grant quietly negates it; check the effective grants, not the trust property alone |
| SID history (migration residue) | sIDHistory on a migrated account carries its old SIDs; inside a forest this is honoured by design | Inventory accounts whose sIDHistory contains Tier 0 SIDs from another domain; that list is a standing cross-domain path with no exploit needed |
| PAM / bastion forest (Microsoft Identity Manager era) | A bastion forest holds privileged accounts; a one-way PAM trust from the production forest trusts the bastion, with SID filtering deliberately disabled for privileged SIDs and shadow principals (groups in the bastion whose SID mirrors a production privileged group) representing production privileges | Compromise of the bastion is compromise of production by design; the bastion's own hardening is therefore the finding surface. Shadow principals mean production group reviews that ignore the bastion undercount privilege |
| "Shadow trust" terminology | There is no Microsoft trust type literally named "shadow trust". The term is used in practitioner writing for (a) PAM shadow principals and trusts above, and (b) undocumented or forgotten trusts discovered in enumeration that do not appear in architecture diagrams | In reports, never use the term without defining which meaning is meant; prefer "undocumented trust" for (b) and "PAM trust with shadow principals" for (a) |
| Entra cloud trust analogues | Cloud Kerberos trust and hybrid trust objects are not AD forest trusts, but they create cross-boundary authentication paths | Keep them in the hybrid evidence; do not model them as forest-trust edges in the graph |

### GPO abuse in depth

| Abuse / check | Mechanism | Proof and detection |
|---|---|---|
| Edit rights on a GPO | The editor changes settings, scripts, preferences, or software installation items that apply to every object in the GPO's scope | Test GPO proof only; GPO object changes (event 5136) and SYSVOL file changes are the detection |
| Create + link chain | Group Policy Creator Owners can create GPOs but cannot link them; combined with link rights (write on gPLink / gPOptions of an OU, site, or domain) the pair becomes a full path | Report the pair as one chain with two preconditions; fixing either breaks it |
| Immediate scheduled task / script items | Preference and policy items that run code as SYSTEM on applying computers | The item type and its security context are the evidence; a benign marker task on a test computer is the proof ceiling |
| Group Policy Preferences passwords | Legacy preference XML in SYSVOL could contain cpassword values encrypted with a published key (MS14-025 addressed new creation; old files persist) | Finding old XML is a credential finding; report the account named, not the decrypted secret in the report body |
| Restricted Groups / local admin grants via GPO | A GPO can grant local administrator membership at scale | Enumerate which principals receive local admin by policy per OU; this is often the real local-admin map, ahead of per-host collection |
| Security filtering assumptions | A GPO filtered to a group still applies to the computers and users in that group wherever they sit in linked OUs | Resolve filtering plus WMI filters plus link order and enforcement before claiming a GPO reaches a target |
| Loopback processing | Merge or replace loopback can make user settings follow the computer (kiosks, RDS hosts) | Relevant when a user-side script item unexpectedly applies on a server; record loopback mode for server OUs |
| GPO on DC scope | Write rights over a GPO linked to the Domain Controllers OU, or over the Default Domain Controllers Policy, are Tier 0 | Any non-Tier 0 writer on a DC-scope GPO is reported at Tier 0 severity even if the GPO currently contains nothing dangerous |

### SCCM / Configuration Manager and WSUS surfaces (documented, conditional)

These platforms are not AD, but they are routinely the shortest AD path in estates that run them, so an AD assessment records their presence and tests them only under their own gate.

| Surface | Documented mechanism (source class) | AD consequence | Verification posture |
|---|---|---|---|
| SCCM - Network Access Account (NAA) | SpecterOps Misconfiguration Manager knowledge base (CRED techniques): NAA credentials are distributed in client policy and recoverable by a client; NAAs are frequently over-privileged, in documented cases up to domain administrator | One recovered credential can be a direct Tier 0 path | Enumerate whether an NAA exists and its privilege; recovering it is a gated proof |
| SCCM - PXE / OSD media (CRED-1 family) | PXEthief research (Christopher Panayi): PXE boot media and task-sequence policy can expose credentials and secrets when media is not password-protected | Task-sequence accounts (domain join, NAA) become owned principals | Record PXE password posture and media distribution; do not boot rogue PXE clients outside the agreed window |
| SCCM - client push coercion and relay (RELAY family) | Misconfiguration Manager RELAY techniques: automatic client push makes the site server authenticate out; relay to the site database or SMS Provider / AdminService can yield SCCM Full Administrator where signing or EPA is not enforced | SCCM Full Administrator can deploy code to managed clients, including servers | Relay proofs follow the same one-target gate as other relay work |
| SCCM - management point relay and policy secrets (ELEVATE family) | SpecterOps 2025 research on relaying a management point to the site database to recover policy secrets (NAA, task sequences, collection variables) | Policy secrets at scale without touching individual clients | Documented research; treat as a hypothesis to verify against the deployed version and configuration |
| SCCM - site server computer account privilege | The site server's machine account typically holds broad rights over the site database and often local admin across clients | Compromise or coercion of the site server is a Tier 0 event | Tier SCCM explicitly in the report; an untiered SCCM is itself a finding |
| WSUS over HTTP | Classic documented abuse (WSUSpect research, Black Hat USA 2015 era): clients configured to fetch updates from a WSUS server over HTTP could be served malicious updates built from Microsoft-signed binaries carrying attacker payloads | Code execution on updating clients as SYSTEM | Largely mitigated where clients use HTTPS with correct validation; the finding today is an HTTP WSUS URL in policy - verify, do not assume |
| WSUS server compromise / CVE-2025-59287 | Microsoft out-of-band fix, October 2025, for an unauthenticated deserialization RCE in WSUS (CVE-2025-59287, CVSS 9.8 per Microsoft/NVD), added to the CISA Known Exploited Vulnerabilities catalog and reported exploited in the wild; WSUS listens on 8530/8531 where configured | A WSUS server is a trusted code-distribution point; its compromise is a supply-chain event for its clients | Patch verification is in scope for an AD assessment that finds WSUS; exploitation is not - record patch level and exposure |
| WSUS via a server-authentication certificate path | A server-authentication certificate for the WSUS host name obtained through a requester-supplied-subject template lets an attacker stand in for WSUS over HTTPS (the AD CS ESC17 class in current Certipy documentation) | Bridges certificate abuse into update abuse | Cross-reference the template finding; the WSUS impact statement must name this dependency |

### DA-path methodology - assembling and grading a domain-dominance path

A domain-admin path is a chain with a grading discipline, not a vibe.

| Stage | Work | Exit criterion |
|---|---|---|
| 1. Candidate generation | Graph queries from owned, and from all enabled users, to Tier 0 targets | A ranked candidate list with hop counts and edge types |
| 2. Edge verification | Direct query per edge; inheritance, deny, AdminSDHolder, and filtering resolved | Every edge in the chosen path is verified or the path is downgraded |
| 3. Mechanism rehearsal | Each new mechanism proved on a test object | No mechanism is first attempted on a production privileged object |
| 4. Sequential proof | Hops executed in order, each marked owned only on success | The path statement can be written with a verb per hop and evidence per verb |
| 5. Stop-point discipline | Stop at the scope's defined proof (test file read, test-account DCSync, ticket for a test Tier 0 identity) | No hop beyond the proof point is taken "because it was there" |
| 6. Break-point analysis | For each hop, state the single change that breaks it and whether an alternate path survives | The report's remediation is the cheapest break point, with the alternate-path check attached |
| 7. Population analysis | Count how many principals hold the first-hop right | Severity reflects population, not only the tester's path |
| 8. Retest design | Name the re-collection and query that will prove the class is gone | Retest is executable by someone else from the report alone |

Path grading pitfalls:

- A path through a disabled account is not a path until the account's re-enablement right is itself a hop in the chain.
- A path that requires a specific user to be logged on to a specific host is a conditional path; grade it below a deterministic path of the same length and say why.
- A path whose middle hop is "obtain local admin somewhere" without naming the somewhere is not a path; it is two paths with a gap.
- Shorter is not always more severe: a two-hop path available to three people can matter less than a four-hop path available to every domain user. Report length and population separately.

### Detection engineering - consolidated per-technique map

| Technique class | Primary telemetry | High-fidelity pattern | Common tuning mistake |
|---|---|---|---|
| BloodHound-style collection | DC event 4662, LDAP query volume, Microsoft Defender for Identity enumeration alerts | One workstation identity reading ACLs and membership across the whole directory in minutes | Alerting on any LDAP read (the directory is readable by design) instead of on volume plus breadth plus principal |
| Kerberoasting | 4769 | Many SPNs, one requester, RC4 requested where AES is normal | Suppressing the rule because a scanner service also requests many tickets - allow-list the scanner account, not the pattern |
| AS-REP roasting | 4768 without pre-authentication | Any occurrence for a normally pre-authenticating account | Having no rule because "we have no such accounts" - the rule is how you learn that changed |
| Password spraying | 4625 / 4776 / 4768 failures across many accounts from one source | One source, many accounts, few attempts each | Threshold set per account only, which spraying is designed to stay under |
| ACL writes | 5136, 4662/4670, 4728/4732/4756 (group membership) | Writes to msDS-KeyCredentialLink, msDS-AllowedToActOnBehalfOfOtherIdentity, altSecurityIdentities, or DACLs of Tier 0 objects by non-Tier 0 principals | SACLs missing on the objects that matter, so the events never fire - audit SACL coverage, not only the SIEM rule |
| Delegation changes | 5136 on delegation attributes and userAccountControl | New unconstrained delegation anywhere; a new RBCD attribute on a DC or Tier 0 server | Only alerting on unconstrained, while RBCD writes by helpdesk tooling go unreviewed |
| DCSync | 4662 with replication GUIDs; Defender for Identity | Replication requested by a non-DC machine account or by a user account outside a named sync exception | Treating one sync account's normal activity as a blanket exception for all accounts |
| GPO changes | 5136/4663, SYSVOL change auditing, GPO version increments | An edit to a DC-scope or Tier 0-scope GPO by a non-Tier 0 principal | Monitoring GPO creation but not edits to the few GPOs that actually govern Tier 0 |
| LAPS reads | 4662 with the LAPS attribute GUID (forest-specific; resolve it from the schema once) | One principal reading LAPS attributes on many computers in a short window | Assuming Windows LAPS encryption makes reads harmless - the read population is still the finding, and legacy clear-text attributes often coexist |
| gMSA password reads | Directory access auditing on msDS-ManagedPassword | Reads by principals or hosts not on the documented retrieve list for that gMSA | No inventory of retrieve lists, so there is nothing to alert against |
| Coercion and relay | Host authentication events, Defender for Identity, network flows | A DC machine account authenticating to a workstation; NTLM appearing where Kerberos is expected | Alerting on a coercion tool's name instead of on the impossible authentication pattern |
| Ticket forgery use | Logon events with tickets the KDC has no issuance record for; lifetime anomalies | A logon using a ticket with groups or a lifetime the KDC never issued | Expecting the KDC to log a silver ticket's use as an issuance - it cannot; detection must live at the target service |
| Entra sync tampering | Entra audit logs, sync server local logs | A sync configuration change, a new federation certificate, or a synced account gaining a cloud role outside change control | Reviewing cloud and on-premises logs in separate teams with no join on the synced identity |

### Hardening verification - proving the fix, not the intention

| Control | Verification method (evidence, not attestation) |
|---|---|
| Tiering | Re-collect the graph; confirm no credential usable at Tier 0 is exposed at a lower tier by session, local admin, or delegation edges in the new collection |
| LDAP signing and channel binding | Record per-DC policy and the DC's OS and deployment type: Server 2025 new deployments require signing by default and default channel binding to "when supported"; Server 2022 and earlier default to not requiring signing and channel binding "never". Verify with events 2887/2889 (unsigned binds) and channel-binding audit events during the audit window, not only with a GPO screenshot |
| SMB signing | Per-server-class policy read plus a connection test from the tester host showing signing required, for DCs, file servers, and SCCM site systems separately |
| MachineAccountQuota = 0 | Read the domain attribute; then confirm the legitimate computer-join workflow still works through its delegated path (a control that breaks provisioning gets quietly reverted) |
| krbtgt rotation | Evidence of two resets with replication completed between them, and the account's password-last-set value; one reset is recorded as an incomplete remediation |
| Trust password rotation after a child compromise | Trust account password-last-set values on both sides, post-dating the incident window |
| Protected Users coverage | Membership list joined against the Tier 0 account inventory; every exception has an owner and a technical reason |
| Delegation inventory | A dated export of every unconstrained, constrained, protocol-transition, and RBCD setting, each with an owner; "none found" claims require the query that produced them |
| LAPS coverage and delegation | Percentage of computers with a current LAPS attribute value, the extended-rights holder list per OU, and confirmation that legacy clear-text attributes are absent or unreadable after migration to Windows LAPS |
| gMSA adoption | Service accounts with SPNs joined against account type: human-managed service accounts with old passwords are listed individually as residual risk, not hidden in an average |
| AdminSDHolder hygiene | The AdminSDHolder ACL itself reviewed (it is the template that propagates), plus a count of stale AdminCount objects |
| SCCM / WSUS tiering | SCCM site systems and WSUS servers appear in the tier inventory with Tier 0 handling, NAA existence and privilege recorded, WSUS patch level for CVE-2025-59287 recorded |

### Adversary grounding

How real actors have used this technique class, from MITRE ATT&CK Groups/Software and public vendor threat intelligence. Prevalence labels are deliberate: proven-in-the-wild means the cited reporting documents operational use; lab-documented means published research and tooling without the same operational record.

| Actor / software | ATT&CK anchor | Documented AD behaviour | Prevalence |
|---|---|---|---|
| APT29 (G0016; aliases include Midnight Blizzard / NOBELIUM) | T1003.006 DCSync, T1558.001 Golden Ticket, T1087.002 Domain Account discovery | In the SolarWinds compromise (Campaign C0024), ATT&CK records APT29 using AdFind for domain enumeration, using privileged accounts to replicate directory data (DCSync), and forging SAML tokens (Golden SAML) from AD FS token-signing material - the federation analogue of a golden ticket | Proven in the wild |
| FIN7 (G0046) | T1558.003 Kerberoasting, T1003 credential dumping family | ATT&CK and Mandiant / Google Threat Intelligence reporting record FIN7 harvesting administrative credentials and using Kerberoasting and credential-dumping tooling as it moved from point-of-sale crime to big-game ransomware | Proven in the wild |
| Wizard Spider (G0102; Ryuk/Conti ecosystem) | T1003.006, T1558 family | Public ransomware reporting and leaked Conti playbooks, widely covered by vendor threat intelligence, describe a standard sequence of AD enumeration, DCSync once replication-capable access was obtained, then domain-wide deployment | Proven in the wild |
| Scattered Spider (G1015) | T1078 Valid Accounts, T1003 / T1555 family | Vendor and government reporting (including the joint CISA advisory on Scattered Spider) describes help-desk social engineering to obtain credentials, then AD enumeration and credential theft to reach virtualization and cloud control planes | Proven in the wild |
| Mimikatz (S0002) | T1003.001, T1003.006, T1558.001/.002, T1550.002/.003 | ATT&CK lists dozens of groups using Mimikatz; its lsadump and sekurlsa modules are the reference implementation for several families in this file. Tool prevalence is not actor attribution: finding Mimikatz artefacts says a tool was run, not who ran it | Proven in the wild (as tooling) |
| Impacket (S0357) | T1003.006 (secretsdump), T1558.003 (GetUserSPNs), T1558.004 (GetNPUsers), T1557 relay tooling | ATT&CK records Impacket use by multiple groups; its examples are the de facto Linux-side implementation of roasting, DCSync-style extraction, and relay used in both intrusions and assessments | Proven in the wild (as tooling) |
| BloodHound / SharpHound (S0521 for BloodHound) | T1087 / T1069 discovery family, T1482 Domain Trust Discovery | ATT&CK records BloodHound use by ransomware and espionage actors for exactly the graph enumeration this file teaches; detect the collection pattern, not only a binary name | Proven in the wild (as tooling) |
| Rubeus (S1072) | T1558 family | ATT&CK records Rubeus use by actors including ransomware affiliates for Kerberoasting, ticket requests, and S4U abuse | Proven in the wild (as tooling) |
| Diamond / sapphire tickets; DCShadow | T1558.001 family; T1207 (Rogue Domain Controller, the ATT&CK home of the DCShadow class) | Published research and tooling implementations exist and are valuable for detection design, but public operational reporting is sparse compared with golden tickets and DCSync | Lab-documented; limited public operational record - do not inflate |

Grounding rules for emulation and reporting:

- Emulate the sequence, not the malware: enumeration, quiet credential access, one escalation chain, a DCSync-class proof, then impact is the documented actor pattern across espionage and ransomware reporting alike.
- Where a report claims an actor "uses AD CS" or "uses delegation abuse", require the same standard as this table: a named ATT&CK technique or a named vendor report. Unattributed repetition is not grounding.
- Ransomware affiliates and initial-access brokers reuse the same AD playbook as espionage actors up to the point of domain dominance; the divergence is what happens after, which is outside this file's proof scope.

### Hybrid Entra ID in depth - bridge mechanics and failure modes

| Bridge element | Mechanism detail | Failure mode to test (methodology) | Evidence to capture |
|---|---|---|---|
| Entra Connect Sync - password hash sync (PHS) | A hash of the on-premises NT hash (further hashed) syncs to Entra ID for the same UPN; the sync service account (commonly named MSOL_*) holds DS-Replication rights on-premises | A synced Tier 0 on-premises account is a cloud Tier 0 account with the same password; compromise in either direction is compromise in both | Sync account's replication ACEs on the domain root; the list of synced accounts that hold cloud privileged roles |
| Entra Connect Sync - configuration database and extraction concept | The sync server stores connection configuration and key material protected on that host; public research (for example the well-documented mcrypt / keyset extraction methodology) shows a local administrator on the sync server can recover the sync account's credentials | Local admin on the sync server is therefore Tier 0, even if the server is filed as "just a utility box" | Local Administrators membership of the sync server; who can log on interactively; whether the server is in a Tier 0 OU and patch ring |
| Pass-through authentication (PTA) | Cloud sign-ins are validated by an agent on-premises against a DC; agents register with the tenant and hold a certificate identity | An agent host compromise lets an attacker influence validation for cloud sign-ins; multiple stale agents widen the surface | Agent inventory from the tenant joined against the host inventory; stale agents are a finding |
| Federation - AD FS token signing | The token-signing certificate's private key lets its holder mint SAML tokens for any synced user with arbitrary claims (Golden SAML, ATT&CK T1606.002 family) | Key exportability and AD FS server admin membership decide feasibility; APT29's SolarWinds activity is the documented operational case | Token-signing certificate storage (software vs HSM), AD FS local admins, certificate rollover history |
| Federation - third-party IdP | The same logic applies to any federated IdP whose signing key is reachable from a lower tier | Signing-key custody, not the IdP brand, is the control | Key custody statement verified against the server or HSM configuration |
| Seamless SSO - AZUREADSSOACC$ | The computer account's Kerberos decryption key is shared to Entra ID so browsers can silently obtain cloud tokens for synced users on domain-joined machines | The account's key is long-lived in many estates; whoever obtains it can forge the Kerberos tickets the cloud flow trusts for synced users, per Microsoft's own documentation warnings to roll the key over regularly | Key age (password last set on AZUREADSSOACC$), rollover procedure existence |
| Cloud Kerberos trust / Entra Kerberos | A Kerberos trust object and a krbtgt-like key in Entra ID let cloud-issued tickets be honoured on-premises for hybrid resources (for example Windows Hello for Business cloud trust) | Trust object administrators and the RODC-like key object's custody bridge cloud compromise back on-premises | Trust object ACL, key rollover state |
| Hybrid join and device objects | Devices hold both an AD computer identity and an Entra device identity, joined by matching attributes; device writeback (where enabled) creates on-premises objects from cloud registrations | A cloud-side device administrator or a user with broad device registration rights can influence objects that on-premises policy trusts | Device registration quota and roles in the tenant; writeback scope |
| Synced groups and role-assignable groups | On-premises group membership can drive cloud role assignment where groups are synced and role-assignable | An on-premises ACL hop into a synced group becomes a cloud role hop; neither side's review sees the whole chain alone | The joined list: synced groups that are role-assignable, with their on-premises ACL holders |
| Application permissions and consent | A service principal with broad Microsoft Graph application permissions (for example directory read/write class permissions) is a cloud Tier 0 principal independent of any user | App owners can add credentials to their app; an over-privileged app plus a low-privilege owner is a standing path | App permission inventory joined against app owner inventory |
| Privileged Identity Management and cloud-only break glass | Cloud roles held by synced accounts defeat the purpose of just-in-time elevation if the underlying on-premises password is permanently privileged | Synced role-holders are listed as a policy exception class, not discovered one by one | Role assignment export filtered to synced accounts |

Hybrid proof discipline additions:

- Name the crossing artefact in every hybrid finding: the synced account, the signing certificate, the SSO computer account, the trust object, or the app credential. A finding that says only "hybrid misconfiguration" is not actionable.
- Cloud-side proofs use test identities created in the tenant for the engagement; a synced test account created on-premises and allowed to sync is the cleanest bridge proof, and its sync cycle time is recorded rather than forced.
- Never change sync rules, federation settings, or trust configuration as a proof. Read, demonstrate with test objects, and stop.

### FSMO, functional levels, and directory infrastructure checks

| Element | Why an assessor records it | Risk signal |
|---|---|---|
| PDC emulator holder | Runs SDProp (AdminSDHolder propagation), is the default time source, and is the target of most password-change replication urgency | An FSMO holder that is also a general-purpose server, or one excluded from patching |
| RID master, infrastructure master, schema master, domain naming master | Forest and domain structural control points | Schema Admins non-empty outside a change window; schema changes with no change record |
| Domain and forest functional levels | Gate features: for example, authentication policies and silos need Windows Server 2012 R2 domain functional level or higher; dMSA needs Server 2025 DCs; newer levels retire weak crypto defaults | A low functional level held down by one forgotten legacy DC that is itself the risk |
| RODCs | Read-only DCs hold a filtered attribute set and their own krbtgt account (krbtgt_<number>); allowed/denied password replication policy decides which credentials cache there | A privileged account in the allowed replication list for a branch RODC in a physically insecure site |
| Global Catalog placement and universal group membership caching | Affects logon and group expansion in multi-domain forests | Logon behaviour that silently depends on one GC is an availability finding, recorded separately from security paths |
| DC patch and OS inventory | Several techniques in this file are patch-verification items (noPac, Certifried, Bronze Bit, BadSuccessor) | Any DC below the patch level for a named CVE in scope is reported with that CVE, not as generic "patching" |
| SYSVOL replication health (DFS-R) | GPO content and logon scripts replicate here; a replication backlog means policy the graph assumes may not be the policy applied | Stale SYSVOL on one DC explains contradictory GPO test results; check before arguing with the evidence |
| Time hierarchy | Kerberos tolerance and log correlation both depend on it | Skew above a minute between DCs is investigated before any Kerberos finding is signed off |
| Backup of AD (system state) | Whoever can restore or read AD backups holds NTDS-class material | Backup operators, backup product service accounts, and backup storage ACLs are Tier 0 by consequence |

### Password policy, fine-grained policy, and account hygiene analytics

| Check | Method | What good looks like |
|---|---|---|
| Default domain policy vs fine-grained password policies (PSOs) | Enumerate PSOs, their precedence, and the groups they apply to; the effective policy for a privileged account is the one that actually applies, not the domain default | Tier 0 accounts covered by the strictest PSO; no PSO accidentally weakening a service-account population |
| Lockout policy and lockout observation window | Read the policy; correlate with the spraying rules in this file | A threshold and window that make spraying slow, plus alerting on the pattern rather than only on lockouts |
| Password never expires population | Directory query on the flag, joined with privilege | Empty for human accounts; every service account on the list has an owner and a rotation story or is a gMSA candidate |
| Reversible encryption population | Directory query on the flag | Zero. There is no current operational need that survives review |
| Unconstrained delegation population | Directory query on userAccountControl | Only DCs (which are trusted by design); every other entry is a finding with an owner |
| Accounts not required to pre-authenticate | Directory query on the flag | Zero, or each entry individually justified (see AS-REP roasting) |
| Stale privileged accounts | Last-logon and password-age joins against privileged group membership | No privileged member that has not logged on inside the client's own dormancy window without a documented reason |
| Dormant computer accounts in privileged OUs | Computer last-logon and OU joins | Pre-staged accounts are the Timeroasting and hijack population; they are inventoried, not assumed benign |
| Service accounts in interactive logon paths | Logon events for service accounts on workstations | Service accounts log on only to their service hosts (ideally enforced by policy/silo), so a workstation logon is an alert |
| krbtgt age | Password last set on krbtgt | Within the client's rotation policy, with the double-reset procedure documented |

### Non-Windows and cross-platform surfaces

| Surface | Relevance | Check |
|---|---|---|
| Linux domain members (SSSD, winbind, realmd) | Ticket caches (KCM, KEYRING, file ccaches), keytabs at /etc/krb5.keytab, and SSSD configuration can hold machine and service keys readable by local root - and sometimes by less | Local admin on a joined Linux host is a machine-identity compromise, the same as on Windows; inventory joined hosts in the graph |
| macOS bound clients | Historically weaker credential protection for the directory node; modern estates increasingly use platform SSO instead of binding | Record which model is in use; do not apply binding-era assumptions to platform-SSO devices |
| Samba file servers and member servers | Samba honours AD ACLs and delegation in its own implementation; MS-SNTP extended-authenticator support gaps have caused real interoperability workarounds that weaken time authentication | A Samba DC or member in the estate is named in scope explicitly; its version is part of Kerberos evidence |
| NAS and appliance Kerberos/LDAP integrations | Appliances often hold a stored bind account with broad read, use LDAP simple bind without TLS, or cache credentials | Every appliance bind account is inventoried as a service account with its real rights, not its intended rights |
| Printers and scanners with LDAP address books | A classic stored-bind-credential population, frequently a shared account with more rights than "read the address book" | The printer fleet's bind account appears in the service-account inventory or the gap is a finding |
| Applications with LDAP simple binds | Credentials traverse the network to the DC for every bind; without TLS they are exposed, and the application's service account rights are often broad | Simple-bind-without-TLS sources are enumerated from DC events during the window and reported as a class |

### Second worked walkthrough - RBCD chain with a quota precondition (test objects only)

| Step | Action | Evidence | Decision point |
|---|---|---|---|
| 1 | Graph shows the test user can write the RBCD attribute on a test server via an OU-level GenericWrite delegation to a support group | ACE resolution showing inheritance from the OU, with the support group's nesting resolved | If the ACE were only on one computer, severity and fix would be scoped to that computer; the OU source makes it a population finding |
| 2 | Read ms-DS-MachineAccountQuota for the domain | Attribute value | If the quota were 0 and no other controlled machine or service account existed, the chain would stop here and be reported as a partial path with its missing precondition named |
| 3 | Create one test computer account within the quota; record it in the test-object register | Object creation event and the register entry | The created account is a test object from birth, which is what makes the rest of the proof clean |
| 4 | On a second test computer first, rehearse writing the RBCD attribute and requesting the S4U tickets, to confirm the KDC behaviour in this forest (including cross-domain behaviour if the test objects span domains) | Ticket requests in DC logs; the attribute before/after | Rehearsal failure (for example a patched or policy-blocked behaviour) is reported as a tested-and-failed mechanism, not silently dropped |
| 5 | Apply the attribute write once to the in-scope test server, request a service ticket for the agreed test administrator identity to the agreed service class only | The ticket, showing the impersonated identity and the target service | Proof is the ticket and one agreed validation of it, not a logon tour of the server |
| 6 | Remove the RBCD attribute value, delete the test computer account, verify both in the directory | After-state query output | Cleanup verification is part of the evidence pack, not an assertion |

### Event and telemetry catalogue for report appendices

| Event / source | Meaning in this file's context |
|---|---|
| 4624 / 4625 (Security) | Successful and failed logons; type distinguishes network, interactive, and remote-interactive paths used in spraying and lateral-movement analysis |
| 4648 | Explicit-credential logon (runas-style); useful for spotting credential use from an unexpected host |
| 4662 | Directory service access; with SACLs and property GUIDs it carries ACL-read, LAPS-read, gMSA-read, and replication (DCSync) detection |
| 4670 | Permissions changed on an object; pairs with 5136 for ACL findings |
| 4728 / 4732 / 4756 | Member added to a global, local, or universal security group; the group-hop evidence |
| 4739 | Domain policy changed; delegation and policy findings |
| 4741 / 4742 / 4743 | Computer account created, changed, deleted; MachineAccountQuota abuse and test-object lifecycle |
| 4768 / 4769 / 4770 / 4771 / 4776 | Kerberos AS, TGS, renewal, pre-auth failure, and NTLM validation events; the roasting, spraying, and delegation detection base |
| 4776 (credential validation) | NTLM validation on a DC; spraying through NTLM surfaces here even when Kerberos logs look clean |
| 5136 / 5137 / 5141 | Directory object modified, created, deleted; attribute-level evidence for ACL, delegation, dMSA, and GPO findings (requires directory-service auditing and SACLs) |
| 2887 / 2889 (Directory Service log) | LDAP signing posture: unsigned bind counts and the principals making them, during a signing-enforcement audit window |
| 3074 / 3075-class channel-binding events | LDAP channel-binding audit outcomes when the DC is set to audit or enforce; used to prove readiness before enforcement |
| 39 / 40 / 41 (KDC operational, certificate authentication) | Certificate mapping outcomes on DCs (documented in the KB5014754 guidance); the bridge between AD CS findings and DC enforcement state |
| Sysmon 1 / 3 / 10 / 11 | Process creation, network connection, process access (LSASS), and file creation; the host side of credential-access and collection detections |
| Microsoft Defender for Identity alerts | Managed detections for enumeration, DCSync, golden-ticket anomalies, and delegation changes; record which alerts fired during the window as detection evidence, including the ones that did not fire |

### Engagement anti-patterns specific to graph-first AD work

| Anti-pattern | Why it fails | Replacement behaviour |
|---|---|---|
| Importing a collection collected by someone else, at an unknown time, as another identity | The graph silently encodes that identity's read rights and that date's directory | Re-collect under the engagement's own identity and window; use the supplied collection only as a lead |
| Reporting "paths to DA" counts from the graph as findings | Unverified edges, stale sessions, and disabled accounts inflate the count | Report proved paths individually and graph counts as exposure context, labelled as unverified |
| Fixing the reported user and declaring the class closed | The same ACE usually covers a group or an OU population | Fix at the ACE's source object and re-run the population query |
| Treating the CA, SCCM, sync server, and backup platform as "out of scope infrastructure" while claiming a complete AD assessment | In documented intrusions those platforms were the path, not a footnote | Record each as in-scope, gated, or explicitly excluded with the exclusion's consequence stated |
| Cracking every roastable ticket because it was collected | Collection is not authorization to crack a real user's password beyond the proof the scope defines | Crack the agreed sample; report counts, ages, and encryption types for the rest |
| Leaving the graph's owned flags and notes in a shared drive after close | The graph is a map of the client's weaknesses with credentials-adjacent metadata | Handle the graph export under the same rules as credential material: encrypted, access-logged, destroyed or handed over at close |

### Relay and coercion in depth - protections by target

Relay viability is decided per target protocol, per host, per patch level. Record the matrix for the estate instead of a single "relay works" claim.

| Target | Protection that blocks relay | Audit signal when missing | Conditional notes |
|---|---|---|---|
| SMB on member servers | SMB signing required | A relayed session can execute the agreed proof action | Signing "enabled but not required" on either side is not protection |
| SMB on DCs | Signing required by policy for DCs in healthy estates | Any exception is Tier 0 news | Do not generalize a member-server result to DCs |
| LDAP (389) | LDAP signing required | Events 2887/2889 show unsigned binds in normal operation | Server 2025 new deployments change the default (see hardening verification) |
| LDAPS (636) | Channel binding token validation ("always") | Audit events show binds accepted without a valid token | "When supported" audits; only "always" enforces |
| AD CS web enrollment | HTTPS plus Extended Protection for Authentication (EPA) | NTLM accepted over HTTP, or EPA not required | This is the ESC8 condition; see the AD CS catalogue |
| AD CS RPC (ICPR) | IF_ENFORCEENCRYPTICERTREQUEST on the CA | RPC requests accepted unencrypted | This is the ESC11 condition |
| SCCM site database / SMS Provider | Signing and EPA on the database and AdminService endpoints | Relay yields an SCCM administrative context in documented research | Version and configuration dependent; verify, do not assume |
| MSSQL on a service host | EPA / signing where configured, plus least-privilege service account | A relayed context inherits the victim's database rights | Impact is bounded by the victim account's database role |
| WinRM / HTTP management endpoints | Channel binding and Kerberos-only policies where set | NTLM accepted from arbitrary sources | Inventory management endpoints explicitly; they are rarely in the first-pass list |
| Exchange / EWS-era endpoints | EPA rollout has been staged by Microsoft across versions | Version-specific; record the exact build before claiming | Several historical relay chains depended on Exchange behaviour that current builds changed |

Coercion primitives - conditions and current status:

- Printer Bug (MS-RPRN, SpoolSample class):
  - Mechanism: an RPC call asks a print spooler service to notify a tester-controlled host, causing the machine account to authenticate out.
  - Condition: spooler service running on the target.
  - Status note: disabling the spooler on DCs has been standard guidance since the PrintNightmare era (CVE-2021-34527 family); a DC with a running spooler is itself a finding.
- PetitPotam (MS-EFSRPC):
  - Mechanism: EFSRPC calls that cause the target to authenticate to a named path.
  - Condition: the EFS service reachable and the specific call not filtered.
  - Status note: Microsoft mitigations and RPC filtering changed which calls work on patched systems; record the exact call and result, never just "PetitPotam worked".
- DFSCoerce (MS-DFSNM):
  - Mechanism: Distributed File System namespace calls triggering outbound authentication.
  - Status note: public research tooling exists; patch and filter state varies - a patch-verification item, not an assumed primitive.
- WebDAV-based coercion:
  - Mechanism: a target is induced to fetch a UNC path that resolves to a WebDAV share, producing an HTTP authentication that is easier to relay in some configurations.
  - Condition: the WebClient service running on the target, which is not a default on servers.
  - Status note: its absence on servers is the common case; workstations differ.
- ShadowCoerce (MS-FSRVP):
  - Mechanism: File Server Remote VSS Protocol calls triggering outbound authentication.
  - Condition: the VSS agent service present on the target, which is uncommon.
  - Status note: lab-documented more than operationally common; label prevalence honestly.

Coercion proof rules, expanded:

- One coercion call, against the named test target, inside the window, is the proof unit.
- A coercion that produces an authentication from a DC machine account is a Tier 0 event even if the relay then fails; announce it to the client contact as agreed before running it.
- If the first call fails, record the failure and the interface's response; do not iterate through every known coercion interface as a sweep unless the scope explicitly names a coercion survey.
- The relay target and the coercion source are separate scope items; permission for one is not permission for the other.

### Lateral movement in depth - channel selection and evidence

| Channel | Authentication it accepts | Noise and logging profile | When it is the right proof |
|---|---|---|---|
| SMB / service creation (PsExec class, T1021.002 / T1569.002) | NTLM and Kerberos | Service install events (7045), ADMIN$ writes; the loudest common channel | When the finding is specifically about service creation rights, or no quieter channel is in scope |
| WMI (T1047) | NTLM and Kerberos | WMI operational logs, process creation on the target | A good default proof channel where WMI is already used administratively |
| WinRM / PowerShell Remoting (T1021.006) | Kerberos by default; NTLM where configured | WinRM operational logs, 4624 type 3 | Estates that administer by remoting; the proof blends with real administration, so timing evidence matters |
| DCOM (T1021.003) | NTLM and Kerberos, object-dependent | DCOM activation logs are sparse by default | Only where a specific DCOM object is the finding |
| RDP (T1021.001) | Interactive, NLA | 4624 type 10, session events; highly visible to the user of the host | Rarely the right proof channel in an assessment; it disturbs a real session |
| Scheduled tasks remotely (T1053.005) | NTLM and Kerberos | Task creation events on the target | Where task-based administration is the estate's norm |
| SQL Server administration paths | The service account's rights, xp_cmdshell-class features where enabled | Database audit logs | Only when a database service account is the owned principal and the database is in scope |
| Hypervisor / virtualization management | The virtualization layer's own accounts | Outside AD logging entirely | When DCs are virtualized (almost always), the virtualization admin list is a Tier 0 list and is reported as such |
| Backup platform consoles | The backup service's accounts and stored credentials | Backup job logs | Backup platforms can restore DC system state; their admin population is Tier 0 by consequence |

Movement accounting, per host:

- Host name and IP as enumerated, and as resolved at proof time (they can differ).
- Credential used, by register reference, never by value.
- Channel used and why it was the least noisy in-scope option.
- Proof obtained, stated as the smallest action that settles reach.
- Time, from a synchronized clock, so the client can find the events.
- Any artefact left (service, task, file) and its removal, verified.

### Persistence proofs - what may be shown, and how it is worded

Persistence is demonstrated as a mechanism class on test objects. Nothing in this section authorizes leaving a live persistence mechanism in a production estate.

| Mechanism class | What the proof shows | Wording discipline |
|---|---|---|
| Golden ticket capability | krbtgt key material was obtainable (usually via a gated DCSync proof on a test account plus the replication-rights evidence) | Claim the capability and its precondition; forging and using a golden ticket on production needs its own gate |
| ACL persistence on AdminSDHolder | A write right on AdminSDHolder propagates to protected accounts hourly | The finding is the write right; editing AdminSDHolder on production is not the proof |
| Shadow credentials on a test account | A key credential added to a test object authenticates as that object and is then removed | Never add a shadow credential to a real privileged account as a "demonstration" |
| GPO persistence class | A test GPO on a test OU delivers a marker setting repeatedly | Production GPO edits are configuration changes, not proofs |
| DSRM account behaviour | The Directory Services Restore Mode account on a DC can, where its registry configuration allows network logon, act as a local backdoor-class logon to that DC (documented since the DSInternals research era) | Check the DsrmAdminLogonBehavior value and report it; do not set a DSRM password or test-logon to a production DC outside its gate |
| DCShadow class | A rogue DC registration could push replication changes; requires rights to register a DC object (effectively Tier 0 already) | Report as a consequence of Tier 0 compromise, with ATT&CK T1207 as the anchor; do not register a rogue DC on production |
| SID history on a test account | A test account carrying a foreign privileged SID is honoured where filtering allows | Migration of a real account is never the proof vehicle |
| Delegation persistence class | An RBCD or delegation setting planted by a previous hop survives password changes of the impersonated users | The detection (attribute auditing) is the deliverable; the setting is removed at proof end |
| Certificate persistence class | A certificate issued through an AD CS path remains valid until expiry or revocation regardless of password resets | Cross-reference the AD CS finding, its serial number, and its revocation status; a password reset does not close a certificate finding |

### Reporting language - claims that survive scrutiny

| Avoid | Use instead | Why |
|---|---|---|
| "We got domain admin" | "The test principal obtained a ticket / membership / replication right that is domain-admin-equivalent, proven by [named action] at [time]" | Names the asset, the proof, and the time |
| "All users can reach DA in 3 hops" (from the graph alone) | "The collected graph contains a 3-hop path class available to N [counted] enabled principals; hop [n] was proven, hop [m] is unverified because [reason]" | Separates exposure from proof |
| "The password was weak" | "The service account's password, set [date/age], length [n], was recovered offline from its RC4 service ticket in [effort class]; the account is not a gMSA" | The policy failure is the finding; effort class avoids inventing a precise crack time |
| "No paths exist" | "The collection of [date], run as [principal], contains no path of the classes queried; classes not queried are listed" | Absence claims need the same evidence standard as presence claims |
| "Relay is possible everywhere" | "Relay succeeded to [target/protocol] on [host] because [protection] was [state]; the same protection was [state] on [other classes tested]" | Relay is per-target, per-protection, per-patch-level |
| "Trusts are misconfigured" | "Trust [name] is [direction/type] with SID filtering [state] and selective authentication [state], which means [consequence]" | Trust findings live in their flags |
| "Fix patching" | "DC [name] is below the patch level that closes CVE-[id]; the technique [name] succeeded against it and failed against [patched DC]" | A named CVE and a differential result are actionable |

### Phase checklists - line-level prompts for the operator

Phase 1 prompts (context):

- [ ] Domain and forest names confirmed from the DC, not from the brief alone.
- [ ] FSMO holders identified.
- [ ] Functional levels recorded for every domain in scope.
- [ ] Lockout threshold, duration, and observation window recorded.
- [ ] Password policy and every fine-grained policy recorded.
- [ ] Time source and current skew measured.
- [ ] In-scope and out-of-scope DCs listed by name.
- [ ] Test identities listed with owners.
- [ ] Test objects listed with a creation register.
- [ ] Stop conditions repeated back to the client contact.

Phase 2 prompts (enumeration):

- [ ] Users: enabled, disabled, stale, privileged, service, and synced populations counted separately.
- [ ] SPNs listed with account type, encryption types, and password age.
- [ ] Pre-authentication-disabled accounts listed.
- [ ] Reversible-encryption accounts listed.
- [ ] Delegation settings exported in all four forms.
- [ ] Trusts exported with attributes, not only names.
- [ ] GPO inventory includes edit rights, link rights, filtering, and link order.
- [ ] LAPS deployment generation identified (legacy, Windows LAPS clear, Windows LAPS encrypted).
- [ ] gMSA inventory includes every retrieve list.
- [ ] dMSA inventory included where Server 2025 DCs exist.
- [ ] CA inventory handed to the AD CS review.
- [ ] SCCM, WSUS, backup, and virtualization platforms inventoried as Tier 0 candidates.
- [ ] Sync, federation, and PTA components inventoried for the hybrid review.
- [ ] Local admin truth collected from hosts and from policy, then reconciled.

Phase 3 prompts (graph):

- [ ] Owned flags set only for principals actually controlled.
- [ ] High-value targets defined with the client, not assumed.
- [ ] Deterministic and probabilistic edges separated in every candidate path.
- [ ] Population counted for every candidate first hop.
- [ ] Chokepoint nodes identified.
- [ ] Alternate paths noted for every path that will be reported.
- [ ] Every edge in the chosen path scheduled for direct verification.

Phase 4 prompts (credential access):

- [ ] Each credential source named by host and mechanism.
- [ ] Offline work only for Kerberos material, on tester hardware.
- [ ] Cracked, uncracked, and unrequested counts reported separately.
- [ ] Encryption type reported per roasted account.
- [ ] Spraying, if any, logged per password, per window, per account count.
- [ ] No spraying of sync, krbtgt, break-glass, or shared service accounts.
- [ ] Recovered credentials validated once and registered as secrets.
- [ ] Real-user credential material minimized, redacted, and scheduled for destruction.

Phase 5-6 prompts (ACL, delegation, certificates):

- [ ] New mechanisms rehearsed on test objects first.
- [ ] Inheritance, deny ACEs, and AdminSDHolder checked per contested edge.
- [ ] Both DCSync rights verified before a DCSync edge is claimed.
- [ ] Delegation proofs used test or owned identities only.
- [ ] MachineAccountQuota recorded before any RBCD chain is claimed.
- [ ] Certificate proofs cross-referenced to serial numbers and revocation.

Phase 7 prompts (relay and coercion):

- [ ] Signing and channel-binding posture observed per target before any attempt.
- [ ] Coercion source and relay target each separately gated.
- [ ] One coercion, one relay, named targets, inside the window.
- [ ] DC coercion, if any, announced and separately authorized.
- [ ] Resulting context used for one proof action only.

Phase 8 prompts (movement and target proof):

- [ ] Every host touched is named in the notes before it is touched.
- [ ] Channel choice justified as the least noisy in-scope option.
- [ ] Proof action is the scope's defined stop point.
- [ ] Credential dumping, if any, is on a named host under its own gate.
- [ ] Artefacts per host listed with their removal.

Phase 9 prompts (hybrid):

- [ ] Every bridge element inventoried before any cloud proof.
- [ ] Synced privileged role-holders listed.
- [ ] Signing-key custody stated for federation.
- [ ] SSO computer account key age recorded.
- [ ] Cloud proofs used tenant test identities.
- [ ] No sync, federation, or trust configuration changed as a proof.

Phase 10 prompts (close):

- [ ] Every path written as Evidence -> Finding -> Path.
- [ ] Proved and unproved hops separated in the wording.
- [ ] Break point and alternate-path check stated per path.
- [ ] Test objects, memberships, ACL changes, tickets, and certificates accounted for.
- [ ] Graph exports and credential material handled as secrets at close.
- [ ] Retest queries saved with the report so the retest is reproducible.
- [ ] Detection notes state which client detections fired during the window, and which did not.

## Tooling

> [!TIP]
> Use ordinary, realistic tooling; no specialized local setup is assumed.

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

### Defence verification prompts - per family

Kerberos family:

- [ ] No account has pre-authentication disabled without a named owner and reason.
- [ ] Every SPN account is a gMSA, or has a long random password and a rotation date.
- [ ] RC4 is disabled or restricted where the estate's applications allow it, with exceptions inventoried.
- [ ] krbtgt has a documented double-reset procedure and a last-completed date.
- [ ] Ticket lifetimes in policy match the values the KDC actually issues.

ACL family:

- [ ] No non-Tier 0 principal holds a write-class right on a Tier 0 object.
- [ ] AdminSDHolder's own ACL contains only intended administrators.
- [ ] OU delegations are scoped to the object classes and attributes the delegated team actually needs.
- [ ] Ownership of Tier 0 objects rests with administrator groups, not project groups.
- [ ] Stale AdminCount objects are cleared or explained.

Delegation family:

- [ ] Unconstrained delegation exists on no non-DC computer.
- [ ] Every constrained list names only the services the application demonstrably uses.
- [ ] Protocol transition is present only where a design document requires it.
- [ ] Every RBCD attribute value has an owner and a review date.
- [ ] Tier 0 accounts are marked not delegable, or are in Protected Users.

Platform family:

- [ ] The sync server, CA servers, SCCM site systems, WSUS servers, backup servers, and virtualization managers appear in the Tier 0 inventory.
- [ ] Each of those platforms has a named admin population smaller than, or equal to, the Domain Admins population in discipline.
- [ ] MachineAccountQuota is 0, or the population able to create computer accounts is deliberately accepted in writing.
- [ ] DSRM logon behaviour on every DC is at its restrictive setting.
- [ ] RODC allowed-replication lists contain no privileged accounts.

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

Every named technique in this file is real and sourceable; nothing is invented for length.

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

## Sources & references

Primary and high-credibility sources consulted for this file. Claims are anchored inline to ATT&CK technique IDs, Microsoft documentation behaviours, and CVE IDs; this list records the source classes and the principal works behind them.

- Microsoft Learn (official documentation): Active Directory Domain Services overview; LDAP Signing Overview and LDAP channel binding documentation (including the Windows Server 2025 default changes); Protected Users security group documentation; Windows LAPS documentation and attribute reference; delegated Managed Service Account (dMSA) setup documentation for Windows Server 2025; Kerberos and delegation documentation including the S4U extensions and resource-based constrained delegation.
- Microsoft Security Response Center and KB articles: KB5014754 (certificate mapping changes; Certifried context); KB5008380 with CVE-2021-42278 and CVE-2021-42287 (PAC hardening, noPac); CVE-2020-17049 (Bronze Bit); CVE-2022-26923 (Certifried); CVE-2025-53779 (BadSuccessor dMSA); CVE-2025-59287 (WSUS remote code execution, out-of-band October 2025, CISA KEV listed).
- MITRE ATT&CK: techniques T1003 and sub-techniques (including T1003.001 LSASS Memory and T1003.006 DCSync), T1558 and sub-techniques (.001 Golden Ticket, .002 Silver Ticket, .003 Kerberoasting, .004 AS-REP Roasting), T1550, T1557, T1552, T1555, T1087.002, T1207; Groups G0016 (APT29), G0046 (FIN7), G0102 (Wizard Spider), G1015 (Scattered Spider); Software S0002 (Mimikatz), S0357 (Impacket), S0521 (BloodHound), S1072 (Rubeus); Campaign C0024 (SolarWinds Compromise).
- SpecterOps research and documentation: BloodHound and SharpHound documentation (collection methods, edge model, OpenGraph in current Community Edition); the Misconfiguration Manager knowledge base for Configuration Manager techniques (CRED, RELAY, and ELEVATE families); management point relay research (2025).
- Practitioner knowledge bases used as learning indexes: HackTricks Active Directory methodology; The Hacker Recipes (Active Directory sections); Secura research by Tom Tervoort on Timeroasting, Trustroasting, and computer spraying (MS-SNTP); Akamai research by Yuval Gordon on BadSuccessor (2025); Christopher Panayi's PXEthief research on SCCM task-sequence credentials; WSUSpect research (Black Hat USA 2015) for the historical WSUS-over-HTTP class.
- Vendor and government threat intelligence: Mandiant / Google Threat Intelligence reporting on FIN7; CrowdStrike adversary reporting; CISA joint advisory material on Scattered Spider; Huntress detection research on Timeroasting's extended authenticator form.
- Public repositories consulted as learning indexes only (behaviour and terminology; never copied text and never runtime dependencies): BloodHound / SharpHound, Impacket, Rubeus, and Certipy-class tooling documentation.

Contradictions and currency notes resolved during research:

- LDAP posture: older practitioner material describes unsigned LDAP and no channel binding as "the AD default" without qualification. That remains accurate for Windows Server 2022 and earlier, but Microsoft Learn documents that Windows Server 2025 new deployments require LDAP signing by default and default channel binding to "when supported". This file therefore conditions relay and LDAP claims on DC version and deployment type.
- AD CS numbering spillover: ESC numbering disputes (including whether an ESC12 exists) belong to the AD CS catalogue and are resolved there; this file cross-references AD CS only at the family level to avoid importing a numbering claim it does not own.
- "Shadow trust": the term has no Microsoft definition as a trust type. This file defines its two practitioner meanings explicitly (PAM shadow principals; undocumented trusts) rather than treating it as a protocol feature.
- Timeroasting value: some summaries imply any machine account can be cracked this way. The primary Secura research and follow-on detection work are clear that default random machine passwords are not crackable; the technique's value is against human-set, pre-staged, pre-Windows-2000, and trust-account passwords. This file states that limit wherever the technique appears.

Verified entry points:

- [BloodHound (SpecterOps)](https://github.com/SpecterOps/BloodHound)
- [SharpHound (BloodHoundAD)](https://github.com/BloodHoundAD/SharpHound)
- [T1003 OS Credential Dumping (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1003/)
- [T1550 Use Alternate Authentication Material (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1550/)
- [T1003.006 OS Credential Dumping: DCSync (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1003/006/)
- [T1558 Steal or Forge Kerberos Tickets (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1558/)
- [Windows LAPS overview (Microsoft Learn)](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview)
- [Kerberos authentication overview in Windows Server (Microsoft Learn)](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview)
- [KB5014754: Certificate-based authentication changes on Windows domain controllers (Microsoft)](https://support.microsoft.com/help/5014754)
- [Certified Pre-Owned: Abusing Active Directory Certificate Services (SpecterOps)](https://specterops.io/assets/resources/Certified_Pre-Owned.pdf)

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-active-directory - SCCM, relay and ADCS chain in one pass.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_ad.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py ad --help
```

Sinopsis: `usage: offensive_ad [-h] --host HOST [--dc DC] [--domain DOMAIN] [--user USER] [--password PASSWORD] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py ad --host 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py ad --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--host HOST` | DC atau site server |
| `--dc DC` | — |
| `--domain DOMAIN` | — |
| `--user USER` | — |
| `--password PASSWORD` | — |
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
