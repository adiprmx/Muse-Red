---
name: identity-federation
description: Authorized testing of SAML and OIDC single sign-on federation flows, covering assertion validation, signature handling, identity mapping, and federation misconfigurations.
---

# SAML / SSO Federation
Methodical, proof-of-concept level testing of SAML and OIDC federation, from metadata and trust setup through assertion validation and identity mapping.

## Overview
Level: Advanced
Federation lets one organisation trust another organisation's
authentication. A user signs in once at an identity provider
(IdP) and is accepted by many service providers (SPs) or relying
parties (RPs) without a second password.

Two protocol families dominate:
- SAML 2.0: XML assertions, XML signatures, and XML encryption,
  carried by browser redirects, POST bindings, or artefacts.
- OIDC federation patterns: JWT ID tokens, discovery documents,
  and dynamic or manual client registration across organisations.

The actors mirror each other across the families:
- Identity provider: authenticates the user and asserts identity.
- Service provider / relying party: consumes the assertion and
  creates a local session.
- User agent: the browser that carries redirects and posts.
- Directory: the account store the SP maps assertions into.

The trust artefacts decide everything:
- Metadata: endpoints, entity IDs, certificates, and bindings,
  exchanged manually, by URL, or through a federation operator.
- Signing certificate: the key the SP trusts for assertions.
- Assertion / ID token: the signed statement about the user.
- NameID / subject identifier: the value the SP maps to an account.
- Attributes / claims: group, role, email, and entitlement data
  that often drive authorization directly.

Federation failures concentrate in predictable places:
- A signature that is present but not actually validated.
- XML parsing that can be wrapped, duplicated, or confused.
- An assertion accepted outside its time or audience limits.
- A subject identifier mapped to the wrong local account.
- Metadata or certificates accepted from an unauthenticated source.
- A logout that ends one session and leaves the others alive.

The impact is unusually broad. One accepted forged or replayed
assertion can become any user, including administrators, at
every SP that trusts the same IdP. That breadth is exactly why
testing stays strictly at proof-of-concept level: assertions
are forged, replayed, or mutated only for tester-controlled
identities, and impact is shown by the session that results,
never by exercising another person's account.

This skill maps the trust first, then the message flow, then
validation. It never treats a visually plausible assertion as
evidence; the SP's resulting session is the evidence.

## When to use
Use this skill when any of the following are in scope:
- An enterprise SSO login for employees, partners, or customers.
- A SAML SP or IdP operated by the organisation under test.
- An OIDC tenant-to-tenant or social federation integration.
- A metadata import, certificate rollover, or IdP migration.
- A just-in-time provisioning flow that creates accounts from
  attributes on first login.
- A multi-tenant product where each customer brings an IdP.
- A step-up, MFA, or assurance claim carried in an assertion.
- A single logout implementation across several applications.
- A legacy federation that predates current parsing libraries.

Do not use this skill as the primary method when:
- The flow is a single-provider OAuth login with no federation
  of trust between organisations; that is OAuth testing proper.
- The target has no assertion consumption at all.
- The engagement forbids handling signing material of any kind,
  including expired or test certificates provided for the work.
- The issue is purely a local session flaw after login, with no
  assertion, mapping, or trust element involved.
Record the boundary plainly rather than stretching the method.

## Authorization & scope
Record the target, scope, and permission BEFORE any active step.
Authorized use only. Federation testing touches the keys to
many doors at once, so the written scope matters more, not less.

Before any mutated assertion is sent, write down:
- Every IdP and SP in scope, by entity ID and by hostname.
- Which side of the federation the tester may exercise: SP,
  IdP, or both, stated separately for each party.
- The federation operator, if any, and whether its metadata
  feed is in scope or only the local trust copy.
- The test identities at the IdP, their owners, and the local
  accounts they are expected to map to.
- Whether forging or mutating assertions is permitted, and for
  which tester identities only.
- Whether test signing material may be generated, and the rule
  for its custody and destruction after the engagement.
- The tenants in scope in a multi-tenant product, named one
  by one; an unlisted tenant is out of scope by default.
- The permitted window, the notification contact at each party,
  and the stop condition if a session is created unexpectedly.
- The handling rule for captured assertions: they are identity
  credentials, redacted in notes, never shared outside the
  engagement, and destroyed at close.
- The named authoriser and the engagement reference.

Hard boundaries that apply throughout:
- Never forge or replay an assertion for a real person.
- Never use a session created in testing to browse real data.
  Prove the session's identity and privileges, then stop.
