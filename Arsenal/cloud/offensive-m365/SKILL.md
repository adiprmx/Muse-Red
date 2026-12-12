---
name: offensive-m365
description: Microsoft 365 workload attacks for authorized assessments: Exchange Online mail abuse, SharePoint and OneDrive sharing and discovery, Teams external access, and Entra application consent and service principal abuse in tenants you own or are permitted to test. Use when the engagement target is the M365 workloads themselves, from a foothold identity or an external attacker position, and workload-specific proof is required.
---

# Microsoft 365 Workload Attacks

> Proof-of-concept methodology for testing Exchange Online, SharePoint Online,
> OneDrive for Business, Microsoft Teams, and the Entra application layer in
> tenants you own or are authorized to assess.

Microsoft 365 is not one product. It is a federation of workloads — mail, files, chat, meetings, and an application
platform — sharing one identity system and one audit pipeline, but exposing very different abuse surfaces,
administrative planes, and defaults. An operator who treats "M365 access" as a single thing will miss the finding that
matters: the inbox rule that survives a password reset, the anonymous sharing link that outlives its project, the
consented application reading mail long after the phishing page is gone, or the service principal credential added
quietly to an application nobody reviews.

This skill covers the workloads themselves, from one of two starting positions: an external attacker with no tenant
identity, or a foothold identity inside the tenant — a standard user, a compromised mailbox, a delegated
administrator, or an application identity — whose workload reach must be measured honestly. Tenant-wide cloud strategy
belongs to the multi-cloud skill; identity provider internals (token issuance, federation, conditional access
construction, directory synchronization) belong to the IdP attacks skill. This file stays on the workloads: what a
mailbox can do to other mailboxes, what a sharing link actually grants, what a consent grant really authorizes, and
what the Unified Audit Log records about each.

Every technique is stated at the level its public sources support: Microsoft Learn for workload behaviour, the Graph
API reference for endpoints and scopes, MITRE ATT&CK for framing, and published incident reporting for real-world
shape. Where a feature depends on licensing, a tenant setting, or a client version, the dependency is named — in M365
the difference between a working technique and a dead end is very often a licence SKU or a single tenant toggle rather
than a patch level.

A finding is complete only when the starting identity, the enabling setting or grant, the demonstrated action, and the
resulting reach are all recorded, together with the audit operation that should have captured it. A rule that "could
forward mail" is a lead; a rule created with a test identity, delivering a canary to a test external mailbox, and
found in the audit log under its real operation name is a finding.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Starting positions | External (no tenant identity); standard user; compromised mailbox; delegated or workload administrator; application / service principal identity |
| Workloads in scope | Exchange Online, SharePoint Online, OneDrive for Business, Microsoft Teams, Entra application layer (app registrations, enterprise applications, consent grants) |
| Out of scope here | Tenant-wide Azure resource-plane strategy (multi-cloud skill); Entra ID protocol and policy internals (IdP attacks skill); on-premises Exchange Server (infrastructure skills) |
| Primary planes | Microsoft Graph API; Exchange Online PowerShell; SharePoint Online Management Shell and PnP PowerShell; Teams PowerShell; SharePoint and Exchange admin centres |
| Core evidence source | Microsoft Purview Unified Audit Log; mailbox audit logging; Entra audit and sign-in logs; message trace |
| Proof standard | Canary messages, canary documents, and test accounts only; smallest reversible action that proves the reach |
| Typical deliverable | Per-workload finding set with the enabling setting or grant quoted, the proof action, the audit operation that records it, and the cleanup read |

Key concepts the operator must hold throughout:

- Tenant: the boundary. Almost every setting here is tenant-wide until scoped down, and almost every M365 reporting
  mistake is a tenant setting described as if it were a per-user fact.
- Workload administrator versus Global Administrator: Exchange, SharePoint, Teams, and Application Administrator are
  separate Entra directory roles. A foothold in one workload's admin plane does not confer another's; the report names
  the exact role used for every administrative action.
- Delegated versus application permissions: a delegated permission acts with the signed-in user's reach and needs a
  user context; an application permission acts as the service principal itself, with no user present. Confusing the
  two inverts the severity of a consent finding.
- Consent: the act that turns a registration into a working grant. User consent, admin consent, and the tenant's
  user-consent settings decide whether a phishing page becomes a persistent mail reader.
- Sharing capability: SharePoint and OneDrive external sharing is governed at tenant level and can be restricted —
  never loosened — at site level. The tenant setting is the ceiling every site inherits.
- Audit asymmetry: some operations are logged by default for every tenant, some require mailbox auditing or a licence
  tier, and some client-side actions leave thinner records than their admin-plane equivalents. The detection section
  maps each technique to its exposing operation.

Licensing and feature caveats that decide what is testable:

| Caveat | Practical consequence |
|---|---|
| Exchange Online Plan 1 versus Plan 2 | Plan 2 adds capabilities such as larger archive and compliance features; core rule, forwarding, and delegation abuse is present in both |
| Microsoft 365 E3 versus E5 | E5 adds Microsoft Defender for Office 365 Plan 2, Entra ID P2, and Purview Audit Premium with longer retention and additional audit events; absence of E5 changes detection, not most attack paths |
| Purview Audit (Standard) versus Premium | Audit Standard retains records for 180 days; Audit Premium extends retention to one year by default, with longer retention available through add-on policies — verify the tenant's actual tier before promising a lookback window |
| Mailbox auditing on by default | Microsoft turned mailbox audit logging on by default for Exchange Online; owners, delegates, and administrators are audited, but the default action sets differ per access type and can be customized per mailbox, so verify with `Get-Mailbox` audit properties rather than assuming |
| Basic authentication retired | Microsoft disabled basic authentication for Exchange Online protocols including EWS, POP, IMAP, and Exchange ActiveSync for most tenants; legacy-protocol findings must be tested, not asserted from old write-ups |
| EWS retirement path | Microsoft has announced the retirement of Exchange Web Services for Exchange Online, with Graph as the successor; EWS findings are time-sensitive and must record the test date |
| Teams external access versus guest access | External access (federation) lets users in other tenants chat and call without joining the tenant; guest access adds the user to the tenant with a guest account. They are different controls, different settings, and different findings |
| Verified publisher | An application from a verified publisher is a signal in the consent decision, not a guarantee; the permission scopes requested remain the decisive evidence |

Prerequisites before the first workload call:

- Graph fluency: read any scope and state whether it is delegated or application, read-only or read-write, user-scoped
  or tenant-wide — `Mail.Read` and `Mail.Read.All` are not the same finding.
- PowerShell plane fluency: Exchange Online PowerShell (`ExchangeOnlineManagement`), SharePoint Online Management
  Shell, PnP PowerShell, and Teams PowerShell are separate modules with separate connections and role requirements;
  connecting to one proves nothing about the others.
- Audit fluency: search the Unified Audit Log through Purview and through `Search-UnifiedAuditLog`, allow for
  ingestion delay, and state the search window in every detection claim.
- Rule vocabulary: inbox rules, transport rules (mail flow rules), and sweep rules are three different mechanisms in
  three different places; a report that calls all of them "mail rules" cannot be remediated.

## When to use

Use this skill when:

- You hold a foothold identity in an M365 tenant — a user, a mailbox, a workload administrator, or an application
  identity — and must measure its real reach across mail, files, chat, and the application layer.
- An assessment scope names M365 workloads explicitly: mail-flow abuse, sharing posture, Teams external exposure, or
  consent and application review.
- A phishing-resilience or consent-governance review asks whether a standard user can grant an application durable
  access to mail or files, and what that grant would actually allow.
- An incident review or purple-team exercise needs realistic, logged, reversible M365 steps — a forwarding rule, a
  sharing link, a consent grant — for detection engineering against the Unified Audit Log.
- You are validating a remediation: a disabled auto-forwarding setting, a tightened sharing capability, a restricted
  consent policy, and you need to re-run the exact path that worked before.
- External exposure is in scope: anonymous sharing links, Teams federation with external tenants, and externally
  reachable application consent.

Do not use this skill when:

- The question is tenant-wide cloud strategy — subscription design, Azure resource-plane escalation, or cross-cloud
  pivots. Use the multi-cloud skill; this file touches Azure only where an M365 workload setting is the enabling fact.
- The question is identity provider internals — token issuance and signing, federation trust construction,
  pass-through authentication, directory synchronization internals, or conditional access design. Use the IdP attacks
  skill.
- The target is on-premises Exchange Server, SharePoint Server, or Skype for Business Server, including hybrid mail
  flow beyond the Exchange Online side. Use the infrastructure skills.
- You have no authorization covering mail and file content handling. M365 testing touches the most personal data class
  most organizations hold; without the content rules in the next section, do not start.
- The objective is real data collection, stealth persistence in a production tenant, or contacting real external
  recipients. This skill is for demonstrated, attributed, reversible proof with test accounts.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the following before any active step, in the engagement record:

| Item | What to record |
|---|---|
| Tenant | Tenant display name and tenant ID (GUID), written in full; the onmicrosoft.com domain and every verified domain in scope |
| Starting identities | Each user, administrator, shared mailbox, and application identity provided, with its licences and directory roles |
| Test accounts | The named internal test mailboxes and the named external test mailbox that receives forwarding and sharing proofs — created or designated before testing, never improvised |
| Permitted workloads | Which of Exchange, SharePoint/OneDrive, Teams, and the application layer are in scope, stated per workload |
| Permitted actions | Read-only review, or active proof (rule creation, link creation, consent grant) per workload, stated explicitly |
| Mail-content rule | Headers, subjects, and metadata by default; message bodies only for canary messages the operator sent, unless the scope explicitly says otherwise |
| File-content rule | Canary documents planted by the operator; existing documents are inventoried by name, type, and sharing state, not opened, unless scope says otherwise |
| External contact rule | Proofs go only to the designated external test accounts; no real external user is emailed, invited, or federated with |
| Persistence rule | Whether persistence proofs (rules, site collection administrators, application credentials) may be created at all, and their maximum lifetime before removal |
| Time window | Start and end, and the timezone used in evidence (audit timestamps are UTC) |
| Emergency contact | Who can disable accounts, revoke grants, and remove rules tenant-wide, and how to reach them |

Authorization rules that never bend:

- Mail is personal data even in a corporate tenant. Mailbox-reading techniques are demonstrated against a test mailbox
  or with canary messages in the foothold mailbox, never by sampling a real user's correspondence as proof.
- A consent grant made during testing goes to a test application owned by the engagement, in the agreed scope, and is
  revoked and verified gone in the same engagement — never left as a "harmless" grant.
- Rules, forwarding settings, delegates, site collection administrators, and application credentials created for proof
  enter a cleanup register at creation time, with the exact cmdlet or request that removes them.
- Shared mailboxes and executive, HR, legal, and finance mailboxes are named-scope items; appearing in enumeration
  output does not scope them.
- Guest and external accounts found during testing are inventoried, not exercised, unless the scope names them.
- Mail leaving the tenant goes only to the designated external test mailbox, with a canary subject identifying the
  engagement.

## Workflow

```mermaid
flowchart LR
    A["1 · Establish position and tenant map"] --> B["2 · Collect the governing settings"] --> C["3 · Prove workload abuse paths"] --> D["4 · Map persistence and lateral reach"] --> E["5 · Verify detection"] --> F["6 · Cleanup and verification"]
```

### Phase 1 — Establish position and tenant map

1. Resolve the starting identity precisely: user principal name, licences, directory and workload roles, group
   memberships, cloud-only or synchronized.
2. Record the tenant's verified domains, default domain, and tenant ID; every later Graph request and admin connection
   is checked against this record to prevent cross-tenant evidence errors.
3. Inventory the workload planes reachable from the starting position: Graph scopes held, Exchange PowerShell rights,
   SharePoint and Teams admin rights.
4. Deliverable: an identity card per starting identity and a tenant card stating domains, licence mix observed, and
   the audit tier in force.

### Phase 2 — Collect the governing settings

1. Exchange: outbound spam policy auto-forwarding state, transport rule inventory, remote domain settings, mailbox
   forwarding inventory.
2. SharePoint and OneDrive: tenant sharing capability, link defaults (type, permission, expiration), guest and
   resharing settings, per-site overrides on sensitive sites.
3. Teams: external access (federation) configuration, guest access state, meeting and messaging policies in force for
   the test identity.
4. Application layer: tenant consent settings — who may consent, to which permissions, from which publishers — and the
   enterprise application inventory with owners and grants.
5. Deliverable: a settings baseline per workload, quoted from the actual cmdlets or Graph reads, not from console
   summaries.

### Phase 3 — Prove workload abuse paths

1. Work through the Techniques sections workload by workload, choosing the smallest proof per path: one canary message
   through one rule, one canary document behind one link, one consent grant to one test app.
2. For every proof, record the enabling setting or grant before acting, the exact request or cmdlet used, and the
   observed result.
3. Stop at proof. A rule that delivered one canary has proved forwarding; a search that surfaces a canary document's
   title has proved discovery. Neither needs real content.
4. Deliverable: a proof log per workload, with cleanup register entries opened at creation time.

### Phase 4 — Map persistence and lateral reach

1. For each proved path, state what survives: a password reset, an MFA enrolment, a session revocation, the departure
   of the foothold user.
2. Map lateral reach honestly: mail access that enables password-reset interception for third-party services, file
   access that enables further phishing from a trusted internal identity, application grants that outlive the
   consenting user.
3. Deliverable: a persistence table for this tenant, following the taxonomy in this file, each mechanism marked
   proved, mapped only, or blocked — and by what.

### Phase 5 — Verify detection

1. Search the Unified Audit Log for every proof action under its real operation name, allowing for ingestion delay and
   stating the window.
2. Check mailbox audit records for mailbox-level proofs and Entra audit logs for consent and credential proofs.
3. Record gaps as findings: an action that succeeded and left no findable record is a detection finding with the query
   attached.
4. Deliverable: an expected-event table — proof, expected operation, actual result, query used.

### Phase 6 — Cleanup and verification

1. Remove every rule, forwarding setting, delegate, sharing link, guest, site collection administrator, consent grant,
   and application credential created during testing.
2. Verify each removal with a follow-up read — the rule list, the grant list, the credential list — not with the
   delete call's success alone.
3. Confirm canary messages and documents are removed or handed over to the tenant owner with a register.
4. Deliverable: a cleanup verification record the owner can re-run.

## Techniques

The catalogue is organized by workload, because in M365 the workload is where the enabling setting lives. Each entry
states the mechanism, the precondition, the proof shape, and the audit anchor; the deep dives that follow carry the
full mechanics for the highest-value paths.

Catalogue at a glance:

| # | Technique | Workload | ATT&CK framing |
|---|---|---|---|
| 1 | Malicious inbox rule (forward, redirect, delete, move) | Exchange | T1114.003 Email Collection; T1137 boundary — see note below |
| 2 | Admin transport rule redirect or BCC | Exchange | T1114.003; T1114.002 Remote Email Collection |
| 3 | Mailbox forwarding address set on the mailbox object | Exchange | T1114.003 |
| 4 | Delegate and shared-mailbox abuse | Exchange | T1078 Valid Accounts (cloud) |
| 5 | Application mail access via Graph | Exchange / Apps | T1550.001 Application Access Token |
| 6 | Anonymous and organization sharing links | SharePoint / OneDrive | T1530 Data from Cloud Storage |
| 7 | Search-driven sensitive site discovery | SharePoint | T1526 Cloud Service Discovery; T1530 |
| 8 | Site collection administrator persistence | SharePoint | T1098 Account Manipulation |
| 9 | Teams federation and external message abuse | Teams | T1566 Phishing (delivery channel) |
| 10 | Teams file delivery and app / tab abuse | Teams | T1566; T1204 User Execution |
| 11 | Illicit consent grant (consent phishing) | Entra apps | T1550.001; T1078 |
| 12 | Application credential persistence (secret / certificate) | Entra apps | T1098; T1550.001 |
| 13 | Application owner abuse | Entra apps | T1098 |
| 14 | Enterprise application assignment gaps | Entra apps | T1078 |

A note on T1137 (Office Application Startup): it covers persistence through Office client startup mechanisms on an
endpoint — the boundary of this file, not a workload technique. Client-only Outlook rules and Office add-in
persistence belong to endpoint work. A rule created through a client but stored server-side and executed by Exchange
Online is an Exchange technique here, and the report states where the rule executes, because remediation and detection
differ.

### Technique entries by workload

**Exchange — inbox rules.** Server-side rules are created through Outlook on the web, the desktop client, Graph, or
Exchange Online PowerShell, and execute whether or not any client runs. Conditions match sender, recipient, subject
keywords, headers, and attachments; actions include forward, forward as attachment, redirect, move, copy, delete, and
mark as read. The classic business email compromise pattern — documented in Microsoft and Mandiant reporting —
forwards mail matching financial keywords externally, or moves replies to a low-visibility folder marked read so the
owner never sees the thread conducted in their name.

**Exchange — transport rules.** Administrator-only mail flow rules apply to messages in transit organization-wide:
conditions on sender, recipient, content, and classification; actions including redirect, blind copy, forward for
approval, block, and modify. Tenant-wide by design: the highest-impact mail technique and the most visible in change
auditing.

**Exchange — mailbox forwarding.** Distinct from rules: the mailbox object carries `ForwardingAddress`,
`ForwardingSmtpAddress`, and `DeliverToMailboxAndForward`. Set by an administrator, or influenced through synchronized
attributes in hybrid estates. Invisible in the user's own client rule list — precisely why intruders prefer it.

**Exchange — form-based rules.** Legacy Outlook forms and client rule paths historically allowed form-tied rule
behaviour. Narrow, client- dependent modern relevance; a legacy note in the deep dive, tested only where a scope names
legacy Outlook clients.

**Exchange — delegation and shared mailboxes.** `FullAccess`, `SendAs`, and `SendOnBehalf` are three grants with three
audit shapes; folder-level permissions are quieter still, granting reads that mailbox-level reports miss. Shared
mailboxes have no direct sign-in by design, so every access is a delegation — one over-broad FullAccess grant is the
whole finding, and finance, payroll, and executive shared mailboxes concentrate exactly the mail an attacker wants.

