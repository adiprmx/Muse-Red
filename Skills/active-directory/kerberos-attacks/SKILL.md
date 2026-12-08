---
name: kerberos-attacks
description: Test Kerberos weaknesses including AS-REP roasting, Kerberoasting, ticket forgery, and delegation abuse to prove AD identity takeover in authorized engagements.
---
# Kerberos Attacks

Turn Kerberos protocol weaknesses, weak service credentials, and delegation misconfigurations into a single proved identity outcome, then stop.

## Overview

Kerberos is Active Directory's primary authentication protocol. A client asks a Key Distribution Center (KDC), running on domain controllers, for tickets. The Authentication Service issues a Ticket Granting Ticket (TGT) after pre-authentication, normally a timestamp encrypted with the user's long-term key. The Ticket Granting Service then issues service tickets for specific Service Principal Names (SPNs), encrypted with the target service account's key. Services trust tickets because only the KDC could have produced them.

Every major Kerberos attack exploits one of four trust assumptions:

1. Offline-verifiable material leaves the KDC. An AS-REP for an account without pre-authentication, and a service ticket for a Kerberoastable account, both contain material that can be attacked offline against a password dictionary without further contact with the domain.
2. A long-term key is the identity. Whoever holds an account's hash or AES key can request tickets as that account (pass-the-key, overpass-the-hash) or decrypt and forge tickets it should sign.
3. A forged ticket is believed. If the krbtgt key or a service key is known, a ticket built entirely offline can name any user, any group set, and any lifetime, and services will accept it.
4. Delegation moves identity between services. Unconstrained, constrained, and resource-based delegation each let one service act as a user to another service. Misconfigured delegation turns a single service compromise into impersonation of its users, including administrators who connect to that service.

The tester's job is not to collect tickets. It is to prove, within the agreed scope, one clear outcome per finding: a recovered weak credential for a named account, a ticket accepted as a named target identity, or a delegated ticket obtained for a named user to a named service. Each outcome needs the precondition that made it possible stated plainly, so the client can remove that precondition.

Kerberos work is quiet compared with many network attacks, but it is not invisible. Roasting generates distinctive ticket requests, forged tickets create logon events without matching KDC issuance in some detection views, and delegation abuse creates S4U events. Plan evidence capture with the client's detection team where the engagement includes detection validation, and keep volumes low where it does not.

Terminology used consistently in this skill:

- AS-REQ / AS-REP: the initial exchange for a TGT.
- TGS-REQ / TGS-REP: the exchange for a service ticket.
- PA-ENC-TIMESTAMP: the usual pre-authentication proof.
- PAC: the authorization data inside tickets carrying group SIDs.
- Long-term key: the RC4 hash (NT hash) or AES128 / AES256 key derived from an account password.
- Encryption types: RC4 (etype 23) is weakest and fastest to attack offline; AES types (17 and 18) raise offline cost considerably.

## When to use

Use this skill when any of the following is true:

- The engagement scope includes Active Directory authentication and at least one domain credential, or unauthenticated network access to a domain controller is in scope for AS-REP testing.
- Enumeration shows user accounts with SPNs (Kerberoastable) or accounts flagged as not requiring Kerberos pre-authentication.
- Service accounts appear old, privileged, or likely to carry weak passwords, for example accounts in administrative groups with SPNs.
- A prior phase produced hashes, AES keys, or ticket material whose use as a Kerberos proof is in scope.
- Delegation fields are set on computer or service accounts: unconstrained, constrained to named services, or resource-based delegation configured on a target resource.
- The client asks about persistence or domain dominance paths, which in Kerberos terms means krbtgt key exposure and ticket forgery.
- A retest must confirm fixes: pre-authentication re-enabled, service account passwords rotated to long random values, AES enforced, or delegation removed or constrained.
- Detection validation is requested for roasting, forged tickets, or S4U delegation events.

Do not use this skill when:

- The only proof available would crack or use a real person's password outside the agreed account list.
- Ticket forgery would require a krbtgt hash that was obtained outside this engagement's authorized scope.
- The target is a production domain controller whose stability the client has not accepted being tested against directly.

## Authorization & scope

Record target, scope, and permission BEFORE any active step. Authorized use only.

Before sending any Kerberos request for test purposes, write down:

- Engagement identifier, client authorizer name and role, and the written permission covering Active Directory authentication testing.
- Forest, domains, and domain controllers in scope, including child domains and trusts that may be traversed. Note out-of-scope domains explicitly; a ticket path that crosses into them stops at the edge.
- Starting position: unauthenticated, a named test account, a set of recovered credentials from an earlier in-scope phase, or a foothold host. Record exactly which.
- Accounts that may be targeted for roasting and offline attack, and accounts that must never be targeted, such as real executives, break-glass accounts, or third-party service accounts.
- Whether offline password attack is permitted, on what hardware, with what wordlist scale, and for how long. Roasting without permission to attack the captured material is enumeration only.
- Whether ticket forgery is in scope at all, which key material may be used, which identity may be forged, and which single service the forged ticket may be presented to as proof.
- Whether delegation abuse proofs are in scope, which delegating service and which impersonated user and target service form the agreed triangle.
- Prohibited actions: no password spraying beyond agreed accounts, rates, and windows; no lockout-risk testing on production accounts; no use of a forged or delegated ticket to access business data, mail, or files unless that access is the agreed proof; no creation of persistence tickets beyond the proof lifetime agreed.
- Handling rules for hashes, keys, and tickets: all are secrets. Store encrypted, redact in reports, and destroy at the end as the client directs.
- Stop conditions: account lockouts beginning, KDC errors suggesting instability, a cracked credential for an out-of-scope account appearing in captured material, or any ticket accepted as an identity not on the agreed target list.

If offline attack, forgery, or delegation is not explicitly in scope, limit work to enumeration and configuration review and report those techniques as unproved hypotheses with their preconditions.

## Workflow

Phase 0 - Prepare and record

1. Confirm authorization and scope as described above.
2. Set up the evidence structure for requests, captured ticket material (redacted), cracked results, and acceptance proofs.
3. Record tester host, source IP, time synchronization source, and tool versions. Kerberos is time-sensitive; note clock skew.
4. Agree the proof outcome per technique before running it.

Phase 1 - Enumerate the Kerberos surface

5. Identify domain controllers and KDC reachability on port 88.
6. Enumerate user accounts that do not require pre-authentication.
7. Enumerate accounts with SPNs, excluding built-in machine accounts, and record their group memberships and password age.
8. Enumerate delegation: accounts trusted for delegation to any service, accounts constrained to specific services, and resources with resource-based delegation entries.
9. Record encryption types supported and offered per account where observable, and the domain functional level context.

Phase 2 - Prioritize targets

10. Rank Kerberoastable accounts by privilege first, password age second, and encryption type third (RC4 before AES).
11. Rank AS-REP roastable accounts by privilege; a roastable standard user is a foothold finding, a roastable privileged account is critical.
12. Select the smallest target set that proves the finding. Roasting every account in the domain is rarely necessary and increases detection noise and lockout-adjacent risk.
13. Re-confirm every selected account is on the permitted list.

Phase 3 - Roasting proofs (offline material)

14. Request AS-REPs only for selected accounts without pre-authentication, and service tickets only for selected SPNs.
15. Record request counts, timestamps, KDC used, and etypes returned.
16. Transfer captured material to the agreed offline attack location. Do not attack it on a domain-joined or client system unless agreed.
17. Run the offline attack within the agreed wordlist scale and time. Record rules, masks, and duration so the result is reproducible.
18. On a recovery, verify the credential once, minimally: confirm it authenticates as that account, then stop. Do not explore with it unless a next step was separately authorized.

Phase 4 - Credential-to-ticket proofs

