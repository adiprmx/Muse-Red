---
name: offensive-idp-attacks
description: Authorized offensive testing of identity providers themselves — Okta, AD FS, and Microsoft Entra ID device trust — covering admin takeover, API tokens, federation trust abuse, Golden SAML, and pass-the-PRT. Use when the IdP, not a relying application, is the target.
---

# Identity Provider Attacks

Every other authentication skill in a library like this one starts after the identity provider has
spoken. A SAML assertion is accepted or rejected by a service provider, a JWT is validated or forged, a
session cookie is issued and then stolen. Behind all of those checks sits one system that was trusted
enough to make the statement in the first place: the identity provider. This skill turns around and looks
at that system as the target.

That reversal changes the arithmetic of impact completely. Compromising one application gives an attacker
that application. Compromising the identity provider that federates to that application gives the
attacker the ability to become, in principle, any user at every application that trusts it — including
the administrators of those applications. The SolarWinds-era intrusions made the point in public:
Mandiant and Microsoft reported that the actors stole or abused identity material, including AD FS
token-signing capability, so that forged SAML assertions would be accepted by cloud services that had no
independent way to tell a forged assertion from a real one. The service providers were not broken. The
trust anchor was.

So the IdP is tier zero. It is not merely another server in the estate; it is the estate's statement of
who everyone is. Its admin plane, its API tokens, its provisioning connectors, its federation trusts in
both directions, its MFA enrollment flows, and its device-trust tokens are all attack surface, and a flaw
in any one of them tends to inherit the blast radius of the whole federation rather than the blast radius
of a single app.

This skill covers three target families in depth. Okta is treated as the named primary SaaS IdP: its
admin role model, API tokens, federation trusts, Okta Verify and MFA flows, SCIM provisioning,
IdP-initiated SSO, and session handling, with the Okta System Log presented throughout as the paired
detection record. AD FS is treated as the on-premises federation server: token-signing certificate theft
and Golden SAML forgery in full mechanics, farm and Web Application Proxy exposure, extranet lockout
posture, and claim rule manipulation. Microsoft Entra ID device trust is treated through the Primary
Refresh Token: what a PRT is, how it is bound to a device and protected, how PRT cookies are minted and
replayed in published research tooling, and how Conditional Access evaluates the result.

The stance throughout is evidence over assertion. An IdP finding is not proven by a screenshot of an
admin console; it is proven by the session, token, provisioning change, or forged assertion that
resulted, correlated against the IdP's own log record of the same event. Where this skill describes a
capability that public documentation or cited research supports, it says so at that level and no further.
IdP internals that vendors do not publish are not invented here.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
| --- | --- |
| Target families | Okta (SaaS IdP), AD FS (on-premises federation), Microsoft Entra ID device trust (PRT) |
| Primary assets | IdP admin plane, API tokens and service apps, token-signing keys, federation trusts, MFA enrollment, SCIM provisioning, device refresh tokens |
| Core primitives | Admin takeover, token theft and replay, trust abuse, Golden SAML forgery, pass-the-PRT |
| Paired detection record | Okta System Log, AD FS admin and security auditing, Entra ID sign-in and audit logs |
| MITRE ATT&CK anchors | T1550.001 (SAML tokens), T1078 (valid accounts), T1556 (modify authentication process), T1528 (steal application access token), T1552.004 (private keys) |
| Out of scope by default | Protocol abuse from the SP side, JWT library flaws, on-premises AD domain attacks unrelated to federation |
| Required posture | Tier-zero authorization, named test identities, pre-agreed stop conditions, sealed handling of signing and token material |

An identity provider concentrates four kinds of power in one place, and an attacker values each of them:

- Authentication power: it decides whether a presented credential, factor, or device is good enough to
  proceed.
- Assertion power: it signs statements about identity that other systems accept without re-checking
  the credential.
- Provisioning power: through SCIM and directory sync it creates, modifies, and deactivates accounts
  downstream.
- Recovery power: password reset, factor enrollment, and helpdesk-driven recovery flows can mint a
  fresh path to an identity even when the original credential is strong.

The attack surface follows from that concentration:

- The admin plane: consoles, admin APIs, and the role model that decides who may change policy,
  trusts, and other administrators.
- Programmatic credentials: API tokens, OAuth service applications, and client credentials that act
  while no human is watching, often with broad scopes.
- Federation trusts, inbound and outbound: external IdPs the provider trusts, and relying parties that
  trust it.
- Enrollment and recovery: the flows by which a new factor, device, or password is attached to an
  identity.
- Provisioning connectors: SCIM endpoints, attribute mappings, group push, and import schedules.
- Sessions and tokens: IdP session cookies, refresh tokens, and device-bound tokens such as the PRT.
- Signing material: token-signing certificates and keys whose theft converts directly into assertion
  forgery.

> **The principle:** Two properties make IdP findings different in kind from ordinary application findings.

First, transitivity: a single forged or abused assertion is honoured by every relying party that trusts the IdP, so severity is a property of the federation, not of one endpoint. Second, log asymmetry: after Golden SAML forgery, the relying party's logs show a normal sign-in and only the IdP side — if the forgery touched it at all — can show that no matching authentication ever happened. Detection design has to account for both properties from the start.

## When to use

Use this skill when any of the following are in scope:

- An Okta org, including its admin plane, API tokens, service applications, or System Log coverage.
- An AD FS farm, its Web Application Proxy servers, its token-signing certificates, or its relying
  party trusts.
- A Microsoft Entra ID tenant where device registration, hybrid join, or Primary Refresh Token
  behaviour is the subject of the test.
- A federation trust review: inbound external IdPs, outbound relying parties, or a trust added during
  an integration or migration.
- An MFA programme built on Okta Verify, AD FS MFA adapters, or Entra ID authentication methods, where
  enrollment and fatigue resistance are to be tested.
- A SCIM provisioning integration whose attribute or group mappings drive downstream authorization.
- A red-team objective stated in terms of identity dominance rather than a single application's
  compromise.
- A detection exercise that needs the IdP-side log record for an identity attack run in another skill.
- A merger, divestment, or tenant consolidation where cross-tenant and cross-org trust must be
  re-proven.

When NOT to use this skill:

- Protocol-level SAML or OIDC abuse from the service provider side — assertion wrapping, signature
  validation on the SP, identity mapping at the SP — routes to the identity-federation skill. This
  skill treats the IdP as the target; that skill treats the SP's consumption of assertions as the
  target. Golden SAML is the exception that proves the split: the forgery primitive lives here because
  it begins with theft of the IdP's signing key.
- JWT signing, algorithm, and claim mechanics as such — `kid` handling, algorithm confusion, JWKS
  abuse — route to the offensive-jwt skill. This skill covers IdP-issued tokens only where their
  theft, scope, or replay at the IdP layer is the issue.
- On-premises Active Directory attacks with no federation element — Kerberoasting, delegation abuse,
  domain persistence — route to the Active Directory skill. AD FS and pass-the-PRT appear here only in
  their federation and device-trust roles.
- Ordinary credential phishing or password spraying against a single application with no IdP policy,
  lockout, or federation component in scope.
- Any IdP, tenant, or org that is not named in the written scope. Proximity to an in-scope IdP confers
  no scope.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission BEFORE any active step. Authorized use only. IdP work is tier-zero work: a mistake here does not affect one application, it can lock out, impersonate, or deprovision an entire organisation. The written scope therefore needs language that ordinary application testing does not require.

Before any active step, write down:

- Every IdP in scope, named exactly: the Okta org domain, the AD FS farm and federation service name,
  the Entra ID tenant ID. An unnamed tenant or org is out of scope.
- The explicit statement that IdP-tier actions are in scope: admin plane testing, token handling,
  trust review, or signing-material handling, each named separately. General "web application" scope
  language does not cover tier-zero identity actions.
