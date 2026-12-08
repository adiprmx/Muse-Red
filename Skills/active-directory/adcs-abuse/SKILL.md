---
name: adcs-abuse
description: Abuse Active Directory Certificate Services ESC1 to ESC15 template, enrollment, relay, and policy flaws to prove identity takeover in authorized tests.
---
# AD CS Abuse

Prove how a low-privileged domain identity can become another identity through a misconfigured certificate authority, template, or enrollment path.

## Overview

Active Directory Certificate Services (AD CS) is an identity system, not just a certificate factory. A certificate issued by a trusted enterprise CA can be presented for Kerberos PKINIT, Schannel client authentication, smart-card style logon, EFS, code signing, or agent authentication depending on its Enhanced Key Usages (EKUs) and subject. When enrollment permissions, template settings, CA flags, or web and RPC endpoints are misconfigured, an attacker does not need to steal a password hash. They request a legitimate certificate as someone else, and the domain trusts it because the CA signed it.

This skill covers the ESC family of techniques, named ESC1 through ESC15 in public research. The numbering is a catalogue, not a severity ranking and not a checklist to run blindly. Each ESC describes a different root cause:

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

A certificate in hand is not itself impact. Impact is demonstrated when that certificate authenticates as a different, more privileged principal, or grants a capability such as decryption or signing that the original account did not have. Report the chain, not just the request.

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

Record target, scope, and permission BEFORE any active step. Authorized use only.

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

If any item above is missing, limit work to passive review of documentation the client provides and report the gap. Do not enroll first and seek forgiveness later; a signed certificate cannot be un-issued, only revoked, and revocation is not always honoured.

## Workflow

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
| ESC9 | No strong mapping, certificate policy tricks (szOID trick) | Any user via UPN change |
| ESC10 | Weak certificate mapping registry settings on DCs | Any user via mapping |
| ESC11 | Relay to ICPR RPC interface, encryption not enforced | Relayed machine or user |
| ESC13 | Issuance policy linked to a privileged group via OID group link | Member-equivalent of group |
| ESC14 | Weak explicit mapping in altSecurityIdentities editable by non-admin | Mapped account |
| ESC15 | Schema v1 template, requester can supply application policies | Any, via policy injection |

Notes on numbering:

- There is no widely used ESC12 in the public catalogue; do not invent one to fill the gap. If a client report cites ESC12, ask for its definition and map it to a root cause in this table.
- Newer ESC numbers extend the same root causes. Always state the root cause in words, not only the number, so the finding survives renames.

### Family A - Requester controls the identity (ESC1, ESC6, ESC9)

These are the most direct paths: the requester names another principal and the CA signs it.

| Variant | Required condition | Observable signal | Edge case |
|---|---|---|---|
| ESC1 direct SAN | Template flag for supply-in-request, client-auth EKU, enroll right, no approval | Template properties show subject supplied by requester | SAN as UPN proves user; DNS SAN proves machine, different impact |
| ESC1 via SAN type confusion | Template accepts multiple SAN forms | Enrollment succeeds with a form the reviewer did not test | Email SAN alone may not map to logon; test UPN form |
| ESC6 CA-wide SAN | CA edit flag honours SAN in any request | CA flag value includes the SAN-honouring bit | Works even on well-built templates; check CA, not only templates |
| ESC9 policy/SAN trick | Template with specific policy OID, no strong mapping check | Certificate carries attacker-chosen UPN in a policy extension | Needs a step where the requester sets a temporary UPN on own account |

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

## Tooling

Use tools conceptually as described here; select the build and host appropriate to the engagement and record versions in evidence.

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
- Stating there is no ESC12 finding or inventing a definition for it instead of recording that the catalogue has no such entry.
- Stopping at the certificate request and never performing the single agreed authentication proof, leaving impact as speculation.

## Self-check

Before closing an AD CS assessment, confirm each item:

- [ ] Authorization, in-scope CAs, test accounts, and permitted target identities were recorded before any active step.
- [ ] Every published template on every in-scope CA was enumerated.
- [ ] EKUs, subject source, SAN rules, approval, signatures, and schema version were recorded per template.
- [ ] Effective enrollment rights were resolved through group nesting.
- [ ] CA-wide flags, RPC encryption, and web endpoint EPA were checked.
- [ ] ESC1 through ESC15 were each considered and marked proved, not present, or unproved hypothesis with a reason.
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