19. Where hash or key material from an in-scope phase is to be proved, use it to request a TGT as its owner (pass-the-key or overpass-the-hash) for the single agreed confirmation.
20. Inspect the returned ticket: principal, groups in the PAC, encryption type, and lifetime. That inspection is the evidence.

Phase 5 - Forgery proofs (only if separately in scope)

21. Confirm the key material to be used was obtained in scope and is recorded by source, not by value, in the evidence log.
22. Build one forged ticket for the agreed identity, the agreed service (silver) or TGS (golden), and the agreed short lifetime.
23. Present it once to the agreed service and capture how the service identifies the caller.
24. Do not reuse the forged ticket elsewhere. Note its expiry and the krbtgt or service key rotation needed to invalidate the class.

Phase 6 - Delegation proofs

25. Identify the exact delegation configuration under test from directory data, not from tool labels alone.
26. Trigger or await the agreed user connection to the delegating service only if that interaction is authorized for that user; prefer dedicated test users for both ends of the proof.
27. Perform the S4U or resource-based exchange to obtain a ticket for the agreed user to the agreed target service.
28. Present that ticket once and capture the identity the target service records. Stop there.

Phase 7 - Cleanup

29. List every ticket, hash, and key artefact created or captured, and destroy or hand over per the handling rules.
30. Note credentials that must be rotated because they were proved weak or exposed, including krbtgt handling where forgery was proved, following the client's double-rotation procedure.
31. Confirm no test tickets remain in caches on shared tester hosts.

Phase 8 - Report

32. Write each result as Evidence, Finding, Path. Separate proved outcomes from enumerated-but-unproved exposure.

## Techniques

Tables name each variant, its conditions, its observable signals, and the edge cases that change the conclusion. Subsections group the techniques by family.

### Summary map

| Family | Technique | Starting position | Proved outcome |
|---|---|---|---|
| Roasting | AS-REP roasting | No creds or any user | Cracked account credential |
| Roasting | Kerberoasting | Any authenticated user | Cracked service credential |
| Roasting | Targeted Kerberoasting via write rights | Control over an account's SPN or password fields | Cracked target credential |
| Credential use | Pass-the-hash (Kerberos context) | Account NT hash | TGT as that account via RC4 key |
| Credential use | Overpass-the-hash / pass-the-key | NT hash or AES key | TGT with chosen etype |
| Credential use | Pass-the-ticket | Stolen ticket in cache | Session as ticket owner |
| Forgery | Golden ticket | krbtgt key | TGT as any user, any groups |
| Forgery | Silver ticket | Service account key | Service ticket, no KDC contact |
| Forgery | Diamond ticket | krbtgt key, plus a real request | Modified legitimate ticket, stealthier |
| Forgery | Sapphire ticket | krbtgt key, plus S4U2Self abuse | Ticket with a legitimate-looking PAC |
| Forgery-adjacent | Skeleton key concept | DC code execution | Any password accepted; out of pure Kerberos scope |
| Delegation | Unconstrained delegation abuse | Control of a delegated host | Captured TGTs of connecting users |
| Delegation | Constrained delegation (S4U) abuse | Delegating service key or ticket | Ticket as any user to allowed services |
| Delegation | Resource-based delegation abuse | Write to a resource's delegation attribute | Ticket as any user to that resource |
| Trust | Cross-domain / cross-forest ticket paths | Referral trust plus key material | Access across the trust boundary |

### Family A - AS-REP roasting

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Classic AS-REP roast | Account has do-not-require-preauth flag | AS-REP returned without a credential prompt | Flag may be a legacy leftover on a disabled account; check enabled state |
| Roast of privileged account | Same flag on an admin-group account | Same, with high-value group membership | Severity follows the account, not the technique |
| Partial roast set | A few accounts flagged in a large domain | Enumeration returns a short list | Short list can still contain the oldest, weakest passwords |

Detail:

