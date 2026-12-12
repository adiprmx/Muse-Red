---
name: offensive-google-workspace
description: Google Workspace offensive testing for authorized assessments: admin-plane privilege escalation, Gmail delegation and forwarding abuse, Drive sharing exposure, Groups misconfiguration, OAuth consent phishing, and domain-wide delegation pivots into GCP. Use when a Workspace tenant is in scope and the operator must map, prove, and report identity and data paths inside the tenant.
---

# Google Workspace Attacks

> Proof-of-concept methodology for testing privilege, sharing, consent, and
> delegation failures inside a Google Workspace tenant you own or are
> authorized to assess, and for tracing the bridge from that tenant into
> Google Cloud.

Google Workspace is not a mail system with documents attached. It is an identity provider, an administration plane, a file-sharing network, a group
authorization system, and an OAuth ecosystem that happens to deliver mail and documents. A compromised or over-privileged Workspace identity can therefore do
things that never touch a password: read another person's mail through delegation, persist through a filter nobody remembers creating, collect files through a
search box rather than a breach, inherit access from a group that was meant only for announcements, or consent an application into a mailbox in one click. At
the top of the tenant, a single mechanism — domain-wide delegation — converts a Google Cloud service account into any user in the domain, for any scope an
administrator once approved, which makes it one of the most consequential settings in the whole estate.

This skill treats the tenant as the attack surface. It covers the Admin console and Admin SDK, Gmail settings as persistence and exfiltration controls, Drive
sharing models, Google Groups as an authorization layer, third-party OAuth consent, and the service-account bridge into GCP. It does not treat Workspace as a
generic web application to be scanned, and it does not confuse a Workspace finding with a GCP infrastructure finding: the two meet at delegation and identity,
and this file follows the seam without swallowing either side.

Every technique here is stated at the level an operator needs to prove it in a test tenant or under written authorization in a production tenant: the starting position, the exact setting, role, scope, or sharing state that enables the step, the smallest reversible proof, the audit record that should show it, and the control that should have stopped it. Mail and file content are evidence hazards, not trophies: the standard proof is a planted canary, a settings read-back, or a metadata listing — never reading a real person's correspondence to demonstrate that reading was possible.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Level | Operator |
| Primary surface | Google Workspace tenant: Admin console, Admin SDK (Directory, Reports, Groups Settings APIs), Gmail, Drive and Docs, Google Groups, OAuth consent and third-party app governance |
| Secondary surface | Google Cloud: service accounts holding domain-wide delegation, Workspace data reachable from GCP projects, identity federation between the two |
| Starting positions | Low-privilege user account, delegated mailbox access, a consented third-party app, a group membership or ownership, a delegated admin role, a service account key, or read-only enumeration access provided by the tenant owner |
| Typical proofs | Role or group path to a higher admin capability, a forwarding or filter rule planted on a canary account, a canary document found through search or an anyone-with-the-link share, a group grant reaching a non-Workspace resource, a consented app reading canary mail metadata, a delegated service account minting a token for a canary user |
| Out of scope by default | Reading real user mail or files beyond agreed canaries, sending mail as a real user, changing recovery or password settings on real accounts, consenting real users to a test app, destructive admin actions |
| Detection anchors | Admin audit log, login audit log, Drive audit log, Gmail log search and Email Log Search, OAuth token audit log, Groups audit log, Alert Center alerts, Google Cloud Audit Logs on the GCP side of a delegation proof |
| Closest neighbours | Multi-cloud attacks (GCP infrastructure), OAuth and token attacks (generic protocol abuse), identity provider attacks (IdP internals and federation), SaaS application testing |

Three structural facts decide almost every Workspace finding:

- Administration is role-based and delegable. Super administrators sit above a set of prebuilt and custom admin roles that can be assigned to individual
  users or to groups, scoped to the whole organization or to organizational units. Any path that reaches role assignment, group membership of a privileged
  group, or password and recovery control over a privileged account is an escalation path, whether or not it is labelled one.
- Sharing and consent are user-level powers. Any user can, within the sharing settings an administrator chose, share a file outside the domain, create an
  anyone-with-the-link share, delegate a mailbox, create filters that forward mail, and consent third-party applications to broad scopes. Tenant posture is
  therefore the sum of defaults an administrator set and thousands of individual decisions those defaults permitted.
- Delegation crosses the Workspace–GCP boundary. Domain-wide delegation is granted in the Workspace Admin console to a GCP service account's OAuth client
  ID, with a list of scopes. The service account can then request access tokens that impersonate any user in the domain for those scopes. Whoever controls
  that service account — or a key for it — holds a tenant-wide impersonation capability that no per-user password reset will revoke.

Key concepts the operator must hold throughout:

- Tenant and primary domain: the Workspace customer, identified by a customer ID, with one primary domain and possibly secondary and alias domains. Scope
  records name the customer and every domain in scope; a secondary domain is not automatically in scope because the primary is.
- Organizational unit (OU): the administrative hierarchy inside the tenant. Settings, policies, and some role scoping follow the OU tree. A user moved
  between OUs can gain or lose controls without any role change.
- Admin role: a named bundle of admin privileges, either prebuilt by Google or custom-built by an administrator, assigned to a user or group, sometimes
  limited to an OU scope. Privileges, not role names, decide what the holder can do.
- Delegated admin: a non-super administrator holding a subset of admin privileges. Delegation is the normal way large tenants operate, and the normal place
  escalation hides.
- Scope (OAuth): a string naming an API capability, for example `https://www.googleapis.com/auth/admin.directory.user.readonly` or
  `https://mail.google.com/`. Scope reading — stating exactly what a scope permits — is a core operator skill in this file.
- Domain-wide delegation (DWD): an administrator-approved authorization for a service account's client ID to act on behalf of users across the domain for
  listed scopes. DWD is configured in the Admin console and exercised from GCP; it belongs to both worlds and is governed in neither by default.
- Shared drive: a Drive container owned by the organization rather than by a person, with its own membership roles. Shared drives survive staff departures,
  which is their purpose and their governance risk.
- Collaborative inbox and group settings: Google Groups settings that can make a group publicly postable, publicly viewable, or able to grant access to
  other services through membership.

Editions and feature caveats, stated honestly:

Workspace is sold in tiers — among them Business Starter, Business Standard, and Business Plus; Enterprise editions; Education editions; Essentials variants;
and Nonprofits — and the security surface differs between them. Features an operator will meet in documentation, such as Google Vault retention and eDiscovery,
Drive and Gmail data loss prevention rules, context-aware access, advanced endpoint management, the security center and investigation tool, certain Alert Center
rules, and some audit-log retention and export options, are not present in every edition, and Google changes packaging over time. This file therefore never
assumes a control exists because the documentation describes it. The workflow requires recording the tenant's edition and verifying each relevant feature in the
tenant itself. A defence note that recommends a feature the client's edition does not include is a failed defence note; the report must name the edition-gated
alternative or state the gap.

> **The principle:** A finding is complete only when the starting identity, the enabling role, setting, scope, or share, the demonstrated action against a canary or a settings read-back, and the resulting capability are all recorded, together with the audit event that proves the tenant could see it happen.

## When to use

Use this skill when:

- A Workspace tenant is named in scope and you must map its admin-plane, sharing, and consent posture from a provided user, delegated admin, or read-only
  position.
- A compromised-account scenario starts from a Workspace user and the question is how far delegation, filters, groups, and consent carry it.
- A client asks whether a departing employee, a vendor, or a third-party application could retain access after password changes and offboarding.
- Drive exposure must be assessed: external sharing, anyone-with-the-link files, and shared drive membership at tenant scale.
- An OAuth consent-phishing concern exists and the tenant's third-party app governance, verified and unverified apps, and scope approvals must be tested
  and explained.
- A GCP assessment touches service accounts and you must determine whether any of them hold domain-wide delegation into Workspace — or the reverse, whether
  a Workspace administrator can reach GCP through delegation.
- A purple-team exercise needs realistic, logged, reversible Workspace attack steps for detection engineering in the Admin audit log and Alert Center.

Do not use this skill when:

- The target is GCP infrastructure itself — projects, networks, compute, and GCP IAM as the primary surface. Use the multi-cloud skill; return here only
  for the delegation bridge.
- The task is generic OAuth protocol abuse against arbitrary providers — authorization-code interception, redirect manipulation, PKCE failures. Use the
  OAuth skill; this file covers Google's consent ecosystem and tenant governance, not the protocol in the abstract.
- The task is identity-provider internals — SAML assertion forgery, OIDC provider configuration attacks, federation trust exploitation at the protocol
  layer. Use the IdP attacks skill; Workspace appears there as one relying party among many.
- The only foothold is a personal consumer Google account. Workspace controls, admin roles, audit logs, and DWD do not exist there, and findings do not
  transfer.
- There is no authorization covering the tenant. A test mailbox in a tenant you do not control is not authorization for the tenant.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the following before any active step, in the engagement record, and re-check it whenever the work moves from enumeration to action:

| Item | What to record |
|---|---|
| Customer and domains | Workspace customer ID, primary domain, and every secondary or alias domain in scope |
| Edition | The tenant's Workspace edition, verified in the tenant, because it gates controls and logs |
| Test accounts | Named canary users created or provided for the engagement, their OUs, and their owners |
| Starting identities | Each provided user, delegated admin, group, app, or service account, and who issued it |
| Permitted planes | Admin console, Admin SDK, Gmail settings, Drive, Groups, OAuth consent, DWD — each stated separately |
| Mail and file handling | Canary content only by default; what metadata may be listed; explicit prohibition or permission for any real content |
| Sending rules | Whether test mail may be sent, from which canary, to which addresses; sending as a real user is prohibited unless separately authorized |
| Consent rules | Whether a test OAuth app may be registered and consented, and by which canary accounts only |
| Persistence proofs | Whether filters, delegates, forwarding, or app passwords may be created on canaries, and their removal deadline |
| GCP boundary | Whether DWD may be exercised, mapped only, or not touched; which GCP projects are in scope for the bridge |
| Time window | Start and end, and the timezone used when correlating audit logs |
| Emergency contact | The super administrator who can revoke roles, tokens, shares, and delegation, and how to reach them |

Authorization rules that never bend:

- Mail and file content are out of scope by default. Listing metadata, settings, sharing state, and audit events is the normal evidence. Reading a real
  person's message or document to prove readability is a scope breach; plant a canary and read that.
- A delegate, filter, or share found during testing does not extend scope. It is evidence about the tenant, recorded and reported; it is not a route to
  follow into another person's data without explicit authorization naming that step.
- Admin actions are proved on canary accounts and canary OUs. Resetting a real administrator's password, changing real recovery settings, or altering a
  real group's membership to prove it was possible converts a finding into an incident.
- Consent proofs use a test application and canary accounts only. Never run a consent-phishing demonstration against real users, even as a simulation,
  unless a separate social-engineering authorization names the population and the handling rules.
- DWD proofs impersonate a canary user, for one listed scope, with one read of canary data. Impersonating a real user under DWD is prohibited even when the
  service account technically permits it.
- Every created artefact — user, group, role assignment, filter, delegate, share, app, service account key — goes into a cleanup register at creation time
  and is removed and verified gone within the window.

## Workflow

```mermaid
flowchart LR
    A["1 · Establish the tenant map"] --> B["2 · Enumerate posture and settings"] --> C["3 · Prove admin-plane paths"] --> D["4 · Prove mail, file, and group paths"] --> E["5 · Prove consent and delegation bridges"] --> F["6 · Detection review and cleanup"]
```

### Pre-flight checks before any active Workspace step

Run this list immediately before the first active step each day:

- Tenant identity re-confirmed: customer ID, primary domain, and the signed-in administrator identity match the scope record; admin sessions inherited from
  a previous day are never trusted silently.
- Edition and feature check refreshed for the controls today's proofs depend on, because packaging and admin settings change between visits.
- Canary accounts verified: they exist, sit in the agreed OU, contain the planted messages and documents, and are not real users' accounts.
- Logging expectation set: before acting, state which audit log should record the planned step, and check in the final phase whether it did.
- Cleanup register opened for the session; every artefact created today is written down at creation time.
- Emergency contact reachable, and the revocation routes for roles, OAuth tokens, and DWD confirmed with the tenant owner at least once per engagement.

### Phase 1 — Establish the tenant map

1. Record customer ID, domains, edition, OU tree, and the super administrator population, from the Admin console and the Directory API.
2. Inventory users, suspended users, and recently deleted users; note dormant accounts, service-like accounts, and accounts without two-step verification
   where the tenant reports it.
3. Inventory admin roles: prebuilt roles in use, custom roles and their privilege sets, who holds each role directly, and who holds each role through group
   membership.
4. Inventory groups, their types and access settings, and every place a group is known to grant access outside Groups itself.
5. Deliverable: a tenant map — identity, role, group, and OU structure — that every later phase cites.

### Phase 2 — Enumerate posture and settings

1. Record account and recovery settings: password policy, two-step verification enforcement and grace periods, account recovery options for administrators
   and users, and sign-in challenges.
2. Record Gmail posture: external forwarding controls, automatic forwarding availability, IMAP and POP enablement, less secure access paths as currently
   offered, and per-user setting variation by OU.
3. Record Drive posture: internal and external sharing defaults, link sharing defaults, shared drive creation rights, and warning and approval settings for
   external shares.
4. Record third-party access posture: API controls, trusted and blocked apps, whether users can consent unverified apps and sensitive scopes, and the DWD
   client list with every authorized scope.
5. Deliverable: a posture record per plane, each entry tied to the OU or domain level at which it was set.

### Phase 3 — Prove admin-plane paths

1. From each delegated starting position, compute effective privileges: direct role privileges, group-inherited roles, and OU scoping.
2. Attempt the smallest escalation proof available: a role-relevant read first, then, on canaries only, the write that demonstrates the path — for example
   managing a canary group that confers a role.
3. Test recovery and help-desk paths against canary accounts only: who can reset a password, change recovery information, or suspend and restore an
   account, and what verification is demanded.
4. Deliverable: per-path evidence with starting identity, enabling role or group, proof action, and resulting capability.

### Phase 4 — Prove mail, file, and group paths

1. On canary accounts, prove each in-scope Gmail mechanism: delegation, send-as, filters, forwarding, and legacy access paths, each created, exercised once
   against canary mail, read back, and registered for cleanup.
2. In Drive, plant canary documents under each sharing state to be tested and prove discovery and access from the agreed second position: another user, an
   external canary account, or an unauthenticated link check where authorized.
3. In Groups, prove the effect of each misconfiguration found: posting, viewing, joining, and the downstream access a membership confers.
4. Deliverable: one evidence record per mechanism, with the setting that enabled it and the audit event that recorded it.

### Phase 5 — Prove consent and delegation bridges

1. With the test application, walk the consent flow as a canary user: record the scopes requested, the warnings shown for unverified status and sensitive
   or restricted scopes, and what the granted token can actually read against canary data.
2. Test token reality: how long refresh tokens remain usable, what user revocation does, what administrator revocation does, and what a password change
   does and does not revoke.
3. For DWD, map first: list every authorized client ID and scope from the Admin console and match each to its GCP service account. Exercise impersonation
   only if authorized, against a canary user only.
4. Deliverable: a consent and delegation register — app, scopes, grant population, token behaviour, service account, DWD scopes — with proved and
   mapped-only rows distinguished.

### Phase 6 — Detection review and cleanup

1. For every active step, find its record in the expected audit log and note the delay between action and log visibility.
2. Review Alert Center for alerts the proofs generated, and record which proofs generated none.
3. Remove every artefact in the cleanup register and verify removal by read-back: roles unassigned, filters and delegates deleted, shares withdrawn, tokens
   revoked, test app grants removed, keys deleted.
4. Deliverable: a detection table (action, expected log, actual event, alert or silence) and a cleanup verification record.

## Techniques

The catalogue below is organized by plane. Each entry names the enabling condition, the proof standard, and the detection anchor. Techniques are real and
sourceable from Google's own documentation, the Admin SDK and API references, MITRE ATT&CK, and published practitioner research cited in Sources; where a
behaviour varies by edition or setting, the entry says so rather than asserting a universal default.

| # | Technique | Plane | Enabling condition | ATT&CK |
|---|---|---|---|---|
| 1 | Admin role escalation via privileged group membership | Admin | Attacker can manage a group that holds an admin role | T1078.004, T1098 |
| 2 | Custom role privilege creep | Admin | Custom role quietly accumulates sensitive privileges | T1098 |
| 3 | Account recovery abuse against an administrator | Admin | Weak recovery settings or help-desk verification | T1078.004 |
| 4 | Dormant and suspended account reactivation | Admin | Suspended or dormant accounts retain roles, shares, or grants | T1078.004 |
| 5 | Gmail delegation abuse | Gmail | Delegate access granted, excessive, or unreviewed | T1114.002 |
| 6 | Send-as identity abuse | Gmail | Extra send-as identities, including external or group addresses | T1114.002 |
| 7 | Malicious filter with forward, delete, or skip-inbox actions | Gmail | User-level filter creation; attacker session or consented app with Gmail settings scope | T1114.003 |
| 8 | Automatic forwarding to an external address | Gmail | Auto-forwarding enabled at domain or user level | T1114.003 |
| 9 | Legacy IMAP/POP and app-password access | Gmail | IMAP/POP enabled; app passwords available where two-step verification is on | T1078.004 |
| 10 | Gmail API access through a consented app | Gmail | User consents sensitive Gmail scopes to a third-party app | T1550.001, T1528 |
| 11 | Anyone-with-the-link Drive exposure | Drive | Link sharing permitted; file or folder set to anyone with the link | T1530 |
| 12 | Domain-wide and external Drive sharing | Drive | Sharing defaults allow domain-wide visibility or external recipients | T1530 |
| 13 | Search-driven Drive discovery | Drive | Broad internal sharing makes search an enumeration tool | T1526 |
| 14 | Shared drive governance gaps | Drive | Over-broad shared drive membership; external members; manager sprawl | T1530 |
| 15 | Public or joinable Google Group | Groups | Group access settings allow public view, post, or join | T1069.003 |
| 16 | Collaborative inbox exposure | Groups | Group used as a shared mailbox with weak membership or visibility | T1114.002 |
| 17 | Group-based access grant into other services | Groups | A group membership confers Drive, GCP, or third-party access | T1069.003, T1098 |
| 18 | OAuth consent phishing with an unverified app | OAuth | Users can consent; app requests sensitive scopes behind a plausible name | T1566.002, T1528 |
| 19 | Scope overreach in a legitimate app | OAuth | A real app requests and receives broader scopes than its function needs | T1550.001 |
| 20 | Token persistence after password change | OAuth | Refresh tokens survive events users assume revoke them | T1550.001 |
| 21 | Domain-wide delegation impersonation | DWD / GCP | Service account client ID authorized for broad scopes in the Admin console | T1550.001, T1078.004 |
| 22 | Service account key theft enabling DWD | DWD / GCP | A downloadable key exists for a delegated service account | T1528, T1552 |
| 23 | Admin audit log blind spots and delays | Detection | Data-access logging gaps, edition limits, or unmonitored Alert Center | T1526 |
| 24 | Account creation and role assignment as persistence | Admin | A role with user creation or role assignment privileges is reached | T1136.003, T1098 |