**SharePoint/OneDrive — sharing links.** Three link types decide the finding: specific-people (named, authenticated),
organization (anyone in the tenant with the link), and anyone (anonymous). View versus edit, expiration, and guest
resharing decide the rest. An anyone link to a canary document, opened externally with no identity, is the cleanest
proof in this file.

**SharePoint — search-driven discovery.** Search is security-trimmed, so the value is scale, not bypass: a foothold or
broadly-membered guest can discover every site, library, and document title its permissions touch, including sites
whose existence was never communicated. An enumeration finding about permission breadth, proved with canary content.

**SharePoint — site collection administrators.** Full control of one site collection regardless of its permission
lists; persistence that survives group-membership cleanup, inventoried per site with no single tenant-wide list most
administrators check by habit.

**SharePoint/OneDrive — sync client.** Sync turns cloud access into local file presence: content leaves the managed
boundary onto endpoints, and sync relationships survive in ways sharing reviews do not capture. A data-boundary
consideration, not an exploit.

**Teams — external access and delivery.** External access (federation) lets users find, call, and chat with users in
external tenants — open, allow-listed, block-listed, or off. Chat and channels then deliver files and links from
identities that look internal or federated-trusted; incident reporting documents Teams chat used this way from
external tenants. Proof is a message and canary file between test tenants or test accounts — never a real payload to a
real user.

**Teams — apps and tabs.** Custom apps (sideloading) and tabs embedding web content extend the client's trust surface,
covered at documented level only: app permission policies, app setup policies, sideloading state, and tab content
provenance.

**Entra apps — illicit consent grants.** An application requests scopes; a user or administrator consents; the grant
persists and the application acts through refresh tokens without the user present. Consent phishing — documented by
Microsoft, Secureworks, and Mandiant — replaces credential theft with a consent step: no password stolen, MFA not
bypassed because no sign-in is attacked, and a password reset does not revoke the grant.

**Entra apps — registrations, principals, owners, assignment.** The registration defines the application; the service
principal is its tenant instance and holds its grants and credentials. Adding a password or certificate credential to
either is application-layer persistence — the attacker no longer needs the user. Owners can manage credentials and
configuration, so an owner population including ordinary users is a standing escalation path. Enterprise apps with
user assignment not required admit the whole tenant (within consent settings); the gap between intended and effective
population is the finding.

## Deep dive: Exchange Online — rules, forwarding, and mail access paths

### Inbox rules in full

Enumeration comes before creation. In Exchange Online PowerShell, after `Connect-ExchangeOnline`, the operator
inventories rules for the test mailbox — including disabled rules, because a disabled malicious rule is still a
finding about a past intrusion:

```powershell
Connect-ExchangeOnline -UserPrincipalName admin@testtenant.onmicrosoft.com
Get-InboxRule -Mailbox test.user@testtenant.example | Format-List Name, Enabled, Priority, From, SubjectContainsWords, ForwardTo, RedirectTo, MoveToFolder, DeleteMessage, MarkAsRead
Get-Mailbox test.user@testtenant.example | Format-List ForwardingAddress, ForwardingSmtpAddress, DeliverToMailboxAndForward
```

The proof rule uses the same cmdlet family a real intruder's tooling uses, scoped to a canary. This example forwards
messages whose subject contains a unique canary token to the designated external test mailbox, and nothing else:

```powershell
New-InboxRule -Mailbox test.user@testtenant.example -Name "Canary forward proof" -SubjectContainsWords "MUSERED-CANARY-001" -ForwardTo external.test@lab.example -StopProcessingRules $true
Get-InboxRule -Mailbox test.user@testtenant.example -Identity "Canary forward proof" | Format-List Name, Enabled, ForwardTo
Remove-InboxRule -Mailbox test.user@testtenant.example -Identity "Canary forward proof" -Confirm:$false
```

Graph exposes the same object through message rules on a mail folder. Creating the equivalent rule with a delegated
token for the signed-in user:

```http
POST https://graph.microsoft.com/v1.0/me/mailFolders/inbox/messageRules
Authorization: Bearer <token>
Content-Type: application/json

{ "displayName": "Canary forward proof", "sequence": 1, "isEnabled": true,
  "conditions": { "subjectContains": ["MUSERED-CANARY-001"] },
  "actions": { "forwardTo": [ { "emailAddress": { "name": "External Test", "address": "external.test@lab.example" } } ], "stopProcessingRules": true } }
```

Reading rules back — the review action a defender performs — is `GET
https://graph.microsoft.com/v1.0/me/mailFolders/inbox/messageRules` for the signed-in user, or `GET
https://graph.microsoft.com/v1.0/users/{user-id}/mailFolders/inbox/messageRules` with application permissions. The
permission that governs the Graph path is `Mail.ReadWrite` (delegated or application); a read-only review uses
`Mail.Read`. Scopes are stated in every finding because a rule created through Graph with an application permission is
an application-layer finding as well as a mail finding.

What decides whether the proof works at all:

- The outbound spam filter policy setting for automatic forwarding to external recipients. In the anti-spam outbound
  policy, automatic forwarding can be set to Automatic (system-controlled), On, or Off; Microsoft's system-controlled
  default blocks automatic external forwarding in the default posture. Review it before testing:

```powershell
Get-HostedOutboundSpamFilterPolicy | Format-List Name, AutoForwardingMode
```

- Remote domains can further allow or block automatic forwarding per destination domain (`Get-RemoteDomain` —
  `AutoForwardEnabled`).
- Redirect versus forward matters to the proof's meaning: a forwarded message arrives as a new message from the
  mailbox; a redirected message retains the original sender, which is why redirect rules feature in impersonation
  threads.

Client-side versus server-side: rules created in Outlook on the web, PowerShell, or Graph are server-side and run
without a client. Rules depending on client-only conditions or actions (local folder moves, sound and alert actions)
exist only while Outlook desktop runs and are marked client-only in modern Outlook. The report states the execution
side for every rule found: a server-side rule survives device loss, a client-only rule does not, and the audit record
differs.

Form-based rules, honestly scoped: older Outlook versions allowed rules tied to custom forms, and historical
intrusions used form-based techniques against on-premises Exchange. In Exchange Online the modern surface is the
server-side rule set above; custom form mechanisms are legacy-client dependent, recorded as mapped where a scope names
legacy clients, and never reported as a tenant finding.

### Transport rules in full

Transport rules are enumerated and proved with the mail flow cmdlets:

```powershell
Get-TransportRule | Format-List Name, State, Mode, Priority, RedirectMessageTo, BlindCopyTo, SentTo, FromScope
New-TransportRule -Name "Canary transport proof" -SubjectContainsWords "MUSERED-CANARY-002" -BlindCopyTo audit.test@testtenant.example -Mode Enforce -Enabled $true
Get-TransportRule -Identity "Canary transport proof" | Format-List Name, State, BlindCopyTo
Disable-TransportRule -Identity "Canary transport proof" -Confirm:$false
Remove-TransportRule -Identity "Canary transport proof" -Confirm:$false
```

The proof rule blind-copies canary-subject mail to an internal test mailbox. The malicious shape it stands for —
redirect or BCC of mail to executive or finance recipients, or of mail containing payment keywords — is stated in the
finding text, not enacted against real recipients. Transport rule changes are administrator actions; the finding names
the role used, and detection relies on admin audit logging of `New-TransportRule`, `Set-TransportRule`, and
`Remove-TransportRule`.

Message trace (`Get-MessageTrace` for the window, filtered on the test sender) is the corroborating evidence that a
rule acted.

### Delegates, folder permissions, and shared mailboxes

Mailbox-level grants, enumerated completely:

```powershell
Get-MailboxPermission -Identity finance.shared@testtenant.example | Where-Object { $_.User -notlike "NT AUTHORITY*" -and $_.IsInherited -eq $false } | Format-List User, AccessRights, Deny
Get-RecipientPermission -Identity finance.shared@testtenant.example | Format-List Trustee, AccessRights
Get-Mailbox finance.shared@testtenant.example | Format-List GrantSendOnBehalfTo
Get-MailboxFolderPermission -Identity test.user@testtenant.example:\Inbox | Format-List User, AccessRights
Get-MailboxFolderPermission -Identity test.user@testtenant.example:\ -ErrorAction SilentlyContinue | Format-List User, AccessRights
```

The three send and access grants, kept distinct:

| Grant | Cmdlet to add | What it allows | What the recipient sees |
|---|---|---|---|
| FullAccess | `Add-MailboxPermission -AccessRights FullAccess` | Open the mailbox, read and manage content as delegate | Nothing by itself; sending still needs a send grant |
| SendAs | `Add-RecipientPermission -AccessRights SendAs` | Send as the mailbox identity | The mailbox as sender, no delegate marker |
| SendOnBehalf | `Set-Mailbox -GrantSendOnBehalfTo` | Send on behalf of the mailbox | "Delegate on behalf of Mailbox" in the From line |