- The KDC returns an AS-REP whose encrypted part is protected by the target account's long-term key. That material is attacked offline. No password is ever sent, and no lockout counter is touched by the offline phase.
- Enumeration of the flag is a configuration finding on its own. A recovered password is a separate, stronger finding. Report both layers distinctly.
- Accounts with AES-only keys raise offline cost sharply. Record the etype of each captured AS-REP; an RC4 result and an AES256 result are not equivalent exposure.
- Newer KDC behaviour and auditing can log these requests. Note the event IDs the client can hunt for in Defence notes.

### Family B - Kerberoasting

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Classic Kerberoast | Any authenticated user; target user account has an SPN | TGS-REP for the SPN with RC4 etype | Machine accounts rotate strong passwords; user SPNs are the real target set |
| AES Kerberoast | Same, but account enforces AES | TGS-REP with etype 17 or 18 | Slower offline attack; long random service passwords defeat it entirely |
| Downgrade request | Requester asks the KDC for RC4 explicitly | KDC honours the requested etype | If the account has an RC4 key available, the weakest etype wins |
| Targeted Kerberoast | Tester can write an SPN onto a target account, or set its password via write rights | New SPN appears, then a ticket is requestable | Requires a separate ACL finding; chain both findings in the path |
| AS-REP-assisted roast | Roasted standard user first, then roast from that foothold | Two-stage request pattern | Report as one path with two credential steps |

Detail:

- Any authenticated user can request a service ticket for any SPN. The ticket's encrypted part uses the service account's key, which is exactly the offline attack material. Request volume is the main detection and noise consideration, so keep the set minimal.
- Password age is a strong predictor: a service account whose password predates current length policy, and that sits in a privileged group, is the classic domain-takeover step.
- Group Managed Service Accounts (gMSA) defeat this family in practice because their long, automatically rotated passwords are not crackable. Record gMSA use as a positive control where present.
- A ticket that does not crack within the agreed attack budget is still exposure evidence, but it must be reported as unproved credential recovery, with the budget stated, not as a compromise.

### Family C - Kerberos password attacks

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Kerberos password spraying | List of likely passwords, many accounts, via AS-REQ | Repeated pre-auth failures spread across accounts | Lockout policy applies; spraying must respect agreed rate and window |
| Single-account brute force | One high-value account, online guessing | Dense failures on one account | Almost always out of scope on production due to lockout; prefer offline paths |
| User enumeration via AS-REQ | KDC responses differ for valid vs invalid users | Distinct error codes for unknown principal vs wrong password | Information finding only; feeds spraying target lists |

Detail:

- Online Kerberos guessing interacts with lockout policy exactly as other logon guessing does. Agree accounts, passwords per account, and observation windows in Phase 0, and stop at the first lockout.
- Prefer one password against many accounts over many passwords against one account, and never spray privileged or break-glass accounts unless they are named in scope.

### Family D - Using stolen key material

| Variant | Material needed | What is requested or used | Signal in evidence |
|---|---|---|---|
| Pass-the-hash (NTLM-adjacent, Kerberos use) | NT hash | Hash used as the RC4 key in an AS-REQ | TGT issued with etype 23 |
| Overpass-the-hash | NT hash | AS-REQ with pre-auth built from the hash | TGT obtained without knowing the plaintext password |
| Pass-the-key | AES128 or AES256 key | AS-REQ using that AES key | TGT with etype 17 or 18; survives RC4 disablement |
| Pass-the-ticket | A valid TGT or service ticket | Ticket imported into the tester's cache and presented | Service accepts a ticket the tester never requested from the KDC in this session |
| Ticket reuse after password change | Old ticket still within lifetime | Presentation of a pre-change ticket | Works until expiry; a lifetime and revocation lesson, not a key compromise |

Detail:

- These are proof techniques for material obtained in an earlier in-scope phase. Their finding belongs partly to that earlier phase (how the material was exposed) and partly here (what it unlocks). Cross-reference, do not double-count severity.
- RC4 disablement in a domain changes which variants still work. Record which etypes the KDC accepted during the proof.
- Pass-the-ticket proofs should use a ticket belonging to a test account or an account named in scope, exported from a host the engagement already controls. Do not harvest tickets from a real user's workstation outside scope.

