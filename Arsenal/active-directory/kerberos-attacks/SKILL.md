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

> **The principle:** The tester's job is not to collect tickets.

It is to prove, within the agreed scope, one clear outcome per finding: a recovered weak credential for a named account, a ticket accepted as a named target identity, or a delegated ticket obtained for a named user to a named service. Each outcome needs the precondition that made it possible stated plainly, so the client can remove that precondition.

Kerberos work is quiet compared with many network attacks, but it is not invisible. Roasting generates distinctive ticket requests, forged tickets create logon events without matching KDC issuance in some detection views, and delegation abuse creates S4U events. Plan evidence capture with the client's detection team where the engagement includes detection validation, and keep volumes low where it does not.

Terminology used consistently in this skill:

- AS-REQ / AS-REP: the initial exchange for a TGT.
- TGS-REQ / TGS-REP: the exchange for a service ticket.
- PA-ENC-TIMESTAMP: the usual pre-authentication proof.
- PAC: the authorization data inside tickets carrying group SIDs.
- Long-term key: the RC4 hash (NT hash) or AES128 / AES256 key derived from an account password.
- Encryption types: RC4 (etype 23) is weakest and fastest to attack offline; AES types (17 and 18) raise offline cost considerably.

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts the tester must hold before any request is sent:

- Protocol fluency: the tester can draw the AS exchange, the TGS exchange, and the AP exchange from memory, name every message (AS-REQ, AS-REP, TGS-REQ, TGS-REP, AP-REQ, AP-REP), and state which key encrypts each part. If that drawing is not possible, stop and study RFC 4120 first; every attack in this file is a consequence of those encryptions, not a tool feature.
- Key derivation fluency: the tester can explain how a password becomes a long-term key for each encryption type. For RC4 (etype 23) the key is the NT hash directly, with no salt and no iteration. For AES128 (etype 17) and AES256 (etype 18) under RFC 3962 the key is derived with PBKDF2 using 4,096 iterations and a salt formed from the realm and the principal name. That single difference explains almost all of the cracking economics in this file.
- PAC fluency: the tester knows the Privilege Attribute Certificate carries the user SID, group SIDs, and logon information inside the ticket authorization data, that it is signed with the service key and the krbtgt key, and that modern domain controllers validate those signatures. Forgery techniques differ mainly in how they obtain or preserve a valid PAC.
- Directory fluency: the tester can read, without tool translation, the attributes that decide every family below: `userAccountControl` flags (notably DONT_REQ_PREAUTH and TRUSTED_FOR_DELEGATION), `servicePrincipalName`, `msDS-AllowedToDelegateTo`, `msDS-AllowedToActOnBehalfOfOtherIdentity`, `msDS-SupportedEncryptionTypes`, `pwdLastSet`, and group membership. Tool labels are hypotheses; attribute values are evidence.
- Time and realm fluency: Kerberos tolerates only a small clock skew (five minutes by default). The tester records the time source of the tester host and of the KDC before blaming a technique for a failure with error KRB_AP_ERR_SKEW.
- Prior skills assumed: authenticated directory enumeration, credential handling discipline, and offline password-attack operation on an agreed host. This skill does not teach how the starting credential or hash was obtained; it proves what that material unlocks through Kerberos.

Core concept - the four exchanges an assessor must be able to read in a capture:

| Exchange | Request carries | Reply carries | Key that protects the prize |
|---|---|---|---|
| AS exchange | Principal name, pre-authentication data (usually PA-ENC-TIMESTAMP) | TGT plus a session key encrypted for the client | Client long-term key protects the session-key part; krbtgt key protects the TGT itself |
| TGS exchange | TGT, authenticator, target SPN | Service ticket plus a service session key | Client session key protects the session-key part; service account key protects the ticket itself |
| AP exchange | Service ticket, authenticator | Optional mutual-authentication reply | Service session key proves freshness; the service decrypts the ticket with its own key |
| S4U extensions | S4U2Self or S4U2Proxy request under MS-SFU | Service ticket for another user | Delegating service key authenticates the request; target service key protects the result |

Core concept - encryption types decide cost, not possibility:

| Etype | Name | Value in events | Key derivation | Offline-attack character |
|---|---|---|---|---|
| 23 | RC4-HMAC | 0x17 | NT hash used directly | Fastest known Kerberos offline target; GPU throughput in the hundreds of millions to billions of guesses per second depending on hardware and mode |
| 17 | AES128-CTS-HMAC-SHA1-96 | 0x11 | PBKDF2, 4,096 iterations, salted | Orders of magnitude slower than RC4 on identical hardware |
| 18 | AES256-CTS-HMAC-SHA1-96 | 0x12 | PBKDF2, 4,096 iterations, salted | Slowest of the three common types; still falls to genuinely weak passwords |
| 1, 3 | DES variants | 0x1, 0x3 | Legacy | Disabled by default since Windows 7 and Windows Server 2008 R2; any appearance is a finding |

Contradiction resolved during research for this file: published cracking-speed ratios for RC4 versus AES vary widely between sources (roughly 20x to 800x) because they mix different GPUs, different hashcat versions, and TGS-REP versus AS-REP modes. This file therefore states the direction and the mechanism (unsalted direct hash use versus salted iterated derivation) and requires the tester to record the measured rate on the actual attack host, rather than quoting any single published ratio as fact.

Outdated-technique flags applied throughout this file:

- DES-based Kerberos attacks are historical only. DES is disabled by default on supported Windows versions and is named here only so its appearance in logs is recognised as an anomaly.
- Unconstrained delegation as a default configuration is historical. It remains in estates as legacy configuration, which is why it is still tested, but no current Microsoft guidance recommends it for new designs.
- RC4-by-default assumptions are becoming outdated. Microsoft has publicly committed to moving domain controllers to AES-only defaults for accounts without an explicit encryption-type setting, with the transition described in its RC4 deprecation guidance tied to CVE-2026-20833 handling. Testers must record the actual etypes observed in this estate instead of assuming RC4 will be issued.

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

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Authorized use only.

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

> [!WARNING]
> If offline attack, forgery, or delegation is not explicitly in scope, limit work to enumeration and configuration review and report those techniques as unproved hypotheses with their preconditions.

## Workflow

```mermaid
flowchart TD
    A["1 · Prepare and record"] --> B["2 · Enumerate the Kerberos surface"] --> C["3 · Prioritize targets"] --> D["4 · Roasting proofs (offline material)"] --> E["5 · Credential-to-ticket proofs"] --> F["6 · Forgery proofs (only if separately in scope)"] --> G["7 · Delegation proofs"] --> H["8 · Cleanup"] --> I["9 · Report"]
```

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


Pre-proof sanity checklist (run immediately before Phase 3):

- Tester host time synchronised and skew recorded.
- Target list re-read from the scope record, not from memory or from a previous run's output.
- Attack host confirmed as the agreed host, with the agreed wordlist present and hashed or otherwise identified.
- Evidence store confirmed writable and access-controlled; no ticket material staged in shared folders.
- Detection-team notification sent where the engagement includes detection validation, with the agreed request volume stated.
- Stop conditions re-read aloud by the tester: lockout signs, out-of-scope identity acceptance, KDC instability.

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