Proof shape for delegation: grant the test identity FullAccess plus SendAs on a test shared mailbox, send one canary
message as the shared mailbox to the external test mailbox, then remove both grants and verify:

```powershell
Add-MailboxPermission -Identity shared.test@testtenant.example -User test.user@testtenant.example -AccessRights FullAccess -InheritanceType All -Confirm:$false
Add-RecipientPermission -Identity shared.test@testtenant.example -Trustee test.user@testtenant.example -AccessRights SendAs -Confirm:$false
Remove-MailboxPermission -Identity shared.test@testtenant.example -User test.user@testtenant.example -AccessRights FullAccess -Confirm:$false
Remove-RecipientPermission -Identity shared.test@testtenant.example -Trustee test.user@testtenant.example -AccessRights SendAs -Confirm:$false
```

Folder-level permission is the quiet variant: `Add-MailboxFolderPermission` on the Inbox or top-level folders grants
read access that mailbox-level reviews miss, so every delegation review includes the folder reads above. Automapping
matters too: FullAccess granted to an individual automaps the mailbox into their Outlook profile by default
(`-AutoMapping` on `Add-MailboxPermission` controls this), making the access visible to the delegate — its absence in
a found grant is itself a signal worth recording.

### EWS versus Graph — the mail access paths

Two programmatic mail access families matter, and a current assessment must test and report them separately:

| Path | Protocol shape | Auth | Status discipline |
|---|---|---|---|
| Microsoft Graph mail | REST: `/me/messages`, `/users/{id}/messages`, mail folders, message rules | OAuth 2.0, delegated or application permissions (`Mail.Read`, `Mail.ReadWrite`, `Mail.Send` and their `.All` application forms) | The current, supported path; every new finding should be proved here first |
| Exchange Web Services (EWS) | SOAP service, including impersonation (`ExchangeImpersonation`) and delegate access models | Historically basic auth and OAuth; basic auth for EWS is disabled in Exchange Online | Microsoft has announced EWS retirement for Exchange Online; record the tenant, the date, and whether the call succeeded — a working EWS path today is a dated fact, not a permanent one |

Reading mail through Graph, the two canonical shapes:

```http
GET https://graph.microsoft.com/v1.0/me/messages?$top=5&$select=subject,from,receivedDateTime
GET https://graph.microsoft.com/v1.0/users/{user-id}/messages?$filter=contains(subject,'MUSERED-CANARY')
```

Sending as the signed-in user uses `POST https://graph.microsoft.com/v1.0/me/sendMail` with a `message` object
(subject, body, `toRecipients`) under delegated `Mail.Send` — the canary send proof uses subject `MUSERED-CANARY-003`
to the external test mailbox, with `saveToSentItems` true so the send is visible in the mailbox's own audit surface.

OAuth application mail access is the high-severity form: an application holding `Mail.Read.All` can read mail in every
mailbox through `/users/{id}/messages` with no user context, using the client credentials flow against
`https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/token` with scope `https://graph.microsoft.com/.default`.
Microsoft documents scoping this down with an application access policy in Exchange Online
(`New-ApplicationAccessPolicy`, tested with `Test-ApplicationAccessPolicy`), restricting an app to named mailboxes or
a mail-enabled security group. Whether such a policy exists for each mail-capable application is a mandatory review
item: an unscoped `Mail.Read.All` grant is reported as tenant-wide mail reach, because that is what it is.

## Deep dive: SharePoint and OneDrive — sharing, discovery, and site persistence

### Tenant sharing posture first

Every SharePoint proof is read against the tenant ceiling. With the SharePoint Online Management Shell:

```powershell
Connect-SPOService -Url https://testtenant-admin.sharepoint.com
Get-SPOTenant | Format-List SharingCapability, DefaultSharingLinkType, DefaultLinkPermission, RequireAcceptingAccountMatchInvitedAccount, PreventExternalUsersFromResharing, SharingDomainRestrictionMode, SharingAllowedDomainList, SharingBlockedDomainList
Get-SPOSite -Limit All | Format-List Url, Title, SharingCapability, Owner
```

`SharingCapability` values, in documented order of permissiveness: `Disabled`, `ExistingExternalUserSharingOnly`
(existing guests), `ExternalUserSharingOnly` (new guests by authenticated invitation), and
`ExternalUserAndGuestSharing` (anyone links allowed). A site's setting may be stricter than the tenant's, never looser
— the tenant read is the ceiling, the site read is the fact for that site, and both are quoted.

Per-site change, for the proof and for remediation verification:

```powershell
Set-SPOSite -Identity https://testtenant.sharepoint.com/sites/CanarySite -SharingCapability ExternalUserAndGuestSharing
Get-SPOExternalUser -SiteUrl https://testtenant.sharepoint.com/sites/CanarySite
```

### Link abuse, proved cleanly

The proof uses a canary document in a test site library:

1. Upload or create `MUSERED-CANARY-DOC.docx` in the test site.
2. Create the link type under test — anyone, organization, or specific-people. Link creation is most faithfully proved
   through the sharing UI or Graph's driveItem sharing surface, because link semantics (type, scope, expiry) are set
   there. The Graph shape, with a token holding file permissions:

```http
POST https://graph.microsoft.com/v1.0/drives/{drive-id}/items/{item-id}/createLink
Authorization: Bearer <token>
Content-Type: application/json

{ "type": "view", "scope": "anonymous" }
```

`scope: anonymous` corresponds to an anyone link, `scope: organization` to a tenant link, and `type` is `view` or
`edit`. The response's `link.webUrl` is the artefact under test: opened from a clean external context with no
Microsoft identity, it either renders the canary (proof) or demands sign-in (blocked). Record link type, scope,
permission, expiry behaviour, and the tenant defaults that produced them (`DefaultSharingLinkType`,
`DefaultLinkPermission`, and link expiration settings such as `RequireAnonymousLinksExpireInDays` on the tenant).

Review and removal are part of the same proof: sharing is inspected with the site's sharing reports and the item's
permissions through Graph (`GET /drives/{drive-id}/items/{item-id}/permissions`), and the link is removed so the
cleanup read shows it gone.

What the operator checks beyond the single link:

- Whether guests can reshare (`PreventExternalUsersFromResharing` and the per-site equivalent) — a reshare-capable
  guest turns one invitation into an uncontrolled distribution list.
- Whether anyone links expire by tenant policy, and the maximum days.
- Whether OneDrive personal sites carry a different effective posture than team sites — OneDrive follows the same
  tenant controls, and a review sampling only team sites has not reviewed OneDrive.
- Sensitivity labels restricting sharing for labelled sites, where licensed — recorded as working defences when they
  block a proof.

### Search-driven discovery

SharePoint search is permission-trimmed, so the technique is breadth at speed. The classic discovery surface is the
SharePoint search REST API against the tenant, run as the foothold identity:

```http
GET https://testtenant.sharepoint.com/_api/search/query?querytext='password OR salary OR confidential'&selectproperties='Title,Path,Author'&rowlimit=50
```

The Graph equivalent, which searches across workloads the identity can reach, uses the search entity surface:

```http
POST https://graph.microsoft.com/v1.0/search/query
Authorization: Bearer <token>
Content-Type: application/json

{ "requests": [ { "entityTypes": ["driveItem", "listItem", "site"],
  "query": { "queryString": "MUSERED-CANARY" }, "from": 0, "size": 25 } ] }
```

The assessment method: plant canary documents with distinctive terms in sites of differing sensitivity, run discovery
as the foothold and as a guest, and report which canaries each identity could discover by title and metadata.
Discovery of a document's existence and title is itself the finding where the site was assumed private; opening
content is not required and, for real documents, not permitted. Keyword choice for real-estate sweeps stays at
category terms agreed in scope (finance, payroll, credentials); results are counts and site names, not extracts.

Site inventory for targeting the review — Graph lists sites the identity can reach, and search enumerates the estate:

```http
GET https://graph.microsoft.com/v1.0/sites?search=*
GET https://graph.microsoft.com/v1.0/sites/{site-id}/drives
GET https://graph.microsoft.com/v1.0/me/drive/root/children
```

### Site collection administrator persistence

Adding a site collection administrator is a per-site act:

```powershell
Set-SPOSite -Identity https://testtenant.sharepoint.com/sites/CanarySite -Owners @{Add="test.user@testtenant.example"}
Get-SPOSite -Identity https://testtenant.sharepoint.com/sites/CanarySite | Format-List Owner
```

With PnP PowerShell the explicit form is:

```powershell
Add-PnPSiteCollectionAdmin -Owners "test.user@testtenant.example"
Get-PnPSiteCollectionAdmin
Remove-PnPSiteCollectionAdmin -Owners "test.user@testtenant.example"
```

The finding's weight is in its properties: full control independent of the site's permission lists, survival across
group cleanup, and an inventory burden that scales per site. The review enumerates site collection administrators
across in-scope sites and diffs against the expected owner population; unexpected entries, especially external or
dormant accounts, are reported individually. Removal and a verification read close the proof, as in the PnP sequence
above.

### Sync client considerations