- Which actions are permitted against the admin plane: read-only review, role assignment to tester
  identities, policy change in a test scope, or none of these.
- The test identities: IdP administrators, standard users, and service accounts created for the
  engagement, with their owners and their expected privileges.
- Whether token-signing material may be accessed, and if so whether it may only be proven present and
  exportable in principle, or actually exported under seal for a forgery proof against a named test
  relying party.
- Whether forged assertions may be minted, for which tester identities only, and against which named
  relying parties only.
- Whether MFA fatigue, enrollment, or recovery social flows may be exercised, against which tester
  accounts, and the maximum number of prompts or attempts agreed.
- Whether PRT or session material may be extracted from a tester-owned device, and the rule for its
  custody, transport, and destruction.
- The provisioning actions permitted: which SCIM-connected applications may receive test creates,
  updates, or deactivations, and how they will be rolled back.
- The log access granted for detection correlation: Okta System Log, AD FS auditing, Entra ID sign-in
  and audit logs, and who receives the detection findings.
- The permitted window, the IdP owner's notification contact, and a stop condition that accounts for
  lockout risk to real users, not only to tester accounts.
- The named authoriser, who must be someone with actual authority over the IdP — an application
  owner's approval does not authorise testing the provider behind it — and the engagement reference.

Hard boundaries that apply throughout:

- Never mint a forged assertion, PRT cookie, or session for a real person. Tester identities only,
  always.
- Never export production token-signing private keys outside the sealed handling rule agreed in the
  scope note, and never retain them after the engagement.
- Never change a production federation trust, claim rule, or authentication policy outside the agreed
  test scope and rollback plan.
- Never run MFA prompt or password-spray sequences at a volume that could lock out or harass real
  users.
- Never use an IdP admin session obtained in testing to browse real user data. Prove the privilege,
  then stop.
- Stop and escalate immediately if a test action affects authentication for users outside the tester
  population, or if signing material is found exposed outside the IdP owner's own records of where it
  should be.
- One organisation's authorisation does not cover a federated partner's IdP, tenant, or relying
  parties.

## Workflow

```mermaid
flowchart TD
    A["1 · Inventory the IdP and its power"] --> B["2 · Establish the detection baseline"] --> C["3 · Admin plane and role review"] --> D["4 · Programmatic credential review"] --> E["5 · Federation trust abuse tests"] --> F["6 · MFA, enrollment, and recovery tests"] --> G["7 · Provisioning abuse tests"] --> H["8 · Target-family deep dives"] --> I["9 · Session and token replay tests"] --> J["10 · Confirm, minimise, and report"]
```

Follow the phases in order. Map the IdP and its trusts before touching any token, trust, or signing
material.

### Phase 1 — Inventory the IdP and its power

1. Identify the IdP precisely: vendor, org or tenant, farm, region, and the administrators of record.
2. List every relying party and application federated to it, with the protocol each uses and the owner
   of each.
3. List every inbound trust: external IdPs, social or partner federation, and HR or directory sources
   of truth feeding provisioning.
4. Record the admin role model as actually assigned: who holds the highest roles, through which
   groups, and whether assignment is direct or group-derived.
5. Inventory programmatic access: API tokens, OAuth service applications, their owners, scopes, and
   last use, so far as the console and logs expose them.
6. Record signing certificates: thumbprints, expiry, and rollover state for SAML and OIDC signing
   material.

### Phase 2 — Establish the detection baseline

7. Confirm access to the IdP log record: Okta System Log, AD FS auditing, or Entra ID sign-in and
   audit logs.
8. Perform one benign tester sign-in, one admin action, and one API call, and find each in the log
   record.
9. Note log latency, retention, and export path. A test that cannot be correlated afterwards is half a
   test.
10. Record which high-value event types the organisation already alerts on, and which it does not.

### Phase 3 — Admin plane and role review

11. Walk the role model: for each admin role held by a tester identity, record what it can actually
    change — users, groups, policies, trusts, tokens, other admins.
12. Test the separation between roles: whether a lower role can modify a group, application, or policy
    that grants a higher role indirectly.
13. Review dormant and break-glass admin accounts, their MFA state, and their last sign-in from the
    log record.
14. Confirm whether admin access requires phishing- resistant MFA, a managed device, or a network
    zone, and test the policy with a tester admin only.

### Phase 4 — Programmatic credential review

15. For each API token and service application, record scope against actual use from the log record.
16. Test, with a tester-owned token only, whether scope and the owning user's role are both enforced.
17. Review token custody: where tokens are stored by integrations, who can read them, and rotation
    state.
18. Check for tokens owned by deactivated users, tokens with no recent use, and service apps with no
    owner.

### Phase 5 — Federation trust abuse tests

19. For each inbound trust, test what a tester identity asserted by the external IdP can reach, and
    whether its attributes are filtered or trusted as presented.
20. For each outbound trust, review claim and attribute release: whether sensitive attributes leave
    the IdP to relying parties that do not need them.
21. Test whether a tester admin role below the highest tier can add or modify a trust, an IdP, or a
    claim rule — and whether that change is logged and alerted.

### Phase 6 — MFA, enrollment, and recovery tests

22. Exercise MFA fatigue resistance using tester accounts only, within the agreed prompt ceiling:
    repeated push prompts, and whether number matching or an equivalent context check is enforced.
23. Exercise new-factor enrollment after a password-only authentication, and record what step-up is
    required.
24. Exercise recovery: helpdesk and self-service flows that reset a password or replace a factor, for
    a tester identity, and record the proofing required.
25. Record every one of these events in the log record and confirm the organisation can see them.

### Phase 7 — Provisioning abuse tests

26. Map the SCIM and sync mappings for one connected application end to end: source attribute,
    transform, target attribute, and group push behaviour.
27. Change a tester identity's mapped attribute and group membership at the source and observe the
    downstream account that results.
28. Test deactivation: disable the tester identity at the IdP and time how long downstream access
    survives.
29. Roll every provisioning change back and verify the rollback in the downstream application itself.

### Phase 8 — Target-family deep dives

30. Run the Okta deep dive checks that the org's features make applicable, from the dedicated section
    below.
31. Run the AD FS deep dive: signing-certificate custody, farm and proxy exposure, lockout posture,
    claim rules.
32. Run the PRT deep dive on a tester device: issuance, binding, cookie minting in the lab, replay
    evaluation, and Conditional Access outcome.
33. Keep each family separate in the notes; a control that works in one family proves nothing about
    another.

### Phase 9 — Session and token replay tests

34. Test IdP session lifetime, idle timeout, and what a stolen tester session cookie can still do
    after password change, factor reset, and admin revocation.
35. Test refresh token behaviour for tester applications: rotation, reuse detection, and revocation
    effect.
36. Record the gap, if any, between revocation in the console and revocation in observed effect.

### Phase 10 — Confirm, minimise, and report

37. Re-run each candidate finding from a clean profile and a tester identity, end to end.
38. Reduce it to the smallest action sequence that still demonstrates the privilege or forgery
    obtained.
39. Correlate every step with the IdP log record and note what the organisation's alerting did or did
    not see.
40. Write the finding in Evidence → Finding → Path form.
41. Destroy tokens, keys, cookies, and assertions per the scope note, and remove tester trusts and
    identities.

## Techniques

Techniques are grouped by the power they abuse. Each family names the condition that enables it, the
signal that it worked, and the log record that should catch it.

### Admin plane takeover paths

| Variant | Enabling condition | Signal of success |
| --- | --- | --- |
| Dormant admin revival | Break-glass or legacy admin with weak or no MFA, unused and unmonitored | Admin sign-in from an unusual context, followed by policy or role change |
| Role-through-group | A lower admin can edit a group that a role assignment rule maps to a higher role | Tester gains the higher role without any direct role assignment event |
| Helpdesk reset chain | Helpdesk can reset factors for accounts above its own privilege tier | Factor reset event for a higher-tier account, then a successful new-factor enrollment |
| Integration admin creep | An integration or sync account holds standing admin rights beyond its sync need | Non-human account appears in admin action events |
| Session inheritance | Admin session survives role removal or password change | Revoked tester admin session still performs an admin action |