### Worked walkthrough - from one low-privilege account to one proved service credential

This walkthrough is the canonical shape of a roasting engagement. Names are illustrative lab names; the sequence, checks, and stop points are the deliverable.

Starting position: one named standard domain account, in scope, with no administrative rights. Agreed proof: recover the credential of one named privileged service account, verify it once, and stop. Offline attack budget, wordlist identity, and attack host agreed in Phase 0.

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Resolve the domain controllers and confirm KDC reachability on port 88; record tester clock skew against a DC | DC list, skew measurement | Skew above two minutes: fix time first; do not interpret later failures until skew is small |
| 2 | Enumerate accounts with SPNs; exclude machine accounts; record groups and `pwdLastSet` for each user SPN account | SPN table with privilege and password age | If no user account carries an SPN, the Kerberoasting family is reported as reviewed with no target set; do not invent targets |
| 3 | Rank the set: privileged group membership first, oldest password second, weakest likely etype third; select the single agreed target | Ranking note naming the one selected account | If the top-ranked account is not on the permitted list, move to the next permitted account or stop; never substitute silently |
| 4 | Request one service ticket for the selected SPN; record the KDC, timestamp, and the etype returned | TGS-REQ record; etype value (for example 0x17 for RC4 or 0x12 for AES256) | An AES256 result changes the budget conversation before cracking starts; record it, do not request repeatedly hoping for RC4 |
| 5 | Transfer the captured material to the agreed offline host only; confirm no copy remains in shared locations | Transfer record with material referenced by target and etype, never by value | Any copy found outside the evidence store is a handling incident; record and remediate it before continuing |
| 6 | Run the offline attack with the agreed wordlist, rules, and duration; record tool, version, mode matched to the etype, and measured guesses per second | Attack record: mode, list, rules, runtime, measured rate, outcome | Budget exhausted with no recovery: the finding is exposure, not compromise; write it that way and stop this path |
| 7 | On recovery, verify the credential exactly once by requesting a TGT as that account; inspect principal and PAC groups in the returned ticket | Ticket inspection: principal, groups, etype, lifetime | Verification fails: the recovered candidate is wrong or the account state changed; record the failure, do not spray variants |
| 8 | Stop. Write Evidence, Finding, Path for the single proved credential; list the account on the rotation list | Finding record plus rotation entry | Any use beyond the single verification needs separate authorization; the walkthrough ends here by design |

What this walkthrough proves and does not prove:

- It proves one credential was recoverable within a stated budget from material any authenticated user could request. That is the finding.
- It does not prove the service itself is vulnerable, that other SPN accounts share the password, or that the recovered credential was ever used by an adversary. None of those claims may appear in the report.
- The same skeleton, with steps 2 to 4 replaced by the AS-REP request, is the AS-REP roasting walkthrough. The evidence discipline is identical; only the request type and the hashcat mode family differ.

A note on scope discipline for this walkthrough: the ranking step is where engagements most often drift, because the full SPN list is visible and testing all of it feels thorough. It is not thorough; it is noisy. The proved result from one well-chosen account, with its budget and etype recorded, is worth more to the client than fifty unproved captures, and it leaves the detection team a clean, attributable signal to validate against.

### Worked walkthrough - delegation proof with test users only

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Read the delegation configuration from directory attributes, not from a scanner label: delegating account, allowed SPN list, protocol-transition setting | Attribute export for the delegating account | Label and attributes disagree: attributes win; record the disagreement |
| 2 | Confirm both the impersonated user and the target service are the agreed test identities | Scope cross-check note | Any real administrator as the impersonated user: stop unless that exact identity was separately authorized |
| 3 | Perform the S4U2Self step to obtain a ticket to the delegating service as the test user, then the S4U2Proxy step toward the one allowed target SPN | Both ticket inspections, including Transited Services content | The KDC refuses: record the refusal code and the control that produced it; a refusal is a defence result, not a failed test |
| 4 | Present the resulting ticket once to the target service and capture the identity the service records | Service-side identity record with timestamp | Service records any other identity: stop and report the mismatch; do not retry with altered group sets |
| 5 | Destroy the proof tickets from caches and confirm removal | Cache listing after cleanup | Any ticket that cannot be removed is listed in the handover with its expiry |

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

### Family H - Protocol grounding: why each family works

Each family is restated here at protocol level so a finding can be explained to a directory engineer without naming any tool.

| Family | Protocol fact that creates the surface | What the KDC cannot know at decision time |
|---|---|---|
| AS-REP roasting (T1558.004) | When pre-authentication is not required, the KDC encrypts part of the AS-REP with the account key for any requester who names the account | Whether the requester knows the password; that is the point of the disabled check |
| Kerberoasting (T1558.003) | Any authenticated principal may request a service ticket for any SPN; the ticket is encrypted with the service account key by design | Whether the requester intends to use the service or to attack the ticket offline |
| Pass-the-ticket (T1550.003) | Services validate the ticket and authenticator, not the process or history that carried the ticket to them | Whether the presenter is the principal the ticket was issued to |
| Golden ticket (T1558.001) | A TGT is trusted because it is encrypted and signed with the krbtgt key | Whether the KDC ever issued that TGT; a correctly keyed forgery is indistinguishable at decryption time |
| Silver ticket (T1558.002) | A service ticket is trusted because it is encrypted with the service key; no KDC contact is needed to use it | Whether the TGS ever issued that ticket |
| Delegation abuse (T1550.002 family behaviour in ATT&CK cloud and enterprise mappings for S4U) | The KDC issues tickets for one principal to be used by another when directory attributes say that is allowed | Whether the business still needs that delegation; the attribute is the whole decision |
| Kerberos relay | An AP-REQ is accepted by a service that holds the SPN key when signing or channel binding is not enforced | Which network path delivered the AP-REQ; relay separates the connection target from the ticket target |

ATT&CK anchoring used in this file: T1558 is Steal or Forge Kerberos Tickets, with sub-techniques T1558.001 Golden Ticket, T1558.002 Silver Ticket, T1558.003 Kerberoasting, T1558.004 AS-REP Roasting, and T1558.005 Kerberos Cache Files in current ATT&CK versions. Pass-the-ticket is T1550.003 under Use Alternate Authentication Material. Testers must cite the sub-technique that matches the proved step, not the parent alone.

### Family I - Cracking economics and encryption-type realities

The offline phase is an economics question: keyspace size divided by measured guesses per second, bounded by the agreed budget. The table below states relationships, not universal speeds; the tester measures the real rate on the agreed host and records it.