### Family E - Ticket forgery

| Variant | Key required | Ticket built | KDC contact | Detection note |
|---|---|---|---|---|
| Golden ticket | krbtgt hash or AES key | TGT for any user with any PAC | None to build; used normally after | Ticket lifetimes and group sets that match no real account stand out |
| Silver ticket | Target service account key | Service ticket for one SPN | None at all | Service-side logon with no corresponding TGS request on the DC |
| Diamond ticket | krbtgt key | A real TGT is requested, then its PAC is modified and re-signed | Yes, a legitimate request first | Blends with real issuance; harder to spot than a golden ticket |
| Sapphire ticket | krbtgt key | A legitimate PAC is obtained via S4U2Self, then copied into a forged ticket | Yes | PAC contents are entirely legitimate for the impersonated user |

Detail:

- Forgery is a proof about key exposure, not a protocol break. The protocol is working as designed for whoever holds the keys. Frame findings that way: the root cause is how krbtgt or service keys were reachable, and the fix is key rotation plus tiering.
- Golden ticket proofs: forge for the agreed test or target identity with a modest lifetime, present once, and state in the report that only a double rotation of the krbtgt account invalidates the class of forged tickets, and that a single rotation is insufficient because the previous key remains accepted.
- Silver ticket proofs need no domain controller contact to build, which is their stealth property and also their limit: they affect one service, and rotating that service account's password twice invalidates them.
- Keep forged group sets realistic in proofs. Adding every privileged group makes the point crudely and creates noisy artefacts; matching the target identity's real groups proves the same acceptance with cleaner evidence.
- Skeleton key is not a ticket forgery: it patches a domain controller so any password works. It requires code execution on the DC and belongs to a DC-compromise finding. Name it only to keep it out of this skill's proof set.

### Family F - Delegation abuse

| Variant | Configuration signal | Abuse step | Proved outcome |
|---|---|---|---|
| Unconstrained delegation | Account trusted for delegation to any service | User connects to the host; their TGT lands in its memory; host controller reuses it | Ticket use as the connecting user, up to domain admin if an admin connects |
| Constrained delegation, protocol transition | Service allowed to delegate to named services, with S4U2Self permitted | Holder of the service key requests a ticket as any user to an allowed service | Access to the allowed service as a privileged user |
| Constrained delegation, Kerberos-only | Same, without protocol transition | Requires a user ticket to extend via S4U2Proxy | Narrower; still abusable with a captured forwardable ticket |
| RBCD | Resource's msDS-AllowedToActOnBehalfOfOtherIdentity lists an attacker-controlled account | Controlled account performs S4U to itself-as-resource as any user | Access to that resource as any user, commonly its local admin context |
| RBCD via machine account creation | Testers can create machine accounts (default quota allows it) and write the target resource attribute | Create a machine account, set it in the attribute, then S4U | Same as RBCD, with account creation as an extra precondition |
| Delegation to a sensitive service | Allowed services list includes LDAP, CIFS, or HTTP on a DC or tier-zero host | S4U ticket for that SPN as an admin user | Tier-zero service access from a mid-tier service compromise |

Detail:

- Unconstrained delegation is the oldest and broadest form. Any user who authenticates to that host delegates their full identity. The classic proof pairs it with a coercion primitive that makes a domain controller machine account connect, but coercion of a real DC needs separate authorization, exactly as in relay proofs.
- Constrained delegation proofs hinge on the allowed services list. Read the actual SPN list from the directory. A list containing only a low-value web service and a list containing LDAP on a domain controller are different findings with the same label.
- Protocol transition matters: with it, the delegating service needs only its own key to impersonate anyone. Without it, an existing user ticket is required, which changes the preconditions.
- RBCD shifts control to the resource side. The security question is who can write the delegation attribute on the resource. Generic write, write-property, or ownership rights held by non-admins on computer objects are the enabling ACL finding, and they should be reported alongside the delegation proof.
- Accounts flagged as sensitive and not allowed for delegation are a mitigating control for the highest-value users. Check the flag on privileged test accounts and record it as a positive or negative control, but note it does not protect machine accounts the same way and does not fix RBCD against services.
- Delegation chains can cross services: a ticket to one allowed service can become the input to the next hop where that service also delegates. Map the chain on paper first; prove only the hops in scope.