- Never upload mutated metadata to a production federation feed.
- Never retain a private key, including a test key, beyond the
  engagement's agreed destruction step.
- Stop and escalate immediately if a test creates a session as
  an identity outside the agreed tester population.
- Where two organisations are parties, one party's written
  authorisation does not silently cover the other's systems.

## Workflow
Follow the phases in order. Trust mapping comes before messages.

### Phase 1 - Map the federation and its trust
1. List every IdP-SP pair and draw the trust direction for each.
2. Record entity IDs, endpoints, bindings, and name formats.
3. Obtain the metadata each side actually loads, not a brochure
   copy: file, URL, or federation feed, with its refresh rule.
4. Record signing and encryption certificates, their expiry,
   and how rollover is supposed to happen.
5. Note whether metadata is signed, how that signature is
   checked, and what happens when the fetch fails.

### Phase 2 - Capture legitimate flows
6. Complete SSO with a tester identity, start to finish.
7. Save the full SAML message or OIDC flow, decoded, as baseline.
8. Record the assertion's issuer, audience, recipient, validity
   window, NameID format, and attribute set.
9. Record the local session created and the account it maps to.
10. Repeat for IdP-initiated flow if it is enabled.
11. Repeat for a second tester identity with different attributes.

### Phase 3 - Establish validation baselines
12. Confirm a plain unsigned assertion is rejected.
13. Confirm an expired assertion is rejected.
14. Confirm an assertion for a different audience is rejected.
15. Confirm a second use of the same assertion is handled as
    the design intends, and record which behaviour occurs.
16. Record exact error behaviour: generic page, detailed message,
    or silent redirect. Error detail is evidence, not decoration.

### Phase 4 - Signature and parsing tests
17. Work through the signature and wrapping tables below,
    one mutation at a time, always against tester identities.
18. Test signature removal, relocation, and algorithm changes.
19. Test duplicate elements and wrapping structures.
20. Test parser-level inputs: comments, namespaces, external
    references, and encoding variations, at PoC level only.

### Phase 5 - Assertion condition tests
21. Test validity windows, audience, recipient, and destination.
22. Test assertion and response identifier replay.
23. Test InResponseTo handling in SP-initiated flows.
24. Test assertions minted for one SP presented to another SP
    that trusts the same IdP.

### Phase 6 - Identity mapping and provisioning tests
25. Vary one attribute at a time and observe the local mapping.
26. Test NameID format changes and transient versus persistent
    identifiers.
27. Test just-in-time provisioning with new, changed, and
    colliding attribute sets, using tester identities only.
28. Test group and role attributes that drive authorization.
29. Test account linking between federated and local identities.

### Phase 7 - OIDC federation tests
30. Apply the OIDC checks in the dedicated table below:
    discovery trust, issuer validation, registration, and claims.
31. Compare the OIDC tenant behaviour with the SAML behaviour
    where both exist for the same organisation.

### Phase 8 - Session, logout, and lifecycle tests
32. Test session creation, fixation, and lifetime after SSO.
33. Test single logout from both the SP side and the IdP side.
34. Test deprovisioning: a disabled IdP account, a removed
    attribute, and a deleted local account.
35. Test certificate expiry and rollover behaviour in a staging
    or agreed test configuration where available.

### Phase 9 - Confirm, minimise, and report
36. Re-run each candidate finding from a clean browser profile.
37. Reduce it to one baseline message and one mutated message.
38. Record the resulting session identity as the impact proof.
39. Write the finding in Evidence -> Finding -> Path form.
40. Destroy test keys and captured assertions per the scope note.

## Techniques
Techniques are grouped by family. Each table names the variant,
the condition that enables it, the signal that it worked, and
the edge cases that change the result or the severity.