| Material | Hashcat mode family (verify against the installed version) | Derivation cost per guess | Practical consequence |
|---|---|---|---|
| TGS-REP, RC4 (etype 23) | 13100 | One unsalted NT-hash computation path | Dictionary and rule attacks cover very large candidate sets inside a normal engagement budget |
| TGS-REP, AES128 (etype 17) | 19600 | PBKDF2 with 4,096 iterations, salted by realm and principal | The same candidate set costs orders of magnitude more time than RC4 |
| TGS-REP, AES256 (etype 18) | 19700 | PBKDF2 with 4,096 iterations, salted by realm and principal | Weakest passwords still fall; long random passwords are out of reach for any realistic budget |
| AS-REP, RC4 (etype 23) | 18200 | Unsalted path as above | Same economics as RC4 TGS material |
| AS-REP, AES types | 18200 family handling by prefix in current hashcat releases; verify locally | Salted iterated path | Record the exact build behaviour in evidence; do not assume mode numbers from memory |

Downgrade realities, stated precisely:

- A requester can ask the KDC to prefer RC4. The KDC can only honour that request if an RC4 key exists for the target account and policy allows RC4 issuance. Asking does not create a key.
- An account that has never had its password changed since AES keys were provisioned may hold both AES keys and an RC4 key. Rotating the password under an AES-only configuration is what removes the RC4 key from play; merely enabling AES does not.
- The `msDS-SupportedEncryptionTypes` value on the account, the domain policy for allowed encryption types, and the client offer all participate in the result. Evidence must record which of the three decided the observed etype when that can be determined.
- Tool options that harvest an RC4-formatted ticket through delegation tricks still depend on the KDC issuing RC4 for that account. Where the estate has moved to AES-only issuance, those tricks return AES material or fail; report the observed behaviour, not the tool documentation.
- Microsoft's published direction is to retire RC4 defaults: domain controllers will assume AES-SHA1 support for accounts without explicit settings, and RC4 should be disabled entirely where the estate allows. A retest in a migrated estate should expect roasting economics to worsen sharply for the attacker; that change is the remediation working, not a test failure.

Budget honesty rules:

| Situation | Correct report wording |
|---|---|
| Material cracked inside budget | Credential recovered, with budget, wordlist identity, and measured rate stated |
| Material not cracked inside budget | Material exposed and attacked for the stated budget without recovery; password strength beyond that budget is unproved |
| AES material not attempted because budget was sized for RC4 | Scope limitation stated plainly; no strength claim in either direction |
| Multiple accounts share one recovered password | Each account is listed; reuse is its own finding with its own evidence |

### Family J - S4U mechanics in depth

S4U (Service for User, MS-SFU) is the extension set behind constrained delegation and the sapphire ticket PAC source. Testers must distinguish the two steps because their preconditions differ.

| Step | Requester | What is requested | Result | Precondition that matters most |
|---|---|---|---|---|
| S4U2Self | A service, for itself | A service ticket to its own service, naming another user as the client | A ticket (typically not forwardable on its own) carrying that user's authorization data as the KDC computes it | The service account must be trusted for delegation in the relevant form, or the special user-to-user combination used by sapphire research applies |
| S4U2Proxy | A service holding a ticket for a user | A service ticket to a second service, presenting the first ticket as evidence | A ticket to the second service as that user | The second service must appear in the delegating account's allowed list, or the resource-side RBCD attribute must name the requester |
| S4U2Self with protocol transition | A service allowed to use any authentication protocol | Same as S4U2Self, but the user never presented a Kerberos ticket at all | The service can then chain into S4U2Proxy for any user | The protocol-transition flag is the difference between impersonating connecting users and impersonating anyone |
| S4U2Proxy without protocol transition | A service holding a forwardable user ticket | Same proxy step | Ticket to the allowed service as the connecting user only | A forwardable ticket must have been obtained legitimately first |

Edge cases that change conclusions:

- Bronze Bit (CVE-2020-17049): a KDC validation flaw in Kerberos Constrained Delegation allowed a compromised service to tamper with a ticket's forwardable flag handling so the KDC accepted a ticket that was not valid for delegation. Microsoft addressed it with the PerformTicketSignature enforcement progression in KB4598347 and related updates. On a fully patched estate with signature enforcement at its strictest setting, the historical variant must be reported as not applicable; on an estate with enforcement relaxed for compatibility, the precondition still exists and must be named. This is the model for handling all CVE-anchored variants: name the CVE, name the enforcement state observed, and conclude from the state, not from the CVE's existence.
- The forwardable flag: S4U2Proxy output handling has historically produced forwardable tickets in paths where the input was not forwardable, which is one reason RBCD chains remain powerful after NTLM is removed. Record the flags on every proof ticket; flags are evidence.
- User-to-user (U2U) authentication combined with S4U2Self is the documented route by which sapphire research obtains a genuine PAC for a target user. The PAC is genuine because the KDC built it; only its placement into a different ticket is forged. Detection that inspects PAC contents alone therefore cannot see a sapphire ticket; detection must correlate ticket issuance.
- Accounts marked sensitive (NOT_DELEGATED) and members of Protected Users are refused in delegation paths. A refusal for those accounts is the control working. The same refusal does not extend automatically to machine accounts, which is why coerced machine-account authentication remains the classic unconstrained-delegation escalation.

### Family K - Kerberos relay: research status, stated honestly

Kerberos relay is real but narrower than NTLM relay, and this file separates the proven shapes from the folklore.

| Shape | Status | Mechanism in one line | Hard limit |
|---|---|---|---|
| Local relay for privilege escalation (KrbRelay and KrbRelayUp class) | Proven in the wild and in labs; widely documented since 2022 | A local coercion path makes a privileged local service authenticate with the machine account to an attacker listener, which relays the AP-REQ to a target such as LDAP on a domain controller where signing is not enforced | Requires a domain-joined host, a suitable local coercion primitive, and a target that does not enforce signing or channel binding |
| Network relay with DNS steering (krbrelayx with mitm6 class positioning) | Proven in labs and documented by multiple independent researchers | The attacker influences name resolution so a victim requests a ticket for a chosen SPN but delivers the AP-REQ to the attacker, who relays it to the real service | The target is fixed by the SPN inside the ticket before relay begins; the attacker cannot retarget after capture the way NTLM relay allows |
| Cross-service relay under one account | Proven where services share one account key | A ticket for one service class (for example HTTP) is accepted by another service class (for example CIFS) because both SPNs belong to the same account and the receiving service does not strictly verify the service class | Fails where the services run under different accounts or where SPN verification is enforced |
| Relay to AD CS web enrollment | Proven in labs; a standard relay target in current research | A relayed machine-account AP-REQ obtains a certificate the attacker then uses for authentication as that machine | Extended Protection for Authentication on the enrollment endpoint, or requiring HTTPS with channel binding, breaks this target |
| General internet-style Kerberos relay to arbitrary hosts | Not established | No credible public research shows arbitrary cross-host retargeting equivalent to classic NTLM relay | The ticket's encryption under the target account key is the structural barrier; do not claim this capability in a report |

Rules for relay proofs in an assessment:

- Name the coercion or steering primitive separately from the relay. Each needs its own authorization; coercing a domain controller is never implied by relay scope.
- Name the target's signing and channel-binding state before the proof. A relay that succeeds only because LDAP signing is not enforced is a finding about that enforcement state, chained with the relay.
- A relay proof ends at the single agreed action on the target (for example, reading back one test delegation value the tester just set). Harvesting credentials or writing persistence through a relayed session needs separate scope.

### Family L - FAST, armoring, authentication policies, and silos: effects on every family

Kerberos FAST (Flexible Authentication Secure Tunneling, RFC 6113), exposed in Windows as Kerberos armoring, wraps the AS and TGS exchanges in a tunnel keyed by the machine's TGT. Its effects are specific, and overstating them is a reporting error.

| Control | What it actually does | Families affected | What it does not do |
|---|---|---|---|
| Kerberos armoring (FAST), KDC and client policies set to supported | Protects pre-authentication data inside the armored tunnel and enables claims and compound authentication | Raises the cost of offline attacks against captured pre-authentication exchanges; enables device restrictions in authentication policies | Does not fix AS-REP roasting (accounts without pre-authentication remain a configuration error), does not strengthen a weak service password against Kerberoasting, and does not invalidate forged tickets |
| Armoring required (fail unarmored requests) | KDC refuses unarmored AS requests from in-scope clients | Blocks legacy clients and some tooling paths that cannot armor | Breaks clients that cannot support FAST; rollout must be staged through the supported mode first |
| Kerberos authentication policies | Per-account TGT lifetime, and conditions on where and how an account may authenticate | Shrinks reuse windows for stolen tickets; restricts tier-zero accounts to privileged access workstations when combined with armoring | Policies without armoring cannot enforce device conditions with the same strength |
| Authentication policy silos | Groups of users, computers, and managed service accounts sharing one policy set | Contains tier-zero identities as a set rather than account by account | Audit mode (events in the Authentication log family for audit versus enforcement) proves nothing until enforcement is on; record which mode was observed |
| Protected Users group | Members cannot use NTLM, DES, or RC4, cannot be delegated, and receive short (four-hour) TGTs | Blocks delegation impersonation of members and weakens pass-the-ticket value for their tickets | Must never contain service or computer accounts; their authentication breaks by design, so membership lists need review before citing this control as missing |
| Credential Guard | Isolates derived credentials and tickets from the normal operating system on supported hosts | Reduces ticket and key theft from LSASS on member hosts | Does not run on domain controllers and does not help a host class it is not deployed to |

Detection-relevant FAST facts: an armored AS exchange shows pre-authentication type 138 in event 4768 in current Microsoft documentation and practitioner references. Absence of armoring in an estate that claims to require it is itself a configuration finding.

### Family M - Detection engineering reference

All events below are written on domain controllers. A detection claim requires the audit subcategories to be enabled: Audit Kerberos Authentication Service and Audit Kerberos Service Ticket Operations, each for success and failure.

| Event | Meaning | Fields that carry the signal | Attack signal to hunt |
|---|---|---|---|
| 4768 | TGT requested (AS exchange result) | Pre-Authentication Type, Ticket Encryption Type, Client Address, Result Code, target account | Pre-Authentication Type 0 against a user account (AS-REP roasting exposure); bursts of failures for enumeration; armoring type 138 presence or absence |
| 4769 | Service ticket requested (TGS exchange result) | Service Name, Ticket Encryption Type, Client Address, Transited Services | Ticket Encryption Type 0x17 (RC4) for an account that holds AES keys (downgrade or roasting); one requester asking for many distinct SPNs in a short window; Transited Services entries showing S4U delegation hops |
| 4771 | Pre-authentication failed | Failure Code (0x18 is a wrong-password class result), Client Address, target account | Password spraying and guessing patterns spread across accounts from one source |
| 4770 | Service ticket renewed | Ticket Encryption Type, Client Address | Renewal patterns inconsistent with the claimed client; long-lived reuse |
| 4624 and 4672 (member and DC) | Logon and special-privilege assignment | Logon type, account, privileges assigned | Service logon with no preceding matching 4769 on any DC (silver ticket indicator); privilege sets that match no real group membership (forgery indicator) |
| 5136 | Directory object modified | Attribute name, old and new value where logged | Writes to delegation attributes, SPN additions to user objects (targeted Kerberoasting setup), and encryption-type changes |
| 4662 | Directory operation with replication rights | Access mask, subject | DCSync-class operations that supply krbtgt material; the upstream event for forgery findings |

Newer Windows Server builds add fields to 4768 and 4769 that record the account's supported encryption types and available keys, which makes RC4 anomaly detection substantially more precise. Testers validating detections must record the DC operating system level, because the available fields differ.

Forged-ticket detection, stated without folklore:

| Ticket class | Most reliable observable | Why weaker signals fail |
|---|---|---|
| Golden | Service tickets in use whose preceding TGT issuance cannot be found, or TGT lifetimes and flag sets outside domain policy | PAC content alone looks plausible because the forger chooses it |
| Silver | A service logon with no corresponding 4769 anywhere in the estate for that service and time window | The ticket never touches a KDC in use, so KDC-only monitoring is blind by construction |
| Diamond | Correlation failure between the genuine 4768 (which exists) and the authorization data later presented; requires PAC-aware inspection or anomaly rules on group changes between issuance and use | A genuine issuance event exists, so presence-of-4768 checks pass |
| Sapphire | Same correlation problem as diamond, harder: the PAC itself is genuine for the impersonated user | PAC inspection passes completely; only ticket-to-PAC pairing and issuance correlation can help, which is why vendor research frames sapphire as the stealthiest class |

### Family N - PKINIT and certificate crossover

Where an engagement also covers certificate services, Kerberos and certificates meet at PKINIT (RFC 4556), the Kerberos pre-authentication mechanism that uses an X.509 certificate instead of a password.

| Path | Condition | Kerberos result | Evidence note |
|---|---|---|---|
| Certificate logon via PKINIT | Tester holds a certificate that maps to an account under the domain's mapping rules | TGT issued for the certificate's account without any password | Record the mapping rule that matched (issuer and subject or SAN forms), not only the tool output |
| Key recovery after certificate authentication (the NTAuth and shadow-credential class of techniques in current research) | The certificate path yields the account's NT hash or permits setting key credentials on the account | The recovered key feeds Family D proofs (overpass-the-hash, pass-the-key) | Report the certificate step and the Kerberos step as two findings chained in one path; neither alone is the full path |
| Strong versus weak mapping | Mapping enforcement level on domain controllers after the 2022 certificate-mapping updates (KB5014754 line) | Weak mapping may accept certificates that strong mapping refuses | Record the enforcement mode observed on the DCs; conclusions do not transfer between modes |
| Machine certificate paths | Computer account certificates used for device authentication | TGT for the computer account, which then feeds delegation and relay preconditions | Computer-account results must not be reported as user compromise |

Rules: certificate material is handled under the same secret rules as keys. A certificate obtained for a test account proves the mapping; presenting it for a real privileged account needs that account named in scope.