Reading the catalogue correctly: an enabling condition is a finding lead, not a finding — the finding exists when the proof in the relevant deep dive has been
performed against a canary and the audit record located. Several techniques share one root cause, excessive standing privilege; report the root cause once and
the distinct paths separately. ATT&CK mappings are anchors for detection engineering, not severity claims; severity is argued in Evidence & reporting from end
capability, data reach, population size, and detection state.

## Deep dive: the Workspace surface map

Before any technique, the operator builds the surface map. Workspace tenants accumulate surface for years — domains added for projects, OUs that no longer match
the organization chart, groups created for one announcement and reused for access, apps consented by staff who have since left. Enumeration is therefore not a
preliminary chore; it is where most findings are first visible.

Surface inventory, plane by plane:

| Plane | Objects to inventory | Where the inventory lives |
|---|---|---|
| Identity | Users (active, suspended, archived, recently deleted), aliases, recovery state, two-step verification enrolment as reported | Admin console Users; Directory API `users.list` |
| Administration | Super administrators, prebuilt role assignments, custom roles and privileges, role-holding groups | Admin console Admin roles; Directory API `roleAssignments.list`, `roles.list` |
| Organization | OU tree, settings inheritance points, domain list (primary, secondary, alias) | Admin console; Directory API `orgunits.list`, `domains.list` |
| Mail | Per-user delegates, send-as identities, filters, forwarding addresses and auto-forwarding state, IMAP/POP state | Gmail API settings endpoints per user (requires appropriate access); Gmail settings in the console for administrators |
| Files | External shares, anyone-with-the-link files, domain-visible files, shared drives and their members and managers | Drive audit log, Drive API `files.list` and `permissions.list`, shared drive administration |
| Groups | All groups, owners, managers, members, posting and viewing settings, collaborative inbox flags | Admin console Groups; Directory API `groups.list`, Groups Settings API |
| Applications | Third-party apps with API access, OAuth grants by app and scope, marketplace apps, SAML and OIDC apps | Admin console API controls; Directory API `tokens.list` per user; Reports API token activity |
| Delegation | DWD client IDs and their authorized scopes, matched to GCP service accounts | Admin console: Security, Access and data control, API controls, Domain wide delegation |
| Logging | Audit logs available for the edition, retention, export to BigQuery or GCP where configured, Alert Center rules | Admin console Reports; Alert Center |

Honest caveats for the map:

- There is no single API call that exports a whole tenant's effective posture. Directory, Reports, Gmail, Drive, and Groups Settings APIs each expose a slice, and some settings are visible only in the Admin console; an inventory claiming completeness from one API is wrong.
- Per-user Gmail settings (filters, delegates, forwarding) are readable through the Gmail API only with access acting as that user or through appropriately authorized service-account delegation — an administrator cannot casually read every user's filters with a single Directory call. Assessments plan canary-first and sample-based review accordingly, and say so rather than implying a tenant-wide filter census that was never performed.
- Drive exposure review at scale works from the Drive audit log, reports, and targeted Drive API queries, not from downloading file content: exposure is a sharing-state claim, proved from permission records.
- Settings inherit through the OU tree and can differ per OU. Every posture statement must name the OU it was read at; a domain-level statement made from the root OU alone may be false for child OUs.

## Deep dive: admin-plane abuse and privilege escalation

### The admin role model

Google documents a set of prebuilt admin roles. The operator should know the shape of the model rather than memorize a marketing list:

- Super Admin: unrestricted tenant administration, including role assignment, security settings, and DWD approval. The tier-zero identity of the tenant.
- Groups Admin: manages Google Groups — membership, settings, creation and deletion within its documented scope.
- User Management Admin: manages users (creation, updates, password resets for non-admin users within documented limits) without managing administrators.
- Help Desk Admin: a narrower user-support role centred on password resets and user information, designed for support staff.
- Services Admin: manages services and their settings rather than users.
- Mobile Admin: manages mobile devices and related settings.
- Storage Admin: manages storage-related administration.
- Other prebuilt roles exist for specific products and functions, and Google adds and renames roles over time; the operator verifies the current list in
  the tenant and in Google's admin role reference rather than trusting any static list, including this one.

Custom roles let an administrator bundle individual privileges — Google documents privileges as granular capabilities such as organizational unit management,
user management operations, group operations, and role and security-related privileges — and assign that bundle to users or groups, optionally scoped to part of
the OU tree. Custom roles are where least privilege is supposed to happen, and where it quietly fails: a role built for one project accumulates privileges over
years, because adding a privilege is easy and auditing the bundle is nobody's job.

Role assignment mechanics that matter offensively:

- Roles can be assigned to groups as well as to individual users. Every member of a role-holding group holds the role. Group membership management thereby
  becomes role management, at one remove.
- Some privileges are dangerous in combination rather than alone: password reset over a privileged user, group management over a role-holding group, user
  creation plus role assignment, or OU moves that place a controlled account under weaker settings.
- OU scoping limits some roles. A proof must record the scope the role was assigned at; an escalation that works only inside one OU is still a finding,
  argued at that radius.

### Escalation path 1: group-based privilege

1. From the tenant map, list every group that holds an admin role, directly from role assignment records.
2. For each such group, list who can change its membership: group owners and managers, Groups Admins, and any setting allowing users to join or be added
   without approval.
3. If the starting position can add a member to any role-holding group, the path exists. Prove it by adding the canary account, confirming the canary's
   effective admin capability with one read appropriate to the role, then removing the canary and verifying removal.
4. Record the chain in the finding: membership control, group, role, privileges, proof action. The group is the enabling statement; quote the role
   assignment and the membership setting, not a screenshot of a console summary.

Variants of the same root cause — a group managing another group that holds a role, membership synced from a weaker external system, or open join settings on a
role-holding group — are each tested at the membership step, not assumed.

### Escalation path 2: admin delegation misuse

Delegated administration fails in predictable ways:

- Over-broad custom roles: a "site administrator" role that quietly includes user creation, group management, and password reset is a
  super-admin-in-waiting when combined with a role-holding group.
- Privilege creep by accumulation: compare each custom role's privilege list against its stated purpose. Privileges with no purpose — especially security,
  role, recovery, and API-access privileges — are findings.
- Delegated admins managing their own scope boundary: a role that can move users between OUs may be able to move a controlled account into an OU with
  weaker sign-in or sharing controls, or move itself.
- Service and product admins reaching identity through the side door: a role that administers a product whose groups or shared drives confer access
  elsewhere can convert product administration into data access.

Proof standard: for each suspected misuse, demonstrate the single smallest capability that the role's stated purpose does not explain, against a canary object,
and record the privilege name from the role definition that enables it. "The role seemed too powerful" is not a finding; "privilege X in role Y let the starting
admin reset the canary help-desk account's password, which holds role Z" is.

### Escalation path 3: account recovery as an attack surface

Account recovery decides who can become an account again after losing access, which makes it an authentication system in its own right.

Settings and processes to review, at documented level:

- Whether users may recover accounts with personal recovery email and phone information, and what verification Google requires — behaviour the operator
  verifies in the tenant and in current Google documentation, because recovery flows change.
- Administrator account recovery: Google documents specific recovery routes for administrator accounts, including domain-ownership proof mechanisms for
  cases where no other administrator can help. Any tenant where a single person is both the sole super administrator and the domain registrar contact
  concentrates recovery power dangerously.
- Help-desk reset practice: a User Management or Help Desk admin resetting a password is a technical capability; the identity proofing demanded before the
  reset is a process control. Assessments test the process only within the social-engineering scope actually granted, and otherwise report the capability
  plus the absence of a documented proofing procedure as the finding.
- Recovery information on privileged accounts: a super administrator whose recovery email is a personal mailbox outside the tenant has moved tier-zero
  recovery outside tenant control. Inventory recovery posture for privileged accounts at metadata level (which recovery factors exist), never by exercising
  recovery against a real admin.

Proof standard: recovery findings are normally proved on canary accounts (the canary's password is reset by the starting role; the canary's recovery path is
walked with owner consent) and argued for privileged accounts from settings and process evidence, never by recovering a real administrator's account.

### Dormant, suspended, and departed identities

- Suspended accounts retain data, shares they created, group memberships, and OAuth grants in states that vary by service. Reactivation by a delegated
  admin can silently restore all of it.
- Recently deleted users can be restored within Google's documented window (undelete is time-limited; the operator verifies the current limit in
  documentation rather than quoting a number from memory).
- Departed users' Drive files transfer, group ownership, and delegate access are classic leftovers: a delegate grant to a departed user's mailbox, or a
  group owned by a suspended account, is both a governance finding and a potential access path.

## Deep dive: Gmail attack paths

Gmail is where Workspace compromise becomes visible impact, and where persistence is cheapest. Four mechanisms matter most, plus the legacy access paths
underneath them. All proofs run on canary accounts with canary mail.

### Delegation abuse

Gmail delegation lets a user grant another account access to read, send, and manage mail in their mailbox, without sharing a password. Delegates act inside the
mailbox through the Gmail interface, and delegation is a documented, legitimate feature for assistants and shared functions.

Offensive relevance:

- A delegate grant survives password changes on the mailbox owner's account, because it is not a credential — it is an authorization attached to the
  mailbox. Offboarding checklists that rotate passwords but never review delegates leave the door open.