### SAML signature validation failures
The signature is the federation. If the SP does not verify the
right signature over the right content, nothing else matters.

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Signature not verified | SP checks presence only, or nothing | An unsigned or self-signed tester assertion creates a session | Some stacks verify at response level only; test both levels |
| Response signed, assertion not | SP trusts the response signature and skips the assertion | A swapped assertion inside a signed response is accepted | Common where IdPs sign one level and the SP assumes both |
| Assertion signed, response not | Mirror configuration gap | A wrapped response around a valid assertion is accepted | Binding matters: redirect and POST behave differently |
| Wrong certificate trusted | SP accepts any cert in the message | Assertion signed with a tester-generated key is accepted | Embedded certificates must be compared to metadata, not trusted |
| Certificate from message | SP reads the signing cert from the assertion itself | Self-signed assertion validates against its own key | The single most decisive SAML validation flaw |
| Expired certificate accepted | SP ignores certificate validity dates | Assertion signed with an expired test cert is accepted | Distinguish IdP cert expiry from metadata staleness |
| Algorithm downgrade | Weak or null-style signature handling accepted | Assertion with a weakened algorithm validates | Library defaults decide this more than configuration |
| Signature stripping | Removing signature elements still succeeds | Unsigned assertion accepted after stripping | Test both response and assertion stripping separately |
| Key confusion | RSA and HMAC handling share a verification path | A token or assertion verifies with a public value as secret | Bridges into JWT testing when OIDC is also present |
| Metadata cert mismatch ignored | SP does not compare against loaded metadata | A cert absent from metadata still validates assertions | Rollover configurations sometimes intentionally trust two certs |

Testing notes for this family:
- Prove with a tester identity whose attributes are distinctive,
  so the resulting session is unambiguous evidence.
- Change exactly one property per test: signer, algorithm,
  placement, or presence. Never combine mutations in a proof.
- Record which level was signed in the baseline before claiming
  a level is unchecked in the mutated case.
- A library name and version, when observable, belongs in the
  evidence; parser and signature bugs are often version-bound.

### XML signature wrapping and parser attacks
Wrapping keeps a valid signature while moving the content the
application actually reads. It is a parser disagreement flaw:
the verifier and the business logic read different nodes.

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Classic wrapping | Verifier finds the signed node by reference, app reads by position | Session created from the moved, altered assertion copy | Node selection method decides which copy wins |
| Duplicate assertion | Two assertions present, different nodes consumed | Verifier checks one, session built from the other | Some SPs reject duplicates outright; record that control |
| Duplicate attribute | Repeated attribute with different values | Authorization uses the more privileged copy | Group and role attributes are the high-value targets |
| ID reference confusion | Duplicate or relocated element IDs | Signature resolves to the benign node | ID naming conventions vary by library |
| Namespace confusion | Same local name in different namespaces | Parser selects the attacker-favoured node | Strict schema validation blocks most forms |
| Comment and text tricks | Parser normalises content differently | Signed value and read value diverge | Canonicalisation differences are the root cause |
| External reference handling | Parser resolves external entities or references | Processing behaviour changes or errors reveal resolution | Keep strictly at PoC level; no destructive payloads |
| Encoding variation | Mixed encodings across declaration and content | One layer decodes differently from another | Rare with modern libraries; still worth one test |
| Oversized or deeply nested XML | Parser limits absent or generous | Slow processing or error paths that skip validation | Availability angle only; stop at the first clear signal |
| Schema validation absent | No structural validation before use | Malformed but signed-shaped messages reach business logic | Absence alone is a hardening note until a bypass is shown |

Testing notes for this family:
- Wrapping proofs require the baseline signed message from a
  tester login. Never wrap a message belonging to anyone else.
- The signal is always the session or attribute outcome, never
  merely that the message was accepted by an endpoint.
- If the SP rejects duplicates or enforces a schema, record
  that as a working control and move on; do not force the family.

### Assertion conditions and replay

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Expired assertion accepted | NotOnOrAfter ignored | An old tester assertion still creates a session | Clock skew allowance is minutes, not hours; measure it |
| Not-yet-valid accepted | NotBefore ignored | A future-dated assertion works immediately | Relevant when combined with stolen assertion scenarios |
| Audience not checked | Assertion for SP A accepted at SP B | Session created at the wrong service | Highest value where one IdP serves many SPs |
| Recipient not checked | Recipient URL ignored | Assertion posted to a different endpoint succeeds | Recipient and destination checks are distinct; test both |
| Destination mismatch | Destination attribute ignored | Message accepted at an unlisted endpoint | Often missed when several SP endpoints share code |
| Assertion replay | Same assertion accepted twice | Two sessions from one assertion | One-time use may be enforced by ID cache; test the window |
| Response replay | Whole response replayed later | Replay succeeds inside or outside the window | Record whether time or ID checks stop the second use |
| InResponseTo ignored | Unsolicited responses accepted in SP-initiated-only design | IdP-initiated style login succeeds unexpectedly | IdP-initiated may be intentional; confirm the design first |
| RelayState manipulation | RelayState trusted as a return address | Post-login redirect leaves the application | Chain value: session plus open redirect |
| Binding confusion | Assertion minted for one binding used on another | Artefact or POST assertion accepted cross-binding | Check redirect, POST, and artefact resolution separately |