### Family O - Ticket lifetime, renewal, and revocation realities

| Property | Default behaviour (verify in this estate) | Attack relevance | Test action |
|---|---|---|---|
| Maximum TGT lifetime | Commonly 10 hours under default domain policy | Bounds pass-the-ticket and forgery usefulness per ticket, not per key | Read the domain Kerberos policy values and record them; never assume defaults |
| Maximum service ticket lifetime | Commonly aligned with TGT lifetime | Long windows reward ticket theft from busy hosts | Compare policy against the client's stated intent |
| Renewal window | TGTs are commonly renewable for up to 7 days by default | A stolen renewable TGT outlives its initial lifetime substantially | Inspect the renewable flag and end-time fields on proof tickets |
| Revocation | Kerberos has no per-ticket revocation list in classic AD deployments | Disabling an account does not instantly kill already-issued tickets for every service | State the residual window honestly in findings; do not promise instant containment |
| krbtgt rotation effect | New TGTs use the new key; the previous key remains accepted for validation until the second rotation | One rotation leaves forged-TGT validation possible with the previous key | The rotation list in the report must say two rotations, with the lifetime interval between them |

### Family P - Enumeration depth: what to collect before any proof

| Attribute or signal | Where it is read | Why it decides a family |
|---|---|---|
| `userAccountControl` DONT_REQ_PREAUTH bit | Target user object | AS-REP roasting exists only where this bit is set on an enabled account |
| `userAccountControl` TRUSTED_FOR_DELEGATION bit | Delegating computer or service object | Unconstrained delegation population |
| `userAccountControl` NOT_DELEGATED bit | Privileged user objects | Delegation refusal control; its absence on admins is a finding |
| `servicePrincipalName` set | Any account | Kerberoasting target set and relay SPN steering surface |
| `msDS-AllowedToDelegateTo` | Delegating service object | Constrained delegation target list |
| `msDS-AllowedToActOnBehalfOfOtherIdentity` | Resource object (security descriptor form) | RBCD population; must be decoded, not string-matched |
| `msDS-SupportedEncryptionTypes` | User, computer, and krbtgt objects | Which etypes the KDC may issue for that account |
| `pwdLastSet` and password policy for the account's scope | User object and policy | Roasting priority and strength inference (age only, never proof) |
| MachineAccountQuota (`ms-DS-MachineAccountQuota`) | Domain object | Whether standard users can create the machine accounts RBCD chains commonly need; the documented default is 10 |
| Trust attributes and SID filtering state | Trust objects and forest configuration | Whether cross-domain ticket paths are plausible at all |

### Family Q - KDC error codes the tester must read correctly

A failed request is data. The result code in the KRB-ERROR and in event 4768 decides whether a technique failed, a precondition was absent, or the test itself was malformed.

| Result code | Name | Meaning for the tester |
|---|---|---|
| 0x6 | KDC_ERR_C_PRINCIPAL_UNKNOWN | The named principal does not exist; enumeration signal, not a password result |
| 0x12 | KDC_ERR_CLIENT_REVOKED | Account disabled, locked, or otherwise revoked in KDC terms; stop targeting it |
| 0x18 | KDC_ERR_PREAUTH_FAILED | Pre-authentication data was wrong; the normal wrong-password result in AS exchanges and the spraying signal in 4771 |
| 0x25 | KDC_ERR_PREAUTH_REQUIRED | The KDC requires additional pre-authentication; expected when probing accounts that do require it |
| 0x2C | KDC_ERR_ETYPE_NOSUPP (unsupported encryption type class) | The offered etype set and the account or KDC supported set do not intersect; an encryption-policy result, not a credential result |
| 0x21 (33 decimal in some listings) | KRB_AP_ERR_SKEW class clock errors appear as skew-specific codes in AP exchanges | Fix time synchronisation and retest once before drawing any conclusion |
| 0x3C | KDC_ERR_GENERIC class | Catch-all; record the full error and the DC build before interpreting |
| 0x44 | KDC_ERR_WRONG_REALM class results in cross-realm attempts | Realm or trust routing problem; check the trust configuration before claiming a trust path fails |

Rules for error evidence:

- Record the code, the DC that returned it, and the exact request type. The same code in an AS exchange and a TGS exchange does not carry the same conclusion.
- A single skew failure invalidates the timing of the whole test batch around it. Fix the clock, note the correction, and repeat only the agreed proofs.
- Enumeration conclusions drawn from differing error codes (valid versus invalid principal) are an information finding. They must be reported at that weight and never upgraded into an authentication result.
- Where the estate runs mixed DC operating system levels, repeat the decisive request against a second DC only when scope allows; differing answers between DCs are a configuration finding in their own right.

### Retest discipline for Kerberos findings

| Retest situation | Correct approach |
|---|---|
| Password rotated on a previously roasted account | Re-request the ticket, confirm the etype, and attack for the original budget; recovery inside budget means the new password is also weak, which is a new finding, not a failed fix |
| gMSA adopted for the service | Confirm the account type changed and that the old user account is disabled; the technique no longer applies to the new identity |
| Delegation removed | Re-read the attributes; a scanner cache hit is not evidence the setting survives |
| krbtgt double rotation claimed | Check rotation dates against the forgery proof date and the maximum ticket lifetime; both rotations must post-date the exposure and be separated by more than that lifetime |
| AES enforcement claimed | Request tickets for the previously RC4-issued accounts; any RC4 issuance is listed with the account whose configuration still permits it |

### Adversary grounding

This subsection records how the technique classes in this file have been used by real actors, limited to public reporting. It exists so severity language in reports matches observed adversary behaviour rather than tool popularity.

| Actor or reporting source | Technique class | Public anchor |
|---|---|---|
| Wizard Spider (associated in public reporting with Ryuk and later Conti operations) | Kerberoasting (T1558.003) as a service-credential step inside ransomware intrusions | Named as a confirmed Kerberoasting operator in multiple detection-engineering references summarising vendor reporting; MITRE ATT&CK software and group pages for the Ryuk ecosystem list Kerberos ticket theft among observed behaviours |
| FIN7 | Kerberoasting and broader Kerberos ticket abuse during intrusion and privilege-escalation phases | Listed among confirmed operators of T1558.003 in practitioner detection references drawing on vendor threat-intelligence reporting |
| Indrik Spider (associated with Dridex-lineage operations) | Kerberoasting for service account credential recovery | Named alongside the operators above in public detection references for T1558.003 |
| APT29 (G0016; also Midnight Blizzard and Cozy Bear in vendor naming) | Forged SAML and Kerberos-adjacent ticket abuse in hybrid identity intrusions, including the SolarWinds supply-chain campaign's use of forged tokens to move between on-premises and cloud identity | CISA and partner advisories on SVR and APT29 activity, and MITRE ATT&CK group page G0016, document token forgery and valid-account abuse as core behaviours; the on-premises Kerberos lesson is that ticket-signing keys are treated by this actor class as strategic material |
| Ransomware affiliates generally (multiple groups, per CISA and vendor reporting on ransomware intrusions) | AS-REP roasting and Kerberoasting as early domain-escalation steps after a first foothold | Recurring placement of both techniques in published intrusion timelines for ransomware pre-encryption phases; ATT&CK technique pages for T1558.003 and T1558.004 carry the procedure examples |