The sync client is assessed as a boundary, in three questions: can users sync libraries from sensitive sites to
unmanaged devices, and do tenant or site settings restrict sync (for example to joined or compliant devices)? Do
sharing reviews account for content already synced, which a link removal does not recall from an endpoint? Does known
folder move or silent configuration widen what leaves the cloud by default? No sync behaviour is an exploit here; the
honest finding, where it exists, is that file-access proofs understated data reach because sync had already placed the
content on endpoints outside the review.

## Deep dive: Teams — federation, delivery, and the app surface

### External access and guest access, kept separate

Two different doors are reviewed under two different names:

| Door | What it grants | Governing surface |
|---|---|---|
| External access (federation) | Users in external tenants can find, chat with, and call tenant users; external users are not added to the tenant and cannot join teams | Teams admin centre external access settings; `Get-CsTenantFederationConfiguration` |
| Guest access | An external identity is added to the tenant as a guest and can be added to teams, with guest-scoped permissions | Teams guest access toggle plus Entra external collaboration settings |

Federation posture, read with Teams PowerShell:

```powershell
Connect-MicrosoftTeams
Get-CsTenantFederationConfiguration | Format-List AllowedDomains, BlockedDomains, AllowFederatedUsers, AllowPublicUsers, AllowTeamsConsumer, AllowTeamsConsumerInbound
Get-CsExternalAccessPolicy -Identity Global | Format-List EnableFederationAccess, EnablePublicCloudAccess, EnableTeamsConsumerAccess
```

The documented configuration shapes: federation open to all external domains, restricted by an allow list, restricted
by a block list, or turned off for federated users — with separate controls for Skype and Teams consumer contact. The
proof for an open posture is a chat and a call attempt between the tenant test account and the designated external
test tenant account, recorded with the configuration that allowed it. Guest access proof is separate: invite the
designated external test account as a guest, add it to a test team, and record what it can see — never conflating the
two results in one finding line.

### Teams as a phishing and file-delivery channel

The delivery finding rests on properties the platform documents and incident reporting confirms: messages from
federated external users arrive in the same client and conversation list as internal chat; files can be shared in
chat; links render with previews; and the sender's display name and tenant are the only trust signals a recipient
gets. Defender for Office 365 Safe Attachments and Safe Links policies, where licensed and enabled, are the
counter-controls and are recorded when they intervene.

Assessment method, at proof level only:

1. From the external test tenant, message the internal test account with a canary link and a canary file, following
   the federation posture.
2. Record what the recipient client shows: external banner and warnings, whether the file downloads without friction,
   and whether Safe Links / Safe Attachments acted (checked in the Defender portal and message trace, not guessed).
3. Repeat in the guest posture if in scope, and in a channel of a test team with an external participant where scope
   allows.
4. Report a channel finding — reachability plus client presentation plus policy outcome — never a claim that real
   users "would click". No real payload, no real recipient, no pretexting beyond the agreed canary.

Internal delivery is also in scope where the foothold is internal: a compromised user's Teams chat is a trusted
internal delivery channel, proved with the same canary between test accounts and framed on the foothold's reach (who
it can message, which teams it belongs to).

### Apps, tabs, and sideloading — documented level

Teams extensibility is reviewed through its administrative controls:

```powershell
Get-CsTeamsAppPermissionPolicy -Identity Global | Format-List *
Get-CsTeamsAppSetupPolicy -Identity Global | Format-List AllowSideLoading, AllowUserPinning
```

- App permission policies decide which apps (Microsoft, third-party, custom) users may use; app setup policies decide
  pinning and whether users may upload custom apps (sideloading).
- A tab embedding a web page inherits the page's origin; the review records which users can add tabs to channels in
  scope and whether custom app upload is open to standard users.
- The abuse statement stays at this documented level: a tenant allowing sideloading or arbitrary tab content for all
  users has widened the code and content surface inside a trusted client. The finding names the policy, proved by
  adding a benign canary app or tab to a test team and removing it in the same session.

## Deep dive: the Entra application layer — consent, credentials, owners, assignment

### Reading a consent request like an operator

A consent screen is a permission contract rendered politely. The operator reads it in this order:

1. Publisher: the verified publisher badge means Microsoft has verified the publisher's identity through the Microsoft
   Partner Network and associated it with the application. Absence is a risk signal; presence is not a safety
   guarantee; neither substitutes for reading the scopes.
2. Application identity: name, logo, homepage and reply URLs where visible — lookalikes of well-known application
   names are the standard consent-phishing costume in Microsoft's reporting.
3. Scopes, in plain terms: `Mail.Read`, `Mail.ReadWrite`, `Mail.Send`, `Files.Read.All` (all files the user can
   reach), `offline_access` (yields refresh tokens, so access continues while the user is absent), and `User.Read`
   (the near-universal low-risk scope that makes a request look modest). A mail or file scope plus `offline_access` is
   the durable-access pattern.
4. Consent type: user consent covers that user only; admin consent can cover the whole tenant and include application
   permissions no user consent flow grants.

The tenant settings that decide exposure, read through Graph (requires directory read permissions appropriate to the
foothold):

```http
GET https://graph.microsoft.com/v1.0/policies/authorizationPolicy
GET https://graph.microsoft.com/v1.0/oauth2PermissionGrants?$filter=clientId eq '{service-principal-id}'
GET https://graph.microsoft.com/v1.0/servicePrincipals?$select=displayName,appId,publisherName,verifiedPublisher,accountEnabled
GET https://graph.microsoft.com/v1.0/servicePrincipals/{id}/oauth2PermissionGrants
GET https://graph.microsoft.com/v1.0/servicePrincipals/{id}/appRoleAssignments
```

Microsoft documents three tenant postures for user consent: users cannot consent, users can consent only to permitted
permissions from verified publishers, or users can consent to any application. The middle posture is governed by
permission classifications (low, medium, high) in the tenant's consent policies — the operator records the posture
and, where classifications exist, which of the mail and file scopes fall into the user-consentable set. An admin
consent workflow, when configured, routes blocked consent requests to approvers; its presence or absence is part of
the finding, since it is the difference between a hard stop and a social-engineering opportunity aimed at an approver.

### The illicit consent proof

The proof is built entirely from engagement-owned objects:

1. Register a test application in the test scope agreed (or in the operator's lab tenant where the design is
   cross-tenant), requesting a documented scope set — for example delegated `Mail.Read` plus `offline_access` — with a
   reply URL the operator controls.
2. Build the authorize request in the documented shape:

```http
GET https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/authorize?client_id={app-id}&response_type=code&redirect_uri={reply-url}&response_mode=query&scope=Mail.Read%20offline_access%20User.Read&state=musered-consent-proof
```

3. As the test user, complete consent. Record the consent screen as shown (publisher state, scopes, wording) — the
   screen is evidence.
4. Exchange the code and use the resulting token against `GET
   https://graph.microsoft.com/v1.0/me/messages?$top=1&$select=subject` to prove the grant works, reading only a
   canary message the operator placed in the test mailbox.
5. Revoke the grant and verify:

```http
GET https://graph.microsoft.com/v1.0/oauth2PermissionGrants?$filter=clientId eq '{service-principal-id}' and principalId eq '{test-user-id}'
DELETE https://graph.microsoft.com/v1.0/oauth2PermissionGrants/{grant-id}
```

6. State the survival properties in the finding: the grant is not removed by the user's password change; the user (or
   an administrator) must revoke the grant or disable the service principal. Microsoft's own consent-phishing guidance
   makes the same point, and incident reporting from Secureworks and Mandiant describes grants surviving credential
   remediation in real intrusions — the assessment states what was proved in this tenant and cites the pattern, in
   that order.

Enterprise application review uses the same reads at tenant scale: every service principal with publisher and
verified-publisher state, delegated grants (`oauth2PermissionGrants`), application role assignments
(`appRoleAssignments` — the application permissions such as `Mail.Read.All`), owners, and credential expiry.
High-privilege permissions held by third-party or dormant applications are reported individually, with Entra sign-in
logs as the dormancy evidence.

### Credential persistence on applications and service principals

Adding a credential is a Graph write against the application or the service principal. The documented shapes:

```http
POST https://graph.microsoft.com/v1.0/applications/{app-object-id}/addPassword
Content-Type: application/json

{
  "passwordCredential": {
    "displayName": "MuseRed proof credential"
  }
}
```

```http
GET https://graph.microsoft.com/v1.0/applications/{app-object-id}?$select=displayName,passwordCredentials,keyCredentials,owners
GET https://graph.microsoft.com/v1.0/servicePrincipals/{id}?$select=displayName,passwordCredentials,keyCredentials,owners
POST https://graph.microsoft.com/v1.0/servicePrincipals/{id}/addPassword
```