- Delegation granted to a group address or to an account outside the intended circle widens the reader population invisibly; the grant names one address,
  but that address may itself be a group.
- Excessive delegate counts and delegates for executives, finance, and HR mailboxes are high-value review targets.

Proof and evidence: list delegates for the canary mailbox through the Gmail API settings surface (`GET /gmail/v1/users/{userId}/settings/delegates` in the
documented Gmail API shape), add a canary delegate where authorized, exercise one read of canary mail as the delegate, then remove and verify. For real
mailboxes, report delegate listings as metadata evidence only. CWE anchor: CWE-862 (Missing Authorization) is not the issue here — delegation is authorized by
design; the weakness class is CWE-284 (Improper Access Control) in its governance form: authorization granted, never reviewed, and broader than the need.

### Send-as identities

Send-as (custom "From") identities let a user send mail appearing from another address they control or have been permitted to use, including group addresses
and, where configured, external addresses verified through Google's documented confirmation flow.

Offensive relevance: a send-as identity for a group address, a former role address, or an executive's alias lets a holder originate mail that recipients
reasonably trust, without any mailbox access at all. Send-as is therefore a spoofing-inside-the-tenant capability, distinct from external SMTP spoofing, and it
survives in accounts long after the role that justified it ends.

Proof: list send-as identities for the canary (`GET /gmail/v1/users/{userId}/settings/sendAs`), add and exercise an agreed canary identity, record the received
message headers, remove the identity. In findings, name the identity, the business justification claimed, and whether the address is a group whose membership
can also send as it.

### Filters and forwarding rules: persistence and exfiltration

Filters are user-level automation: match criteria (sender, recipient, subject, words, attachment properties) plus actions — skip the inbox, mark, label, delete,
forward to an address, and combinations. Automatic forwarding is a separate setting that forwards all incoming mail to a verified forwarding address, where the
tenant permits it.

This is ATT&CK T1114.003 (Email Forwarding Rule) in its native SaaS form, and it is the single most abused Gmail persistence mechanism in real compromises, for
three reasons:

- It operates after the attacker leaves. No session, token, or password is needed once the rule exists; mail flows on its own.
- It is quiet. A filter that forwards a copy and marks messages read, or forwards only messages matching finance or password-reset keywords, produces
  little visible change in the mailbox.
- Users do not review filters. A rule created during a brief compromise can persist for years across password changes, device changes, and two-step
  verification enrolment.

Proof sequence on a canary mailbox:

1. Record the baseline: list filters and forwarding addresses through the Gmail API (`GET /gmail/v1/users/{userId}/settings/filters` and `GET
   /gmail/v1/users/{userId}/settings/forwardingAddresses`), and the auto-forwarding state (`GET /gmail/v1/users/{userId}/settings/autoForwarding`).
2. Create the test filter with an unmistakable canary criterion (a unique subject token) and a forward action to the canary external address, using the
   documented creation shape (`POST` to the same filters collection with `criteria` and `action` objects, where `action` can include `forwardTo`,
   `addLabelIds`, and `removeLabelIds` — removing `INBOX` is the skip-inbox behaviour).
3. Send one canary message matching the token from an agreed sender.
4. Confirm arrival at the external canary address and the in-mailbox behaviour the actions specified.
5. Delete the filter and the forwarding address, verify by list read-back, and find the corresponding events in the audit records available for the
   edition.

Forwarding-address verification is a control worth naming: Gmail requires a forwarding address to be confirmed before filters can forward to it, which means a
proof (and a real attack) includes a confirmation step at the destination address. Assessments record whether tenant settings disable automatic forwarding
entirely, restrict it, or leave it to users — Google documents administrator control over automatic forwarding at the domain level, and its state is a headline
posture item.

### IMAP, POP, and app passwords: the legacy paths

- IMAP and POP access, where enabled for the OU, allow mail clients to synchronize or download mailbox content with protocol access that bypasses much of
  the web interface's session context. POP download in particular can copy mail out wholesale.
- App passwords are Google's documented mechanism for letting less modern applications sign in where two-step verification is enabled: a generated per-app
  password that authenticates as the account for the services that accept it. An app password is a long-lived credential created in a moment, listed
  nowhere in most offboarding checklists, and it must be inventoried as a credential, not a setting.
- Administrators can disable IMAP and POP per OU and control app-password availability indirectly through two-step verification policy and application
  access controls; the operator records the actual state per OU rather than assuming the modern default.

Proof: on the canary account only, enable the agreed path, authenticate once from an agreed client position, read canary mail metadata, then disable and revoke
(including deleting any app password created) and verify. ATT&CK anchor: T1078.004 (Valid Accounts: Cloud Accounts) — the legacy path converts account access
into a durable credential.

### Gmail API access via consented apps

A third-party application holding a Gmail scope is a standing reader (or sender) of the mailbox that does not appear in delegates, filters, or forwarding at
all. This is covered fully in the OAuth deep dive; the Gmail-specific point is scope granularity. Google documents Gmail scopes from read-only
(`https://www.googleapis.com/auth/gmail.readonly`) through modify and settings scopes to full mail access (`https://mail.google.com/`). A settings-capable scope
can create the filters above programmatically, which is how consent phishing converts into forwarding-rule persistence without the attacker ever opening the
mailbox UI. CWE anchor: CWE-862 and CWE-863 (Missing and Incorrect Authorization) apply to the app side when an application receives scopes beyond its function;
on the tenant side the weakness is governance, recorded as such.

## Deep dive: Drive and Docs

Drive exposure is rarely a hack. It is a sharing state, chosen by a user inside defaults an administrator set, discovered by someone who knows that Drive search
is an enumeration tool. The operator's job is to make the sharing state legible: who can reach a file, through which grant, and how large the reachable
population is.

### The sharing model, as documented

Google Drive sharing grants access to a file or folder through permissions. The Drive API represents each grant as a permission resource with a type and a role:

- Types include `user`, `group`, `domain`, and `anyone` — a specific person, a Google Group, everyone in the domain, or anyone with the link, respectively.
- Roles include reader, commenter, writer (editor), and owner, with file-organizer and organizer concepts applying in shared drives.
- Folder permissions inherit to children unless changed, so one broad folder grant can expose an entire tree.
- Link sharing state is part of the permission set: an `anyone` permission is the anyone-with-the-link state, and a `domain` permission is the
  domain-with-the-link or domain-visible state, depending on how it was created.

CWE anchors: CWE-732 (Incorrect Permission Assignment for Critical Resource) and CWE-552 (Files or Directories Accessible to External Parties) describe the
resulting exposure accurately; CWE-359 (Exposure of Personal Information to an Unauthorized Actor) applies where the content is personal data.

### Anyone-with-the-link and domain-wide exposure

Proof standard for link exposure:

1. Plant a canary document with a unique token in its title and body.
2. Set the exact sharing state under test on the canary only.
3. From the agreed second position — an external canary account for external states, an unauthenticated browser context for anyone-with-the-link where
   authorized, a low-privilege domain user for domain states — attempt to open the canary by link and by search.
4. Record the permission resource that enabled access, read from the Drive API (`GET /drive/v3/files/{fileId}/permissions`), not inferred from the UI.
5. Withdraw the share and verify the permission list no longer contains the grant.

Real-tenant review works from permission records and audit logs across the estate, listing files whose permission sets include `anyone` or external `user` and
`group` grants, and reporting counts and data classes — not file contents. A single anyone-with-the-link payroll spreadsheet outweighs a thousand harmless
link-shared canaries; severity follows content class and reach, argued from metadata the owner confirms.

### Search-driven discovery

Inside a domain, Drive search indexes what the searcher may access — which, in tenants with liberal internal sharing, is a great deal. The attack is a query:
file-type, owner, keyword, and sharing filters of the kind the Drive API exposes through its `q` parameter (for example, searching by `mimeType`, `name
contains`, and visibility properties in documented query syntax), and the Drive web interface exposes to any signed-in user.

Assessment method: from the low-privilege starting account, run an agreed set of discovery queries for canary terms planted across sharing states, plus a small
set of generic sensitive terms agreed with the owner (names of the canary project, not real confidential terms) and record which sharing states made canaries
findable. The finding is the sharing posture that made search an inventory tool; the canaries prove it without touching real documents. ATT&CK anchors: T1526
(Cloud Service Discovery) and T1530 (Data from Cloud Storage Object) frame the behaviour for detection engineering.

### Shared drives governance gaps

Shared drives concentrate risk because they are durable, collectively owned, and administered by their own managers rather than centrally:

- Membership sprawl: members and managers accumulate; external members may be permitted depending on tenant and shared drive settings.
- Manager equivalence: shared drive managers can add members and change sharing, which makes each manager a delegated administrator for that drive's
  contents.
- Creation rights: if every user can create shared drives, governance cannot keep up; drives created outside any register are unreviewed by definition.
- Departure behaviour: content stays when people leave — correct for continuity, dangerous when the departing person's other access (delegates, groups, app
  grants) is not reviewed alongside.

