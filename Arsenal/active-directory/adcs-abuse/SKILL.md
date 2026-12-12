---
name: adcs-abuse
description: Abuse Active Directory Certificate Services ESC1 to ESC16 template, enrollment, relay, and policy flaws to prove identity takeover in authorized tests.
---
# AD CS Abuse

Prove how a low-privileged domain identity can become another identity through a misconfigured certificate authority, template, or enrollment path.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts:

- Prerequisites: the authorization gate in this file completed; a test account with ordinary domain rights; a named proof target identity (preferably a test administrator); a revocation agreement with the CA owner; and working knowledge of the general Active Directory methodology (enumeration, Kerberos PKINIT, ACL reading) at operator level. AD CS work without the revocation agreement is enumeration only.
- Core concept - a certificate is a credential the CA mints: unlike a password, it is not typed, not sprayed, and not reset when the account's password changes. It stays valid until expiry or revocation, and many relying parties check revocation weakly or not at all.
- Core concept - template, CA, and relying party are three separate trust decisions: the template decides who may ask and what the certificate says; the CA decides whether to issue; the relying party (a DC for PKINIT or Schannel, a VPN gateway, a web service) decides what the certificate proves. A flaw in any one of the three can be the finding, and a fix in the wrong one changes nothing.
- Core concept - EKU and subject are the identity payload: the Enhanced Key Usage list states what the certificate is for (Client Authentication is OID 1.3.6.1.5.5.7.3.2; Server Authentication is 1.3.6.1.5.5.7.3.1; Certificate Request Agent is 1.3.6.1.4.1.311.20.2.1; Any Purpose is 2.5.29.37.0), and the subject plus Subject Alternative Name state who it is for. Read both on every template and on every issued certificate.
- Core concept - certificate mapping is where certificates become accounts: a DC maps a presented certificate to an account either implicitly (by UPN or name in the certificate) or strongly (by the SID security extension, OID 1.3.6.1.4.1.311.25.2, or by an explicit mapping in altSecurityIdentities). Microsoft KB5014754 (May 2022) introduced the SID extension and strong-mapping enforcement; full enforcement became the default with the February 2025 updates, and the compatibility-mode registry opt-out stopped being honoured with the September 2025 updates. Mapping claims in a report must state the DCs' patch and enforcement state at test time.
- Core concept - numbering is a research catalogue, not a standard: ESC1-ESC8 come from SpecterOps' Certified Pre-Owned (Will Schroeder and Lee Christensen, June 2021). Later numbers were added by different researchers and tool projects at different times, so sources disagree at the edges (see the numbering reconciliation in Techniques). Always report the root cause in words alongside the number.

Active Directory Certificate Services (AD CS) is an identity system, not just a certificate factory. A certificate issued by a trusted enterprise CA can be presented for Kerberos PKINIT, Schannel client authentication, smart-card style logon, EFS, code signing, or agent authentication depending on its Enhanced Key Usages (EKUs) and subject. When enrollment permissions, template settings, CA flags, or web and RPC endpoints are misconfigured, an attacker does not need to steal a password hash. They request a legitimate certificate as someone else, and the domain trusts it because the CA signed it.

This skill covers the ESC family of techniques, named ESC1 through ESC16 in current public research, with an ESC17 in the newest Certipy documentation. The numbering is a catalogue, not a severity ranking and not a checklist to run blindly. Each ESC describes a different root cause:

- Template-controlled identity: the requester supplies the subject.
- Template-controlled purpose: the requester supplies or inherits dangerous EKUs.
- Enrollment rights held too broadly: low-privileged users can enroll in a template that was meant for administrators or machines.
- Object control: a non-administrator can edit a template, a CA object, or its ACL and change the rules for everyone after them.
- CA behaviour: flags or interfaces that let a requester bypass approval, add a subject alternative name, or relay authentication.
- Policy and mapping flaws: weak certificate-to-account mapping that turns a certificate for one principal into logon as another.

The tester's job is to establish three things for every finding:

1. The exact configuration that makes enrollment possible.
2. The identity the resulting certificate can authenticate as.
3. The concrete authentication proof, kept to the minimum scope agreed in advance, such as a PKINIT authentication that returns a ticket for the target identity and is then stopped.

> **The principle:** A certificate in hand is not itself impact.

Impact is demonstrated when that certificate authenticates as a different, more privileged principal, or grants a capability such as decryption or signing that the original account did not have. Report the chain, not just the request.

AD CS findings are durable. A misissued certificate usually remains valid until expiry or revocation, often one to two years, and revocation is rarely checked for every use. That durability is why scope, evidence handling, and cleanup notes matter more here than in a transient password-spray finding.

## When to use

Use this skill when any of the following is true:

- The engagement scope includes Active Directory and an enterprise CA is present in the forest, even if the CA was not named in the brief.
- Certificate enumeration shows templates enrollable by the test account, especially templates with client authentication EKUs.
- A template allows a requester-supplied subject or subject alternative name (SAN).
- A template has no manager approval, no authorized signature requirement, and a low issuance requirement despite sensitive EKUs.
- Web enrollment, CEP/CES, NDES/SCEP, or RPC enrollment endpoints are reachable from the tester's network position.
- NTLM relay or coercion work in the same engagement points at a CA endpoint as a high-value relay target.
- The client asks specifically about persistence, privilege escalation, or identity takeover paths beyond password and hash theft.
- A prior audit listed template names without proving authentication as another principal, and retesting must close that gap.
- Defensive validation is required after template remediation, CA flag changes, or strong certificate mapping enforcement.

Do not use this skill when:

- There is no enterprise CA, only a standalone or third-party CA with no AD trust for authentication. Record that distinction instead.
- The only available proof would require enrolling as a real executive or service owner outside the agreed target list.
- The environment is a production CA whose issuance would trigger incident response that the client has not accepted in writing.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Authorized use only.

Before enumeration that touches the CA, write down:

- Engagement identifier, client authorizer name and role, and the written permission covering Active Directory and PKI testing.
- Forest, domain, and CA names in scope, including subordinate CAs. Note explicitly any CA out of scope, such as a separate forest or a partner organization's CA.
- The test accounts to be used, their current group memberships, and who owns them. Confirm they are test accounts, not borrowed real user accounts.
- The target identities that may be impersonated in a proof. Prefer a dedicated test administrator or test service account created for this purpose over a real person's account.
- Whether certificate enrollment itself is permitted, or only read-only enumeration of templates, ACLs, and CA configuration.
- Whether authentication with an obtained certificate is permitted, and to which systems. A PKINIT proof against a domain controller is different from logging into a production server with that ticket.
- Prohibited actions: no mass enrollment, no enrollment for out-of-scope identities, no persistence beyond the proof window, no use of an obtained certificate to access mail, files, or business data unless that access is the agreed proof.
- Certificate handling rules: private keys generated for the test are secrets. Store them encrypted, never in a shared report folder, and destroy or hand them over at the end as the client directs.
- Revocation and cleanup plan agreed with the CA owner before the first enrollment: which serial numbers will be recorded, who will revoke them, and how revocation will be verified.
- Stop conditions: unexpected issuance to a real user, CA errors that suggest service instability, or any request that would be approved automatically for a tier-zero identity not on the target list.

> [!WARNING]
> If any item above is missing, limit work to passive review of documentation the client provides and report the gap. Do not enroll first and seek forgiveness later; a signed certificate cannot be un-issued, only revoked, and revocation is not always honoured.

## Workflow

```mermaid
flowchart TD
    A["1 · Prepare and record"] --> B["2 · Discover the PKI"] --> C["3 · Enumerate templates and rights"] --> D["4 · Review CA-level configuration"] --> E["5 · Prioritize candidate paths"] --> F["6 · Controlled enrollment proof"] --> G["7 · Authentication proof"] --> H["8 · Cleanup and revocation"] --> I["9 · Report"]
```

Phase 0 - Prepare and record

1. Confirm authorization and scope as described above.
2. Create an evidence folder structure for configuration exports, requests, serial numbers, and authentication proofs.
3. Record tester host, source IP, tools and versions, and time source.
4. Agree the proof target identity and the exact proof action.

Phase 1 - Discover the PKI

5. Enumerate certification authorities in the forest from directory data: CA name, host, enrollment services objects, and AIA/CDP data.
6. Distinguish enterprise CAs integrated with AD from standalone CAs.
7. Map each CA to the templates it publishes; a template that exists but is not published on any in-scope CA is not directly enrollable.
8. Note CA interfaces: RPC/DCOM enrollment, web enrollment, CEP/CES, NDES, and any custom enrollment agent or portal.

Phase 2 - Enumerate templates and rights

9. For every published template, record: display name and OID, version (schema v1 vs v2+), EKUs, subject type (user, computer, agent), subject name source (directory-built vs requester-supplied), SAN rules, enrollment permissions by group, approval requirement, authorized signature count, validity period, and key usage.
10. Resolve which groups grant the test account enrollment, directly and through nesting. Authenticated Users, Domain Users, and Domain Computers are the high-signal broad grants.
11. Flag templates matching any ESC condition in the Techniques section, but treat flags as hypotheses until enrollment is tested.

Phase 3 - Review CA-level configuration

12. Check CA flags that affect all templates, in particular the flag that honours a SAN supplied in a request regardless of template settings (ESC6 condition).
13. Check whether the CA requires manager approval by default and whether pending requests can be retrieved by a non-owner (ESC7 and related officer and manager role separation).
14. Review CA object ACLs and certificate manager restrictions.
15. Review web and policy endpoints for authentication type: whether NTLM is accepted, whether EPA/channel binding is enforced, and whether HTTP (not HTTPS) enrollment is exposed (ESC8, ESC11).

Phase 4 - Prioritize candidate paths

16. Rank candidates by resulting identity and capability: domain administrator equivalent first, then tier-zero service accounts, then any other user, then machine identities with useful rights.
17. Prefer the path needing the fewest assumptions: broad enrollment right plus requester-supplied SAN beats a chain needing object write access plus a second enrollment.
18. Select one candidate for proof and re-confirm it is in scope.

Phase 5 - Controlled enrollment proof