### Identity mapping, attributes, and provisioning

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Email as NameID | Accounts mapped on an unverified email value | Tester assertion maps onto a matching local account | Prove only against a tester-owned local account |
| NameID format confusion | SP accepts a different format than configured | Mapping succeeds with an unexpected identifier type | Transient IDs should never map to persistent accounts |
| Attribute injection by case | Matching is case- or whitespace-sensitive in one layer only | A near-duplicate identity maps or provisions unexpectedly | Normalisation must match across IdP, SP, and directory |
| Group attribute escalation | Group or role attribute trusted directly | Adding a tester group value yields an elevated local role | The federation equivalent of scope escalation |
| Missing attribute handling | Absent attribute defaults to a privileged value | Login without the attribute gains more than login with it | Default and fallback logic is rarely reviewed |
| Attribute release excess | IdP releases more than the SP needs | Sensitive attributes present in the assertion | A privacy and attack-surface finding, rated on content |
| JIT provisioning collision | New assertion attributes collide with an existing account | Provisioning merges into or overwrites a tester account | Creation, merge, and rejection must each be tested |
| JIT privilege creation | Provisioning assigns roles from attributes | First login creates an elevated tester account | Pair with group escalation evidence where both exist |
| Deprovisioning gap | Removed IdP user or attribute still maps | Access continues after the IdP-side change | Measure the delay; some delay is design, persistence is not |
| Link to local account | Federated login links without fresh proof | A federated session attaches to a local tester account silently | Fresh-auth and user confirmation are the controls |
| Domain routing abuse | Home-realm discovery routes by email domain | A crafted domain value routes to the wrong tenant IdP | Discovery pages and identifier-first flows expose this |
| Tenant isolation failure | Assertion from tenant A maps in tenant B | Cross-tenant session with tester identities | Multi-tenant SPs carry the highest federation risk |

### Metadata and trust establishment

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Metadata fetched over plain HTTP | Trust material travels unauthenticated | The loaded metadata matches a tester-served variant in a test setup | Only test substitution in an agreed staging configuration |
| Metadata signature ignored | Signed feed accepted without verification | Unsigned or altered test metadata loads | Federation feeds and bilateral exchanges differ here |
| Metadata URL user-controlled | Tenant can supply an arbitrary metadata URL | SP fetches and trusts a tester-hosted IdP definition | Server-side fetch protections decide the blast radius |
| Certificate rollover window | Old and new certs both trusted indefinitely | Assertions signed with the retired cert still work | A grace window is normal; an endless window is not |
| Stale metadata tolerated | Expired metadata still used silently | Expired test configuration continues to authenticate | Failure mode on refresh error decides severity |
| Entity ID collision | Two parties share or spoof an entity ID | Assertions route or validate across parties | Operator-run federations police this centrally |
| Unauthenticated metadata upload | Admin function accepts metadata without checks | Tester metadata becomes trusted configuration | Treat as an admin-surface finding with federation impact |
| Encryption misconfiguration | Assertions expected encrypted arrive in plain form and are accepted | Plain assertion succeeds where policy demands encryption | Policy versus enforcement gap; quote the stated policy |

### OIDC federation patterns

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| Issuer discovery spoofing | Discovery fetched from a user-influenced issuer value | Client trusts a tester discovery document in a test tenant | Pinning and allow lists are the expected controls |
| Issuer mismatch accepted | ID token iss differs from the configured issuer | Token from a look-alike tenant validates | Multi-tenant issuers need per-tenant comparison |
| JWKS fetched without pinning | Keys roll or substitute silently | Token signed with a substituted test key validates in a test setup | Key caching behaviour changes the test timing |
| Dynamic registration abuse | Open client registration at a provider or RP | A tester client registers with privileged settings | Registration policy and software statements matter |
| Subject identifier change | Sub value unstable or reassignable | Accounts remap when the provider changes identifiers | Pairwise subjects exist precisely to limit this |
| Claim-based role mapping | Roles assigned from a group claim | Claim change alone elevates the local session | Mirrors the SAML group attribute family |
| Email verified claim ignored | Email trusted without the verified flag | Unverified provider email maps to a local account | A recurring social-login federation failure |
| Cross-tenant token acceptance | One tenant's token accepted by another tenant's RP | Session created across tenants | Audience and tenant claims both need checking |
| Federation logout gap | RP sessions survive IdP logout | Local sessions remain after global sign-out | Front-channel, back-channel, and RP-initiated differ |
| Assurance claim over-trust | ACR values accepted without policy mapping | Weak authentication satisfies a strong requirement | Step-up and MFA claims must map to local policy |