### Family G - Trust and cross-realm paths

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Child-to-parent path | Key material for the trust or a child krbtgt-adjacent account, plus SID filtering state | Referral ticket accepted in the parent domain | SID filtering quarantines many forged SIDs; record its state |
| Cross-forest ticket use | Forest trust with selective authentication settings | Ticket accepted only for allowed services | Selective authentication limits which services accept foreign principals |
| Extra SIDs in PAC | Forged or abused ticket carries SIDs from another domain | PAC contains foreign privileged SIDs | Modern DCs filter these; patch and configuration decide |
| Trust account key reuse | Inter-domain trust key recovered | Forged referral tickets | Rotation of trust keys is the remediation, rarely tested |

Detail:

- Trust paths are configuration-dependent to a degree that forbids generic claims. Every cross-domain proof must name the trust type, direction, SID filtering state, and selective authentication state observed in this environment.
- Stop at the scope boundary of the trust. Acceptance in an out-of-scope domain is recorded as a risk statement, not pursued as a proof, unless that domain is added to scope in writing.

### Enumeration signals reference

| Observation | Likely meaning | Next check |
|---|---|---|
| AS-REP returned with no credential | Pre-authentication disabled on that account | Account privilege and password age |
| Many user accounts with SPNs | Kerberoastable population is large | Group membership and password age per account |
| RC4 etype returned by default | Weak etype still enabled | Whether AES keys exist for the account |
| Delegation fields set on a server | Delegation family applies | Allowed services list and who can write it |
| msDS-AllowedToAct entries present | RBCD already configured | Whether the listed accounts are legitimate services |
| Very long ticket lifetimes in policy | Forgery and reuse windows are long | Domain Kerberos policy values |

## Tooling

Use tools by capability, record exact versions in evidence, and never invent local paths or prebuilt scripts.

Terminal and protocol basics:

- A tester host with Kerberos client tooling, correct DNS for the domain, and synchronized time. Record the skew; five minutes of skew breaks proofs and creates misleading failures.
- Standard LDAP query tooling for SPNs, delegation fields, account flags, group membership, password age, and ACL review.

Impacket concepts:

- GetNPUsers style action: request AS-REPs for accounts without pre-authentication and save the crackable material.
- GetUserSPNs style action: request service tickets for SPN accounts and save them in a crack-ready format, with etype recorded.
- GetTGT and ticket-request actions: obtain a TGT from a password, hash, or AES key (overpass-the-hash and pass-the-key proofs).
- Ticketer style action: build golden or silver tickets from key material, with chosen user, groups, and lifetime.
- Ticket inspection and cache tools: read ticket contents, convert formats, and place a ticket into the tester's cache for a pass-the-ticket proof.
- S4U helpers in the library: perform S4U2Self and S4U2Proxy exchanges for constrained and resource-based delegation proofs.

Rubeus concepts (Windows tester host):

- AS-REP roasting and Kerberoasting request actions, with etype selection and per-account targeting.
- AskTGT actions from password, hash, or AES key, and ticket display to evidence principal, PAC groups, and lifetime.
- Pass-the-ticket import into the Windows logon session cache.
- S4U actions for constrained delegation and RBCD proofs from the Windows side, where the proof must match a Windows service path.
- Golden and silver ticket creation where a Windows-side proof is required, using the same key-handling rules.

Certipy concepts:

- Certificate-to-Kerberos crossover: where an engagement also holds a certificate for an account, use it to obtain that account's ticket or key material through PKINIT and the related key-recovery technique, and record the crossover as its own path step. This is the bridge between certificate abuse and Kerberos proofs.