19. Build the certificate signing request for the agreed target identity only, with the minimum EKUs and validity the template dictates. Do not add extra SAN forms beyond the one being proved.
20. Submit the request from the recorded tester host using the test account's own credentials.
21. Record request ID, CA name, template name, timestamp, and, on issuance, the certificate serial number and thumbprint.
22. If the request is pended for approval, stop. A pending request proves a control exists; do not attempt to approve it unless the tester legitimately holds a manager role in scope (ESC7 test).

Phase 6 - Authentication proof

23. Use the certificate for the single agreed authentication proof, typically PKINIT to obtain a ticket as the target identity, or a Schannel client-authentication handshake to a test endpoint.
24. Capture who the authenticating system reports the identity to be. A ticket or session naming the target principal is the evidence.
25. Stop at identity proof. Do not use the new identity to browse data, change configuration, or create further accounts unless that next step was separately authorized as the proof.

Phase 7 - Cleanup and revocation

26. Hand the serial number list to the CA owner for revocation.
27. Verify revocation status where the client permits the check.
28. Delete local private keys and certificate files per the agreed handling rules, and note the deletion in the evidence log.
29. Re-enumerate the remediated template if this is a retest, and record whether enrollment now fails or pends as expected.

Phase 8 - Report

30. Write each finding as Evidence, Finding, Path (see Evidence & reporting). Separate proved paths from unproved hypotheses.


### Worked walkthrough - ESC1 proof end to end (test identities only)

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Enumerate CAs and published templates with the test account; record every template's EKUs, subject source, approval, signature requirements, schema version, and effective enrollment rights through group nesting | Template export; group-nesting resolution for the test account | Templates that are not published on an in-scope CA are recorded but not pursued |
| 2 | One template allows a requester-supplied subject, carries Client Authentication, is enrollable by a broad group, and requires neither approval nor an authorized signature | The four template fields side by side; this conjunction is the ESC1 condition, and each field alone would not be | If approval were required, the finding would be downgraded and the approval workflow, not the template, would become the test surface |
| 3 | Re-confirm the proof target: a dedicated test administrator account created for the engagement, not a real administrator | The scope record naming the target | Any target substitution restarts this step |
| 4 | Submit one request naming the test administrator in the UPN SAN; record request ID, CA, template, and timestamp before issuance completes | Request record from the CA database view, via the CA owner | A pended request stops the walkthrough: the control worked, and self-approval would be an ESC7 test needing its own gate |
| 5 | On issuance, record serial number and thumbprint immediately in the revocation list | Serial, thumbprint, validity dates, the SAN and EKUs as issued (not as requested) | If the issued SAN differs from the requested SAN, the CA normalized something - report what was issued |
| 6 | Authenticate once with the certificate via PKINIT against a DC; capture the identity the KDC returns | Ticket showing the test administrator as principal; DC event 39/4768-family evidence where available | The proof is the returned identity. No data access, no further logon |
| 7 | Check the same certificate against the estate's mapping state: note whether the DCs are in strong-mapping enforcement and whether the certificate carries the SID extension of the requester or of the target | DC patch/enforcement record; the certificate's extension list | On a fully enforced DC, a certificate whose SID extension names the requester should not map to the target; if it still authenticated, that contradiction is the headline and is investigated before anything is reported as routine ESC1 |
| 8 | Hand the serial to the CA owner for revocation; verify the revocation status; delete local key material per the handling rules | Revocation confirmation; deletion note in the evidence log | The finding is not closed until revocation is verified, because the certificate outlives the engagement |
| 9 | Retest design: after the template is fixed (subject built from the directory, or enrollment restricted, or approval required), repeat step 4 and record that issuance now fails, pends, or issues only with the requester's own identity | Retest request record | Fixing only the broad enrollment group while leaving the supplied-subject flag is recorded as a partial fix if any other population can still enroll |

Lessons this walkthrough enforces:

- The ESC1 condition is a conjunction of four fields; reporting any one field alone overstates or understates the finding.
- The authentication proof, not the issuance, is the impact. A certificate that issues but cannot map to the target on an enforced DC is a different (and currently common) result, and it must be reported as tested, with the enforcement state named.
- Revocation is part of the proof lifecycle, scheduled before enrollment, not negotiated after.

## Techniques

The tables below name each variant, the condition that enables it, the signal an enumerator or tester observes, and the edge cases that change the conclusion. Subsections group the ESC family by root cause.

### Summary map

| ID | Root cause in one line | Typical resulting identity |
|---|---|---|
| ESC1 | Template lets requester supply SAN, client-auth EKU | Any user, incl. admin |
| ESC2 | Template with Any Purpose or no EKU, enrollable broadly | Depends on use; often any |
| ESC3 | Enrollment agent template plus agent-restricted template | Any user via agent cert |
| ESC4 | Non-admin can write the template object itself | Any, after template edit |
| ESC5 | Non-admin can write PKI objects or CA ACLs | Any, after object edit |
| ESC6 | CA flag honours request-supplied SAN on any template | Any user via any template |
| ESC7 | CA manager/officer controls weak, pending requests exposed | Owner of a pending request |
| ESC8 | NTLM relay to web enrollment, HTTP or no EPA | Relayed machine or user |
| ESC9 | Template sets CT_FLAG_NO_SECURITY_EXTENSION, so issued certs carry no SID security extension | Any user via UPN change, where DC mapping still accepts implicit mapping |
| ESC10 | Weak certificate mapping registry settings on DCs | Any user via mapping |
| ESC11 | Relay to ICPR RPC interface, encryption not enforced | Relayed machine or user |
| ESC13 | Issuance policy linked to a privileged group via OID group link | Member-equivalent of group |
| ESC14 | Weak explicit mapping in altSecurityIdentities editable by non-admin | Mapped account |
| ESC15 | Schema v1 template, requester can supply application policies (EKUwu, CVE-2024-49019) | Any, via policy injection |
| ESC12 | CA key held in a YubiHSM2 whose KSP authentication key is stored in clear text; any local logon on the CA host can have the HSM sign | Forged certificates (golden certificate), post-compromise only |
| ESC16 | CA configured to omit the SID security extension from all issued certificates (DisableExtensionList) | Any user via any template on that CA, where mapping allows |
| ESC17 | Enrollee-supplied subject on a Server Authentication template (Certipy-documented usage) | The named server (documented target class: WSUS) |

Notes on numbering:

- ESC12 does exist in the published catalogue (the YubiHSM2 CA-host class), but it is a post-compromise host issue, not a remotely reachable template or CA flaw, and tooling does not detect it remotely. Earlier summaries that denied ESC12 existed were wrong; summaries that grade it like ESC1 are also wrong. The full reconciliation is in the numbering subsection in Techniques.
- Newer ESC numbers extend the same root causes. Always state the root cause in words, not only the number, so the finding survives renames.

### Family A - Requester controls the identity (ESC1, ESC6, ESC9)

These are the most direct paths: the requester names another principal and the CA signs it.

| Variant | Required condition | Observable signal | Edge case |
|---|---|---|---|
| ESC1 direct SAN | Template flag for supply-in-request, client-auth EKU, enroll right, no approval | Template properties show subject supplied by requester | SAN as UPN proves user; DNS SAN proves machine, different impact |
| ESC1 via SAN type confusion | Template accepts multiple SAN forms | Enrollment succeeds with a form the reviewer did not test | Email SAN alone may not map to logon; test UPN form |
| ESC6 CA-wide SAN | CA edit flag honours SAN in any request | CA flag value includes the SAN-honouring bit | Works even on well-built templates; check CA, not only templates |
| ESC9 missing SID extension | Template sets CT_FLAG_NO_SECURITY_EXTENSION, so the issued certificate has no SID security extension for the DC to bind to | Issued certificate's extension list lacks OID 1.3.6.1.4.1.311.25.2 | Needs a step where the requester sets a temporary UPN on their own account, and a DC that still accepts implicit mapping |

ESC1 detail:

- The canonical chain is: low-privileged enrollment right, template builds the subject from the request, an authentication EKU such as Client Authentication or Smart Card Logon is present, and neither manager approval nor an authorized signature is required.
- Proof discipline: request one certificate naming the agreed test target as a UPN SAN, authenticate once via PKINIT, stop.
- A template that supplies the subject but only carries a non-auth EKU, such as code signing alone, is still a finding, but its impact statement must match that EKU. Do not claim logon from it.
- Machine templates with requester-supplied DNS names support machine identity proof, which can matter for relay, delegation, and service access, but is not automatically domain admin.

ESC6 detail:

- The CA-level flag overrides otherwise safe templates. Enumeration that only reviews templates will miss it, which is why Phase 3 exists.
- Because it applies CA-wide, remediation and retest are CA-wide too: after the flag is cleared, retest the previously safest template, not only the one used in the original proof.

ESC9 detail:

- The path abuses how a certificate carrying a certain request policy is treated during mapping when strong mapping is not enforced.
- It depends on the requester temporarily changing a value on their own account, so account self-write permissions are part of the condition and should be recorded.

### Family B - Requester controls the purpose (ESC2, ESC3, ESC15)

| Variant | Required condition | Observable signal | Edge case |
|---|---|---|---|
| ESC2 Any Purpose | EKU is Any Purpose or empty, broad enrollment | Template EKU list shows any-purpose OID or none | Any-purpose cert can stand in for client auth in many checks |
| ESC2 subordinate CA | Template can issue a subordinate CA cert | CA-type EKU present on a user-enrollable template | Rare, critical: holder can mint arbitrary certs under it |
| ESC3 agent enrollment | Enrollment agent template enrollable, then agent can request on behalf of others | Agent EKU present; second template allows agent signatures | Second template may restrict agent certs; read its restrictions |
| ESC3 schema variant | Agent template is schema v1 with loose rules | Version field shows v1 | v1 templates skip several v2 safeguards |
| ESC15 application policy injection | Schema v1 template, requester supplies application policies in request | v1 template with client-auth-compatible use | Policies supplied in the request are added to the issued cert |

ESC2 detail:

- Any Purpose means the certificate is not constrained to one job. Where a relying party checks only that a trusted CA signed the certificate, an any-purpose certificate can authenticate.
- Always name the relying party tested. Impact differs between PKINIT, a VPN gateway, and an internal web application.

ESC3 detail:

- Two-step chain: first enroll for an enrollment agent certificate, then use it to request a certificate on behalf of the target from a template that accepts agent signatures.
- Record both templates in the finding. Fixing either step breaks the chain, and the client may choose either fix.
- Some templates restrict which agent certificates are accepted or which groups the agent may request for. Enumerate those fields before claiming the second step.

ESC15 detail:

- On schema v1 templates, application policies supplied in the request can be carried into the issued certificate, effectively letting the requester add an authentication purpose the template did not intend.
- Version identification is therefore a security property. Record the template schema version for every template, not only flagged ones, so v1 exposure is countable.

### Family C - Approval and issuance controls missing

These conditions multiply every other family. A dangerous template with enforced manager approval and an authorized signature from a separate role is a different risk from the same template with neither.

| Control | Safe state | Unsafe signal | Effect when unsafe |
|---|---|---|---|
| Manager approval | Required for sensitive templates | Disabled | Request issues automatically |
| Authorized signatures | At least one, from a restricted agent | Zero required | No second party gates issuance |
| Issuance requirements | CA certificate validity checks enforced | Disabled or defaulted | Expired or odd requests still issue |
| Key length and algorithm | Modern minimums enforced | Very short keys allowed | Weakens the proof cert, secondary issue |
| Validity period | Short for high-privilege templates | Multi-year for admin-capable templates | Longer misuse window if misissued |

- Treat missing approval on a low-impact template, such as an internal document-signing template with directory-built subjects, as a hygiene note, not a critical finding. Context decides severity.
- Conversely, do not downgrade ESC1 because approval is enabled if the same test shows approval is routinely granted without review, or if the tester can approve their own request under ESC7.

### Family D - Object control (ESC4, ESC5, ESC14)

| Variant | Object controlled | Signal in ACL review | Typical abuse step |
|---|---|---|---|
| ESC4 template write | Certificate template object | Non-admin has write, write-DACL, or ownership on template | Edit template to add ESC1 conditions, then enroll |
| ESC5 PKI object write | Enrollment services, NTAuthCertificates, CA container objects | Broad write on PKI container objects | Add a rogue CA cert to NTAuth or edit CA settings |
| ESC5 CA ACL | CA security descriptor | Non-admin manage-CA or manage-certificates right | Change CA behaviour or approve own requests |
| ESC14 explicit mapping write | Target account altSecurityIdentities attribute | Non-admin can write that attribute on a privileged account | Add a mapping from attacker cert to the target |

ESC4 detail:

- The tester does not need to actually edit a production template to prove the ACL condition in most engagements. Read the ACL, show the exact right, and, if an edit proof is authorized, edit a copy or a test template rather than the live template used by the business.
- If an edit proof is authorized on the live template, snapshot every original value first, make the single change, enroll, then restore and verify restoration field by field.

ESC5 detail:

- NTAuthCertificates is the forest's trust list for authentication. Write access there is tier-zero regardless of templates.
- CA container and enrollment services objects influence which CAs clients and domain controllers trust and discover. Treat unexpected writers on any PKI container as a finding even without a full chain.

ESC14 detail:

- Explicit certificate mappings bind a certificate to an account by issuer and subject or serial data in the account's mapping attribute. If a non-administrator can write that attribute on a privileged account, they can bind their own certificate to it.
- Distinguish strong mapping types from weak ones in the report; remediation usually means removing weak mappings and restricting who can write the attribute.

### Family E - CA management abuse (ESC7)

| Variant | Required condition | Signal | Edge case |
|---|---|---|---|
| Self-approval | Requester also holds certificate manager role | Same principal in requester and manager sets | Role separation may exist on paper only |
| Pending request theft | Manager role can view and approve or retrieve others' pending requests | Pending queue readable by test manager account | Requires a victim request to be pending at test time |
| CA settings change | Manage-CA right held broadly | ACL on CA lists non-admin manage rights | Changing audit or approval settings is itself impact |
| Backup and key access | Non-admin can back up CA including key material | Backup rights or host access for non-admins | Host compromise of the CA is out of template scope, note separately |

- ESC7 proofs are sensitive because they involve other people's real pending requests. Prefer a proof using the tester's own pending request and a second test account in the manager role.
- Never approve, deny, or retrieve a real user's pending request as part of a test unless that exact action was authorized.

### Family F - Relay and coercion to enrollment (ESC8, ESC11)

| Variant | Target interface | Condition | Signal |
|---|---|---|---|
| ESC8 HTTP web enrollment | Web enrollment over HTTP | NTLM accepted, no EPA, HTTP exposed | Endpoint answers NTLM challenge over plain HTTP |
| ESC8 HTTPS without EPA | Web enrollment over HTTPS | NTLM accepted, EPA not required | Relay possible where channel binding is not enforced |
| ESC11 RPC enrollment | ICPR interface on the CA | RPC encryption for enrollment not enforced | CA flag for RPC encryption is off |
| Coercion pairing | Any of the above | A separate coercion primitive forces a machine to authenticate outward | Machine account is the relayed identity |

Relay proof discipline:

- Relay proofs demonstrate that an authentication from a victim machine or user can be forwarded to the enrollment endpoint to obtain a certificate for that victim identity.
- Use a dedicated test machine as the coerced victim wherever possible. Coercing a real domain controller or file server must be separately authorized, time-boxed, and announced to the client contact, because it generates authentication events on tier-zero systems.
- A certificate obtained for a machine account is then used for the agreed identity proof only, for example obtaining a ticket for that machine identity and showing its group memberships.
- Do not chain a relay-obtained certificate into further lateral movement as part of the same finding unless that chain is the agreed proof. Record it as a possible next step instead.
- Note the relay source and target precisely: protocol, endpoint URL or interface, authentication type relayed, and whether signing or channel binding would have blocked it.

### Family G - Policy group link and mapping (ESC10, ESC13)

| Variant | Required condition | Signal | Edge case |
|---|---|---|---|
| ESC10 weak mapping, Schannel | DC registry allows weak Schannel mapping | Mapping mode value is permissive | Affects TLS client-cert logon paths |
| ESC10 weak mapping, Kerberos | DC registry allows weak Kerberos mapping, or full enforcement not enabled | Enforcement mode not at strong setting | Behaviour differs by patch level; record OS build |
| ESC13 OID group link | Issuance policy OID linked to a privileged group, template carries that policy | Policy OID on template has a group link entry | Logon with the cert grants group-equivalent rights |
| ESC13 variant | Policy linked via universal group | Linked group is broadly nested | Effective membership may exceed the named group |

ESC10 detail:

- After public exploitation of certificate mapping weaknesses, domain controllers gained strong mapping and enforcement modes. Many estates remain in a compatibility mode. The finding is the mode, plus a certificate whose mapping is ambiguous between two principals.
- Record patch level and the exact registry values observed. The same template can be safe on a fully enforced DC and unsafe on a DC left in compatibility mode, and a forest can contain both.

ESC13 detail:

- When a certificate carries an issuance policy OID that is linked to a group, authentication with that certificate can confer the linked group's effective rights.
- Enumerate policy OIDs per template and resolve any group links in the directory. A policy OID with no group link is informational.

### Enrollment endpoint review (all families)

| Endpoint | What to record | Common unsafe state |
|---|---|---|
| Web enrollment pages | Auth type, HTTP vs HTTPS, EPA | NTLM over HTTP |
| CEP / CES | Policy server auth, renewal rules | Username-password auth with broad rights |
| NDES / SCEP | Challenge password handling, device template | Static challenge, admin-capable device certs |
| RPC / DCOM enrollment | Encryption requirement, ACL | Encryption not enforced (ESC11) |
| Third-party portal | Who can request, approval workflow | Portal service account with unconstrained enrollment |

- Endpoints inherit template risk. A safe template published only through an unsafe relayable endpoint can still yield certificates for relayed identities if the endpoint accepts requests for that template.

### Numbering reconciliation - ESC1 to ESC17 across sources

The task of verifying the current published numbering produces a genuinely messy answer, and this file states it plainly instead of picking one source silently.