The recurring theme is indirection. Direct role assignment is usually logged, reviewed, and alerted. Role
obtained through group membership, provisioning rules, or a reset chain often is not — test the indirect
paths explicitly and name which assignment mechanism carried the privilege.

### Programmatic credential abuse

| Variant | Enabling condition | Signal of success |
| --- | --- | --- |
| Over-scoped API token | Token created for one integration, granted broad `okta.*` or equivalent scopes | Tester token reads or writes objects far outside the integration's purpose |
| Orphaned token | Token owner deactivated; token itself never revoked | Token still authenticates after its owner's deactivation |
| Service app overreach | OAuth service app granted admin scopes for a narrow scheduled job | Client-credentials token performs an unrelated privileged action |
| Token in code or logs | Token committed, logged, or stored in a readable integration config | Token recovered from a non-secret location and shown valid at read-only scope |
| Scope without role check misunderstanding | Tester assumes scope alone governs; IdP enforces scope and owner role together, or the reverse | Documented mismatch between expected and enforced authorisation, in either direction |

### Federation trust abuse

| Variant | Enabling condition | Signal of success |
| --- | --- | --- |
| Inbound IdP attribute trust | External IdP's group or role attributes accepted without filtering or mapping review | Tester identity from the external IdP receives privileged app access from an asserted attribute |
| Rogue trust addition | Sub-highest admin role can create an inbound IdP or change routing rules | New trust created by the tester role and a sign-in completed through it |
| Claim release excess | IdP releases sensitive attributes to every relying party by default | Low-value relying party receives attributes it never requested |
| Just-in-time provisioning collision | JIT creation keys on an unverified or mutable attribute such as email | Tester-asserted identity provisions into, or links to, an existing local account |
| Trust left after migration | Retired IdP or tenant trust never removed after cutover | Sign-in still possible through the retired trust with a tester identity |

### MFA and enrollment abuse

| Variant | Enabling condition | Signal of success |
| --- | --- | --- |
| Push fatigue | Push approval with no number matching or context, no prompt throttling | Tester approves after repeated prompts; log shows the prompt burst and a success |
| Enrollment after password only | New factor enrollment requires no step-up beyond the password being supplemented | Fresh factor enrolled and used for a full sign-in in one session |
| Recovery weaker than login | Self-service or helpdesk recovery proofing weaker than the MFA it replaces | Factor replaced through recovery with less evidence than enrollment originally required |
| Factor seeding via provisioning | A phone number or email factor destination set by a sync attribute an attacker can influence | Factor challenge delivered to a tester-controlled destination |
| SMS or voice fallback | Strong factors enrolled, but a weak factor remains enabled as fallback | Sign-in completed through the weakest enabled factor |

### Provisioning abuse

| Variant | Enabling condition | Signal of success |
| --- | --- | --- |
| Attribute-to-role mapping | A synced attribute such as department or title maps to downstream roles | Changing the tester attribute changes the downstream role on next sync |
| Group push escalation | IdP group push writes membership into a privileged downstream group | Tester appears in the privileged group downstream with no downstream-side change event |
| Deprovisioning lag | Deactivation propagates slowly, partially, or not at all to some apps | Disabled tester identity still signs in downstream after the agreed window |
| Import matching collision | Directory import matches on a mutable attribute and merges identities | Two tester identities merge, or a tester identity inherits another's entitlements |
| Inactive source account | Account disabled at the HR or directory source stays active at the IdP | Source-disabled tester identity still authenticates at the IdP |

## Deep dive: Okta as the target

Okta is the reference SaaS IdP for this skill because its surface is documented publicly and completely:
admin roles, API tokens, federation, Okta Verify, SCIM, and the System Log all have public administrator
and developer documentation. Everything in this section stays at the level those documents and the System
Log itself support.

### The admin role model and takeover paths

Okta separates standard administrator roles by function — among them Super Admin, Org Admin, Application
Admin, Group Admin, Helpdesk Admin, and read-only and reporting roles — and also supports custom admin
roles built from individual permissions, resource sets, and constraints. Two properties of that model
matter offensively.

First, breadth concentrates at the top. A Super Admin can manage the org's users, applications, policies,
and other administrators; most takeover paths in an Okta org are therefore paths to Super Admin or to an
equivalent custom role, not paths to "admin" in the abstract. A finding should name the exact role
obtained and what it changed.

Second, privilege is often reachable indirectly:

- Group-derived assignment: admin roles can be assigned to groups. Anyone who can edit membership of
  such a group — a Group Admin, a provisioning rule, a SCIM push — holds a path to the role the group
  carries.
- Application-derived paths: an Application Admin who controls an app whose provisioning writes into
  an admin-carrying group has the same indirect path.
- Helpdesk reach: a Helpdesk Admin's ability to reset passwords and factors is a takeover primitive
  for any account whose tier is not explicitly excluded from helpdesk scope. Test the tier boundary,
  not the label.
- API-mediated assignment: any token or service app with role-assignment permissions is an
  admin-equivalent principal and must be inventoried as one.

Test procedure, with tester identities only:

1. Build the assignment graph: roles, groups that carry them, provisioning rules that write those
   groups, and tokens or service apps that can assign roles.
2. For each edge into a high role, identify the lowest role that can traverse it, and test that edge.
3. Record the System Log events each traversal produced — role assignment, group membership change,
   policy change — and whether any alert fired on them.

### API tokens and their scopes