Offline attack tooling concepts:

- A GPU or CPU password recovery tool run only on the agreed attack host, with the mode matched to the captured etype (RC4 modes are fast; AES modes are orders of magnitude slower).
- Curated wordlists and rules sized to the agreed budget. Record list identity, rule set, and runtime for every result, cracked or not, so the client can judge password strength claims honestly.

Native tooling:

- Windows Kerberos cache listing to show which tickets a session actually holds before and after a proof.
- Domain controller security event logs: AS-REQ and TGS-REQ events, ticket encryption types, and S4U events, supplied by the client or read where in scope, for timeline corroboration.

Rules for all tooling:

- Keep request volumes minimal and deliberate. A roasting run is a set of named accounts, not a domain-wide sweep by default.
- Redact hashes, keys, and ticket files in shared output. The full material lives only in the protected evidence store.
- One tool's label for a ticket or account is a hypothesis. Confirm principal, groups, and etype by inspecting the ticket itself.

## Evidence & reporting

Structure every Kerberos result as Evidence, Finding, Path.

Evidence:

- Enumeration records: account name, flags (pre-authentication not required), SPNs, group memberships, password last-set date, and delegation fields, each with its directory source.
- Request records: technique, target account or SPN, KDC used, timestamp, etype returned, and request count.
- Offline attack record: material type and etype, tool and version, wordlist and rules identity, runtime, and outcome. For a recovery, record that the credential was verified once as that account. Never put the recovered plaintext in the report body; reference it through the client's secret-handling channel.
- Ticket inspection output for credential-use, forgery, and delegation proofs: principal, PAC groups, service, lifetime, and etype, with key material referenced by source, never by value.
- Acceptance proof: the service-side or DC-side record showing which identity the presented ticket was accepted as, with timestamp.

Finding:

- One sentence naming the precondition and the proved outcome. Example pattern: a service account in a privileged group has an SPN and a password unchanged for several years, so any domain user can obtain offline-crackable ticket material and recover a privileged credential (Kerberoasting).
- Severity tied to the proved identity: cracked privileged service credential, forged ticket accepted as a named admin, or delegated ticket accepted by a named tier-zero service.
- Exposure without proof, such as a roastable account whose material did not crack in budget, is a separate, lower finding with the attack budget stated.

Path:

- Step-by-step chain from the starting position to the proved identity, each step referencing its evidence item.
- Preconditions per step: flags, SPNs, keys, ACLs, delegation entries, trust settings. The client should see which single change breaks the chain.
- Where a path chains techniques, for example AS-REP roast to a foothold, then Kerberoast to a service account, then delegation to a tier-zero service, number each credential step and keep each step's proof distinct.

Report hygiene:

- Include a rotation list: every credential proved weak or exposed, every service key behind a silver ticket proof, and krbtgt where a golden, diamond, or sapphire proof was performed, with the note that krbtgt requires two rotations to invalidate forged tickets.
- State which families were reviewed and found safe, with evidence, for example domains where no account lacks pre-authentication.
- Never include hashes, AES keys, ticket files, or recovered passwords as report attachments.

## Defence notes

For the client's remediation and for retest criteria:

- Require Kerberos pre-authentication on every account. Audit the do-not-require flag regularly; there is almost no modern reason for it to be set.
- Replace user service accounts with group managed service accounts. Where that is impossible, set service passwords to long random values, rotate them, and remove service accounts from privileged groups they do not strictly need.
- Enforce AES for Kerberos and disable RC4 where the estate allows, so captured material costs far more to attack and RC4-key attacks stop working.
- Reduce the SPN population on user accounts. Every SPN on a user account is offline attack surface offered to any domain user.
- Remove unconstrained delegation everywhere. Replace it with constrained delegation to the smallest SPN list, or resource-based delegation owned by the resource's administrators.
- Audit who can write delegation attributes, SPNs, and password fields on computer and service accounts; those write rights are delegation and roasting preconditions.
- Mark privileged accounts as sensitive and not allowed for delegation, and place tier-zero accounts in a protected group so their tickets and hashes are harder to harvest.
- Protect krbtgt as the domain's master secret: tier-zero handling, a documented double-rotation procedure, and rotation after any suspected DC or backup compromise. Rotate service account keys the same way after silver ticket exposure.
- Shorten maximum ticket lifetimes in Kerberos policy to shrink forgery and ticket-reuse windows, balanced against usability.
- Monitor for: bursts of TGS requests for SPN accounts, AS-REQs without pre-authentication, RC4 ticket requests in an AES estate, tickets with unusual lifetimes or group sets, S4U2Self requests by services for privileged users, and service logons with no matching TGS issuance.
- Keep domain controllers patched so PAC validation, SID filtering, and strong mapping behaviours are current, and verify SID filtering and selective authentication on trusts.
- Hunt proactively: periodically request tickets for your own SPN accounts and test them against current cracking budgets, and alert on any new account gaining an SPN or a delegation setting.

## Common mistakes

- Roasting every account in the domain when three named accounts would prove the finding, creating noise and needless exposure.
- Reporting a roastable account as a compromised account when the material did not crack within the agreed budget.
- Putting a recovered password, hash, or AES key in the report body, a ticket, or a chat message.
- Forgetting etype: treating an AES256 capture as equal to RC4, or claiming pass-the-hash will work after RC4 is disabled.
- Ignoring password age and group membership, so a low-value roast target is reported with the same severity as a privileged one.
- Forging a golden ticket with unrealistic groups and lifetime, then claiming stealth, when the proof only shows acceptance.
- Telling the client to rotate krbtgt once. One rotation leaves the previous key valid for forged tickets; two are required.
- Claiming a silver ticket affects the whole domain when it is scoped to one service and one service key.
- Testing constrained delegation from the label alone without reading the actual allowed SPN list and transition setting.
- Missing RBCD because only the delegating side was reviewed and the resource-side attribute and its writers were never checked.
- Coercing a domain controller to feed an unconstrained delegation proof without separate authorization for that host.
- Spraying passwords without an agreed account list, rate, and lockout stop condition.
- Harvesting tickets from a real user's workstation that was not in scope for a pass-the-ticket proof.
- Letting clock skew fail a proof, then reporting the technique as not working instead of fixing time and retesting once.
- Stopping at enumeration and never performing the single agreed proof, leaving every Kerberos finding as speculation.

## Self-check

Before closing a Kerberos assessment, confirm each item:

- [ ] Authorization, in-scope domains and DCs, permitted target accounts, and prohibited accounts were recorded first.
- [ ] Offline attack permission, budget, wordlist scale, and host were agreed before any material was attacked.
- [ ] Forgery and delegation proofs were separately authorized, with named identities and named services.
- [ ] Accounts without pre-authentication were enumerated and each was checked for enabled state and privilege.
- [ ] SPN accounts were enumerated with groups and password age.
- [ ] Delegation was enumerated in all three forms, including the resource-side attribute and its writers.
- [ ] Roasting request sets were minimal, named, and in scope.
- [ ] Etypes were recorded for every captured item and proof.
- [ ] Cracked credentials were verified once and not explored beyond the agreed next step.
- [ ] Forged tickets used agreed identities, services, and short lifetimes, and were presented once each.
- [ ] Delegation proofs used test users where possible and stopped at the single acceptance proof.
- [ ] No spraying occurred outside the agreed list, rate, and window, and work stopped at the first lockout sign.
- [ ] Findings are written as Evidence, Finding, Path.
- [ ] Proved outcomes are separated from enumerated exposure.
- [ ] A rotation list is included, with double krbtgt rotation stated where forgery was proved.
- [ ] Hashes, keys, tickets, and recovered passwords never appear in the report body and were destroyed or handed over.
- [ ] Safe families are reported as reviewed and safe, with evidence.