Grounding rules for the tester:

- Cite the ATT&CK technique ID and, where a group claim is made in a client report, the public source class (CISA advisory, vendor threat-intelligence report, or ATT&CK group page). Never attribute a specific client's incident to a named group from technique overlap alone.
- Distinguish proven-in-the-wild from lab-only in every severity discussion. Roasting, pass-the-ticket, golden tickets, and delegation abuse are proven in the wild. Diamond and sapphire tickets are, in public reporting to date, primarily researcher-demonstrated evolutions (Unit 42 published the defining analysis in December 2022, building on work by Charlie Clark and others) with detection guidance published before broad confirmed in-the-wild use; report them as high-consequence, lower-observed-frequency classes.
- Kerberos relay tooling (KrbRelayUp class) is publicly documented as used for local privilege escalation in domain environments; treat relay findings as realistic, while respecting the hard limits recorded in Family K.

### Enumeration signals reference

| Observation | Likely meaning | Next check |
|---|---|---|
| AS-REP returned with no credential | Pre-authentication disabled on that account | Account privilege and password age |
| Many user accounts with SPNs | Kerberoastable population is large | Group membership and password age per account |
| RC4 etype returned by default | Weak etype still enabled | Whether AES keys exist for the account |
| Delegation fields set on a server | Delegation family applies | Allowed services list and who can write it |
| msDS-AllowedToAct entries present | RBCD already configured | Whether the listed accounts are legitimate services |
| Very long ticket lifetimes in policy | Forgery and reuse windows are long | Domain Kerberos policy values |

### Family R - Delegated managed service accounts (dMSA) and BadSuccessor

Windows Server 2025 added delegated managed service accounts (dMSAs) so a
legacy service account can be migrated to a managed account while services
keep working during the transition. The security-relevant design point is
succession: a dMSA can name a predecessor account, and during migration the
KDC treats the dMSA as standing in that predecessor's place for Kerberos
purposes. That makes the write permissions around dMSA creation a Kerberos
question, not merely a directory-hygiene question, because whoever controls
the succession link may inherit what the predecessor could authenticate as.

The public research anchor is BadSuccessor (Akamai, Yuval Gordon, May 2025),
patched by Microsoft as CVE-2025-53779 in August 2025. In the pre-patch
behaviour, an attacker who could create a dMSA object (for example through
CreateChild permission on an organizational unit) and set its migration
attributes could name an arbitrary account as predecessor and obtain Kerberos
material that impersonated that account, including its key material in the
returned ticket data. Two conclusions follow for testers, and they must not
be merged:

| Estate state | Correct conclusion | What still must be tested |
|---|---|---|
| Windows Server 2025 DCs without the CVE-2025-53779 fix | The pre-patch succession abuse is in scope as a privilege-escalation proof with test accounts | Whether any non-administrative principal can create dMSA objects or write the migration attributes |
| Patched DCs (fix applied on every DC that can issue tickets) | The original impersonation path is closed; do not report BadSuccessor as exploitable from version alone | Whether dMSA creation and modification rights remain broad enough to support persistence or lateral movement using legitimately migrated accounts, which practitioner reporting still flags after the patch |
| No Server 2025 DCs, or dMSA not in use | Family not applicable | Record the DC versions checked; a single upgraded DC in a mixed estate re-opens the question |

Attributes and objects to collect before any proof:

| Item | Why it decides the family |
|---|---|
| Object class `msDS-DelegatedManagedServiceAccount` population | Whether dMSAs exist at all, and which services they replaced |
| `msDS-ManagedAccountPrecededByLink` | The predecessor the dMSA succeeds; a link to a privileged account is the finding's centre |
| `msDS-DelegatedMSAState` | Migration state; a dMSA stuck mid-migration keeps predecessor linkage alive longer than intended |
| `msDS-GroupMSAMembership` | Which principals may retrieve the dMSA's managed password, as with gMSA |
| CreateChild rights on OUs for the dMSA class, and write rights on the attributes above | The precondition an attacker needs; enumerate effective rights, not group names |
| DC build levels across every ticket-issuing DC | Patch state is per-DC; the least-patched KDC decides exposure |

Proof discipline: use a test predecessor account and a test dMSA in a lab or
agreed OU. Never name a real privileged account as predecessor to "see if it
works" — on an unpatched estate that request is itself the impersonation.
Evidence is the attribute set before and after, the DC build, the ticket
inspection showing which identity and keys the KDC returned, and the cleanup
record showing the test dMSA deleted. Detection: directory-change events
(5136 class) on dMSA creation and on writes to the predecessor-link and state
attributes, plus 4768 records for dMSA principals whose predecessor linkage
changed shortly before first use. A dMSA appearing outside a change window is
a hunt lead even on a patched estate.

### Family S - Read-only domain controllers (RODCs) and branch KDCs

An RODC holds a filtered, read-only replica for physically exposed sites.
Two Kerberos mechanisms make it a distinct family rather than a smaller DC.
First, each RODC has its own krbtgt account (`krbtgt_xxxxx`, linked from the
RODC computer object) instead of the domain krbtgt key, so tickets it issues
are cryptographically separated from writable-DC tickets. Second, the
Password Replication Policy (PRP) decides whose secrets may be cached on it:
by default the allowed group is empty and the denied group contains the
privileged groups and the domain krbtgt, so an RODC should hold almost no
usable credential material beyond its own accounts.

| Surface | Condition that creates risk | Tester check | Edge case |
|---|---|---|---|
| PRP allowed list | Privileged or service accounts allowed to cache on an exposed RODC | Read `msDS-RevealOnDemandGroup` and the denied list on the RODC object; deny wins over allow | Group nesting hides effective membership; expand groups before concluding |
| Revealed secrets | Accounts whose secrets are actually cached (`msDS-RevealedList`) | Compare revealed set against the intended branch population | Removing an account from the allowed list does not purge an already-revealed secret; password rotation is the purge |
| RODC krbtgt key | Key material extracted from a compromised RODC | Establish which principals a forged RODC TGT could name: writable DCs restrict RODC-issued ticket use to principals the PRP permits, which is why PRP breadth decides forgery value | A narrow PRP makes the RODC golden-ticket class a branch-scoped issue; a broad PRP promotes it toward domain scope |
| Write access to the RODC computer object | GenericWrite / WriteDacl-class rights held by non-admins | Check who can modify the PRP attributes on the RODC object | This is an ACL finding that converts directly into credential caching of chosen accounts |
| Forwarding behaviour | Authentication for uncached accounts is forwarded to a writable DC | Confirm branch clients fall back correctly and that forwarding does not silently widen caching | Availability pressure is how PRP lists grow; record the business reason for each allowed account |
| Delegated RODC administration | `managedBy` or local admin delegation on the RODC | Confirm the delegate is branch-appropriate and cannot reach writable-DC material | Local admin of an RODC is not domain admin, but combined with a broad PRP it approaches it |