Okta API tokens (the `SSWS` token type) are created in the admin console under Security → API → Tokens,
are tied to the user who created them, and — as Okta's documentation states — inherit that user's
permissions: a token can do what its creator could do, and its reach shrinks or ends with the creator's
role and account. Tokens expire after a period of inactivity (30 days by default in Okta's documentation)
and each use extends that window, which means a token embedded in a running integration effectively never
ages out.

OAuth 2.0 service applications are the second credential family: a client-credentials grant against
Okta's authorization server, with explicit `okta.*` scopes such as `okta.users.read`,
`okta.users.manage`, `okta.groups.manage`, `okta.apps.manage`, and `okta.authenticators.manage`. Scope
review is literal: compare the granted scope list with the calls the integration actually makes in the
System Log.

Review procedure:

```bash
# List API tokens in the org (admin API token required).
# The response shows each token's name, userId, status,
# created and lastUpdated dates, and expiration.
curl -sS \
  -H "Authorization: SSWS ${OKTA_API_TOKEN}" \
  -H "Accept: application/json" \
  "https://${OKTA_DOMAIN}/api/v1/api-tokens" | jq .

# List the roles assigned to one user — run for every
# token owner to learn what the token inherits.
curl -sS \
  -H "Authorization: SSWS ${OKTA_API_TOKEN}" \
  -H "Accept: application/json" \
  "https://${OKTA_DOMAIN}/api/v1/users/${USER_ID}/roles" | jq .

# List an OAuth service app's granted scopes.
curl -sS \
  -H "Authorization: SSWS ${OKTA_API_TOKEN}" \
  -H "Accept: application/json" \
  "https://${OKTA_DOMAIN}/api/v1/apps/${APP_ID}/grants" | jq .
```

Findings in this family are usually one of: a token whose inherited role is far broader than its
integration; a token that outlived its owner or its project; a service app granted `manage` scopes for a
read-only job; or a token stored where non-admins can read it. Each is proven by the token's own metadata
and one scoped read call — never by exercising write scopes speculatively.

### Federation: inbound and outbound trust abuse

Okta sits on both sides of federation. Inbound, external identity providers are configured under Security
→ Identity Providers, with SAML or OIDC connections, IdP discovery and routing rules deciding which users
are sent where, and just-in-time provisioning able to create Okta users from asserted attributes.
Outbound, applications under Applications → Applications trust Okta as their IdP, with attribute
statements and group claims released per application.

Offensive checks, in order:

- Routing rule reach: an IdP discovery rule keyed on a domain or attribute the user controls can steer
  a victim population — or the tester's own population — to an unexpected IdP. Review what each rule
  matches.
- Attribute trust on inbound federation: profile mapping decides which asserted attributes overwrite
  the Okta profile. An external IdP that can assert `groups`, a title, or a manager attribute that
  downstream apps treat as authorization input is an escalation path.
- JIT collision: if JIT provisioning matches or links on email, test with a tester identity at the
  external IdP asserting a colliding value, per the scope note.
- Outbound release: review each application's attribute statements for attributes released by default
  rather than by need, especially to low-value applications.
- Trust administration rights: determine the lowest role that can add an IdP, change a routing rule,
  or edit a profile mapping, and confirm the change is logged as a policy or system configuration
  event.

### Okta Verify, MFA fatigue, and enrollment abuse

Okta Verify supports push notifications, and Okta's documentation describes number matching for push —
the user must select or enter the number shown in the sign-in — as the control that breaks blind
approval. The fatigue test is therefore precise: with a tester account, trigger repeated push prompts
within the agreed ceiling and record whether approval requires number matching, whether prompt frequency
is throttled, and which authenticator policy and sign-on policy produced that behaviour.

Enrollment is the softer target. The questions that decide real-world resistance are:

- Can a new authenticator be enrolled in a session that authenticated with only the factor being
  replaced?
- Does the global session policy or authenticator enrollment policy require an existing strong factor,
  a managed device, or a network zone for enrollment?
- Are helpdesk factor resets scoped away from admin and executive accounts, and are they logged as the
  high-severity events they are?
- Is a weak authenticator — SMS, voice, security questions — still enabled anywhere as a fallback for
  accounts that hold strong ones?

Every one of these events has a System Log signature: `user.mfa.attempt`, factor enrollment and reset
events, and policy evaluation outcomes. A fatigue or enrollment finding without the matching log excerpt
is incomplete.

### SCIM provisioning abuse

Applications → Provisioning exposes the SCIM connection Okta uses to create, update, and deactivate
downstream accounts, with attribute mappings and group push defined per application, and provisioning can
also run inbound: a SCIM source or directory integration creating and updating Okta users. Okta's
provisioning documentation describes the lifecycle actions — create, update, deactivate — and the mapping
model an attacker abuses.

The abuse cases mirror the mapping table. Whatever attribute the mapping trusts is an input an attacker
wants to control: a department that maps to a role, a group push that writes into a privileged downstream
group, an import match that merges two identities. The deactivation case deserves its own timed test,
because "the IdP disabled the user" and "the user lost access" are different statements in every app with
its own session lifetime. Record the SCIM events in the System Log (`application.provision.*` family)
alongside the downstream state actually observed.

### IdP-initiated SSO and session weaknesses

Okta supports IdP-initiated flows: the user starts at the Okta dashboard or a bookmark application and
lands in the application with an assertion the application did not request. For SAML applications this
means assertions without an `InResponseTo` binding to a request the SP issued. The testing consequence,
exercised from the SP side in the identity-federation skill, is recorded here as an IdP configuration
fact: which applications allow IdP-initiated flow, whether that was a deliberate choice, and whether
high-value applications require SP-initiated flow with request binding instead.

On sessions: the Okta session is governed by the global session policy — session lifetime, idle
behaviour, and persistence across browsers — and application sign-on policies layer on top. Test with a
tester session:

- Whether password change, factor reset, and explicit admin revocation each terminate the existing
  session.
- Whether the session cookie remains usable from a second profile or network context, and what device
  or network signals, if any, the policy evaluates.
- The gap between the configured session lifetime and the lifetime observed in practice.

Session token theft itself — malware, XSS, proxy capture — belongs to session testing; this skill's
concern is what the IdP lets a replayed session do and how quickly revocation actually takes effect,
because those are IdP policy properties, and both appear in the System Log as session and policy events.

### The Okta System Log as the detection record

The System Log, queried at `/api/v1/logs`, is the paired defensive view for every technique above. Okta
documents the System Log API's event model: each event carries an actor, targets, an outcome, a published
timestamp, and a legacy event type alongside the current `eventType`.

```bash
# Pull one hour of admin and authentication events for
# correlation with a test window. Paginate with the
# 'after' cursor from the Link header on large results.
curl -sS \
  -H "Authorization: SSWS ${OKTA_API_TOKEN}" \
  -H "Accept: application/json" \
  "https://${OKTA_DOMAIN}/api/v1/logs?since=2026-01-01T00:00:00.000Z&until=2026-01-01T01:00:00.000Z&limit=100" \
  | jq '.[] | {published, eventType, actor: .actor.alternateId, outcome: .outcome.result}'

# Focus on policy and token administration: filter on
# event types relevant to the test being correlated.
curl -sS \
  -H "Authorization: SSWS ${OKTA_API_TOKEN}" \
  -H "Accept: application/json" \
  "https://${OKTA_DOMAIN}/api/v1/logs?filter=eventType%20eq%20%22system.api_token.create%22" \
  | jq .
```

Event families to correlate for IdP testing include `user.session.start`, `user.authentication.*`,
`user.mfa.*`, `system.api_token.*`, `application.*`, `policy.*`, and group and role administration
events. For each offensive step in the report, quote the event that should have caught it and state
plainly whether the organisation's alerting — not merely the log — saw it.

### Cross-tenant considerations, stated accurately

Okta orgs are separate tenants: there is no built-in cross-org trust between two customers' orgs, and
claims of "cross-tenant Okta access" should not be repeated without a mechanism. The accurate
cross-boundary surface is the configured one: inbound external IdPs and routing rules, org-to-org
provisioning connections, delegated administration arrangements, and the support and integration accounts
an organisation grants to vendors. Each of those is a trust the org chose to create, it is enumerated in
the console, and it is tested like any other inbound trust in this skill. Where a tester believes a
genuine cross-tenant product flaw exists, it is a vendor vulnerability report, not an engagement
technique, and it is handled out of band accordingly.

## Deep dive: AD FS as the target

Active Directory Federation Services is Microsoft's on-premises federation server for Windows Server. It
issues SAML and, in later versions, OAuth and OpenID Connect tokens for relying party trusts,
authenticates against Active Directory, and is frequently published to the internet through Web
Application Proxy (WAP) servers. Microsoft's AD FS documentation is the authority for the mechanics in
this section.

### Token-signing certificates and Golden SAML

AD FS signs its assertions with a token-signing certificate. The corresponding private key is the single
most valuable secret in a federation: whoever holds it can sign an assertion saying anything — any user,
any attributes, any authentication method claim — and every relying party that trusts that certificate
will accept it, because from the relying party's side the signature is genuinely valid. That forgery
primitive is Golden SAML, named by CyberArk's researchers by analogy with the Golden Ticket attack on
Kerberos, and it moved from research to confirmed intrusion tradecraft in the SolarWinds-era campaign
reported by Mandiant and Microsoft (MITRE ATT&CK T1550.001, SAML tokens).

Why the key is hard to reach by design, per Microsoft's documentation: by default AD FS generates
self-signed token-signing and token-decrypting certificates, stores the private keys in the AD FS
configuration, and protects key material across the farm with Distributed Key Manager (DKM), which keeps
the master key material in a container in Active Directory. The certificates are not simply files on the
federation server's disk, and exporting them is not a console operation for a casual administrator.

The theft path that public research documents therefore has preconditions, and a report must state them
exactly:

1. Administrative control of a federation server in the farm, sufficient to read the AD FS
   configuration — the service account context, the configuration database (Windows Internal Database
   or SQL Server), and the DKM-protected material.
2. Access, in that context, to the DKM container in AD so the protected key material can be unwrapped.
3. Extraction of the token-signing private key into a usable form — published tooling for authorised
   lab work includes AADInternals' AD FS functions, which read the farm configuration and DKM data
   from a compromised federation server and export the key.
4. Custody: the exported key is a production signing secret. It is handled sealed, used only for the
   agreed forgery proof, and destroyed at close.

The forgery proof itself, against a named test relying party and a tester identity only:

1. Build an assertion for the tester identity with the attributes and claims the relying party
   expects, matching the claim types in its trust configuration.
2. Sign it with the exported token-signing key, outside AD FS entirely — no authentication event
   occurs at the IdP, which is the detection point below.
3. Present it to the relying party through its normal assertion consumer endpoint, in a clean browser.
4. Record the session created: the identity and roles the relying party granted from a statement the
   IdP never made.

Detection is the log mismatch, and it is the most important defensive idea in this skill. The relying
party — Microsoft 365 or Entra ID in the SolarWinds-era reporting — records a successful federated
sign-in. AD FS records nothing, because no authentication happened there. Correlating cloud sign-in logs
against AD FS sign-in events and alerting on cloud sign-ins with no matching federation event is the
published detection pattern; an engagement should test whether the organisation actually performs that
correlation, by checking both log sets for the proof sign-in above.

### Farm and Web Application Proxy exposure

The farm's exposure surface, reviewed from Microsoft's AD FS and WAP documentation:

- Federation servers should not be internet-facing directly; WAP servers in a perimeter network
  publish selected endpoints through pre-authentication where configured. Record which endpoints are
  published — the federation metadata and discovery endpoints are public by design; user sign-in
  endpoints are the controlled surface.
- The AD FS service account and farm servers are tier-zero assets: patch state, local admin
  membership, and any co-hosted roles are in scope for review.
- Certificate lifecycle: token-signing rollover adds a secondary certificate and promotes it; relying
  parties that fetch federation metadata update automatically, while manually configured parties do
  not — stale trust after rollover is a finding in its own right.
- TLS and endpoint configuration on WAP, including whether device and workplace-join endpoints are
  published when the organisation does not use them.

Useful read-only farm inventory, run on a federation server in an elevated PowerShell session:

```powershell
# Farm properties, endpoints, and certificate state.
Get-AdfsProperties
Get-AdfsEndpoint | Where-Object { $_.Enabled } |
    Select-Object AddressPath, Proxy, Enabled
Get-AdfsCertificate | Select-Object CertificateType,
    Thumbprint, NotBefore, NotAfter

# Relying party trusts and their claim issuance rules.
Get-AdfsRelyingPartyTrust | Select-Object Name,
    Identifier, Enabled, TokenLifetime
Get-AdfsRelyingPartyTrust -Name "Microsoft 365" |
    Select-Object -ExpandProperty IssuanceTransformRules

# Claims providers (inbound trusts) for comparison.
Get-AdfsClaimsProviderTrust | Select-Object Name,
    Identifier, Enabled
```

### Extranet lockout and password-spray posture

AD FS extranet lockout, documented by Microsoft, protects AD accounts from internet password guessing:
after a configured number of failed attempts from the extranet within an observation window, AD FS stops
attempting authentication for that account for the window's remainder — separately from, and designed to
act before, the AD account lockout threshold, so that internet guessing does not become a denial of
service against the directory itself. AD FS also supports an extranet smart lockout mode that
distinguishes familiar from unfamiliar locations.

Test posture, within the spray limits in the scope note and against tester accounts for lockout
measurement:

- Whether extranet lockout is enabled at all, its bad password threshold, and its observation window,
  read from the farm configuration:

```powershell
Get-AdfsProperties | Select-Object `
    ExtranetLockoutEnabled, ExtranetLockoutThreshold, `
    ExtranetObservationWindow, `
    ExtranetLockoutMode
```

- Whether WAP distinguishes extranet from intranet requests for the tested endpoint at all — lockout
  that only sees intranet traffic protects nothing.
- Whether failed attempts are audited at a verbosity the organisation's monitoring actually ingests;
  AD FS auditing must be enabled on the federation servers and in local security policy to produce the
  detailed authentication events detection depends on.
- Whether banned IP, conditional access by location, or MFA-before-password policies reduce the spray
  surface for published endpoints.

### Claim rule manipulation by a compromised admin

A compromised AD FS administrator does not need the signing key to forge identity outcomes. Claim
issuance transform rules on a relying party trust decide which claims leave AD FS and with what values;
access control policies decide who may obtain a token at all; claims provider trust rules decide what an
inbound assertion contributes. Editing any of these is a quieter forgery:

- Add a rule that issues a group or role claim for a chosen account on one high-value relying party
  trust.
- Weaken an access control policy so MFA is no longer required for a population or a network location.
- Modify an attribute store query so a claim is sourced from a value the attacker controls in the
  directory.

The test is administrative, not cryptographic: with a tester admin, make one such change in the agreed
test scope, complete a tester sign-in, and record (a) the token that resulted, (b) the AD FS admin
auditing event for the configuration change, and (c) whether change monitoring on the farm noticed. Then
revert the rule and verify the reversion in a second sign-in. Claim rules are code that runs on every
sign-in; they deserve the change control of code, and the finding is usually that they do not receive it.

## Deep dive: pass-the-PRT

The Primary Refresh Token is Microsoft Entra ID's device-bound refresh token, described in Microsoft
Learn's Primary Refresh Token concepts article. A PRT is issued to a user on a device that is Microsoft
Entra joined, hybrid joined, or registered, after the user signs in on that device. It enables single
sign-on to applications on the device: applications obtain access and ID tokens by redeeming the PRT
rather than asking the user to authenticate again. Microsoft documents a PRT validity of 14 days,
continuously renewed while the device is in use, and its contents include the user, the device ID, and
claims such as the authentication methods used, which later token issuance can carry forward.

### Mechanics: device binding and protection

Per Microsoft's documentation, the PRT's protection is the point of the design:

- A PRT is issued only in the context of a registered device, and is bound to that device. Copying a
  PRT value to a different device is not, by itself, the attack — using it requires the device-bound
  material described next.
- During device registration a session key is created and stored by Entra ID; the PRT is encrypted to
  that session key. Requests that use the PRT must prove possession of the session key, so the PRT
  functions as a proof-of-possession token rather than a pure bearer token.
- On Windows, the session key is protected with DPAPI and, where a TPM is present, sealed to the TPM —
  Microsoft's token protection documentation describes this as the mechanism that ties token use to
  the device. Microsoft documents that a PRT is not issued in a browser session or an incognito
  context in the same way as on a device sign-in, and that browser SSO uses a PRT cookie set by the
  Entra sign-in endpoint when the device state allows it.
- When a token is requested with the PRT, Entra ID evaluates the device and session state and can
  require re-authentication or additional factors; the PRT does not silently override Conditional
  Access.

> [!WARNING]
> Claims about PRT internals beyond this documented level — undocumented key derivations, broker internals, or platform behaviours Microsoft does not publish — are not stated in this skill and must not be stated in a report either. Test what can be observed.

### PRT cookies, minting, and replay in public research

Dirk-jan Mollema's research at Outsider Security is the public reference for offensive PRT use, and his
tooling defines what is described here: ROADtools, the framework for exploring Entra ID, and within it
ROADtoken, which obtains a PRT cookie — the cookie a browser presents to the Entra sign-in endpoint
(`login.microsoftonline.com`) to obtain SSO — from material the operator supplies, such as a PRT and
session key recovered from a device, or a refresh token obtained through device code or other flows the
tool documents.

The documented research workflow, at the level the tools' own documentation supports, in a lab tenant
with a tester device and tester identity:

1. On the tester device, establish the ground truth: a normal device sign-in, and the device's
   registration state as Windows reports it:

```cmd
:: Device registration and SSO state on Windows.
dsregcmd /status
```

The output's `AzureAdJoined` or `WorkplaceJoined` state, device ID, and SSO state fields (including
whether a PRT is present) are the baseline record.
2. Using ROADtools in the lab, authenticate as the tester identity and inspect the tenant objects the
   tool exposes, to confirm the device and user records match the baseline:

```bash
# ROADtools: authenticate and load tenant data into the
# local roadrecon database for offline inspection.
roadrecon auth -u tester@lab.example
roadrecon gather
roadrecon gui
```

3. Using ROADtoken as its documentation describes, mint a PRT cookie from tester-controlled material,
   and present that cookie to the sign-in endpoint in a clean browser profile:

```bash
# ROADtoken usage follows the tool's own README for the
# operator's input type (PRT + session key, refresh
# token, or username/password in a lab tenant). The
# output is a cookie for login.microsoftonline.com.
roadtx --help
roadtoken --help
```

Treat the exact flags as the installed version's documented interface; do not copy flags from blog posts
written against older versions.
4. The proof is the browser session that results: which applications the cookie reaches without a
   password, and — critically — which claims the resulting tokens carry, especially the MFA claim
   discussed next.
5. Record the Entra ID sign-in log entry for the cookie sign-in: its device, authentication
   requirement, and Conditional Access outcome fields are the detection and defence record for the
   whole exercise.

The realistic compromise preconditions must be stated without inflation: obtaining usable PRT material
from a real device generally presupposes code execution or administrative control on that device
sufficient to operate in the context where the session key is usable, which is why pass-the-PRT is a
post-compromise lateral and persistence technique, not an initial-access one. TPM sealing raises that bar
further on protected devices, and Microsoft's token protection work exists precisely to keep raising it.

### The MFA-claim update flow abuse

A PRT records how the user originally authenticated. When the PRT was obtained with a password only,
tokens derived from it should not claim MFA — but the device SSO design includes a legitimate flow in
which the user completes MFA on the device and the PRT is updated so subsequent tokens can carry the MFA
claim. Mollema's published research examines this update flow: whether the step-up that refreshes the
PRT's claims can be triggered or satisfied in ways that let material obtained without real MFA produce
tokens that assert it. The engagement-level test is observational and strictly tester-scoped:

- Record the claims in a token obtained from the tester PRT before any step-up, decoding the ID
  token's `amr` and related claims as the baseline.
- Perform the documented step-up on the tester device and record the claims afterwards.
- Compare both against what the target application's Conditional Access policy required, and report
  any path where the claim and the reality diverge, with the research citation attached rather than a
  theory.

### Conditional Access evaluation of PRT sessions

A replayed PRT cookie does not bypass Conditional Access; it enters it. Entra ID evaluates the sign-in
the cookie produces against the policies that apply: device state (compliant or hybrid joined), MFA
requirements satisfied by claims the PRT carries, sign-in risk, and location. The practical consequences
to test and report:

- A PRT cookie replayed from an unmanaged context may still sign the user in, but tokens for
  applications gated on device compliance should fail or step up — test per application, not once for
  the tenant.
- Policies that require MFA are only as strong as the MFA claim's integrity, which is why the update
  flow above matters.
- Token protection policies in Conditional Access, which Microsoft documents for supported Windows
  clients and applications, bind sign-in tokens to the device cryptographic key and are the direct
  defence against replay of stolen token material off-device.
- Sign-in logs expose the evaluation: report the policy outcomes recorded for the replayed session,
  not an assumption about what the policies should have done.

## Tooling

> [!TIP]
> Capability first, tools second. The tool is never the finding; the IdP state it demonstrates is.

| Capability needed | Representative tooling |
| --- | --- |
| Okta administration and log query | Okta Admin Console; Okta API via `curl` or the Okta PowerShell / Python SDKs |
| Okta role, token, and trust inventory | Admin Console reports; `/api/v1` endpoints for users, roles, api-tokens, apps, idps, logs |
| AD FS farm inventory and claim rules | AD FS management console; `Get-Adfs*` PowerShell cmdlets on a federation server |
| Token-signing key custody proof (lab) | AADInternals AD FS functions, used only under the sealed handling rule in the scope note |
| SAML assertion construction for a forgery proof | A SAML library in Python (`lxml` + a signing library) or the relying party's own test tooling; one assertion, tester identity |
| Entra ID tenant and device inspection | Microsoft Graph PowerShell; `dsregcmd /status` on Windows; Entra admin centre sign-in and audit logs |
| PRT research and PRT cookie minting (lab) | ROADtools / ROADtoken (Dirk-jan Mollema, Outsider Security), used per their current documentation |
| Token claim inspection | `jq` on API responses; a JWT decoder for tester tokens only |
| Log correlation | Okta System Log API; AD FS auditing via Event Viewer / `Get-WinEvent`; Entra ID sign-in logs via the admin centre or Graph |

Working notes:

- Pin tool versions in the engagement record. ROADtools and AADInternals evolve with the platforms; a
  command that worked last quarter is a claim to re-verify, and both projects' own documentation
  outranks any blog summary, including this skill, on current flags.
- Vendor consoles are evidence sources, not just control surfaces: photograph or export the role,
  scope, trust, and policy state as found, before any test changes it.
- AADInternals and ROADtools also cover ground owned by other skills; use only their IdP and
  device-trust functions here, and route the rest accordingly.
- Never run key-export or cookie-minting tooling against a production identity or device outside the
  scope note's sealed, tester-only conditions. The tools do not know the scope; the operator does.

## Evidence & reporting

Report in the form: Evidence → Finding → Path.

Evidence:

- The IdP inventory as found: org, tenant, or farm; relying parties; inbound trusts; admin assignment
  graph; token and service app inventory with scopes.
- The log baseline: the benign tester events located in the System Log, AD FS auditing, or Entra
  sign-in logs before testing began, with observed latency.
- For each finding, the smallest demonstrating artefact: the role assignment event, the token metadata
  and one scoped call, the forged assertion's resulting session, the PRT cookie sign-in's log entry —
  with all token, cookie, and key values redacted to short prefixes.
- The paired log record for every offensive step, quoted by event type and timestamp, including steps
  that produced no event. Absence of an event is evidence.
- Before-and-after exports for any configuration change tested: claim rules, policies, trusts,
  mappings.

Finding:

- One sentence naming the failed control: the role boundary, the scope, the trust filter, the lockout,
  the claim integrity, or the revocation that did not hold.
- The exact preconditions, stated without inflation: the role, device control, or key access the path
  required before it could begin.
- Demonstrated impact only: the tester session, role, or assertion actually obtained, and the relying
  parties it was actually shown to reach.
- Severity that reflects federation breadth: how many relying parties trust the affected IdP, key, or
  trust.

Path:

- Numbered steps from the starting privilege to the demonstrated outcome, each tied to its evidence
  item.
- The controls that did work, named explicitly — a number-matching prompt that held, a policy that
  stepped the replayed session up — so partial strength is not reported as total failure.
- A retest recipe: the same tester action, and the rejection, claim, or log event that should result
  after remediation.

Handling rules:

- Signing keys, PRT material, session cookies, and API tokens are live credentials. They are sealed
  during the engagement, never pasted into tickets or chats, and destroyed at close with the
  destruction recorded.
- If the IdP and a relying party belong to different organisations, agree in advance which evidence
  each receives, and honour that split.

## Defence notes

For the remediation conversation, the durable fixes are:

- Tier the IdP admin plane like tier zero in AD: separate admin identities, no daily-use accounts with
  standing IdP privilege, and phishing-resistant MFA — FIDO2 or certificate-based — for every admin
  role.
- Shrink standing privilege: just-in-time role elevation where the platform supports it, expiry on
  admin group membership, and alerts on every role assignment, trust change, and token creation event.
- Govern programmatic credentials as identities: an owner, a purpose, least-privilege scopes,
  rotation, and automatic review when the owner changes role or leaves. A token with no owner is
  removed, not debated.
- Filter inbound federation: map and allow-list the attributes and group values an external IdP may
  assert, disable JIT linking on unverified identifiers, and review routing rules as security policy.
- Break MFA fatigue structurally: number matching or equivalent context on push, prompt throttling,
  and no weak fallback factor enabled for privileged accounts. Protect enrollment and recovery to the
  same standard as authentication itself.
- Treat SCIM mappings as authorization code: review attribute-to-role mappings and group push targets,
  and test deprovisioning end to end on a schedule.
- Protect AD FS signing keys as the crown jewels they are: dedicated, patched, tightly administered
  farm servers; HSM or the strongest available key storage where the deployment supports it; monitored
  DKM and configuration access; and a rehearsed token-signing certificate rollover plan for suspected
  compromise — rotating the signing certificate is the Golden SAML remediation, and it must be
  executable under pressure.
- Correlate the logs Golden SAML cannot forge: cloud sign-ins with no matching AD FS authentication
  event, Okta admin and token events without a change record, Entra sign-ins whose device and claim
  state changed unexpectedly. Ship IdP logs off the IdP, retain them beyond token and certificate
  lifetimes, and alert on the IdP's own administrative event types by name.
- Enable AD FS extranet lockout and auditing, publish only the endpoints in use through WAP, and place
  claim rules and access control policies under change control with diff review.
- Prefer token protection where the platform offers it: Conditional Access token protection policies,
  device compliance requirements for sensitive applications, and short IdP session lifetimes for admin
  planes, so stolen session and refresh material expires before it can be replayed at leisure.

## Common mistakes

- Treating the IdP as just another web application and scoping the test in application language, so
  tier-zero actions are taken on tier-two authorisation.
- Claiming Golden SAML from certificate presence alone, without the sealed forgery proof — or, worse,
  running the proof against a real identity or an unnamed party.
- Reporting an over-scoped token as critical without showing the inherited role and one in-scope call
  that together define its actual reach.
- Testing MFA fatigue against real users, or past the agreed prompt ceiling against anyone.
- Forgetting the indirect admin paths: reporting direct role assignment as controlled while
  group-derived and provisioning-derived assignment go untested.
- Confusing a relying party's acceptance of an assertion (an SP-side flaw, owned by
  identity-federation) with compromise of the IdP that signed it — and the reverse.
- Describing pass-the-PRT as if a copied token value alone suffices, ignoring the device-bound session
  key and proof-of-possession design documented by Microsoft.
- Inventing IdP internals — undocumented endpoints, key derivations, or "hidden" admin APIs — instead
  of staying at the level public documentation supports.
- Omitting the log correlation, so the report shows an attack the organisation cannot tell whether it
  saw.
- Leaving tester trusts, tokens, admin assignments, or claim rule changes in place after the
  engagement.
- Putting a full token, cookie, assertion, or any part of a signing key into the report or the ticket
  queue.

## Worked walkthrough

End-to-end audit of a tester-owned lab identity provider's SAML
metadata and a sample assertion: extract the trust anchors,
check certificate lifetime and signing posture, and validate the
assertion conditions a service provider must enforce. All
artifacts are generated locally; no tenant is touched.

> [!CAUTION]
> **Authorization gate.** Metadata and assertions from a real
> tenant are engagement evidence. Fetch them only under the
> recorded scope, and never replay an assertion against a
> production service provider to "see if it works".

### Step 1 — Generate lab metadata and an assertion

```bash
mkdir -p idp-lab && cd idp-lab
cat > metadata.xml <<'EOF'
<?xml version="1.0"?>
<EntityDescriptor xmlns="urn:oasis:names:tc:SAML:2.0:metadata"
                  entityID="https://idp.lab.example/metadata">
  <IDPSSODescriptor protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol"
                    WantAuthnRequestsSigned="false">
    <KeyDescriptor use="signing">
      <KeyInfo xmlns="http://www.w3.org/2000/09/xmldsig#">
        <X509Data><X509Certificate>LAB-CERT-PLACEHOLDER</X509Certificate></X509Data>
      </KeyInfo>
    </KeyDescriptor>
    <SingleSignOnService
        Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect"
        Location="https://idp.lab.example/sso"/>
  </IDPSSODescriptor>
</EntityDescriptor>
EOF
cat > assertion.xml <<'EOF'
<?xml version="1.0"?>
<Assertion xmlns="urn:oasis:names:tc:SAML:2.0:assertion" ID="_lab1">
  <Issuer>https://idp.lab.example/metadata</Issuer>
  <Subject><NameID>lab-user@lab.example</NameID></Subject>
  <Conditions NotBefore="2026-01-01T00:00:00Z"
              NotOnOrAfter="2026-01-01T01:00:00Z">
    <AudienceRestriction>
      <Audience>https://sp.lab.example</Audience>
    </AudienceRestriction>
  </Conditions>
  <AuthnStatement AuthnInstant="2026-01-01T00:00:00Z">
    <AuthnContext>
      <AuthnContextClassRef>
        urn:oasis:names:tc:SAML:2.0:ac:classes:Password
      </AuthnContextClassRef>
    </AuthnContext>
  </AuthnStatement>
</Assertion>
EOF
ls -l
```

Two planted observations: `WantAuthnRequestsSigned="false"`, and
an assertion whose authentication context claims password only —
no MFA class — which matters if the SP believes MFA happened.

### Step 2 — Audit mechanically

Save as `audit_idp.py`. It parses both documents with a
hardened parser (no DTD, no network), extracts the trust facts,
and checks the conditions an SP must enforce.

```python
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

MD = "{urn:oasis:names:tc:SAML:2.0:metadata}"
SA = "{urn:oasis:names:tc:SAML:2.0:assertion}"

def audit_metadata(path):
    root = ET.parse(path).getroot()
    print(f"entityID: {root.get('entityID')}")
    idp = root.find(f"{MD}IDPSSODescriptor")
    signed = idp.get("WantAuthnRequestsSigned")
    print(f"WantAuthnRequestsSigned: {signed}")
    if signed != "true":
        print("[GAP] AuthnRequests need not be signed")
    certs = root.findall(f".//{MD}KeyDescriptor")
    print(f"signing key descriptors: {len(certs)}")
    for svc in idp.findall(f"{MD}SingleSignOnService"):
        print(f"SSO endpoint: {svc.get('Location')} "
              f"({svc.get('Binding').rsplit(':', 1)[-1]})")

def audit_assertion(path, expected_audience):
    root = ET.parse(path).getroot()
    issuer = root.findtext(f"{SA}Issuer")
    print(f"issuer: {issuer}")
    cond = root.find(f"{SA}Conditions")
    not_before = cond.get("NotBefore")
    not_after = cond.get("NotOnOrAfter")
    print(f"validity: {not_before} .. {not_after}")
    audience = root.findtext(
        f"{SA}Conditions/{SA}AudienceRestriction/{SA}Audience")
    print(f"audience: {audience}")
    if audience != expected_audience:
        print("[GAP] audience does not match this SP")
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    window = (datetime.strptime(not_after, fmt)
              - datetime.strptime(not_before, fmt))
    print(f"assertion window: {window}")
    if window.total_seconds() > 3600:
        print("[GAP] assertion window longer than one hour")
    acr = root.findtext(
        f"{SA}AuthnStatement/{SA}AuthnContext/"
        f"{SA}AuthnContextClassRef").strip()
    print(f"authn context: {acr}")
    if acr.endswith(":Password"):
        print("[INFO] password-only context; no MFA claimed")

if __name__ == "__main__":
    audit_metadata(sys.argv[1])
    audit_assertion(sys.argv[2], "https://sp.lab.example")
```

```bash
python3 audit_idp.py metadata.xml assertion.xml
```

Expected: entity and endpoint inventory, the unsigned-request
gap, a one-hour window, matching audience, and the password-only
context flagged. Each line maps to a report statement with the
XML excerpt as evidence.

### Step 3 — What this does and does not prove

| Check | Proven by | Not proven |
|---|---|---|
| Trust anchor identity | Metadata entityID + cert | That the SP pinned this cert |
| Request signing posture | Metadata attribute | That the IdP enforces it live |
| Assertion conditions | Parsed Conditions | Signature validity (needs the real cert) |
| MFA claim | AuthnContextClassRef | That MFA actually occurred |

Signature verification is the step that needs the real
certificate and a proper XML-signature library; in the lab the
placeholder cert makes that explicit instead of faking a pass.
In an engagement, verify with the SP's own validation path or a
maintained SAML library, and record the library and version.

### Step 4 — Finding and retest

| Stage | Content |
|---|---|
| Evidence | Metadata + assertion excerpts, audit output |
| Finding | Unsigned AuthnRequests accepted; password-only context |
| Path | Forged request → IdP session misuse; SP over-trusts MFA claim |

Retest criterion: metadata declares signed requests, the IdP
rejects an unsigned lab request, and assertions for MFA-protected
apps carry an MFA authentication context the SP actually checks.

## Self-check

Before closing any IdP engagement, confirm each item:

- [ ] Target, scope, and tier-zero permission were recorded, with the authoriser's authority over the
      IdP itself confirmed, before any active step.
- [ ] The IdP inventory — relying parties, inbound trusts, admin graph, tokens, service apps, signing
      certificates — was built from the live console and APIs, not from documentation alone.
- [ ] A log baseline was established and every offensive step was correlated against the IdP's own
      record.
- [ ] Admin takeover paths were tested through indirect assignment — groups, provisioning, helpdesk
      scope — not only through direct role assignment.
- [ ] Every API token and service app was assessed for scope against observed use and for owner state.
- [ ] Inbound and outbound federation trusts were tested for attribute filtering, JIT behaviour, and
      the lowest role that can change them.
- [ ] MFA fatigue, enrollment, and recovery were tested on tester accounts within the agreed ceilings,
      and number matching or its absence was recorded.
- [ ] SCIM mappings and deprovisioning were tested end to end, timed, and rolled back with
      verification.
- [ ] AD FS signing-key custody, farm and WAP exposure, extranet lockout, auditing, and claim rule
      change control were each addressed where AD FS was in scope.
- [ ] PRT work stayed on tester devices and identities, stated its post-compromise preconditions
      plainly, and recorded Conditional Access outcomes per app.
- [ ] IdP session and refresh token revocation were tested by observation, not assumed from the
      console.
- [ ] Every finding follows Evidence → Finding → Path, names its preconditions, and shows only impact
      actually demonstrated with tester identities.
- [ ] No real person's assertion, session, token, or factor was used, reset, or prompted at any point.
- [ ] All tokens, keys, cookies, tester trusts, and tester identities were destroyed or removed as the
      scope note required, and destruction recorded.

## Sources & references

Primary vendor documentation, published research, and framework references behind the techniques in this
skill. Consult the source, not a summary, before relying on any product behaviour in a report.

- Microsoft Learn, Primary Refresh Token concepts (PRT issuance, device binding, session key,
  validity, browser SSO behaviour, and MFA claim handling).
  https://learn.microsoft.com/en-us/entra/identity/devices/concept-primary-refresh-token
- Microsoft Learn, Token protection in Microsoft Entra ID (device-bound token design and Conditional
  Access token protection policies).
  https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-token-protection
- Microsoft Learn, AD FS documentation hub (farm architecture, relying party and claims provider
  trusts, claim rules, certificates, and WAP).
  https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/
- Microsoft Learn, AD FS extranet lockout and extranet smart lockout documentation, and AD FS auditing
  and troubleshooting guidance for federation servers.
  https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/configure-ad-fs-extranet-smart-lockout-protection
- Microsoft Learn, Distributed Key Manager and AD FS certificate documentation (token-signing
  certificate storage, rollover, and farm key protection).
  https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/ad-fs-certificates
- Okta developer documentation, API tokens (creation, user-inherited permissions, inactivity expiry)
  and the Okta API token and OAuth service app model.
  https://developer.okta.com/docs/guides/create-an-api-token/
- Okta documentation, administrator roles and custom admin roles (standard role definitions,
  permissions, resource sets, and group-based assignment).
  https://help.okta.com/en-us/content/topics/security/administrators.htm
- Okta developer documentation, System Log API (event model, `eventType` catalogue, filtering,
  pagination). https://developer.okta.com/docs/reference/api/system-log/
- Okta documentation, inbound federation and external identity providers; IdP discovery and routing
  rules; profile mapping and just-in-time provisioning.
  https://developer.okta.com/docs/concepts/identity-providers/
- Okta documentation, Okta Verify and number matching for push notifications; authenticator enrollment
  policies and global session policies. https://help.okta.com/en-us/content/topics/security/mfa.htm
- Okta documentation, SCIM provisioning (lifecycle actions, attribute mapping, group push,
  provisioning events). https://developer.okta.com/docs/concepts/scim/
- Mandiant, "Remediation and Hardening Strategies for Microsoft 365 to Defend Against UNC2452" (2021),
  and Microsoft's SolarWinds-era guidance on Golden SAML and federation abuse (on-premises federation
  trust compromise and token-signing key theft).
  https://cloud.google.com/blog/topics/threat-intelligence/remediation-and-hardening-strategies-for-microsoft-365-to-defend-against-unc2452
- CyberArk, Golden SAML research (the original public description of token-signing key theft and
  forged SAML assertions, and the IdP/SP log mismatch idea). https://cloud.google.com/blog/topics/threat-intelligence/abusing-replication-stealing-adfs-secrets-over-the-network
- Dirk-jan Mollema (Outsider Security), ROADtools and ROADtoken documentation and research articles on
  Primary Refresh Tokens, PRT cookies, and device compliance and MFA claim research.
  https://github.com/dirkjanm/ROADtools https://www.outsider-security.com/
- AADInternals documentation (AD FS configuration and token-signing certificate export functions for
  authorised lab and engagement use). https://aadinternals.com/aadinternals/
- MITRE ATT&CK: T1550.001 (Application Access Token: SAML Tokens), T1078 (Valid Accounts), T1556
  (Modify Authentication Process), T1528 (Steal Application Access Token), T1552.004 (Unsecured
  Credentials: Private Keys). https://attack.mitre.org/techniques/T1550/001/
- CWE-287 (Improper Authentication), CWE-294 (Authentication Bypass by Capture-replay), and CWE-798
  (Use of Hard-coded Credentials), as the weakness anchors for replay, capture, and embedded token
  findings respectively. https://cwe.mitre.org/data/definitions/287.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-idp-attacks - Entra ID / Okta style identity provider abuse.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_idp.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py idp --help
```

Sinopsis: `usage: offensive_idp [-h] [--device-code] [--consent] [--client CLIENT] [--redirect REDIRECT] [--prt] [--mfa] [--token TOKEN] [--count COUNT] [--interval INTERVAL] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE] domain`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py idp target.tld
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py idp --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--device-code` | — |
| `--consent` | — |
| `--client CLIENT` | — |
| `--redirect REDIRECT` | — |
| `--prt` | — |
| `--mfa` | — |
| `--token TOKEN` | — |
| `--count COUNT` | — |
| `--interval INTERVAL` | — |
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