### IdP-side and SP-initiated flow issues

| Variant | Condition | Signal | Edge cases |
|---|---|---|---|
| IdP-initiated flow unintended | Unsolicited login enabled without need | Login succeeds with no SP request context | Enables assertion injection style attacks by design surface |
| AuthnRequest not signed | SP requests accepted unsigned | A modified request changes the response behaviour | Request signing support varies; record the design choice |
| ACS URL manipulation | Assertion consumer endpoint influenced by request data | Assertions delivered to an alternate endpoint | Metadata-fixed ACS values are the control |
| ForceAuthn ignored | IdP reuses an old session despite a fresh-auth demand | Auth time in the assertion predates the request | Step-up flows depend on this being honoured |
| Passive mode leakage | IsPassive failure handling reveals state | Error behaviour differs by authentication state | Usually low severity; record as supporting evidence |
| Single logout incomplete | Logout reaches only some SPs | Sessions persist at named SPs after logout | Enumerate which SPs were and were not signed out |
| Session lifetime mismatch | SP session far outlives the assertion design | Local session valid long after IdP session ends | A policy finding unless paired with a bypass |
| Error page information leak | Federation errors echo assertion content | Identity data appears in shareable error output | Redact assertion content in the report itself |

## Tooling
Federation testing is mostly careful message handling.
Ordinary tools, used precisely, cover the whole skill.

### Terminal
- Base64 and URL decoding in the shell for SAML messages,
  which travel deflated, encoded, or both by binding.
- An XML formatter for reading assertions structurally; never
  assess wrapping from an unformatted wall of XML.
- openssl for inspecting certificates, fingerprints, expiry,
  and for generating clearly labelled test signing material
  where the scope note permits it.
- curl for metadata endpoints, discovery documents, JWKS
  endpoints, and artefact resolution calls.
- A small script for replaying one saved message with exactly
  one field changed, so mutations stay reproducible.
- Save decoded baselines and mutants side by side; a diff view
  is the fastest honest summary of any federation test.

### Browser
- A clean profile per tester identity and per tenant.
- Developer tools for following redirect and POST bindings,
  and for saving the exact messages the browser carried.
- A browser extension or proxy view that decodes SAML messages
  in transit can speed reading, but the raw capture remains
  the evidence of record.
- A second profile to prove that a created session belongs to
  the claimed identity and not to leftover cookies.
- Note browser, version, and profile state for every proof;
  SSO flows are unusually sensitive to cached sessions.

### Burp Suite via Burp MCP
- Use Burp Suite through Burp MCP to intercept the browser
  bindings between IdP and SP.
- Proxy history holds the authoritative message sequence:
  AuthnRequest out, response back, session created.
- Repeater is the mutation workbench: one change per send,
  with the baseline and mutant kept as separate tabs.
- Comparer highlights exactly what changed between a baseline
  assertion and a mutated one, and between their responses.
- Decoder handles the layered encodings SAML messages use:
  URL encoding, base64, and raw deflate on redirect binding.
- Intruder-style automation is inappropriate against a live
  IdP; federation mutations are manual and single-shot.
- Scope the target list to the named IdP and SP hosts so
  evidence never mixes tenants, parties, or environments.
- Where an out-of-band check is genuinely needed, a simple
  tester-controlled endpoint that logs arrivals is sufficient;
  most federation findings need no external interaction at all.

## Evidence & reporting
Report in the form: Evidence -> Finding -> Path.

Evidence:
- The trust map: parties, entity IDs, metadata source, and
  certificates, as loaded at test time.
- The decoded baseline message in full, with signatures and
  token values redacted beyond short identifying prefixes.
- The single mutated message, with the mutation highlighted
  by a diff against the baseline.
- The SP's response to each message.
- The resulting session: which local account, which roles,
  shown from the application's own account or profile view.
- Timestamps that let a reader judge validity-window claims.

Finding:
- One sentence naming the failed validation or mapping rule.
- The party responsible for the fix: SP, IdP, tenant admin,
  or federation operator. Misaddressed findings stall.
- The preconditions stated plainly: what must be possessed,
  intercepted, or configured for the flaw to be usable.
- Demonstrated impact only: the tester identity session that
  was actually created, and the privileges actually shown.
- Severity that reflects federation breadth: how many SPs or
  tenants trust the same flawed validation.

Path:
- Numbered steps from the legitimate baseline login through
  the single mutation to the resulting session.