Review method: inventory shared drives and their member and manager lists (Drive API `drives.list` and permission listings where the operator's access permits),
flag external members, manager counts, and drives whose managers have all left, and prove one access path with a canary placed in an agreed shared drive.

### Third-party Drive apps

Applications connected to Drive — through Drive API scopes such as `https://www.googleapis.com/auth/drive` (full Drive access), `drive.file` (access limited to
files the app created or the user opened with it), and read-only variants — inherit the user's file reach at the scope granted. The `drive.file` distinction
matters and should be credited when an app uses it: it is the scoped-down pattern the OAuth deep dive recommends. A full `drive` grant to a casual app is the
Drive equivalent of a full-mail grant, and is inventoried in the same consent register.

## Deep dive: Google Groups misconfiguration

Groups is simultaneously a mailing list system, a shared inbox product, and an authorization primitive. Misconfiguration in any one role leaks into the others.

Settings that decide exposure, per Google's Groups Settings API and Admin documentation:

- Who can view conversations (subjects and messages): from group members only, through domain users, to anyone on the web in the most open state for groups
  that permit external visibility.
- Who can post: members, domain users, or anyone — the difference between a discussion list and a public drop box.
- Who can join: invited only, request-to-join with approval, or open join for domain users (and, for groups allowing external members, wider).
- External member allowance: whether people outside the domain can be members at all.
- Collaborative inbox features: assignment, shared handling of messages as a team mailbox, which makes the group's message archive a business record with
  business sensitivity.

Misconfiguration patterns to test:

1. Public archive: a group whose conversations are viewable by anyone or by the whole domain, where the group's traffic includes support, finance, or
   internal discussion content. Proof: from the agreed second position, open the canary group's archive and read the canary message; report real groups
   from settings records, not by reading their archives.
2. Open posting to a trusted internal address: a group address that staff trust (an announcements or approvals list) accepting posts from anyone, letting
   an external sender originate mail that arrives with internal distribution and implied legitimacy.
3. Self-join into access: a group with open or lightly approved joining that also confers access elsewhere (see below), turning join into privilege
   acquisition.
4. Collaborative inbox exposure: a support or finance inbox whose membership includes departed staff, external addresses, or a nested group with broader
   membership than the inbox owners believe.

### Group-based access grants into other services

This is the Groups finding that outranks the others. Group membership is used as the grant mechanism across the estate:

- Drive files and folders shared to a group reach every member.
- Shared drives admit groups as members.
- GCP IAM can grant roles to a Google Group address, making Workspace group membership a cloud privilege path — a bridge assessed jointly with the
  multi-cloud skill when GCP is in scope.
- Third-party SaaS commonly provisions and authorizes by Google Group membership or by sign-in plus group claims.

Consequence: whoever can manage a group's membership can, in effect, grant everything that group grants. The assessment therefore treats group owner and manager
lists as role-assignment records, cross-checked against the tenant map in Phase 1. ATT&CK anchors: T1069.003 (Permission Groups Discovery: Cloud Groups) for
discovery and T1098 (Account Manipulation) where membership is changed to obtain access. CWE anchor: CWE-862/CWE-863 where a downstream service trusts group
membership without verifying who controls it.

## Deep dive: OAuth consent phishing in the Google ecosystem

### How Google consent works, at documented level

A third-party application registers an OAuth client in a Google Cloud project, declares scopes, and sends users through Google's consent screen. Google
classifies scopes as non-sensitive, sensitive, or restricted; sensitive and restricted scopes trigger stronger consent warnings, and apps requesting them from
the general public are expected to pass Google's verification, with restricted scopes carrying the heaviest review. An unverified app shows an explicit warning
screen that users can click through via an advanced option. Apps in testing mode under Google's OAuth consent configuration have documented limits — including a
capped test-user population and short-lived refresh tokens (the documented testing-mode behaviour includes refresh tokens expiring after seven days) — while
published, verified apps operate at production scale. The operator verifies current verification and testing rules in Google's OAuth documentation at assessment
time, because Google revises them, and reports the rules as found rather than as remembered.

### The consent-phishing pattern

1. The attacker registers an app with a plausible name and icon — imitating a document tool, a mail utility, or an internal system.
2. The app requests scopes beyond any plausible need: full mail (`https://mail.google.com/`), full Drive, or Directory read scopes are the headline asks;
   settings scopes are the persistence asks.
3. Users are lured to the consent link by mail, chat, or a cloned internal page (T1566.002, Spearphishing Link, as the delivery anchor).
4. Consenting users grant tokens directly from Google. No password is typed anywhere, two-step verification is never challenged, and the grant appears in
   no login anomaly report, because the sign-in was entirely legitimate.
5. The attacker uses the refresh token from their own infrastructure, indefinitely, until the grant is revoked (T1528, Steal Application Access Token;
   T1550.001, Use Alternate Authentication Material: Application Access Token).

Scope reading drill — the operator states, in plain words, what each requested scope permits before calling a request excessive:

| Scope | What it actually permits |
|---|---|
| `https://mail.google.com/` | Full Gmail access: read, send, and manage mail and settings, equivalent to mailbox control through the API |
| `https://www.googleapis.com/auth/gmail.readonly` | Read mail and labels; no sending, no settings changes |
| `https://www.googleapis.com/auth/gmail.modify` | Read and modify mail (labels, archive, trash operations within documented limits); cannot permanently delete in the way full access can |
| `https://www.googleapis.com/auth/gmail.settings.basic` | Manage basic settings such as filters and forwarding-related settings within the documented settings surface |
| `https://www.googleapis.com/auth/drive` | Full Drive access to files the user can reach |
| `https://www.googleapis.com/auth/drive.readonly` | Read files and metadata the user can reach |
| `https://www.googleapis.com/auth/drive.file` | Only files created by the app or explicitly opened with it — the narrow pattern |
| `https://www.googleapis.com/auth/admin.directory.user.readonly` | Read Directory user data — an admin-plane scope, normally meaningful only for administrator-authorized apps and DWD |
| `openid`, `email`, `profile` | Sign-in identity only; the baseline a simple login app should need |

A finding of scope overreach quotes the consent screen's scopes, the app's stated function, and the delta. A flashlight-class app holding full mail is a
finding; a mail client holding mail scopes is not, and crediting the difference is what makes the report trustworthy.

### Token persistence and revocation reality

- A granted refresh token remains usable until revoked, the app is deleted, the grant is removed, or Google-side limits intervene. Routine password changes
  do not, by themselves, serve as the universal revocation users assume; Google documents the events that affect tokens, and the operator verifies current
  behaviour in documentation and by canary test rather than asserting folklore.
- Users can revoke an app's access from their Google Account's third-party access page; administrators can revoke a user's token for a specific app through
  the Admin SDK (the Directory API tokens resource supports listing a user's tokens and deleting a specific app's token) and can control future access
  through API controls.
- Revocation is per user, per app. A tenant-wide consent incident therefore has a tenant-wide revocation workload, which is itself a reportable readiness
  finding: can the client actually enumerate every grant of the malicious app and revoke them inside a day?

Proof standard: consent proofs run only with the test app and canary users. Walk the real consent screens, screenshot the warnings shown, exercise one read of
canary data with the granted token, then revoke from both the user side and the admin side and record how long each revocation takes to become effective in
practice.

## Deep dive: domain-wide delegation and service accounts — the Workspace to GCP bridge

Domain-wide delegation deserves its reputation as tier-zero, and the operator should be able to explain exactly why, mechanically.

### Impersonation mechanics

1. In a Google Cloud project, a service account exists with an OAuth client ID (visible in the service account's details and in the Admin console when
   delegation is configured).
2. A Workspace super administrator opens the Admin console — Security, Access and data control, API controls, Domain wide delegation — and authorizes that
   client ID with a list of OAuth scopes. This console action is the entire grant. There is no per-user approval afterwards.
3. Code holding the service account's credential (a downloaded key, or the account's attached identity on GCP compute) builds a signed JWT whose claims
   name the service account as issuer, the target API scopes, Google's token endpoint as audience, and — the decisive claim — the `sub` claim naming the
   user to impersonate.
4. The JWT is exchanged at Google's OAuth token endpoint using the JWT bearer grant (`urn:ietf:params:oauth:grant-type:jwt-bearer`, per RFC 7523 and
   Google's documented service-account flow), yielding an access token that acts as the impersonated user for the granted scopes.
5. That token calls Gmail, Drive, Calendar, or Directory APIs exactly as if the user had consented — because, at tenant level, an administrator
   pre-consented for every user at once.

Why DWD is tier-zero:

- Population: any user in the domain can be impersonated, including executives and, within scope limits, administrators' data surfaces.
- Scope breadth is set once and rarely reviewed: a client authorized years ago for a backup tool may hold full mail and full Drive scopes today.
- Credential portability: a downloaded service account key can be used from anywhere on the internet. Google documents key creation as a high-impact action
  and recommends keyless alternatives; a key for a delegated service account is among the most valuable single files in the estate (T1552, Unsecured
  Credentials, in its cloud-key form).
- Governance split: the grant lives in Workspace admin, the credential lives in GCP, and each side's administrators often assume the other side reviews it.
  Nobody owns the join.
- Revocation is coarse: removing the client ID's authorization in the Admin console ends the delegation for everyone, including the legitimate integration
  — which pressures teams not to touch it.

### Assessment method for DWD

1. Map from the Workspace side: export the DWD client list and scopes from the Admin console (API controls, Domain wide delegation).
2. Map from the GCP side: for each in-scope project, list service accounts, their keys (count, age, creator — metadata only), and which accounts are
   attached to workloads; match client IDs to the Workspace list. The GCP-side impersonation surface (who can mint tokens for the service account through
   IAM) is assessed with the multi-cloud skill's methods.
3. For each matched pair, record: business owner, stated purpose, scopes granted versus scopes the purpose needs, key existence, and who can use the
   service account in GCP.
4. Exercise only if authorized: impersonate the canary user for one narrow scope, perform one read of canary data, and locate the events on both sides —
   Workspace audit records and Google Cloud Audit Logs.