Grading rule: an RODC finding is graded by its revealed set and PRP breadth,
not by the word "domain controller" in its name. Evidence must name the RODC,
its krbtgt account, the allowed and denied lists as expanded, the revealed
accounts at test time, and who can write those attributes. Retest after
remediation requires both the attribute change and rotation of any secret
that was revealed under the old policy; an attribute screenshot alone does
not prove the cached material is gone.

### Family T - Negotiation, naming, and application-layer binding

Kerberos rarely reaches an application raw. SPNEGO negotiates the mechanism
(Kerberos preferred, NTLM as fallback in many Windows paths), GSSAPI carries
the tokens, DNS naming decides which SPN the client asks for, and the
application may or may not bind the resulting authentication to its TLS
channel (Extended Protection for Authentication) or require signing on the
session. Each seam can quietly change which protocol, which service identity,
or which channel the proof actually exercised.

| Seam | Abuse or failure shape | Evidence that settles it |
|---|---|---|
| SPNEGO downgrade to NTLM | Kerberos fails (missing SPN, name mismatch, unreachable KDC) and the application silently falls back to NTLM, re-opening relay and pass-the-hash surfaces the Kerberos design had closed | Event 4624 authentication package field and 4776 records showing NTLM where Kerberos was expected; a Kerberos finding must not be claimed from an NTLM logon |
| CNAME / alias canonicalization | The client builds the SPN from the canonical name behind an alias, so the ticket names a different host or account than the user-visible name suggests; steering name resolution steers ticket requests | The exact SPN in the 4769 record versus the name the application was reached by; duplicate or misplaced SPNs recorded as their own finding |
| Duplicate SPNs | The same SPN registered on two accounts makes KDC behaviour ambiguous and breaks or misdirects service authentication | Directory search for the SPN across all objects; never fix by adding another alias during a test |
| Channel binding (EPA) absent | A Kerberos AP-REQ or NTLM authentication relayed into a TLS service is accepted because the authentication is not bound to the TLS channel | Service EPA setting as configured, plus the relay proof result from Family K; EPA state is part of every relay finding |
| LDAP signing not required | SASL binds without integrity protection can be relayed or tampered with on port 389; LDAPS without channel binding has the parallel problem | DC LDAP signing and channel-binding policy values, and the audit events for unsigned binds before enforcement is claimed |
| Service class confusion | A ticket for one service class is accepted by another service running under the same account because the receiving service does not strictly verify the class | The SPN class in the ticket versus the service that accepted it; same-account service sprawl listed in evidence |

Rules for this family: name the mechanism that actually authenticated in
every proof (Kerberos, NTLM, or certificate), name the SPN exactly as
requested, and treat a fallback as a finding about the application
configuration rather than as a Kerberos failure. Hardening verification is
the negative space: Kerberos succeeds for the correct SPN, NTLM fallback is
refused or alerted where policy requires Kerberos, EPA and signing settings
are enforced rather than audited, and aliases resolve to SPNs owned by the
account that actually runs the service.


## Tooling

> [!TIP]
> Use tools by capability, record exact versions in evidence, and never invent local paths or prebuilt scripts.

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

### Tooling depth - reading results like an engineer

| Observation from tooling | Engineering check before it becomes evidence |
|---|---|
| Roasting tool reports an account as roastable | Confirm the flag or SPN on the directory object directly; tools cache and mislabel |
| Ticket file parses in one tool and fails in another | Check format (kirbi versus ccache) and etype handling before concluding the ticket is invalid |
| S4U helper reports success | Inspect both tickets (S4U2Self result and S4U2Proxy result) and the target service's own identity record; helper success alone is not acceptance |
| Forgery tool produces a ticket file without error | The proof is presentation to the agreed service and its recorded identity decision, never the file's existence |
| Cracking tool reports a candidate | Verify once through a TGT request; candidates from corrupted material do occur |
| Delegation finder shows a path of several hops | Prove only the hops in scope; report longer chains as mapped, with each unproved hop labelled |

Clock discipline for tooling: record the tester host time source and the measured skew in every evidence bundle. A proof that fails with a skew error and is never retried after a time fix must be reported as untested, not as resistant.

### Hardening verification matrix

Use this matrix on retest. Each row is a control, the verification the tester performs, and the result that counts as fixed.

| Control | Verification | Fixed looks like |
|---|---|---|
| Pre-authentication required everywhere | Re-enumerate the flag across the domain | Zero enabled accounts carry the do-not-require flag, or each exception is named and owned |
| Service account strength | Re-request tickets for the previously proved SPNs and attack for the original budget | No recovery inside the original budget; gMSA adoption recorded where present |
| AES enforcement | Request tickets and inspect etypes; review `msDS-SupportedEncryptionTypes` on service accounts | Only etypes 17 and 18 issued for in-scope accounts; RC4 issuance refused or absent |
| SPN hygiene | Re-enumerate user SPNs | SPNs removed from user accounts that do not run services; remaining set owned and reviewed |
| Unconstrained delegation removed | Re-enumerate the delegation flag outside domain controllers | No member host or service account carries it |
| Constrained delegation minimal | Read every allowed list | Each list names only the services the function needs; no LDAP or CIFS on tier-zero hosts from lower tiers |
| RBCD governed | List resources with the act-on-behalf attribute and the writers of that attribute | Entries match an owned register; write access limited to tier-appropriate administrators |
| krbtgt hygiene | Client attestation of double rotation with dates after any forgery proof | Two rotations separated by more than the maximum ticket lifetime, evidenced by the client |
| Ticket lifetimes | Read domain Kerberos policy | Maximum lifetimes reduced from defaults where the client adopted the recommendation, with usability exceptions named |
| Detection | Replay the agreed low-volume test requests with the detection team | The expected events (4768, 4769 with the recorded fields) generate the agreed alerts |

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

### Additional evidence fields for delegation and forgery proofs

| Field | Why it is required |
|---|---|
| Full allowed-SPN list as read from the directory at proof time | Lists change; the proof is valid only against the list that existed then |
| Protocol-transition setting of the delegating account | It decides whether impersonation of arbitrary users was ever possible |
| Ticket flags on every proof ticket (forwardable, renewable, pre-authentication flags) | Flags carry the Bronze Bit and S4U conclusions |
| Transited Services content of the final ticket | It is the KDC's own record of the delegation hop |
| DC name and operating system level for every KDC interaction | Field availability in 4768 and 4769 and enforcement behaviour differ by build |
| Enforcement modes for relevant patches and mapping rules | Conclusions are conditional on these modes; the report must carry the condition |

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

### Additional defence notes - sequencing remediation

Remediation order matters because some fixes break applications if applied blindly:

1. Inventory first: enumerate RC4 issuance from 4768 and 4769 fields, SPN accounts, and delegation settings before changing any of them. Microsoft's RC4 transition guidance follows the same order for the same reason.
2. Rotate the weakest service credentials and move eligible services to gMSA before enforcing AES-only issuance, so enforcement does not become an outage.
3. Stage armoring in supported mode, measure which clients armor (pre-authentication type 138 appearing in 4768), and only then consider requiring it.
4. Remove unconstrained delegation before tightening constrained lists; the unconstrained population is the larger blast radius.
5. Rotate krbtgt twice after any suspected key exposure, with the interval rule observed, and treat backup media containing directory data as key material for handling purposes.

Sequencing note for delegation remediation: removing an entry from an allowed list takes effect for new S4U requests immediately, but tickets already issued under the old configuration remain usable until they expire. A retest performed inside the old tickets' lifetime must account for that window, and the report must state the expiry of the last proof ticket so the client can judge when the fix is fully effective. The same expiry logic applies to constrained delegation tightened during the engagement itself: configuration change time plus maximum ticket lifetime is the earliest moment the old path can be declared closed.

Retest entry point: begin from the hardening verification matrix and the retest discipline table rather than repeating the full proof set.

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

### Additional common mistakes

- Treating a TGT's presence in a cache listing as proof of compromise value without reading its lifetime, flags, and remaining validity.
- Reporting a diamond or sapphire proof with the same detection language as a golden ticket proof, when the detection observables differ fundamentally (see Family M).
- Claiming FAST or armoring would have prevented a Kerberoasting finding. Armoring protects exchanges; it does not change service-ticket encryption economics.
- Testing delegation only from the delegating side and never decoding the resource-side security descriptor, which is where RBCD actually lives.
- Assuming a patched CVE variant is impossible without checking the enforcement mode the patch introduced; several Kerberos fixes ship with compatibility modes that preserve the precondition.
- Forgetting that a silver ticket proof bypasses the KDC entirely, then searching only DC logs for its evidence and reporting a logging gap that is actually expected protocol behaviour.
- Quoting a published cracking speed as the engagement result instead of the measured rate on the agreed host with the agreed wordlist.
- Naming a real threat group in a client report based only on technique overlap with this file's grounding table.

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
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Sources are listed by class so a reader can verify any claim class in this file. Specific claims are anchored inline with ATT&CK IDs, CVE IDs, RFC numbers, and event IDs.

Official documentation and standards:

- RFC 4120, The Kerberos Network Authentication Service (V5): the protocol definition for the AS, TGS, and AP exchanges.
- RFC 3962, Advanced Encryption Standard (AES) Encryption for Kerberos 5: AES etype key derivation, including the iterated salted string-to-key function.
- RFC 6113, A Generalized Framework for Kerberos Pre-Authentication (FAST): the armoring framework.
- MS-SFU, Service for User extension documentation (Microsoft Open Specifications): S4U2Self and S4U2Proxy behaviour.
- MS-PAC, Privilege Attribute Certificate data structure documentation (Microsoft Open Specifications): PAC contents and signature buffers.
- Microsoft Learn: Kerberos authentication overview; KDC configuration and Kerberos armoring policies; authentication policies and authentication policy silos; Protected Users security group behaviour; reset the krbtgt password guidance (double rotation).
- Microsoft Learn and Microsoft Security Response Center: event references for 4768, 4769, 4770, and 4771, including Ticket Encryption Type and Pre-Authentication Type field values.
- Microsoft Windows Server Blog and MSRC guidance on RC4 deprecation and the move to AES-only defaults, including the handling described for CVE-2026-20833.

Threat intelligence and detection references:

- MITRE ATT&CK Enterprise: T1558 and sub-techniques T1558.001 to T1558.005, T1550.003, and the group page for APT29 (G0016).
- CISA and international partner advisories on SVR and APT29 cloud and identity activity, including token forgery behaviour.
- Unit 42 (Palo Alto Networks), December 2022, research on diamond and sapphire tickets: the defining public analysis of both classes, building on earlier work published by Charlie Clark and co-researchers.
- Microsoft and NVD records for CVE-2020-17049 (Bronze Bit, Kerberos Constrained Delegation validation) and the KB4598347 PerformTicketSignature enforcement progression.

Practitioner and tooling behaviour references (learning indexes only; no text copied, no runtime dependency):

- SpecterOps research on S4U abuse and Kerberos delegation, including the S4U2Pwnage line of work.
- Research publications on Kerberos relay by James Forshaw, Dirk-jan Mollema (krbrelayx), Synacktiv, and the KrbRelay and KrbRelayUp authors, used to bound the relay status claims in Family K.
- Hashcat documentation and example-hash references for Kerberos modes 13100, 18200, 19600, and 19700, used only to anchor mode numbers; speeds in this file are stated as relationships and must be measured locally.
- Impacket, Rubeus, and Certipy public documentation, used as behaviour references for what each tool class reports, never as evidence substitutes.

Contradictions resolved in this file: published RC4-to-AES cracking ratios conflict across sources because of differing hardware and modes, so only the mechanism and direction are asserted; diamond and sapphire ticket descriptions conflict in secondary summaries, so the Unit 42 primary analysis governs (diamond edits a genuine ticket's PAC, sapphire transplants a genuine PAC obtained through S4U2Self with user-to-user authentication).


Verified entry points:

- [RFC 4120: The Kerberos Network Authentication Service (V5)](https://datatracker.ietf.org/doc/html/rfc4120)
- [RFC 3962: Advanced Encryption Standard (AES) Encryption for Kerberos 5](https://datatracker.ietf.org/doc/html/rfc3962)
- [RFC 6113: A Generalized Framework for Kerberos Pre-Authentication (FAST)](https://datatracker.ietf.org/doc/html/rfc6113)
- [Kerberos authentication overview in Windows Server (Microsoft Learn)](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview)
- [T1558 Steal or Forge Kerberos Tickets (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1558/)
- [T1558.003 Kerberoasting (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1558/003/)
- [T1550.003 Pass the Ticket (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1550/003/)
- [Protected Users Security Group (Microsoft Learn)](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group)
- [Rubeus (GhostPack)](https://github.com/GhostPack/Rubeus)
- [CVE-2020-17049 (Microsoft Security Response Center)](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2020-17049)

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-kerberos - Kerberos roast toolkit.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_kerberos.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py kerberos --help
```

Sinopsis: `usage: offensive_kerberos [-h] [--asrep ASREP] [--kerberoast] [--realm REALM] [--dc DC] [--user USER] [--password PASSWORD] [--port PORT] [--out OUT] [--timeout TIMEOUT] [--der-dump]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py kerberos --asrep 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py kerberos --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--asrep ASREP` | file daftar user |
| `--kerberoast` | — |
| `--realm REALM` | — |
| `--dc DC` | — |
| `--user USER` | — |
| `--password PASSWORD` | — |
| `--port PORT` | — |
| `--out OUT` | — |
| `--timeout TIMEOUT` | — |
| `--der-dump` | cetak AS-REQ hex untuk debug |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