| Range | Origin | Status |
|---|---|---|
| ESC1-ESC8 | SpecterOps, Certified Pre-Owned (Schroeder and Christensen, June 2021) | Stable across every source consulted; the original whitepaper also paired each with PREVENT/DETECT guidance |
| ESC9, ESC10 | Community and tool research following Microsoft's KB5014754 certificate-mapping changes (2022) | Stable in meaning: ESC9 is the template-side missing SID security extension (CT_FLAG_NO_SECURITY_EXTENSION); ESC10 is the DC-side weak mapping configuration. Older summaries that describe ESC9 as a "policy OID / szOID trick" are describing the pre-KB5014754 mechanism loosely and should not be repeated as the definition |
| ESC11 | Compass Security research (2022) on relay to the ICPR RPC enrollment interface | Stable |
| ESC12 | Documented by Hans-Joachim Knobloch: shell access to a CA whose key is held in a YubiHSM2, whose Key Storage Provider reads its authentication key from a clear-text registry value and does not check the calling account, allowing a low-privileged local user to have the HSM sign attacker-chosen material (a "golden certificate" outcome) | Real and published, but categorically different: it is a CA-host compromise consequence, not a remote template or configuration flaw, and Certipy neither detects nor exploits it. Earlier editions of this catalogue that stated "there is no ESC12" were wrong; the correct statement is that ESC12 exists and is a post-compromise host issue. Any client report citing ESC12 should still be mapped to this root cause in words |
| ESC13 | SpecterOps research (2024) on issuance policies linked to groups | Stable |
| ESC14 | Explicit weak mappings in altSecurityIdentities (community / Certipy wiki lineage) | Stable in meaning; tool detection is limited - Certipy documentation notes ESC14 is not directly detected and must be enumerated by directory review |
| ESC15 | TrustedSec research, "EKUwu" (2024); Microsoft tracked the underlying issue as CVE-2024-49019 and patched it in November 2024 | Stable: application-policy injection against schema version 1 templates. On a patched CA the injection is blocked; a success is therefore also a patch-state finding |
| ESC16 | Certipy wiki lineage: the CA is configured to omit the SID security extension from all issued certificates (the OID sits in the CA policy module's DisableExtensionList), which is ESC9's condition lifted from one template to the whole CA | Stable in current Certipy documentation; absent from older defensive checklists that stop at ESC15, which explains contradictory "complete" lists in client reports |
| ESC17 | Certipy wiki lineage: enrollee-supplied subject on a template carrying Server Authentication, letting the requester obtain a certificate naming a server (the documented target class is a WSUS host, bridging into update abuse) | The newest and least uniformly adopted number. Some secondary sources use ESC17 for hybrid / cloud issuance ideas instead. This file uses the Certipy-documented server-authentication meaning and always states the root cause in words, so a reader using the other convention can still follow the finding |

Rules that follow from the reconciliation:

- Never renumber a client's existing finding to match this file; map it by root cause and note both labels.
- A tool's ESC labels are version-dependent. Record the tool name and version with every label, and verify the underlying fields by a second source (template export, CA configuration, or directory query).
- Where a source lists only ESC1-ESC15, it is not necessarily wrong about those fifteen; it is incomplete about ESC16 and silent on ESC17. Say exactly that in a retest report rather than declaring the earlier report fabricated.
- Microsoft Defender for Identity publishes AD CS posture assessments for a subset (documented for ESC1, ESC2, ESC3, ESC4, ESC6, ESC7, ESC8, ESC11, and ESC15 in Microsoft Learn material). Absence of a Defender assessment for an ESC is not evidence the condition is absent.

### Template anatomy - every field that decides an ESC

| Field (as stored / displayed) | Where it lives | Which ESCs it decides | Reading discipline |
|---|---|---|---|
| msPKI-Certificate-Name-Flag | Template object in the Configuration naming context | ESC1 (enrollee supplies subject bit), ESC17 (same bit, server EKU) | Read the bit, not the console checkbox label alone; consoles differ by version |
| msPKI-Enrollment-Flag | Template object | ESC9 (CT_FLAG_NO_SECURITY_EXTENSION, 0x80000, lives here), approval and publication behaviour | A template can look safe in the name flag and still carry the no-security-extension bit here |
| pKIExtendedKeyUsage / EKU list | Template object | ESC2 (Any Purpose 2.5.29.37.0 or empty), ESC3 (agent EKU), ESC17 (server authentication) | An empty EKU list is not "no use"; in several relying parties it behaves as any-purpose - test the named relying party |
| msPKI-RA-Signature | Template object | ESC1/ESC2 severity (authorized signatures required) | Zero is the unsafe value for authentication-capable templates |
| msPKI-RA-Application-Policies and issuance policies | Template object and OID objects | ESC13 (policy OID with a group link), ESC15-adjacent policy handling | Resolve every policy OID to its object; a policy with no group link is informational |
| msPKI-Template-Schema-Version | Template object | ESC15 (version 1), ESC3 v1 variant | Record for every template, so the v1 population is countable estate-wide |
| msPKI-Minimal-Key-Size, validity and renewal periods | Template object | Severity context (weak keys, long-lived misissued certs) | A two-year validity on an admin-capable template doubles the exposure window of every other flaw on it |
| Enrollment and autoenrollment ACEs | Template security descriptor | ESC1-ESC3, ESC15, ESC17 (who may enroll), ESC4 (who may write) | Resolve group nesting to effective principals; Authenticated Users and Domain Computers grants are the high-signal ones |
| Autoenrollment flags and GPO autoenrollment | Template plus Group Policy | Exposure multiplication: autoenrollment can issue at scale without a human request | A dangerous template with autoenrollment is a fleet-wide issuance, not a single request |
| Application policies in the request (schema v1) | Request, not the template | ESC15 | On an unpatched CA, policies supplied in the request are carried into the issued certificate on v1 templates |
| Superseded templates and template state | Template object | Hygiene: a vulnerable template superseded on paper but still published and enrollable is still vulnerable | "Replaced" is not a state the CA enforces; published plus enrollable is the test |

### CA configuration anatomy - beyond the templates

| Setting | Where it lives | ESC / risk | Safe state and verification |
|---|---|---|---|
| EDITF_ATTRIBUTESUBJECTALTNAME2 | CA policy module EditFlags registry value | ESC6 | Bit cleared; verify by registry read on the CA (via the CA owner) and by a test request against the safest template |
| DisableExtensionList | CA policy module registry value | ESC16 (if it contains OID 1.3.6.1.4.1.311.25.2) | OID absent; verify by registry read and by inspecting the extensions of a freshly issued test certificate |
| IF_ENFORCEENCRYPTICERTREQUEST | CA interface flags registry value | ESC11 | Flag set; verify by configuration read, and the relay proof is gated separately |
| Web enrollment and CES EPA state | IIS configuration on the enrollment server(s) | ESC8 | HTTPS only, EPA required, NTLM disabled or restricted (KB5005413 guidance); Windows Server 2025 enables EPA by default for new web enrollment installs per Certipy documentation notes, upgraded servers still need manual configuration - verify per server |
| CA security descriptor (ManageCA, ManageCertificates, Read, Enroll) | CA object / CA security configuration | ESC7, ESC5-adjacent | Only CA administrators and certificate managers, as separate populations; verify the resolved membership, not the group names |
| Certificate manager restrictions | CA configuration | ESC7 containment: a manager should not be able to approve requests for arbitrary templates or requesters | Restrictions configured per manager where the role is delegated at all |
| Enrollment agent restrictions | CA configuration | ESC3 containment: which agents may request for which groups and templates | Configured; an unrestricted agent population negates template-level care on the second step |
| AuditFilter and CA logging level | CA registry / audit configuration | Detection for every ESC | Auditing enabled for issuance, denial, template, and management events before the assessment window, so the test itself is visible to the client |
| CA backup posture | CA host and backup platform | Key material exposure: a CA database plus key backup is a mint | Backup operators on the CA host inventoried as Tier 0; backup encryption and custody recorded |
| Key storage provider and HSM | CA host configuration | ESC12 (YubiHSM2 KSP behaviour) | No clear-text HSM authentication material in the registry; no unprivileged interactive logon on the CA host at all |
| CRL and AIA publication health | CDP/AIA URLs and the published CRLs | Availability and revocation reality: an unreachable CRL makes revocation checks fail open in many relying parties | Fresh CRLs reachable at every published URL from a client network position, tested, not assumed |
| CA certificate validity and chain | CA certificates in the forest's NTAuth and AIA containers | Trust scope: NTAuthCertificates membership is what makes a CA trusted for AD authentication | Every CA certificate in NTAuth is accounted for by a live, intended CA; a stale or foreign CA certificate there is a critical finding on its own |
| Policy and exit modules, custom scripts | CA host | Non-default modules execute code in the CA's security context on request events | Non-default modules inventoried with owners; an unowned custom module on a CA is reported like an unowned service on a DC |
| Pending request queue hygiene | CA database | ESC7 surface and social surface: stale pending requests reveal who asked for what | Queue reviewed; the assessment never reads real users' pending request contents beyond metadata the CA owner provides |

### Certificate mapping in depth - Schannel vs PKINIT, implicit vs strong

| Path | How the mapping is decided | Weak form | Strong form | ESCs that live here |
|---|---|---|---|---|
| Kerberos PKINIT (KDC) | The KDC maps the certificate to an account for ticket issuance | Implicit mapping by UPN or name, accepted when the DC is in compatibility mode or the certificate lacks a SID extension | SID security extension matching the account, or a strong explicit mapping; enforcement mode rejects weak mappings (KB5014754 timeline: compatibility by default from May 2022, enforcement by default from February 2025, registry opt-out no longer honoured from September 2025) | ESC9, ESC10, ESC14, ESC16 |
| Schannel (TLS client authentication to a service on a Windows server) | The server's Schannel layer maps the certificate, historically consulting CertificateMappingMethods registry flags including a UPN-mapping bit | UPN-based mapping enabled by weak flag values (the pre-hardening default family) | Current default CertificateMappingMethods 0x18 (S4U2Self-based strong methods, per Microsoft documentation summaries); explicit strong mappings | ESC10 (Schannel variant), ESC14 |
| Explicit mapping (altSecurityIdentities) | An administrator-written string on the account binds a certificate by issuer/subject, serial, subject key identifier, or public-key hash forms | Subject-only or issuer-plus-subject strings (X509:<S>... and <I>...<S>... forms) can collide or be satisfied by a certificate from a broadly enrollable template | Serial-qualified (X509:<I>...<SR>...) or public-key-hash (X509:<SHA1-PUKEY>...) forms, written only by PKI administrators | ESC14 |
| Key-trust mapping (msDS-KeyCredentialLink) | The account carries key credentials; authentication proves possession of the matching private key (the shadow-credentials mechanism, bridging to the general AD ACL catalogue) | Any write access to the attribute by non-administrators | Write access restricted to administrators and the account's legitimate provisioning flow | Adjacent to ESC14 in effect; classified as an AD ACL finding, cross-referenced here |
| Smart-card logon and Windows Hello for Business | Certificate or key-trust based, with their own mapping and provisioning flows | Legacy certificates without SID extensions still in circulation | Re-issued certificates carrying the SID extension; strong mapping enforced | ESC9/ESC16 exposure concentrates here because these populations re-enroll slowly |

Mapping assessment rules:

- Record, per DC set: operating system, the February and September 2025 update state as it applies, StrongCertificateBindingEnforcement value where it still exists, and Schannel CertificateMappingMethods value. A forest can legitimately contain mixed states during migration; the mixed state is the reportable fact.
- KDC events 39, 40, and 41 (documented in the KB5014754 guidance) record certificate-authentication outcomes and are the evidence source for whether weak mappings are being used in production, not only in the test.
- A certificate issued before the CA could emit SID extensions does not gain one retroactively. Populations must re-enroll; an enforcement claim without a re-enrollment plan for legacy smart cards and device certificates is incomplete.
- Test the relying party named in the finding. PKINIT enforcement on the DCs does not prove a third-party VPN gateway or an internal web application validates mapping strongly; those are separate, named tests or named hypotheses.

### ESC12, ESC16, and ESC17 - full entries

ESC12 - CA host with a YubiHSM2 (post-compromise class):

| Aspect | Detail |
|---|---|
| Root cause | The CA's private key is used through a YubiHSM2 Key Storage Provider that reads its authentication key from a clear-text registry value (HKLM\SOFTWARE\Yubico\YubiHSM\AuthKeysetPassword in the documented research) and does not verify which Windows account is calling it |
| Precondition | Some logon (even low-privileged) on the CA host itself. This is not reachable from the network by an ordinary domain user, which is why it must never be graded like ESC1 |
| Mechanism, methodology level | A local user associates the CA certificate in their own store with the HSM-held key and uses native certificate tooling to sign attacker-chosen material, producing a forged certificate (the "golden certificate" outcome) without extracting the key from the HSM |
| Why an HSM did not prevent it | The HSM protects key extraction. It does not, in this configuration, protect key use: the authentication material needed to ask the HSM to sign was itself stored unprotected on the host |
| Detection | Host-side only: SACL/auditing on the registry value, interactive logon auditing on the CA, and reconciliation of certificates in use against the CA database (a forged certificate has no database entry - the only reliable after-the-fact signal) |
| Remediation owner | The CA host's platform owner, not only the PKI team: no unprivileged interactive logon on a CA, HSM client software and firmware at Tier 0 patch level, authentication material not stored in clear text |
| Tooling note | Certipy neither detects nor exploits ESC12; the documented interface is native Windows certificate tooling on the CA host. Any source claiming a remote Certipy ESC12 check is misdescribing it |

ESC16 - SID security extension disabled CA-wide:

| Aspect | Detail |
|---|---|
| Root cause | The CA policy module's DisableExtensionList contains the SID extension OID (1.3.6.1.4.1.311.25.2), or the CA predates the KB5014754-era updates and cannot emit the extension, so no certificate it issues carries the account SID |
| Relationship to ESC9 | ESC9 is the same absence caused by one template's flag; ESC16 is the same absence caused by the CA for every template. Enumeration that only reviews templates misses ESC16 exactly as it misses ESC6 |
| Precondition for impact | A DC still accepting implicit mapping for the affected certificates, plus any client-authentication template the attacker can enroll in. Under full strong-mapping enforcement, certificates without the extension fail authentication - which converts ESC16 from an escalation into an availability and migration finding. State which of the two the estate's enforcement level produces; do not claim both |
| Detection | Configuration review of the CA registry value, Certipy-class enumeration flags it, and inspection of a freshly issued certificate's extension list. No directory event records the registry change itself |
| Remediation | Remove the OID from DisableExtensionList, restart the certificate service, patch the CA to a level that emits the extension, and re-issue affected certificate populations |

ESC17 - enrollee-supplied subject for server authentication:

| Aspect | Detail |
|---|---|
| Root cause | The ESC1 conjunction (requester supplies the subject, broad enrollment, no approval) on a template whose EKU is Server Authentication instead of Client Authentication |
| Resulting identity | Not a user: a server. The certificate lets its holder stand in for the named server in TLS, for any client that trusts the CA |
| Documented target class | A WSUS host name is the documented example in Certipy-lineage material: clients that trust the CA complete TLS to the attacker's endpoint as if it were WSUS, after which update traffic can be answered or relayed. Other TLS services that authenticate servers only by a CA-issued certificate for their name are the same class |
| Grading discipline | Grade by the named server's role: a certificate for a WSUS host, an internal update or deployment server, or an IdP-adjacent service is a supply-chain finding; a certificate for a test web server is not |
| Detection | CA issuance records where the requester and the certificate's DNS name belong to unrelated owners; template-level detection is identical to ESC1 with the server EKU |

### Enrollment agent abuse in depth (ESC3 chains)

| Chain element | What to enumerate | Edge case that breaks naive claims |
|---|---|---|
| First template (agent) | EKU includes Certificate Request Agent (1.3.6.1.4.1.311.20.2.1); enrollment rights; approval and signature requirements | An agent certificate alone does nothing; reports that stop here have found a precondition, not a path |
| CA enrollment agent restrictions | Which agents may act, for which target groups, on which templates, as configured on the CA | Restrictions set on the CA can silently save a bad template pair; restrictions absent can silently doom a good one. Check the CA, not only the templates |
| Second template (on-behalf-of target) | Whether it accepts requests signed by an enrollment agent (its authorized-signature / application-policy requirements reference the agent EKU), and its own identity payload (EKUs, subject source) | A second template that builds the subject from the directory for the named target is the design working as intended for legitimate helpdesk enrollment; the finding is the breadth of who the agent may request for |
| Target population | Which users the agent may request for, in configuration and in practice | "Any user" versus "one OU's users" is the severity difference |
| Proof discipline | Two enrollments, both recorded: the agent certificate, then one on-behalf-of request for the agreed test target only | Never request on behalf of a real user outside the target list, even though the mechanism allows it - the test target exists precisely for this chain |

### NTLM relay to AD CS in depth (ESC8 family and its neighbours)

| Element | Detail |
|---|---|
| Why AD CS is the relay target of choice | A successful relay to an SMB server yields a session; a successful relay to enrollment yields a certificate - a durable credential for the relayed identity that survives the session, the password, and often the incident response that only resets passwords |
| Template constraint on relayed requests | The relayed identity can only enroll in templates it may enroll in. The classic DC-machine result works because machine templates (for example the Domain Controller template family) are enrollable by machine accounts. Record which template the relayed request used; a relay proof that names no template is incomplete |
| Web enrollment (ESC8) | HTTP, or HTTPS without EPA, accepting NTLM. KB5005413 is Microsoft's hardening guidance for this surface. Removing web enrollment entirely is a legitimate remediation where nothing depends on it |
| CES (Certificate Enrollment Web Service) | The same relay logic applies to CES endpoints accepting NTLM or username/password authentication without EPA; CES is frequently deployed for non-domain or cross-forest enrollment and forgotten in ESC8 reviews that only look for the classic web pages |
| CEP (Certificate Enrollment Policy Web Service) | Policy disclosure is lower impact, but CEP configuration reveals templates and CAs to an authenticated caller; record it in enumeration |
| RPC enrollment (ESC11) | Relay to the ICPR interface where IF_ENFORCEENCRYPTICERTREQUEST is not enforced; the protection is CA-side, so the check is a CA configuration read, and the proof follows the relay gate |
| Coercion pairing | PetitPotam-class (MS-EFSRPC) and Printer Bug-class (MS-RPRN) coercion are the documented pairings that make a DC authenticate out. Both are patch- and configuration-sensitive; the Microsoft Threat Intelligence case study in the adversary section used PetitPotam for exactly this pairing. Coercing a DC needs its own authorization, always |
| Relay of a user vs a machine | A relayed user yields a user certificate (bounded by that user's enrollment rights); a relayed machine yields a machine certificate whose PKINIT result carries the machine's group memberships and, for a DC, Tier 0 weight |
| Post-relay authentication | The obtained certificate is used via PKINIT (the UnPAC step can also recover the identity's NT hash). Record which was done; a hash recovery widens the proof's consequences and its cleanup (the account's password may now need rotation, which for a machine account has channel consequences - agree this before the proof) |
| Defences that actually compose | EPA on every enrollment endpoint, HTTPS only, NTLM restrictions, signing/channel binding on the coercion side, spooler and EFS hardening on DCs, and tiering so a workstation cannot reach enrollment endpoints with a DC's authentication in the first place. Any one alone leaves a documented variant open |

### Detection engineering for AD CS - events, correlations, and hunts

| Signal | Source | What it catches | Tuning note |
|---|---|---|---|
| Template modified | CA / directory events 4899 (template updated) and 4900 (template change auditing family) as documented for template ACL remediation; directory event 5136 on the template object | ESC4 in progress, ESC15 preparation | Any template change outside a change window is review-worthy; PKI templates change rarely |
| Certificate request and issuance | CA database and event log: request submitted, issued, denied, and pending events (the 4886/4887 request received/approved family and 4888 denial family in the CA's audit configuration) | All ESC issuance | Baseline requesters per template; a first-seen requester-template pair is the hunt |
| SAN mismatch hunt | CA records joined on requester vs issued SAN | ESC1, ESC6, ESC9/ESC16 chains: the issued identity differs from the requester | The single highest-value AD CS hunt; it is a join, not a threshold |
| PKINIT with a young certificate | DC KDC events (39/40/41 family for mapping outcomes; 4768 for the ticket) joined to CA issuance time | First use of a misissued certificate, often within minutes in documented intrusions | Certificates legitimately used at enrollment time (device provisioning) need a per-template baseline, not a global suppression |
| DC account authenticating to enrollment | Network and CA logs: a DC's identity requesting from a host that is not the DC | ESC8 relay in progress - Microsoft Threat Intelligence calls a DC account authenticating to web enrollment from a device that is not that DC a strong pivot signal | Near-zero legitimate occurrences in most estates |
| CA management actions | CA audit events for management and role changes; directory events on PKI containers and NTAuthCertificates | ESC5, ESC7 | CA role changes are rarer than template changes; alert on all of them |
| altSecurityIdentities writes | Directory event 5136 naming the attribute | ESC14 preparation | Only PKI administrators have a routine reason to write this attribute |
| Policy OID and group-link changes | Directory events on OID objects in the Configuration context | ESC13 preparation | OID objects change almost never outside PKI projects |
| Enrollment endpoint authentication anomalies | IIS logs on enrollment servers: NTLM use, HTTP (not HTTPS) requests, requests from server-class source addresses | ESC8 attempts and successes | Keep IIS logs for enrollment servers at the same retention as DC logs; they are usually the first logs discarded and the ones this hunt needs |
| Defender for Identity posture and alerts | Microsoft Defender for Identity AD CS assessments (documented for a subset of ESCs) and its certificate-abuse alerts | Known ESC conditions, continuously | A posture assessment is a lead to verify by configuration read, the same discipline as a tool label |
| Forged certificate in use (ESC12 class) | Reconciliation: certificates presented for authentication whose serials do not exist in the issuing CA's database | Golden-certificate use | Requires collecting presented-certificate data at relying parties; where that is impossible, say so rather than claiming coverage |

Detection gaps to state honestly in reports:

- A CA with AuditFilter effectively disabled produces almost none of the CA-side events above; the first detection finding is the audit configuration itself.
- Revocation checking is uneven across relying parties, so "the certificate was revoked" is not, by itself, evidence that authentication with it stopped everywhere. Name the relying parties tested.
- Certificate issuance for legitimate automation (device provisioning, SCEP/NDES flows, Intune-delivered certificates) is high-volume; hunts must be per-template and per-requester-class or they will be tuned off.

### Hardening verification - retest criteria per family

| Family | Fix | Retest that proves it |
|---|---|---|
| ESC1 / ESC17 | Subject built from the directory, or enrollment restricted plus approval required | Repeat the original request: it fails, pends, or issues only the requester's own identity (user case) or an authorized server name (server case) |
| ESC2 | EKUs reduced to the intended set; broad enrollment removed | A request from the previously broad group fails, and an issued certificate from the fixed template cannot authenticate to the named relying party |
| ESC3 | Agent template restricted; CA enrollment agent restrictions configured | The two-step chain is attempted with test identities and fails at the restricted step |
| ESC4 / ESC5 | Template and PKI object ACLs reduced to PKI administrators; ownership corrected | ACL exports before/after, plus a write attempt with the test account that now fails |
| ESC6 | EditFlags bit cleared and the CA service restarted | A request carrying a SAN against the previously safest template issues without the supplied SAN, or fails |
| ESC7 | CA roles separated and restricted; manager restrictions set | A test manager account cannot approve a request outside its restriction, and cannot approve its own request |
| ESC8 | HTTPS only, EPA required, NTLM removed or restricted, or web enrollment removed | The relay proof is re-attempted under its gate and fails at the endpoint; IIS configuration is exported as evidence |
| ESC9 / ESC16 | Template flag cleared / OID removed from DisableExtensionList; CA patched to emit the extension | A newly issued certificate is inspected and carries the SID extension naming its real account |
| ESC10 | DCs at strong-mapping enforcement (post-September 2025 state), Schannel CertificateMappingMethods at the strong default | A weakly mapped test certificate is rejected by the KDC and by the named Schannel relying party, with the rejection events captured |
| ESC11 | IF_ENFORCEENCRYPTICERTREQUEST set and the CA service restarted | An unencrypted RPC enrollment attempt fails |
| ESC12 | CA host logon restricted; HSM authentication material no longer in clear text; HSM client patched | Host configuration review; no remote retest exists, and the report says so |
| ESC13 | Group link removed from the issuance policy OID, or the template stops carrying the policy | A certificate from the fixed template no longer confers the linked group's rights at logon |
| ESC14 | Weak explicit mappings rewritten in strong forms or removed; write access to altSecurityIdentities restricted | Mapping export before/after; a certificate matching only the old weak mapping no longer authenticates as the target |
| ESC15 | CA patched for CVE-2024-49019; v1 templates retired or replaced with v2+ | The application-policy injection request is re-attempted on the remaining v1 population (ideally none) and the injected policy does not appear in the issued certificate |
| Cross-cutting | CA tiered as Tier 0; validity shortened on sensitive templates; revocation process tested | A tabletop or live revocation of a test certificate is timed and its effect verified at the named relying parties |

### Adversary grounding

How real actors have used this technique class, anchored to MITRE ATT&CK and public vendor threat intelligence. AD CS has a shorter public operational record than password and Kerberos attacks, and this section does not inflate it.

| Source / actor | Anchor | Documented behaviour | Prevalence |
|---|---|---|---|
| Microsoft Threat Intelligence case study, October 2026 - two human-operated intrusions, explicitly not attributed to a named actor | ESC1 and ESC8 as named by Microsoft; PetitPotam coercion; PKINIT; DCSync (T1003.006) | In the first intrusion, after help-desk impersonation over Teams and Quick Assist access, the operator abused an ESC1 template to obtain certificates for privileged accounts (three, then more in a second wave) and performed DCSync within a short time of obtaining a privileged certificate, then used a renamed file-copy tool for exfiltration. In the second, the operator used PetitPotam to make a DC authenticate out, relayed that NTLM authentication to web enrollment (ESC8), obtained a certificate for the DC account from a machine template, and used it for PKINIT. Microsoft Defender generated ESC8-related alerts in the second case and the workstation was isolated | Proven in the wild, unattributed - which is itself the lesson: AD CS abuse is now commodity human-operated tradecraft, not a signature of one named group |
| Ransomware and human-operated intrusion reporting (multiple vendors) | T1557 (Adversary-in-the-Middle, relay family), T1003.006 | Public post-incident reporting repeatedly documents the relay-to-AD CS and certificate-to-DCSync sequence as a fast path from a workstation foothold to domain dominance, which is why Defender for Identity built AD CS posture assessments and ESC-specific alerts | Proven in the wild as a pattern; individual case attribution varies by report and must be cited per case |
| ATT&CK technique coverage | T1557.001 family for relay concepts; T1649 in current ATT&CK for steal-or-forge of certificates as a technique home | ATT&CK's certificate-related coverage has evolved; where a report maps an ESC to an ATT&CK ID, record the ATT&CK version, because the mapping has not been stable across versions | Reference anchor, not an incident claim |
| ESC12, ESC13, ESC15, ESC16, ESC17 as classes | Primary research posts (Knobloch for ESC12; SpecterOps for ESC13; TrustedSec for ESC15 / CVE-2024-49019; Certipy documentation for ESC16 and ESC17) | Published research and tooling support, with defensive guidance. Public reporting of operational use is sparse to absent for these specific classes at the time of writing | Lab-documented / research-proven; do not present them as observed actor tradecraft |
| PetitPotam and coercion tooling generally | T1557 family; the original PetitPotam research (2021) | Coercion tooling is widely used operationally, and its highest-value documented pairing is relay to AD CS rather than relay to SMB, precisely because the output is a durable certificate | Proven in the wild (as a pairing pattern) |

Grounding rules for this file:

- The strongest public AD CS incident evidence is incident reporting (Microsoft's case study above), not actor profiles. Cite incidents as incidents and actors as actors; do not merge them into an attribution neither source made.
- An ESC condition existing in an estate is exposure, not evidence of exploitation. Exploitation evidence is a CA database entry, a presented certificate, or a KDC record - name which one a claim rests on.
- Where a client asks "are attackers using this?", the honest graded answer is: ESC1 and ESC8, yes, documented in real intrusions; the relay and coercion pairings, yes; the higher-numbered classes, published and tooled, with a thin public operational record so far.

### Endpoint and protocol review - extended

| Endpoint / protocol | Enumeration questions | Failure modes beyond the ESC labels |
|---|---|---|
| NDES / SCEP | Is a challenge password used, is it static, who can request one, and which template do device requests land on? | A static challenge plus an admin-capable device template turns network access into device identity; SCEP-delivered certificates also have their own strong-mapping story (the SID extension must be added by the delivery flow, as Microsoft documented for Intune SCEP/PKCS with connector version requirements) |
| Intune Certificate Connector (PKCS / SCEP delivery) | Connector version, which templates it may request, and whether issued certificates carry the SID extension | A connector that requests on behalf of all users is an enrollment-agent-class principal; its host and service account are Tier 0 |
| Third-party MDM / provisioning portals | Who may request, what approval exists, which service account enrolls | The portal's service account often holds enrollment rights far beyond any human population; enumerate it as a principal |
| RPC / DCOM enrollment (ICertRequest) | Encryption enforcement (ESC11), interface ACLs, firewall reachability from user networks | Reachability itself: workstations that can reach every enrollment interface give relay proofs more targets; segmentation is a compensating control worth recording |
| Web enrollment pages (classic) | Authentication methods offered, HTTP exposure, EPA, whether the pages are used at all | An unused web enrollment installation is pure surface; removal is the cleanest finding closure in this whole file when it applies |
| CES / CEP | Authentication type per endpoint, EPA, renewal-only restrictions | A CES endpoint left in username/password mode for a decommissioned cross-forest project is a standing credential-to-certificate exchange |
| Autoenrollment via GPO | Which OUs and templates autoenroll, and what happens on failure | Autoenrollment can re-issue a fixed template's certificates at scale after remediation - plan the re-issuance, do not let it surprise the retest |
| EST / ACME-style gateways in front of AD CS | Whether a modern front-end re-implements approval and identity checks or passes requests through | A gateway is a relying party and a requester at once; its mapping decisions are in scope when it fronts an in-scope CA |

### Persistence and impact framing specific to certificates

- A misissued certificate is persistence by default: it survives password resets of the impersonated account, helpdesk unlocks, and most workstation reimaging, because the credential lives with the requester, not on the victim's host.
- Incident response for a proven AD CS finding therefore has three separate workstreams: revoke the certificates (and verify relying parties honour it), rotate the impersonated accounts' passwords where a hash was also recovered (UnPAC), and fix the template or CA condition. Doing only the third leaves live credentials in circulation.
- Validity period is an impact multiplier in every severity statement: state it. A one-year ESC1 certificate and a ten-year subordinate-CA-class certificate (ESC2 variant) are not the same finding at the same label.
- Subordinate CA issuance (the ESC2 variant where a template can issue a CA certificate) breaks the revocation model itself: certificates minted under the rogue subordinate do not appear in the real CA's database. Grade it as a CA-compromise class finding, not as a template hygiene note.
- Conversely, do not inflate: a certificate that cannot map to any account on the estate's enforced DCs, for a template whose only EKU is document signing, is a real but bounded finding. Its statement names the relying parties actually tested.

### Assessment checklists - line-level prompts

Enumeration completeness:

- [ ] Every enterprise CA in the forest listed, with host, version, and patch level.
- [ ] Every CA's published templates listed; unpublished templates recorded separately.
- [ ] Standalone and foreign CAs distinguished from enterprise CAs, with the NTAuth store as the trust evidence.
- [ ] Every template's schema version recorded.
- [ ] Every template's EKUs recorded, including empty and Any Purpose lists.
- [ ] Every template's subject source and SAN rules recorded.
- [ ] Approval and authorized-signature requirements recorded per template.
- [ ] Effective enrollment rights resolved through nesting per template.
- [ ] Template write rights (ESC4 surface) recorded per template.
- [ ] CA EditFlags, DisableExtensionList, and interface flags recorded per CA.
- [ ] CA role populations (ManageCA, ManageCertificates) resolved to people-class accounts.
- [ ] Enrollment agent restrictions read on every CA.
- [ ] Every enrollment endpoint inventoried, including CES, NDES, and third-party portals.
- [ ] DC mapping state recorded per DC set, with patch levels.
- [ ] altSecurityIdentities population sampled for weak mapping forms.
- [ ] Issuance policy OIDs resolved to group links.
- [ ] CRL and AIA URLs tested from a client position.
- [ ] CA audit configuration recorded before any enrollment.

Proof discipline:

- [ ] One candidate selected and re-confirmed in scope before enrollment.
- [ ] Target identity is the agreed test identity.
- [ ] Request ID recorded before issuance completes.
- [ ] Serial and thumbprint entered in the revocation list at issuance.
- [ ] Issued certificate inspected as issued, not as requested.
- [ ] One authentication proof, of the agreed type, to the agreed relying party.
- [ ] No real user's pending request viewed, approved, or retrieved.
- [ ] No live template edited without a snapshot and a verified restore.
- [ ] Relay or coercion proofs used the agreed victim host only.
- [ ] Private keys stored encrypted, never in the report or a shared folder.

Close-out:

- [ ] Revocation verified for every test certificate, or the still-valid list handed over with an owner.
- [ ] Private keys destroyed or handed over, with the fact recorded.
- [ ] Proved paths separated from hypotheses, each hypothesis naming its missing step.
- [ ] Safe families reported as reviewed and safe, with evidence.
- [ ] Retest criteria stated per finding, in the form the hardening table uses.
- [ ] DC enforcement state re-recorded at report time, since it may have changed during a long engagement.

### Per-ESC field verification - one line per check

ESC1:

- [ ] Name flag shows enrollee supplies subject.
- [ ] EKU list contains an authentication EKU.
- [ ] Effective enrollment includes a broad or low-privilege population.
- [ ] Manager approval is off.
- [ ] Authorized signatures required is zero.
- [ ] Template is published on an in-scope CA.

ESC2:

- [ ] EKU list is Any Purpose, or empty.
- [ ] Subordinate CA capability checked separately and graded separately if present.
- [ ] The relying party for the impact claim is named and tested.

ESC3:

- [ ] Agent EKU present on the first template.
- [ ] CA enrollment agent restrictions read, not assumed.
- [ ] Second template's agent-signature acceptance read.
- [ ] Target population for on-behalf-of requests stated.

ESC4:

- [ ] Template ACL resolved to effective writers, including owner.
- [ ] Write type distinguished: full write, DACL write, owner, or property-specific.
- [ ] Any edit proof used a snapshot and a verified restore, or a test template.

ESC5:

- [ ] ACLs read on the CA object, the enrollment services objects, the PKI containers, and NTAuthCertificates.
- [ ] Every CA certificate in NTAuth accounted for by a live intended CA.
- [ ] Unexpected writers recorded even where no full chain was built.

ESC6:

- [ ] EditFlags read on the CA itself, not inferred from templates.
- [ ] Retest planned against the previously safest template after the flag is cleared.

ESC7:

- [ ] ManageCA and ManageCertificates populations resolved to named accounts.
- [ ] Certificate manager restrictions read per manager.
- [ ] Proof used only the tester's own pending request and a test manager account.

ESC8:

- [ ] Each web and CES endpoint's transport, authentication, and EPA state recorded separately.
- [ ] Template the relayed identity can enroll in is named.
- [ ] Coercion source and relay target each separately authorized.

ESC9:

- [ ] Enrollment flag checked for CT_FLAG_NO_SECURITY_EXTENSION.
- [ ] A freshly issued certificate from the template inspected for the SID extension.
- [ ] DC enforcement state recorded with a date.

ESC10:

- [ ] StrongCertificateBindingEnforcement state recorded where the setting still exists.
- [ ] Schannel CertificateMappingMethods recorded on the named relying parties.
- [ ] Patch level recorded per DC; mixed states reported as mixed.

ESC11:

- [ ] Interface flags read on the CA.
- [ ] RPC enrollment reachability from the tester position recorded.

ESC12:

- [ ] CA key storage provider identified.
- [ ] If YubiHSM2 is in use, host logon population and registry-value protection reviewed with the host owner.
- [ ] Graded as post-compromise, never as a remote path.

ESC13:

- [ ] Every issuance policy OID on the template resolved to its object.
- [ ] Group links on those OIDs resolved, including nested effective membership.
- [ ] Logon effect of the linked group stated from a test, or labelled a hypothesis.

ESC14:

- [ ] altSecurityIdentities values classified as strong or weak forms.
- [ ] Writers of the attribute on privileged accounts listed.
- [ ] Explicit mappings for decommissioned certificates removed or flagged.

ESC15:

- [ ] Schema version recorded for every template in the estate, not only flagged ones.
- [ ] CA patch state for CVE-2024-49019 recorded.
- [ ] Any success on a patched CA re-verified as a possible identification error before reporting.

ESC16:

- [ ] DisableExtensionList read on every CA.
- [ ] Freshly issued certificates inspected per CA, not per template only.

ESC17:

- [ ] Server Authentication templates checked for the same supplied-subject conjunction as ESC1.
- [ ] Named servers in scope for impact grading listed (WSUS and update infrastructure first).

Cross-cutting:

- [ ] Validity period stated in every severity claim.
- [ ] Autoenrollment exposure stated where it applies.
- [ ] Revocation list updated at every issuance, not at report time.
- [ ] Tool name and version recorded beside every ESC label.
- [ ] Every label verified against the underlying fields by a second source.

## Tooling

> [!TIP]
> Use tools conceptually as described here; select the build and host appropriate to the engagement and record versions in evidence.

Terminal and directory basics:

- A domain-joined or credentialed tester host with standard LDAP and Kerberos client tooling for enumeration and PKINIT proofs.
- Directory query tools to read template objects, CA objects, ACLs, group links, and mapping attributes from the configuration and domain naming contexts.
- OpenSSL or equivalent for building certificate signing requests, inspecting issued certificates, extensions, EKUs, SANs, policies, serial numbers, and validity.

Certipy concepts:

- Find mode: enumerate CAs and templates and flag ESC conditions. Treat its labels as hypotheses mapped to the root causes above.
- Request action: submit a CSR, including a chosen UPN or DNS SAN, against a named CA and template, and save the issued certificate and key in the agreed protected location.
- Auth action: use an issued certificate for PKINIT authentication and record the identity and ticket returned.
- Account and template actions: read or, only when authorized for an ESC4 or ESC14 proof, modify the specific attribute under test.
- Relay mode concepts: stand as the enrollment endpoint listener for an ESC8 or ESC11 proof against the agreed test victim.

Impacket concepts:

- Ticket and authentication utilities to inspect a ticket obtained via PKINIT and confirm the principal and group data it carries.
- SMB and directory clients to confirm the authenticated identity as a relying party sees it, where that confirmation is in scope.

Rubeus concepts (Windows tester host):

- PKINIT and certificate-based ticket requests from a Windows host where the proof must match a Windows logon path.
- Ticket inspection to show the principal, groups, and validity of the ticket obtained with the test certificate.

Native and platform tooling:

- Windows certificate management consoles and the CA management console for authoritative template and CA flag values on a retest.
- The CA's own request database view for request ID, disposition, and serial number corroboration, accessed through the CA owner.
- Event logs on the CA and domain controllers: enrollment events, issuance events, and PKINIT logon events for timeline evidence.

Relay tooling concepts:

- An NTLM relay listener configured for the enrollment target only, with logging of source, target, and result.
- A coercion trigger appropriate to the test victim and authorized for that host, used once for the proof.

Rules for all tooling:

- Never invent local paths, shares, or prebuilt scripts. Refer to tools by capability and record the actual commands run in evidence.
- Pin tool versions in the report; ESC detection logic changes between releases and a retest must be comparable.
- Keep private keys out of tool output shared in tickets or chat. Redact keys, passwords, and hashes from every artefact.

## Evidence & reporting

Structure every AD CS result as Evidence, Finding, Path.

Evidence:

- Template export or property listing showing the exact fields relied on: EKUs, subject source, SAN rules, approval, signatures, version.
- Effective enrollment rights for the test account, with group nesting resolved, not just a raw ACL screenshot.
- CA configuration evidence for CA-wide findings: flag values, RPC encryption setting, web endpoint authentication and EPA state, and DC mapping mode and patch level for ESC10.
- The request record: request ID, CA, template, requester, timestamp, disposition, serial number, and thumbprint of the issued cert.
- The authentication proof: the principal the DC or relying party returned for the certificate, with timestamp and tester host.
- ACL evidence for object-control findings, naming the trustee, the right, and the object distinguished name.

Finding:

- One sentence naming the root cause in words, plus its ESC label. Example pattern: a template enrollable by all domain users allows a requester-supplied UPN SAN with client authentication and no approval (ESC1), so any domain user can obtain a certificate that authenticates as a domain administrator.
- Severity tied to the proved identity and capability, not to the template name. Unproved candidates are listed separately as hypotheses with the step that would be needed to confirm them.
- Affected scope: every CA publishing the template, every group with enrollment rights, and every DC in a weak mapping mode.

Path:

- A step-by-step chain from the starting test account to the proved identity, each step referencing its evidence item.
- Preconditions stated per step, so a reader can see which single fix breaks the chain and where.
- Business impact in identity terms: which systems trust this CA for authentication, and what the proved identity can reach, stated only as far as it was proved or as the client confirms.

Report hygiene:

- Include the revocation list: serial numbers issued during the test, their revocation status at report time, and the owner of any still-unrevoked certificate.
- State clearly any ESC family that was reviewed and found safe, with the evidence, so the client does not re-commission the same review.
- Never attach private keys to a report. Reference them by thumbprint and record their destruction or handover.

## Defence notes

For the client's remediation and for retest criteria:

- Remove requester-supplied subject and SAN from any template that carries an authentication EKU, or gate such templates behind manager approval and restricted enrollment.
- Scope enrollment permissions to the smallest group that needs each template. Remove broad grants to Authenticated Users, Domain Users, and Domain Computers from sensitive templates.
- Require manager approval and at least one authorized signature for templates that can authenticate as users, issue agent certificates, or issue subordinate CA certificates.
- Eliminate Any Purpose and empty EKU templates from broad enrollment, and retire unused templates and unpublished leftovers.
- Clear the CA flag that honours request-supplied SANs CA-wide, and enforce RPC encryption for enrollment to close the RPC relay path.
- Serve web enrollment only over HTTPS with Extended Protection for Authentication, disable NTLM where Kerberos or certificate auth can replace it, and consider removing web enrollment entirely.
- Audit ACLs on templates, PKI containers, NTAuthCertificates, and the CA itself; only PKI administrators should hold write or manage rights.
- Enforce strong certificate mapping on domain controllers and move out of compatibility modes; remove weak explicit mappings and restrict write access to mapping attributes.
- Review issuance policy OIDs for group links and remove links that confer privilege not intended by the template owner.
- Prefer schema v2 or later templates; inventory and replace v1 templates, which skip safeguards relied on by several ESC fixes.
- Tier the CA as tier-zero: dedicated admin accounts, no general logon, host hardening, and monitoring equal to domain controllers.
- Monitor for: enrollment by unusual principals, certificates with SANs naming a different user than the requester, issuance outside change windows, template modification events, and PKINIT logons with certificates issued shortly before first use.
- Shorten validity for high-privilege templates and maintain a tested revocation process, including how relying parties check revocation.

## Common mistakes

- Reporting a template name as critical without proving enrollment and authentication as another identity.
- Claiming logon impact from a certificate whose EKUs do not include any authentication purpose.
- Reviewing templates but never the CA flags, missing ESC6 and ESC11.
- Reviewing one CA when the forest has several, and the same template is published with different rights elsewhere.
- Ignoring group nesting, so the effective enrollment population is far larger than the ACL line first suggested.
- Enrolling as a real executive or administrator outside the agreed target list to make the proof more dramatic.
- Editing a live template for an ESC4 proof without snapshotting and restoring every original value.
- Approving or retrieving a real user's pending request during an ESC7 review.
- Coercing a production domain controller for a relay proof without separate, explicit authorization for that host.
- Leaving issued test certificates unrevoked and private keys in a shared folder after the engagement ends.
- Treating tool output labels as findings without mapping them to a root cause and verifying the fields by a second source.
- Forgetting DC mapping mode and patch differences, then declaring ESC10 fixed forest-wide from a single DC check.
- Confusing a standalone CA with an enterprise CA and overstating trust that AD actually places in its certificates.
- Stating that ESC12 does not exist (it does: the YubiHSM2 CA-host class), or grading ESC12 like a remotely reachable template flaw instead of the post-compromise host issue it is.
- Stopping at the certificate request and never performing the single agreed authentication proof, leaving impact as speculation.

## Self-check

Every named technique in this file is real and sourceable; nothing is invented for length.

Before closing an AD CS assessment, confirm each item:

- [ ] Authorization, in-scope CAs, test accounts, and permitted target identities were recorded before any active step.
- [ ] Every published template on every in-scope CA was enumerated.
- [ ] EKUs, subject source, SAN rules, approval, signatures, and schema version were recorded per template.
- [ ] Effective enrollment rights were resolved through group nesting.
- [ ] CA-wide flags, RPC encryption, and web endpoint EPA were checked.
- [ ] ESC1 through ESC16, and ESC17 where the Certipy-documented server-authentication class applies, were each considered and marked proved, not present, or unproved hypothesis with a reason.
- [ ] Each proof enrolled for the agreed target identity only.
- [ ] Each proof stopped at the single agreed authentication action.
- [ ] Request IDs, serial numbers, and thumbprints were logged.
- [ ] No real user's pending request was approved or retrieved.
- [ ] No live template was edited without snapshot and verified restore.
- [ ] Relay or coercion proofs used the agreed victim host only.
- [ ] Findings are written as Evidence, Finding, Path.
- [ ] Proved paths are separated from unproved hypotheses.
- [ ] DC mapping mode and patch level were recorded for ESC10 claims.
- [ ] All test certificates were listed for revocation and tracked.
- [ ] Private keys were protected during the test and destroyed or handed over at the end, with that fact recorded.
- [ ] Safe families are reported as reviewed and safe, with evidence.

## Sources & references

Primary and high-credibility sources consulted for this file. Claims are anchored inline to root causes, Microsoft KB and CVE IDs, and ATT&CK anchors; this list records the source classes and the principal works behind them.

- SpecterOps primary research: Certified Pre-Owned - Abusing Active Directory Certificate Services (Will Schroeder and Lee Christensen, June 2021), defining ESC1-ESC8 with prevention and detection guidance; SpecterOps ESC13 research (2024) on issuance policies linked to groups; SpecterOps AD CS posture material and the BloodHound AD CS edge documentation.
- Certipy project documentation and wiki (Oliver Lyak, ly4k): the current ESC catalogue as implemented, including ESC16 (SID extension disabled CA-wide) and ESC17 (enrollee-supplied subject for server authentication), Certipy's documented detection limits (notably that ESC5, ESC10, ESC12, and ESC14 are not directly detected and require directory or host review), and the find / req / auth / template / ca / relay command behaviour summarized in Tooling.
- Microsoft Learn and KB articles: KB5014754 (certificate-based authentication changes on domain controllers - SID security extension OID 1.3.6.1.4.1.311.25.2, StrongCertificateBindingEnforcement, Schannel CertificateMappingMethods, KDC events 39/40/41, and the February 2025 default-enforcement and September 2025 end-of-opt-out milestones); KB5005413 (hardening AD CS web enrollment against relay, EPA); Microsoft Defender for Identity AD CS posture assessment documentation (the ESC subset it covers); Intune certificate delivery documentation on strong mapping for PKCS and SCEP certificates.
- Microsoft Security Response Center: CVE-2024-49019 (AD CS elevation of privilege, the ESC15 / EKUwu underlying issue, patched November 2024).
- Independent primary research: TrustedSec, EKUwu research (ESC15, 2024); Compass Security research on relay to the ICPR interface (ESC11, 2022); Hans-Joachim Knobloch's ESC12 research on YubiHSM2-protected CA keys; the original PetitPotam coercion research (2021) for the ESC8 pairing.
- Microsoft Threat Intelligence: "From help desk impersonation to AD CS abuse" (October 2026), the two-intrusion case study of ESC1 and ESC8 abuse, DCSync follow-on, and Defender detection guidance used in the adversary grounding.
- Practitioner and defender references used as learning indexes and for cross-checking numbering: the Certipy wiki's ESC-by-ESC pages as summarized by multiple defender guides; HackTricks AD CS sections; The Hacker Recipes AD CS sections.
- Public repositories consulted as learning indexes only (behaviour and terminology; never copied text and never runtime dependencies): Certipy, Certify (the original SpecterOps enumeration tool), and PSPKI-class administration tooling documentation.

Contradictions and currency notes resolved during research:

- ESC12 existence: an earlier edition of this catalogue stated there is no ESC12. That is incorrect against the published record: ESC12 is the documented YubiHSM2 CA-host class. It is, however, categorically different from the other ESCs (a post-compromise host issue, not remotely reachable), and this file grades and places it accordingly instead of either denying it or treating it as a peer of ESC1.
- ESC9 definition: older summaries describe ESC9 as a certificate-policy / "szOID trick". The current, precise definition used by Certipy documentation and defender references is the template flag CT_FLAG_NO_SECURITY_EXTENSION, meaning issued certificates lack the SID security extension, which enables UPN-swap style abuse only where DC mapping accepts implicit mapping. This file uses the precise definition and notes the older description as superseded.
- Catalogue length: sources variously end at ESC15, ESC16, or ESC17. The reconciliation in Techniques records which numbers come from which lineage (ESC16 and ESC17 from Certipy documentation), and notes that ESC17 carries a second, looser usage in some secondary sources. Root-cause wording, not the number alone, is the portable claim.
- Strong-mapping enforcement state: material written before 2025 often treats compatibility mode as a normal, ongoing option. Microsoft's KB5014754 timeline makes that outdated: enforcement by default from February 2025 and the registry opt-out no longer honoured from September 2025. ESC9, ESC10, ESC14, and ESC16 findings must therefore always state the tested DCs' enforcement state and date.
- ESC15 patch dependence: because ESC15 corresponds to CVE-2024-49019, a successful application-policy injection on a CA patched in November 2024 or later would contradict the vendor record; such a result should be treated first as a patch-state or template-identification error and re-verified, and this file frames ESC15 proofs with that check.

Verified entry points:

- [Certified Pre-Owned: Abusing Active Directory Certificate Services (SpecterOps)](https://specterops.io/assets/resources/Certified_Pre-Owned.pdf)
- [Certificates and Pwnage and Patches, Oh My! (SpecterOps)](https://specterops.io/blog/2022/11/09/certificates-and-pwnage-and-patches-oh-my/)
- [ESC1 - Misconfigured Client Authentication Templates (SpecterOps)](https://docs.specterops.io/ghostpack-docs/Certify.wik-mdx/esc1-misconfigured-client-authentication)
- [CoerceAndRelayNTLMToADCSRPC (BloodHound)](https://bloodhound.specterops.io/resources/edges/coerce-and-relay-ntlm-to-adcs-rpc)
- [KB5014754: Certificate-based authentication changes on Windows domain controllers (Microsoft)](https://support.microsoft.com/help/5014754)
- [What is Active Directory Certificate Services in Windows Server? (Microsoft Learn)](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview)
- [CVE-2024-49019 (Microsoft Security Response Center)](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2024-49019)
- [Certipy (ly4k)](https://github.com/ly4k/Certipy)
- [T1649 Steal or Forge Authentication Certificates (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1649/)
- [KB5005413 (Microsoft Support)](https://support.microsoft.com/help/5005413)

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

adcs-abuse - certificate services exposure and ESC checks.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/adcs_abuse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py adcs-abuse --help
```

Sinopsis: `usage: adcs_abuse [-h] --host HOST [--domain DOMAIN] [--user USER] [--password PASSWORD] [--dc DC] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py adcs-abuse --host 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py adcs-abuse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--host HOST` | ca.corp.local atau http://ip |
| `--domain DOMAIN` | — |
| `--user USER` | — |
| `--password PASSWORD` | — |
| `--dc DC` | — |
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