5. Report unmapped pairs in both directions as findings on their own: a DWD grant with no known GCP owner, and a service account whose delegation nobody in
   Workspace admin remembers approving.

## Deep dive: GAM and admin automation

GAM is an open-source command-line tool, maintained outside Google, that drives the Admin SDK and related Google APIs for bulk Workspace administration;
GAMADV-XTD3 is a long-standing extended fork in the same lineage. Administrators use this class of tool to create and update users, manage groups, report on
delegates, filters, and sharing, and run fleet-wide changes that the console makes impractical. (The operator verifies the current project names, maintainers,
and command reference from the projects' own documentation at assessment time.)

Capability framing for assessments:

- Enumeration power: GAM-style tooling can print users, groups, role and OU structures, and per-user mail settings at fleet scale from one authorized
  administrator credential — which makes it the practical way to perform the tenant map in Phase 1 for large tenants, and equally the practical way for an
  attacker holding an admin credential to map the same tenant.
- Credential model: GAM operates through an OAuth client and either an administrator's delegated access or a service account — commonly one holding
  domain-wide delegation. A GAM installation directory therefore concentrates exactly the credentials this skill treats as tier-zero, and its presence on
  an administrator workstation or server is an inventory item: where it lives, whose credentials it holds, and what scopes its service account carries.
- Change power: the same tooling creates users, assigns roles, edits groups, and modifies mail settings in bulk. In an assessment, bulk change capability
  is proved on canaries and reported as capability, never exercised at fleet scale.
- Audit reality: actions taken through GAM appear in the Admin audit log as API-driven administrator actions attributed to the acting identity; the tool
  does not hide activity, but attribution to the service account rather than a human can blur accountability, which the detection review records.

Representative documented command shapes for read-only reporting include `gam print users`, `gam print groups`, and `gam info user <address>`; delegates,
filters, and send-as reports exist in the documented command set. The operator confirms exact syntax against the installed version's own help before running
anything, because flags differ between GAM generations and forks. All GAM use runs under the same scope record as console and API work, with the acting
credential named in the evidence.

## Deep dive: detection — what the tenant can see

A Workspace proof is unfinished until the operator has looked for its record. Google documents several audit and alerting surfaces; availability and retention
vary by edition, and the operator verifies each in the tenant.

| Surface | What it records | Techniques it should catch |
|---|---|---|
| Admin audit log | Administrator actions in the console and via the Admin SDK: user, group, role, OU, and security setting changes | Role assignment, group-based escalation, account creation, recovery-setting changes, DWD client authorization |
| Login audit log | Sign-in successes, failures, challenges, and suspicious login activity as Google classifies it | Legacy protocol sign-ins, dormant account reactivation, impossible-travel style anomalies the tenant can see |
| Drive audit log | File creation, sharing, download, and permission changes (edition-dependent) | External shares, anyone-with-the-link grants, bulk downloads, shared drive membership changes |
| Gmail logs and Email Log Search | Message delivery and, in the admin reporting surfaces, settings-relevant events available for the edition | Forwarding investigations, message tracing during a filter or delegation incident |
| OAuth token audit log (Reports API token activity) | Token grants and revocations, app and scope per user | Consent phishing grants, scope overreach, DWD-adjacent token activity visible at user level |
| Groups audit log | Group creation, membership, and settings changes (edition-dependent) | Membership-based escalation, public-setting changes, collaborative inbox changes |
| Alert Center | Alerts for issues Google surfaces, including categories such as suspicious login activity, leaked password indicators, government-backed attack warnings, mail settings changes such as new forwarding rules in applicable editions, and user-granted third-party access in applicable categories | A subset of the above, pre-triaged; the operator records which proofs raised alerts and which raised none |
| Google Cloud Audit Logs | On the GCP side: service account key creation, token minting, and API calls made with delegated credentials, subject to GCP logging configuration | DWD exercise, service account key creation and use |

Detection method, per technique:

1. Before the proof, write the expected event: log name, actor, object, and approximate fields.
2. After the proof, search the named log for the canary identities and objects first (canaries make the search unambiguous), then record the event's actual
   fields and its delay after the action.
3. Check Alert Center separately: an event can be logged without ever becoming an alert, and that gap — logged but never surfaced — is a distinct finding
   from not logged at all.
4. Classify every gap honestly: not logged by this edition, logged but not alerted, alerted but routed nowhere, or logged under the service account
   identity so human attribution is lost.
5. Hand over the exact searches used, so the client's team can repeat them during remediation and retest.

Known detection realities to state plainly in reports:

- Audit logs are retrospective: none of the surfaces above prevent the action they record; prevention lives in the settings and governance controls of the Defence notes.
- Per-user mail content access by a delegate or a consented app is far less visible than administrator actions. Assessments must not promise the client a log that proves a negative about mailbox reading; the honest statement names which accesses are logged, at what granularity, for this edition, as tested.
- Log retention is finite and edition-dependent. An incident discovered after retention expires may be unrecoverable from Workspace logs alone, which is why export to GCP logging or BigQuery, where the edition and configuration support it, appears in the defence notes.

## Tooling

> [!TIP]
> Capability first, tools second. The operator needs six capabilities; any tool providing one is interchangeable, and no tool's output is a finding until proved.

| Capability | What it must do | Representative means |
|---|---|---|
| Tenant inventory | Export users, groups, roles, role assignments, OUs, and domains | Admin console; Admin SDK Directory API; GAM-class tooling under an authorized admin credential |
| Posture read-out | Record security, Gmail, Drive, and API-control settings per OU | Admin console settings pages, recorded with OU context; documented settings APIs where they exist |
| Per-user mail settings review | List delegates, send-as identities, filters, forwarding for canary and sampled users | Gmail API settings endpoints acting with appropriate authorization |
| Sharing review | List permission sets, find `anyone`, `domain`, and external grants, inventory shared drives | Drive API `files.list`, `files.get`, `permissions.list`, `drives.list`; Drive audit log |
| Consent and token review | List apps, grants, and scopes per user; revoke a specific app's token | Admin console API controls; Directory API `tokens.list` and token deletion; Reports API token activity |
| Delegation mapping | List DWD clients and scopes; match to GCP service accounts and keys | Admin console API controls (Domain wide delegation); GCP IAM and service account administration from the multi-cloud workflow |
| Log review | Search Admin, login, Drive, token, and Groups audit records and Alert Center | Admin console Reports; Reports API activities endpoints; Alert Center |

API shapes used in this skill, from Google's public documentation. Base URLs and resource names are as documented; the operator confirms parameters against the
current API reference before use.

Directory API (Admin SDK):

```text
GET https://admin.googleapis.com/admin/directory/v1/users?domain=example.com&maxResults=200
GET https://admin.googleapis.com/admin/directory/v1/users/{userKey}
GET https://admin.googleapis.com/admin/directory/v1/groups?domain=example.com
GET https://admin.googleapis.com/admin/directory/v1/roles
GET https://admin.googleapis.com/admin/directory/v1/roleAssignments?customer=my_customer
GET https://admin.googleapis.com/admin/directory/v1/users/{userKey}/tokens
DELETE https://admin.googleapis.com/admin/directory/v1/users/{userKey}/tokens/{clientId}
```

The token list and delete operations are the administrator's per-user app revocation route: listing shows the applications a user has granted, identified by
client ID and display name with their scopes; deleting removes that app's authorization for that user.

Reports API (Admin SDK):

```text
GET https://admin.googleapis.com/admin/reports/v1/activity/users/all/applications/admin?startTime=2026-01-01T00:00:00Z
GET https://admin.googleapis.com/admin/reports/v1/activity/users/all/applications/login
GET https://admin.googleapis.com/admin/reports/v1/activity/users/all/applications/token
GET https://admin.googleapis.com/admin/reports/v1/activity/users/all/applications/drive
```

The application names in the path (`admin`, `login`, `token`, `drive`, `groups` in the documented set) select the audit stream; event names within each stream
are enumerated in Google's Reports API documentation and are quoted in evidence exactly as returned.

Gmail API settings surface (per user, acting as that user or through authorized delegation):

```text
GET    https://gmail.googleapis.com/gmail/v1/users/{userId}/settings/delegates
GET    https://gmail.googleapis.com/gmail/v1/users/{userId}/settings/sendAs
GET    https://gmail.googleapis.com/gmail/v1/users/{userId}/settings/filters
POST   https://gmail.googleapis.com/gmail/v1/users/{userId}/settings/filters
GET    https://gmail.googleapis.com/gmail/v1/users/{userId}/settings/forwardingAddresses
GET    https://gmail.googleapis.com/gmail/v1/users/{userId}/settings/autoForwarding
GET    https://gmail.googleapis.com/gmail/v1/users/{userId}/messages?q=<query>
```

A filter creation body follows the documented resource shape:

```json
{
  "criteria": { "subject": "CANARY-TOKEN-2026" },
  "action": {
    "forwardTo": "canary-external@example.net",
    "addLabelIds": ["Label_1"],
    "removeLabelIds": ["INBOX"]
  }
}
```

Label IDs are tenant- and mailbox-specific; the example's action fields (`forwardTo`, `addLabelIds`, `removeLabelIds`) are the documented action properties, and
a real proof resolves the canary mailbox's actual label IDs first rather than copying the placeholder.

Drive API review surface:

```text
GET https://www.googleapis.com/drive/v3/files?q=mimeType != 'application/vnd.google-apps.folder'&fields=files(id,name,mimeType,webViewLink,permissions)
GET https://www.googleapis.com/drive/v3/files/{fileId}/permissions
GET https://www.googleapis.com/drive/v3/drives
GET https://www.googleapis.com/drive/v3/about?fields=user,storageQuota
```

Query syntax, field names, and permission resource fields (`type`, `role`, `emailAddress`, `domain`, `allowFileDiscovery`) are as documented in the Drive API
reference; `allowFileDiscovery` is the field that distinguishes discoverable-by-search domain sharing from link-only domain access, and it belongs in every
domain-sharing finding.

Groups Settings API:

```text
GET https://www.googleapis.com/groups/v1/groups/{groupUniqueId}
```

The returned settings resource carries the access properties this skill tests — among them who can join, post, view conversations, and whether external members
are allowed (documented properties include `whoCanJoin`, `whoCanPostMessage`, `whoCanViewGroup`, `whoCanViewMembership`, `allowExternalMembers`, and
`enableCollaborativeInbox`). Values are enumerations defined in the Groups Settings API reference and are quoted verbatim in evidence.

Tooling cautions:

- GAM-class tooling, inventory scripts, and the operator's own API clients all act through credentials whose scopes decide what they can see. A tool that reports "no delegates found" because its credential cannot read delegates has produced a scope error, not a clean result; record the acting credential and scopes beside every tool output.
- Write-capable modes stay off by default: bulk admin tools run in read and print modes during assessment, and any write is a named, scoped proof step, not a tool default.
- Third-party Workspace security scanners vary widely in what they actually check. Their output enters the report only as leads; the finding standard (enabling record, canary proof, audit event) is unchanged.

## Evidence & reporting

Workspace findings follow the library pattern: Evidence, Finding, Path.

- Evidence: the exported record behind every claim — the role assignment, the custom role's privilege list, the group settings resource, the filter or
  delegate listing, the permission resource, the consent record with scopes, the DWD client entry with its scope list, and the audit log lines for the
  proof action.
- Finding: the single weakness the evidence proves, stated as a condition: which identity, enabled by which role, setting, scope, or share, gained which
  capability over which population or data class.
- Path: the ordered chain from starting position to impact, naming each hop: starting identity, enabling record, proof action, resulting capability, and
  the detection state at each step.

Reporting rules:

| Element | Standard |
|---|---|
| Severity | Argued from end capability, data reach, population size, and detection state — never from the technique's reputation |
| Identity precision | Every claim names the exact user, group, role, app client ID, or service account; "an admin" is not an identity |
| Settings citation | Quote the actual setting value, scope string, or permission resource, with the OU or object it was read from |
| Canary discipline | Mail and file proofs use planted canaries; reports never reproduce real message or document content |
| Before / after | Settings and listings recorded before the proof and after cleanup, both timestamped |
| Detection note | The audit event found, or an explicit classified statement of its absence (not logged, not alerted, attribution lost) |
| Mapped versus proved | DWD pairs, group grants, and consent populations that were mapped but not exercised are labelled mapped-only, with the reason |
| Edition honesty | Every control or log claim is tied to the tenant's verified edition; features the edition lacks are named as gaps, not assumed |

Severity argument patterns, in order:

1. End capability: what the proved identity can do, stated concretely — reset passwords for a named population, read a named class of mail, impersonate any
   user for named scopes.
2. Data reach: which data classes the path reaches, proved with canaries, with identity reach and content reach stated separately where a control divides
   them.
3. Population: how many users, groups, drives, or grants the same enabling record covers, counted from the tenant map.
4. Detection state: logged and alerted by default, logged only, or invisible in this tenant as configured and tested.

A quiet forwarding rule on a finance mailbox outranks a loud super-admin proof in a test OU; the four factors make that argument explicit.

> [!WARNING]
> Redaction: never print service account keys, refresh tokens, app passwords, or recovery information in a report; real users' addresses are quoted only where a finding requires them.

## Defence notes

| Weakness | Primary defences |
|---|---|
| Group-based admin escalation | Assign roles to individuals or to tightly governed groups; treat role-holding groups as privileged objects with named owners, membership change alerts, and periodic review |
| Custom role creep | Build roles from stated purpose, review privilege lists on a schedule, alert on role edits, and separate user creation, role assignment, and password reset across different roles |
| Recovery abuse | Enforce two-step verification for administrators first, restrict recovery options for privileged accounts, document help-desk identity proofing, and avoid sole-super-admin concentration |
| Dormant identity risk | Suspend and offboard with a checklist covering roles, delegates, group ownership, shares, OAuth grants, and app passwords; review suspended accounts that retain any of them |
| Delegation abuse | Review delegates for sensitive mailboxes on a schedule, alert on new delegate grants for executives and finance, and prefer group mailboxes or collaborative inboxes over personal delegation for shared functions |
| Send-as sprawl | Audit send-as identities for role and group addresses, remove identities when roles change, and treat group send-as as a publishing right |
| Filter and forwarding persistence | Disable automatic forwarding to external addresses at domain level where business need allows, alert on new forwarding rules and forwarding addresses (Alert Center categories where the edition provides them), and include filter review in every compromise and offboarding checklist |
| Legacy protocol access | Disable IMAP and POP where not required, enforce two-step verification, inventory and revoke app passwords during offboarding and incident response |
| Drive link and domain exposure | Default new files to restricted sharing, limit who can share externally, require justification or approval workflows where the edition supports them, and run recurring permission reviews for `anyone` and external grants |
| Search-driven discovery | Treat internal sharing as publication: prefer named user and group grants over domain-wide grants, and set `allowFileDiscovery` deliberately rather than by default |
| Shared drive sprawl | Restrict shared drive creation, name an accountable manager set per drive, review external members, and audit manager changes |
| Groups misconfiguration | Default groups to members-only view and post, require approval for joins on access-bearing groups, review collaborative inboxes like mailboxes, and inventory every group used as an access grant |
| Consent phishing | Use API controls to allowlist trusted apps and block or limit others, restrict user consent for sensitive and restricted scopes, require admin consent workflows where available, and educate users that the unverified-app warning is a stop sign |
| Scope overreach | Prefer apps using narrow scopes (`drive.file`, read-only variants); review granted scopes per app in the consent register on a schedule |
| Token persistence | Maintain a revocation runbook: enumerate grants per app through the Directory API tokens surface, revoke per user, block the app in API controls, and verify revocation took effect |
| DWD impersonation | Minimize DWD grants: one client per integration, narrowest scopes, no downloadable keys where keyless GCP identity can be used instead, named owner per client, and a joint Workspace–GCP review of the full client list on a schedule |
| Detection gaps | Enable and retain the audit logs the edition provides, review Alert Center routing so alerts reach a monitored queue, and export logs to GCP or BigQuery where supported so retention outlives an incident's discovery lag |

Defence validation is part of the test: when a control stops a path — a forwarding rule that cannot be created, a consent that is blocked, a role assignment that requires approval — record which control, at which step, with what message or log event, so the report credits working defences as precisely as it faults missing ones.

## Common mistakes

- Reading real mail or files as impact proof instead of planting canaries before testing begins.
- Reporting a scanner's "risky app" or "over-shared file" verdict as a finding without the permission record, the proof, and the audit event.
- Treating a password reset as incident closure while delegates, filters, forwarding addresses, app passwords, and OAuth grants survive it.
- Reviewing admin roles assigned to users and missing the roles assigned to groups — and therefore the membership paths into them.
- Quoting domain-level settings read at the root OU as if they applied to every OU, without checking inheritance and overrides.
- Claiming a tenant-wide filter or delegate census from a sample, or from a credential that could not read those settings at all.
- Confusing a group address's mailbox access with its access grants: reporting the inbox exposure and missing that the same group confers Drive, GCP, or
  SaaS access.
- Calling any broad scope "full access" without reading it: quoting the exact scope string and its documented meaning is the finding.
- Assuming a password change, two-step verification enrolment, or a session sign-out revoked an app's refresh token, without a canary test of revocation
  behaviour.
- Mapping DWD from only one side — the Workspace client list without the GCP service accounts and keys, or the reverse — and calling the bridge assessed.
- Exercising DWD or a role escalation against a real user "just to confirm" when a canary confirmation was available.
- Ignoring Alert Center routing: reporting "no alert exists" when the alert fired into a queue nobody monitors, or the reverse.
- Leaving test artefacts behind: canary filters, delegates, shares, consented test apps, and service account keys are attacker-shaped objects; an
  engagement that leaves them has worsened the tenant.
- Naming an edition-gated control as the remediation for a tenant whose edition does not include it, without naming the gap or an alternative.

## Worked walkthrough

Scenario: a tester-owned Google Workspace test tenant with
two marker users (`alice@lab.example`, `bob@lab.example`
standing in for tenant accounts) and one question set: who
holds admin roles, which clients hold domain-wide
delegation, and does either marker mailbox forward mail
outside the tenant? Read-only throughout; no settings are
changed.

**Step 1 — tenant map from the Admin console.** Record,
with screenshots filed as evidence: super admins, custom
admin roles and their assignees, and the domain-wide
delegation client list under Security → Access and data
control → API controls → Manage Domain Wide Delegation.
Each DWD row is recorded as client ID plus exact scopes —
the scope list is the finding surface, not the client name.

**Step 2 — directory and role enumeration via API.** With
an admin-authorised token for the test tenant, the
Directory API gives the machine-readable version of the
same map:

```bash
# Token comes from the engagement's authorised admin session;
# it is never pasted into tickets or chat.
curl -s -H "Authorization: Bearer $LAB_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/directory/v1/users?customer=my_customer&maxResults=100" \
  | python3 -m json.tool | head -50
curl -s -H "Authorization: Bearer $LAB_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/directory/v1/customer/my_customer/roles" \
  | python3 -m json.tool | head -50
```

**Step 3 — mailbox forwarding check on marker users only.**
Gmail settings are read per marker account; a forwarding
address or auto-forwarding rule pointing outside the
tenant is the persistence/exfiltration pattern this skill
hunts, here checked on accounts the tester owns:

```python
#!/usr/bin/env python3
"""Read-only forwarding audit for marker users in a test tenant.

Uses the Gmail API settings endpoints with an authorised
admin/delegated token from the environment. Prints settings
state only; changes nothing.
"""
import json, os, urllib.request

TOKEN = os.environ["LAB_ADMIN_TOKEN"]
MARKERS = ["alice@lab.example", "bob@lab.example"]

def get(path: str) -> dict:
    req = urllib.request.Request(
        f"https://gmail.googleapis.com/gmail/v1/users/{path}",
        headers={"Authorization": f"Bearer {TOKEN}"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.load(resp)

for user in MARKERS:
    auto = get(f"{user}/settings/autoForwarding")
    addrs = get(f"{user}/settings/forwardingAddresses")
    print(user, "autoForwarding:", auto)
    print(user, "forwardingAddresses:", addrs.get("forwardingAddresses", []))
```

**Step 4 — Drive sharing spot-check.** For a marker file
owned by `alice@lab.example`, list permissions and confirm
no `anyone` or external-domain grant exists beyond the
test plan:

```bash
curl -s -H "Authorization: Bearer $LAB_ADMIN_TOKEN" \
  "https://www.googleapis.com/drive/v3/files/LAB_FILE_ID/permissions?fields=permissions(type,role,domain,emailAddress)" \
  | python3 -m json.tool
```

**Step 5 — detection review.** In the Admin console audit
logs, confirm the read activity above is visible (Admin,
login, Drive, and token log streams) and note retention
for the tenant's edition. A control the tenant cannot see
in logs is reported as a detection gap, with edition
verified in-tenant rather than assumed.

**Step 6 — report.** Evidence: role list, DWD client/scope
rows, forwarding state for both markers, file permission
list. Findings stated per control with the exact scope
strings and permission types. Cleanup: token revoked,
marker users and file deleted or retained per the test
plan, recorded either way.

## Self-check

Before closing the engagement, confirm each item:

- [ ] Scope record completed before the first active step, with customer
      ID, domains, edition, test accounts, and the GCP boundary written
      down.
- [ ] Tenant map delivered: users, OUs, roles and their holders (direct
      and via groups), groups, and domains.
- [ ] Every admin escalation path attempted is recorded with its enabling
      role, group, or privilege, its canary proof, and its audit event.
- [ ] Recovery posture for privileged accounts reviewed at settings and
      process level; no real administrator account was exercised.
- [ ] Gmail proofs (delegation, send-as, filters, forwarding, legacy
      paths) ran on canaries only, were read back, and were removed.
- [ ] Drive findings rest on permission resources, with canary proofs
      for each sharing state claimed and shares withdrawn afterwards.
- [ ] Groups findings distinguish mailbox exposure from access grants,
      and every access-bearing group is cross-checked against the tenant
      map.
- [ ] Consent findings quote exact scope strings with their documented
      meanings, and revocation was tested from both user and admin sides.
- [ ] DWD register lists every client and scope from the Workspace side
      matched to its GCP service account, keys, and owner, with proved
      and mapped-only rows distinguished.
- [ ] No real mail or file content appears in evidence or the report;
      all content proofs are canaries.
- [ ] Detection table completed: every proof's expected log, actual
      event, alert state, and delay recorded.
- [ ] Cleanup verified by read-back: roles, filters, delegates, shares,
      grants, test apps, and keys created for the engagement are gone.
- [ ] Every named technique, scope, role, and API in this file's use was
      verified against Google documentation or the tenant itself; nothing
      was invented for length.

## Sources & references

Sources are listed by class so a reader can verify any claim class in this file. Specific claims are anchored inline with ATT&CK IDs, documented scope strings,
and API resource names.

Official documentation:

- Google Workspace Admin Help: administrator roles and privileges reference (prebuilt roles including Super Admin, Groups Admin, User Management Admin,
  Help Desk Admin, Services Admin, Mobile Admin, and Storage Admin; custom roles and privilege assignment); domain-wide delegation setup under Security,
  Access and data control, API controls; automatic forwarding controls; IMAP and POP access controls; third-party app access and API controls (trusted,
  limited, and blocked apps); audit logs overview (Admin, login, Drive, Groups, and token logs) and Alert Center alert categories.
  https://support.google.com/a/
- Google Workspace Admin SDK documentation: Directory API (users, groups, roles, roleAssignments, orgunits, domains, tokens resources) and Reports API
  (activity streams for admin, login, token, drive, and groups applications). https://developers.google.com/admin-sdk/directory/reference/rest
  https://developers.google.com/admin-sdk/reports/reference/rest
- Gmail API documentation: settings resources for delegates, sendAs, filters, forwardingAddresses, and autoForwarding; Gmail scope list (including
  `gmail.readonly`, `gmail.modify`, settings scopes, and `https://mail.google.com/`). https://developers.google.com/gmail/api/reference/rest
  https://developers.google.com/gmail/api/auth/scopes
- Drive API documentation: sharing and permissions model (permission types `user`, `group`, `domain`, `anyone`; roles; `allowFileDiscovery`), files and
  drives resources, and Drive scope list (including `drive`, `drive.readonly`, and `drive.file`).
  https://developers.google.com/drive/api/guides/manage-sharing https://developers.google.com/drive/api/reference/rest/v3/permissions
- Groups Settings API documentation: group settings resource and its access properties (`whoCanJoin`, `whoCanPostMessage`, `whoCanViewGroup`,
  `allowExternalMembers`, `enableCollaborativeInbox`). https://developers.google.com/admin-sdk/groups-settings/reference/rest
- Google Identity and OAuth documentation: OAuth 2.0 for service accounts and the JWT bearer flow, domain-wide delegation guidance for service accounts,
  OAuth API verification and sensitive/restricted scope classification, unverified app warnings, and testing-mode limits.
  https://developers.google.com/identity/protocols/oauth2/service-account https://developers.google.com/identity/protocols/oauth2
- Google Cloud documentation: service account keys and key management guidance, service account impersonation, and Cloud Audit Logs, for the GCP side of
  the delegation bridge. https://cloud.google.com/iam/docs/service-accounts
- GAM project documentation (open-source, community-maintained): command reference for user, group, and mail-settings reporting and administration, used as
  the behaviour reference for the admin automation deep dive. https://github.com/GAM-team/GAM

Threat intelligence and technique anchors:

- MITRE ATT&CK Enterprise matrix: T1078.004 (Valid Accounts: Cloud Accounts), T1098 (Account Manipulation), T1114.002 (Email Collection: Remote Email
  Collection), T1114.003 (Email Collection: Email Forwarding Rule), T1136.003 (Create Account: Cloud Account), T1526 (Cloud Service Discovery), T1528
  (Steal Application Access Token), T1530 (Data from Cloud Storage Object), T1550.001 (Use Alternate Authentication Material: Application Access Token),
  T1552 (Unsecured Credentials), T1566.002 (Phishing: Spearphishing Link), T1069.003 (Permission Groups Discovery: Cloud Groups). https://attack.mitre.org/
- CWE anchors used in this file: CWE-284 (Improper Access Control), CWE-359 (Exposure of Personal Information to an Unauthorized Actor), CWE-552 (Files or
  Directories Accessible to External Parties), CWE-732 (Incorrect Permission Assignment for Critical Resource), CWE-862 (Missing Authorization), CWE-863
  (Incorrect Authorization). https://cwe.mitre.org/

Practitioner research (learning indexes only; no text copied, no runtime dependency):

- Rhino Security Labs, public research on Google Workspace and GCP attack paths and privilege relationships, used as a cross-check for the admin-plane and
  delegation coverage. https://rhinosecuritylabs.com/
- Bishop Fox, public research and tooling writing on Google Workspace and cloud identity attack surfaces, used as a cross-check for consent and delegation
  coverage. https://bishopfox.com/resources
Contradictions resolved in this file: secondary sources routinely present edition-gated controls (Vault, DLP, investigation tool, certain Alert Center categories, log retention) as universal, so Google's current Admin Help governs and edition and feature presence must be verified in the tenant rather than asserted from a fixed packaging table. Token revocation behaviour is described inconsistently in practitioner writing, so this file requires a canary revocation test with Google's documentation governing. Prebuilt admin role lists change as Google adds product roles, so the role model is taught as a structure with named examples, with the tenant's own role list as the evidence of record.


- Google Workspace Admin Help, *Control API access with
  domain-wide delegation* — super-admin setup path, client
  ID and scope authorisation, multi-party approval note.
  https://support.google.com/a/answer/162106
- Google Identity documentation, *Using OAuth 2.0 for
  Server to Server Applications* — service-account flow and
  domain-wide authority delegation mechanics.
  https://developers.google.com/identity/protocols/oauth2/service-account
- Google Workspace documentation, *Domain-wide delegation*
  (Classroom guide) — worked setup sequence and scope
  authorisation from the Admin console.
  https://developers.google.com/workspace/classroom/guides/key-concepts/domain-wide-delegation

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-google-workspace - DNS-level Workspace recon and misconfiguration.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_gws.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py gws --help
```

Sinopsis: `usage: offensive_gws [-h] [--evidence EVIDENCE] domain`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py gws target.tld
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py gws --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