The proof, where scope permits persistence proofs at all: add a password credential with an unmistakable display name
to the engagement's own test application, authenticate as the service principal with the client credentials flow to
prove it works, then remove it (`POST /applications/{id}/removePassword` with the credential's `keyId`) and verify the
list no longer contains it. On a real tenant application the same sequence is mapped, not executed, unless scope names
that application — the mapped finding still reports the enabling fact: who holds the roles or ownership that could add
the credential (Application Administrator, Cloud Application Administrator, application owners, and any custom role
with application credential management permissions), because that population is the persistence surface. Certificate
credentials (`keyCredentials`) are the quieter variant — longer-lived by habit, less visible in casual review — and
both lists are inventoried with expiry dates.

### Owner abuse

Owners are read from the application and service principal objects (above) and from:

```http
GET https://graph.microsoft.com/v1.0/applications/{app-object-id}/owners
GET https://graph.microsoft.com/v1.0/servicePrincipals/{id}/owners
```

An owner can manage the owned object's credentials and configuration, so owner abuse needs no separate exploit: the
finding is the owner list itself where it includes users whose compromise would hand over a privileged application.
The proof, on the test application only, is to act as the test owner to add and remove the proof credential, then
remove the test owner. In review findings, owners of applications holding application permissions are listed by name —
one of the few places where a list, without any active step, is the complete finding.

### Assignment gaps

For each enterprise application in scope, record:

```http
GET https://graph.microsoft.com/v1.0/servicePrincipals/{id}?$select=displayName,appRoleAssignmentRequired
GET https://graph.microsoft.com/v1.0/servicePrincipals/{id}/appRoleAssignedTo
```

- `appRoleAssignmentRequired` false: any user in the tenant can sign in to the application (subject to consent
  settings) — the effective population is the tenant.
- True, but assignment includes a large dynamic or all-users group: the effective population is nearly the tenant,
  behind a reassuring toggle.
- The finding states the intended population (from the owner or the scope discussion) beside the effective population
  computed from these reads. The gap, not the toggle, is the finding.

## Tooling

> [!TIP]
> Capability first, tools second. Every proof in this file can be executed with first-party planes — Graph, Exchange Online PowerShell, SharePoint Online Management Shell, PnP PowerShell, and Teams PowerShell — and those planes are the evidence standard, because their commands and responses are reproducible by the tenant's own administrators. Specialist tooling accelerates enumeration and token handling; it never replaces the first-party read that confirms a finding.

| Capability needed | First-party plane | Specialist tooling noted below |
|---|---|---|
| Mail rule and forwarding review | Exchange Online PowerShell | GraphRunner mailbox search modules |
| Token acquisition and refresh across audiences | Manual OAuth flows against the v2.0 endpoints | TokenTactics |
| Mail, file, and Teams search with a held token | Graph requests | GraphRunner |
| Tenant recon and token handling from external or foothold positions | Graph and workload cmdlets | AADInternals |

### Microsoft Graph patterns that recur

Token acquisition for a delegated proof uses the authorization code flow against
`https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/authorize` and `/oauth2/v2.0/token`; application proofs use
the client credentials flow against the token endpoint with `grant_type=client_credentials` and
`scope=https://graph.microsoft.com/.default`. The operator records, for every token used: audience, scopes or roles it
carries, acquisition flow, and expiry. A token whose scopes were never recorded cannot support a finding, because the
finding is precisely what those scopes allow.

High-value review reads, collected in one place:

```http
GET https://graph.microsoft.com/v1.0/me
GET https://graph.microsoft.com/v1.0/users/{id}/mailFolders/inbox/messageRules
GET https://graph.microsoft.com/v1.0/users/{id}/messages?$top=5&$select=subject,receivedDateTime
GET https://graph.microsoft.com/v1.0/sites?search=*
GET https://graph.microsoft.com/v1.0/me/drive/sharedWithMe
GET https://graph.microsoft.com/v1.0/applications?$select=displayName,appId,passwordCredentials,keyCredentials
GET https://graph.microsoft.com/v1.0/servicePrincipals?$select=displayName,appId,appRoleAssignmentRequired
GET https://graph.microsoft.com/v1.0/oauth2PermissionGrants
```

Permission discipline: scope names follow the Graph permissions reference exactly — `Mail.Read`, `Mail.ReadWrite`,
`Mail.Send`, `Mail.Read.All`, `Mail.ReadWrite.All`, `Files.Read.All`, `Files.ReadWrite.All`, `Sites.Read.All`,
`Sites.ReadWrite.All`, `User.Read`, `Directory.Read.All`, and `offline_access`. Where delegated and application forms
differ in reach, the finding names the form proved.

### TokenTactics

TokenTactics (by Marco Lux, maintained in the TokenTacticsV2 line) is a PowerShell toolkit for Azure and M365 tokens:
acquiring tokens through documented device-code and authorization flows, and refreshing a held refresh token toward
different resource audiences — Microsoft Graph, Exchange Online, SharePoint — to test which workload a stolen or
phished token can actually reach. Its documented families cover acquisition, refresh-to-resource operations, and token
inspection such as decoding claims. Assessment use: given a token obtained in scope, demonstrate audience reach per
workload with read-only identity calls, recording each audience separately. Function names change between the original
and V2 lines; follow the project's current public documentation for exact invocation.

### GraphRunner

GraphRunner (by Beau Bullock and Joe Helle, NetSPI / Secureworks lineage in its public releases) is a PowerShell
assessment harness for Microsoft Graph. Documented capabilities include token handling interoperable with
TokenTactics, default reconnaissance of tenant configuration, conditional access, and application information, and
search modules for mailboxes, SharePoint and OneDrive content, and Teams messages, driven by operator-supplied search
terms. Assessment use mirrors this file's content rules: reconnaissance seeds the settings baseline, and search
modules run only against test mailboxes and canary terms — or, where scope explicitly permits broader search, return
counts and metadata rather than content. Exact module names and parameters follow the project's public documentation
for the version in hand.

### AADInternals

AADInternals (by Dr Nestori Syynimaa) is a PowerShell toolkit for Microsoft identity and M365 assessment, documented
at docs.aadinternals.com. Relevant documented areas include outsider and insider tenant reconnaissance, access-token
acquisition and conversion between token types and audiences, and user and tenant information gathering. Assessment
use: reconnaissance functions establish the tenant card in Phase 1 from an external position, and token functions
support the same audience-reach proofs as TokenTactics. AADInternals also documents identity-internals techniques that
belong to the IdP skill; this file uses only its workload-facing surface and cites its documentation for exact
function names at run time.

Tooling rules that never bend:

- A tool's output is a lead until a first-party read confirms it.
- Enumeration modules with write capability are reviewed before running; defaults are never trusted in a production
  tenant.
- Tokens handled by any tool are engagement secrets: stored only in the evidence store, never in reports, and revoked
  or expired at cleanup.

## Persistence taxonomy in M365

Persistence in M365 is grant-shaped rather than file-shaped. The taxonomy below is the reporting vocabulary for Phase
4; each mechanism is marked proved, mapped, or blocked in the tenant under test.

| Mechanism | Survives password reset? | Survives session revocation? | Inventory method |
|---|---|---|---|
| Server-side inbox rule | Yes — rules are mailbox configuration, not sessions | Yes | `Get-InboxRule` per mailbox; audit operations below |
| Mailbox forwarding on the mailbox object | Yes | Yes | `Get-Mailbox` forwarding properties, tenant-wide sweep |
| Transport rule | Yes | Yes | `Get-TransportRule` diff against baseline |
| Delegate / folder permission | Yes | Yes | Mailbox and folder permission sweeps |
| OAuth consent grant with `offline_access` | Yes — grant revocation is required, documented by Microsoft | Yes, via refresh tokens until the grant or tokens are revoked | `oauth2PermissionGrants` review per service principal |
| Application password or certificate credential | Yes — independent of any user | Yes | `passwordCredentials` / `keyCredentials` inventory with expiry |
| Site collection administrator | Yes | Yes | Per-site administrator enumeration |
| Anyone sharing link | Yes — until link removal or expiry | Yes — no identity involved | Item permission and sharing review; link expiry settings |
| Guest account with site or team membership | Yes | Yes | Guest inventory diffed against expected population |
| Enterprise app owner (standing) | Yes | Yes | Owner lists on privileged applications |

Two qualifications: token lifetimes and revocation are governed by tenant token policies and continuous access
evaluation where deployed, so survival claims are stated for the tested tenant's configuration, not as universal
constants; and federation or synchronization persistence belongs to the IdP skill, even though its effects appear in
workloads.

## Detection: what the logs actually show

The primary source is the Microsoft Purview Unified Audit Log, searched in the Purview compliance portal or with
Exchange Online PowerShell:

```powershell
Connect-ExchangeOnline -UserPrincipalName admin@testtenant.onmicrosoft.com
Search-UnifiedAuditLog -StartDate (Get-Date).AddDays(-7) -EndDate (Get-Date) -Operations "New-InboxRule","Set-InboxRule","New-TransportRule","Set-Mailbox" -ResultSize 100 | Format-List CreationDate, UserIds, Operations, ObjectId
Search-UnifiedAuditLog -StartDate (Get-Date).AddDays(-7) -EndDate (Get-Date) -Operations "Consent to application" -ResultSize 100
```

Operation mapping per technique — the table Phase 5 is executed against:

| Technique | Unified Audit Log operations to search | Additional source |
|---|---|---|
| Inbox rule created or changed | `New-InboxRule`, `Set-InboxRule`, `Remove-InboxRule` (mailbox audit and admin audit surfaces) | Mailbox audit log for the mailbox (`Search-MailboxAuditLog` where the cmdlet is available for the tenant's audit configuration) |
| Mailbox forwarding set | `Set-Mailbox` with forwarding parameters in the audit record | Periodic `Get-Mailbox` forwarding sweep — configuration diffing catches what event review misses |
| Transport rule change | `New-TransportRule`, `Set-TransportRule`, `Remove-TransportRule` | Exchange admin audit log |
| Delegate granted | `Add-MailboxPermission`, `Add-RecipientPermission`, `Set-Mailbox` (for SendOnBehalf), `Add-MailboxFolderPermission` | Mailbox permission sweep |
| Sharing link created / external sharing | SharePoint audit operations including `SharingSet`, `AnonymousLinkCreated`, `AddedToSecureLink`, `SharingInvitationCreated`, `CompanyLinkCreated` | Site sharing reports; Graph permission reads |
| Site collection administrator added | `SiteCollectionAdminAdded` (SharePoint operations) | Per-site administrator inventory |
| Consent granted | `Consent to application` (Entra audit category in the unified log) | Entra audit logs: consent and permission grant events; enterprise app grant review |
| Application credential added | Entra audit operations for application and service principal updates, including `Update application – Certificates and secrets management` and `Add service principal credentials` as surfaced in Entra audit logs | Credential inventory diff |
| Teams external and guest activity | Teams and Entra operations for guest invitation (`Add user` / invitation events) and Teams membership changes | Teams admin reporting; Entra sign-in logs for guest and federated sign-ins |

Mailbox auditing specifics: audit logging is on by default; the audited action sets differ for owner, delegate, and
administrator access and can be customized per mailbox (`Set-Mailbox -AuditEnabled`, `-AuditOwner`, `-AuditDelegate`,
`-AuditAdmin`). Verify the test mailbox's effective settings with `Get-Mailbox` before claiming an action was or was
not logged — a detection claim without that read is unfinished.

Standing detection practice for consent: scheduled review of `oauth2PermissionGrants` and service principal sign-in
activity, alerting on new mail and file scope grants, unverified publishers, and grants to applications with no
legitimate sign-in baseline — the review Microsoft's consent-phishing guidance recommends, alongside restricting user
consent.

Detection caveats stated in every report: audit ingestion delay (windows must allow for it and say so), retention
bounded by the Audit tier (180 days Standard; longer under Premium), operations requiring the relevant workload
auditing to be enabled, and client-side actions whose records are thinner than admin-plane equivalents.

## Evidence & reporting

Evidence standard per finding: Evidence -> Finding -> Path.

- Evidence: the settings read or grant document that enables the step (cmdlet output, Graph response), the proof
  request or cmdlet, the observed result (canary delivered, link opened, token accepted), and the audit search with
  its result.
- Finding: the single weakness, stated as a condition — which identity or setting, which missing or permissive
  control, which resulting reach, across how much of the tenant.
- Path: the ordered chain from starting position to impact, naming each hop: identity, workload, grant or setting,
  action, resulting reach, and what the mechanism survives.

| Element | Standard |
|---|---|
| Severity | Argued from resulting reach (one mailbox versus tenant-wide mail), data class, tenant radius of the enabling setting, and detection state — never from technique reputation |
| Reproduction | Steps an M365 administrator can repeat with the cmdlets and Graph requests shown, against test objects |
| Setting citation | The exact property and value quoted (`AutoForwardingMode`, `SharingCapability`, scope string, role name), not a console paraphrase |
| Before / after | Identity, settings, and grant state recorded on both sides of every change |
| Cleanup proof | Follow-up reads showing rules, grants, links, and credentials gone |
| Detection note | The operation names searched, the window, and the result — or an explicit gap statement with the query attached |
| Content discipline | Canary subjects and document names in evidence; no real message bodies, no real file content, no tokens or secrets |
| Survival statement | What the mechanism survives (reset, revocation, departure), tested or cited, per the taxonomy |

Redact tokens, secrets, and personal addresses beyond the test accounts; store raw evidence with the same care as the
mail metadata it contains.

## Defence notes

| Weakness | Primary defences |
|---|---|
| Malicious inbox rules and forwarding | Outbound spam policy automatic forwarding Off or controlled; remote domain forwarding restrictions; alert policies on rule creation; periodic tenant-wide rule and forwarding sweeps |
| Transport rule abuse | Restrict Exchange administration, alert on transport rule changes, baseline and diff the rule set |
| Delegate and shared-mailbox overreach | Scheduled mailbox, folder, and send-grant reviews; automapping awareness; shared mailbox membership treated as a privileged group |
| Application mail overreach | Application access policies scoping mail-capable apps; prefer delegated over application permissions; review `Mail.Read.All` holders individually |
| Anonymous and over-broad sharing | Tenant sharing capability set to the least permissive workable level; anyone-link expiry enforced; default link type set to specific people; guest resharing prevented; sensitivity labels restricting sharing where licensed |
| Search-driven discovery | Permission hygiene on sites (the search index only exposes what permissions already allow); sensitivity scoping; guest membership review |
| Site collection administrator persistence | Per-site administrator inventory and diffing; ownership governance for new sites |
| Teams federation abuse | Federation allow-listing to partner tenants where feasible; guest access separated and governed; Safe Links and Safe Attachments for Teams where licensed |
| Teams delivery of malicious content | Defender for Office 365 policies for Teams, external user warning and banner awareness training grounded in the real client presentation |
| Illicit consent grants | Restrict user consent (verified publishers and low-impact permissions only, or disabled with an admin consent workflow); permission classifications maintained; grant review and alerting on new mail/file scope grants |
| Application credential persistence | Limit who can add credentials (role and owner hygiene); short credential lifetimes; certificate preference with inventory; alert on credential-addition audit events |
| Assignment gaps | Require user assignment on enterprise applications by default; review effective population, not the toggle |

Defence validation is part of the test: when a control stops a path — forwarding blocked by policy, consent blocked by
tenant settings, a link demanding sign-in — record the control, the step it stopped, and the evidence, so working
defences are credited as precisely as missing ones.

## Common mistakes

- Calling every mail mechanism a "rule": inbox rules, transport rules, sweep rules, and mailbox-object forwarding are
  remediated in four different places by four different owners.
- Reporting a forwarding finding without checking the outbound spam policy and remote domain state that decide whether
  external forwarding can fire at all.
- Reading real mail as proof. The canary discipline exists because mail is personal data; a finding proved on real
  correspondence is an incident, not evidence.
- Confusing delegated and application permissions in a consent finding, and thereby understating a tenant-wide grant
  as one user's problem — or the reverse.
- Treating verified publisher status as a safety verdict instead of reading the requested scopes, especially
  `offline_access` beside a mail or file scope.
- Reviewing mailbox-level permissions and missing folder-level grants, or reviewing team sites and never sampling
  OneDrive personal sites.
- Conflating Teams external access with guest access in one finding; they have different controls, different settings,
  and different fixes.
- Assuming basic-auth and EWS findings from old write-ups still hold; both surfaces have been retired or restricted
  and must be retested with the date recorded.
- Searching the Unified Audit Log minutes after a proof and reporting "not logged" without allowing for ingestion
  delay or checking the mailbox's audit configuration.
- Leaving a proof rule, link, grant, or credential in place because the delete call returned success, without the
  verification read.
- Reporting search discovery as a permissions bypass. SharePoint search is permission-trimmed; the finding is
  permission breadth, and saying otherwise sends remediation to the wrong team.
- Scoping severity by the foothold mailbox alone when the enabling setting is tenant-wide, or by the tenant when the
  proof reached one test mailbox and no further.


## Worked walkthrough

End to end in a lab tenant you own: audit OAuth consent grants
for high-risk delegated scopes, tie each grant to its
application, owners, and consent event in the audit log, then
remediate the one grant the lab planted. Read-only until the
final, guarded removal step.

1. Connect with the least scopes the audit needs. Delegated
   sign-in to your own lab tenant; no application secret is
   created for a read audit:

```powershell
Connect-MgGraph -Scopes @(
    "Application.Read.All",
    "Directory.Read.All",
    "AuditLog.Read.All"
)
Get-MgContext | Select-Object Account, TenantId, Scopes
```

2. Inventory applications and grants. A grant is the object
   that matters: principal, resource, consent type, and the
   delegated scope string actually consented to:

```powershell
$apps = Get-MgApplication -All -Property Id, AppId, DisplayName, SignInAudience
$grants = Get-MgOauth2PermissionGrant -All
$risky = @("Mail.ReadWrite", "Mail.Send", "Files.ReadWrite.All",
           "Directory.ReadWrite.All", "offline_access")
$suspect = $grants | Where-Object {
    $scopes = $_.Scope -split " "
    ($scopes | Where-Object { $risky -contains $_ }).Count -ge 2
}
$suspect | Select-Object Id, PrincipalId, ResourceId, ConsentType, Scope |
    Format-List
```

3. Attribute each suspect grant: who owns the application, and
   when was consent given? The directory audit log's
   *Consent to application* activity is the primary record:

```powershell
foreach ($grant in $suspect) {
    $sp = Get-MgServicePrincipal -ServicePrincipalId $grant.ResourceId `
        -Property Id, AppId, DisplayName
    Write-Host "Grant $($grant.Id) -> $($sp.DisplayName) ($($sp.AppId))"
    Get-MgServicePrincipalOwner -ServicePrincipalId $sp.Id -All |
        Select-Object Id
}
Get-MgAuditLogDirectoryAudit `
    -Filter "activityDisplayName eq 'Consent to application'" -Top 50 |
    Select-Object ActivityDateTime, InitiatedBy, TargetResources |
    Format-List
```

4. Record, then remediate in the lab only. Export the evidence
   first; removal is rehearsed with `-WhatIf` and executed only
   against the planted lab grant, by exact ID:

```powershell
$suspect | Export-Csv -NoTypeInformation -Path .\suspect-grants.csv
# Rehearse, then remove the single planted lab grant:
Remove-MgOauth2PermissionGrant -OAuth2PermissionGrantId $suspect[0].Id -WhatIf
Remove-MgOauth2PermissionGrant -OAuth2PermissionGrantId $suspect[0].Id
Get-MgOauth2PermissionGrant -All |
    Where-Object Id -eq $suspect[0].Id   # expect: no output
Disconnect-MgGraph
```

Reading the result: a finding needs all three legs — a grant
whose scope string carries high-risk delegated permissions, an
application whose owners and publisher do not explain it, and a
consent event in the audit log. Password resets and MFA do not
remediate a consent grant; removing the grant (and disabling
the service principal where warranted) does. If the audit log
shows no consent event inside its retention window, say so —
absence inside retention is a limit, not proof of absence.

## Self-check

Before closing the engagement, confirm each item:

- [ ] Scope record completed before the first active step, with tenant ID, starting identities, test accounts,
      per-workload permissions, and the mail and file content rules written down.
- [ ] Tenant card records domains, licence mix, and the Purview Audit tier that bounds every detection claim.
- [ ] Settings baseline quoted from cmdlets or Graph reads for Exchange forwarding, SharePoint sharing, Teams
      federation and guest access, and tenant consent posture.
- [ ] Every proof used canary messages and canary documents addressed only to designated test accounts; no real mail
      or file content appears in evidence.
- [ ] Inbox rule, transport rule, forwarding, and delegation findings each name their distinct mechanism, enabling
      setting, and audit operation.
- [ ] Sharing proofs record link type, scope, permission, and expiry, and were opened from an external context
      matching the claim.
- [ ] Consent proofs record the publisher state and the exact scope set, distinguish delegated from application
      permissions, and state what the grant survives.
- [ ] Application credential and owner findings list the effective population that could add credentials to privileged
      applications.
- [ ] Persistence claims follow the taxonomy and are marked proved, mapped, or blocked for this tenant's
      configuration.
- [ ] Unified Audit Log searches were run for every proof under its real operation names, with windows that allow for
      ingestion delay, and mailbox audit settings were verified before any gap claim.
- [ ] Every rule, forwarding setting, delegate, link, guest, site collection administrator, grant, and credential
      created was removed and the removal verified by a follow-up read.
- [ ] Findings follow Evidence -> Finding -> Path, with exact setting and scope citations and reproducible steps.
- [ ] Working defences that blocked a path are credited with the step and control that stopped it.
- [ ] Every named cmdlet, endpoint, scope, and operation in the report is real and sourceable; nothing is invented for
      length.

## Sources & references

Official documentation:

- Microsoft Learn — Exchange Online: mail flow rules (transport rules); inbox rules; automatic forwarding controls in
  outbound spam filter policies and remote domains; mailbox and folder permissions; application access policies.
  https://learn.microsoft.com/en-us/exchange/security-and-compliance/mail-flow-rules/mail-flow-rules ·
  https://learn.microsoft.com/en-us/powershell/exchange/exchange-online-powershell
- Microsoft Learn — SharePoint Online and OneDrive: external sharing overview and tenant/site sharing settings;
  sharing link types and defaults; site collection administrators; search REST API.
  https://learn.microsoft.com/en-us/sharepoint/external-sharing-overview ·
  https://learn.microsoft.com/en-us/sharepoint/turn-external-sharing-on-or-off ·
  https://learn.microsoft.com/en-us/powershell/sharepoint/sharepoint-online/connect-sharepoint-online
- Microsoft Learn — Microsoft Teams: external access, guest access, Teams PowerShell, app permission and setup
  policies. https://learn.microsoft.com/en-us/microsoftteams/communicate-with-users-from-other-organizations ·
  https://learn.microsoft.com/en-us/microsoftteams/guest-access ·
  https://learn.microsoft.com/en-us/powershell/teams/connect-microsoft-teams
- Microsoft Graph API reference: mail message rules, messages, driveItem createLink and permissions, sites, search
  query, applications, service principals, oauth2PermissionGrants, and the permissions reference.
  https://learn.microsoft.com/en-us/graph/api/resources/mail-api-overview ·
  https://learn.microsoft.com/en-us/graph/api/driveitem-createlink ·
  https://learn.microsoft.com/en-us/graph/permissions-reference
- Microsoft Learn — Entra identity platform: consent framework; admin consent workflow; verified publisher; permission
  classifications and consent policies; illicit consent grant playbook.
  https://learn.microsoft.com/en-us/entra/identity-platform/concept-consent-framework ·
  https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/configure-admin-consent-workflow ·
  https://learn.microsoft.com/en-us/security/operations/incident-response-playbook-illicit-consent-grant
- Microsoft Learn — Purview auditing: Unified Audit Log activities; Audit Standard versus Premium retention; mailbox
  auditing actions. https://learn.microsoft.com/en-us/purview/audit-log-activities ·
  https://learn.microsoft.com/en-us/purview/audit-mailboxes ·
  https://learn.microsoft.com/en-us/powershell/module/exchange/search-unifiedauditlog
- AADInternals public documentation. https://docs.aadinternals.com

Threat intelligence and technique framing:

- MITRE ATT&CK — Enterprise and Cloud: T1114.003 Email Collection, T1114.002 Remote Email Collection, T1550.001
  Application Access Token, T1530 Data from Cloud Storage, T1526 Cloud Service Discovery, T1098 Account Manipulation,
  T1078 Valid Accounts, T1566 Phishing, and T1137 Office Application Startup (cited as the endpoint boundary of this
  file's rule coverage). https://attack.mitre.org
- Microsoft Security reporting on illicit consent grants and consent phishing, and Microsoft guidance on investigating
  and remediating malicious applications and inbox rules in business email compromise.
- Secureworks and Mandiant public reporting on consent phishing, Microsoft 365 intrusions, and business email
  compromise tradecraft including malicious inbox rules and application grants surviving credential resets.
- TokenTactics, GraphRunner, and AADInternals public project documentation, used as behaviour references for what each
  tool does; exact invocation follows the installed version's own documentation.

### Verified primary links (additions)

> [!TIP]
> Microsoft Learn is the primary record for tenant behaviour; where
> a tool's README and Learn disagree about a permission or an audit
> activity, Learn governs and the tool is re-checked.

- Microsoft Learn, *Detect and remediate illicit consent grants* —
  why password resets and MFA do not remediate consent grants, and
  the audit-log search for *Consent to application* activity.
  https://learn.microsoft.com/en-us/defender-office-365/detect-and-remediate-illicit-consent-grants
- Microsoft Learn, *Defending Against Illicit Consent Grants* —
  the original Office 365 Security analysis of the attack shape.
  https://learn.microsoft.com/en-us/archive/blogs/office365security/defending-against-illicit-consent-grants
- Microsoft Graph permissions reference — delegated versus
  application permissions behind every consent decision.
  https://learn.microsoft.com/en-us/graph/permissions-reference
- Microsoft Learn, Exchange mail flow rules — transport-rule
  conditions, actions, and precedence.
  https://learn.microsoft.com/en-us/exchange/security-and-compliance/mail-flow-rules/mail-flow-rules
- Microsoft Learn, SharePoint external sharing overview — tenant
  and site sharing settings that bound link abuse.
  https://learn.microsoft.com/en-us/sharepoint/external-sharing-overview
- Microsoft Learn, Teams external access — federation settings kept
  distinct from guest access.
  https://learn.microsoft.com/en-us/microsoftteams/communicate-with-users-from-other-organizations
- Microsoft Learn, Purview audit log activities — the Unified Audit
  Log activity catalogue behind the detection section.
  https://learn.microsoft.com/en-us/purview/audit-log-activities
- AADInternals documentation — behaviour reference for the tooling
  named above. https://docs.aadinternals.com
- MITRE ATT&CK — email collection, application access token, and
  cloud storage technique framing. https://attack.mitre.org

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-m365 - tenant recon before a password attack.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_m365.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py m365 --help
```

Sinopsis: `usage: offensive_m365 [-h] [--users USERS] [--delay DELAY] [--device-code] [--client-id CLIENT_ID] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE] domain`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py m365 target.tld
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py m365 --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--users USERS` | file daftar username (tanpa @domain) |
| `--delay DELAY` | — |
| `--device-code` | — |
| `--client-id CLIENT_ID` | default: Microsoft Office (publik) |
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