- Each step tied to its evidence item.
- The controls that did work, named explicitly, so a partial
  fix is not mistaken for no fix.
- A retest recipe: the same message pair, and the rejection
  or correct mapping that should result after remediation.

Handling rules:
- Assertions are credentials. Redact them, store the sealed
  evidence copy under the engagement's data rule, and destroy
  captured material and test keys at close.
- Never paste a full assertion, private key, or session cookie
  into a ticket, chat, or external tool.
- If two organisations own the two sides, agree in advance
  which side receives which evidence, and honour that split.

## Defence notes
For the remediation conversation, the durable fixes are:
- Validate signatures with a maintained library, against the
  certificate in trusted metadata, never against a certificate
  carried inside the message itself.
- Verify the signed content the application will actually use:
  strict node selection, duplicate rejection, and schema
  validation before any business logic reads the assertion.
- Enforce every condition on every assertion: issuer, audience,
  recipient, destination, and validity window, with only a
  small, documented clock skew allowance.
- Enforce one-time use of assertions and responses within
  their validity window.
- Map identities on a stable, verified identifier; never merge
  or link accounts on an unverified email value alone.
- Treat group and role attributes as authorization input:
  allow-list the values that confer privilege, default to none.
- Make just-in-time provisioning create the least-privileged
  account possible, and require explicit elevation afterwards.
- Exchange metadata over authenticated channels, verify feed
  signatures, pin certificates where the model allows, and
  alert on unexpected trust changes.
- Keep certificate rollover windows short and monitored, and
  remove retired trust promptly.
- Require fresh authentication for linking, unlinking, and
  privilege changes on federated accounts.
- Implement single logout completely, and set SP session
  lifetimes from policy rather than from library defaults.
- Log federation decisions with assertion identifiers, never
  with full assertion content, and alert on validation failures.
- For OIDC: pin issuers per tenant, validate discovery and
  JWKS sources, require the verified flag before trusting an
  email claim, and map assurance claims to explicit policy.

## Common mistakes
- Testing with an administrator tester identity, so every
  success looks like privilege escalation when it is not.
- Mutating five things at once in an assertion, then being
  unable to attribute acceptance to any single failure.
- Claiming signature bypass because a message was accepted by
  an endpoint, without showing the session it created.
- Wrapping or replaying a message captured from a real user
  instead of a baseline minted for a tester identity.
- Confusing response-level and assertion-level signing, and
  reporting the wrong level as unchecked.
- Forgetting that IdP-initiated flow may be intentional, and
  reporting a design choice as a vulnerability without proof.
- Ignoring the mapping layer: a perfectly validated assertion
  can still take over accounts if the identifier mapping is weak.
- Rating every federation flaw as critical by default instead
  of from the demonstrated session and its actual privileges.
- Overlooking the second SP: testing one consumer and missing
  that the same IdP trust serves ten more.
- Leaving test signing material, tenant test IdPs, or mutated
  metadata in place after the engagement ends.
- Putting a full assertion or session cookie in the report.
- Assuming a big-name IdP means the SP integration is sound;
  nearly every flaw in this skill lives on the consuming side.

## Self-check
Before closing any federation engagement, confirm each item:
- [ ] Target, scope, permission, parties, and tenants were
      recorded before the first mutated message was sent.
- [ ] The trust map was built from metadata actually loaded,
      including certificates, expiry, and refresh behaviour.
- [ ] A decoded baseline flow was saved for each tester identity.
- [ ] Unsigned, expired, and wrong-audience baselines were
      confirmed rejected before advanced testing began.
- [ ] Signature tests changed one property at a time and each
      success is backed by the resulting session.
- [ ] Wrapping and duplicate tests were run, or the working
      controls that block them were recorded.
- [ ] Audience, recipient, destination, and time conditions
      were each tested individually.
- [ ] Replay was tested for assertions and for whole responses.
- [ ] Identity mapping, group attributes, and provisioning were
      tested with tester identities only.
- [ ] Metadata trust, rollover, and tenant-supplied metadata
      handling were reviewed against the scope note.
- [ ] OIDC issuer, discovery, JWKS, and claim checks were run
      wherever an OIDC federation exists.
- [ ] Logout, deprovisioning, and session lifetime were exercised.
- [ ] Every finding follows Evidence -> Finding -> Path, names
      the responsible party, and states its preconditions.
- [ ] No real person's assertion, session, or account was used.
- [ ] Test keys, captured assertions, and test tenants were
      destroyed or removed as the scope note required.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
