---
name: identity-federation
description: Authorized testing of SAML and OIDC single sign-on federation flows, covering assertion validation, signature handling, identity mapping, and federation misconfigurations.
---

# SAML / SSO Federation
Methodical, proof-of-concept level testing of SAML and OIDC federation, from metadata and trust setup through assertion validation and identity mapping.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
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

> **The principle:** It never treats a visually plausible assertion as evidence; the SP's resulting session is the evidence.

This skill maps the trust first, then the message flow, then validation.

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
> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission BEFORE any active step. Authorized use only. Federation testing touches the keys to many doors at once, so the written scope matters more, not less.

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

```mermaid
flowchart TD
    A["1 · Map the federation and its trust"] --> B["2 · Capture legitimate flows"] --> C["3 · Establish validation baselines"] --> D["4 · Signature and parsing tests"] --> E["5 · Assertion condition tests"] --> F["6 · Identity mapping and provisioning tests"] --> G["7 · OIDC federation tests"] --> H["8 · Session, logout, and lifecycle tests"] --> I["9 · Confirm, minimise, and report"]
```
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
> [!TIP]
> Federation testing is mostly careful message handling. Ordinary tools, used precisely, cover the whole skill.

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

## Deep dive: SAML assertion anatomy and bindings
Read every assertion as five separate trust decisions, not
one blob. A validator that gets four right and one wrong is
still a bypass, and the report must name which decision failed.

A SAML 2.0 Response normally carries:
- Response attributes: ID, IssueInstant, Destination, and
  InResponseTo linking it to the SP's AuthnRequest.
- Issuer: the IdP entity ID. It must match metadata exactly,
  including trailing slashes and scheme. Loose string matching
  here is issuer confusion in XML form.
- Status: Success is necessary but never sufficient. A
  response with a success status and a broken assertion must
  still be rejected.
- One or more Assertions, each with its own ID, IssueInstant,
  Issuer, Subject, Conditions, AuthnStatement, and
  AttributeStatement.

Inside the Assertion, test each element as its own check:
- Subject / NameID: the identifier the SP maps. Record its
  Format (persistent, transient, emailAddress, unspecified),
  its SPNameQualifier, and whether a SubjectConfirmation
  element constrains how it may be presented.
- SubjectConfirmation with Method bearer and a
  SubjectConfirmationData element carrying Recipient,
  NotOnOrAfter, and InResponseTo. Bearer means whoever
  presents it owns it, so Recipient and time checks are the
  only replay defences. Missing SubjectConfirmationData is a
  finding candidate, not a detail.
- Conditions: NotBefore, NotOnOrAfter, AudienceRestriction
  with one or more Audience values, and optionally
  OneTimeUse and ProxyRestriction. Each missing condition is
  a separate test, because libraries enforce them separately.
- AuthnStatement: AuthnInstant, SessionIndex, and
  AuthnContextClassRef (for example a password or MFA URN).
  SPs that promise step-up must compare the class ref against
  policy, not merely note that authentication happened.
- AttributeStatement: the attributes that drive mapping and
  authorization. Record Name, NameFormat, and every value;
  multi-valued attributes are where duplicate-value tricks
  and first-versus-last parser disagreements appear.

Bindings change what the attacker controls:
- HTTP-POST: the full Response travels in the browser form
  post. Easy to capture and mutate in a proxy; the baseline
  for almost all tests in this skill.
- HTTP-Redirect: only requests and logout messages normally
  travel here, deflated and signed by query parameter. The
  signature covers a constructed string, not the raw XML, so
  encoding handling differs from POST.
- HTTP-Artifact: the browser carries a short artefact and
  the SP resolves it back-channel. Mutation surface moves
  to the resolution call and the trust on that channel.
- PAOS and Enhanced Client or Proxy profiles appear in
  legacy and mobile estates. Treat them as in scope when
  present; do not assume POST-binding results transfer.

Baseline capture discipline: decode the message fully,
pretty-print it, and annotate which elements are signed,
which are encrypted, and which are neither, before any
mutation. Most wrapping and stripping findings are visible
in that annotation step alone.

## Deep dive: XML Signature, canonicalization, and wrapping
An XML Signature does not sign "the document". It signs the
canonicalized octets of the nodes selected by one or more
Reference URIs, then signs the SignedInfo that lists those
digests. Every wrapping attack exploits a gap between the
nodes the verifier digests and the nodes the application
reads. Name the gap precisely in the finding.

Canonicalization (C14N) pitfalls to test and report:
- Inclusive versus exclusive canonicalization handle unused
  namespaces differently. A node moved into a new parent
  can digest differently after the move, or, worse for the
  defender, digest identically while meaning something new.
- Comments are handled differently by canonicalization
  variants that include or strip them. A library that signs
  with comments stripped but reads text with comments kept
  creates the NameID comment split described below.
- Whitespace and attribute order are normalized by C14N,
  so visual diffs are meaningless. Always compare canonical
  digests and parsed values, never raw formatting.
- Transforms matter: an enveloped-signature transform and
  an XPath transform select different node sets. A Reference
  with a permissive or absent transform list deserves a
  dedicated test with a tester assertion.
- ID is just an attribute the parties agree to treat as an
  identifier. Duplicate IDs, ID on the wrong element type,
  and libraries that fall back to document-order search when
  an ID lookup fails are the classic verifier confusion.

XML Signature Wrapping (XSW) variants, as a test checklist.
Run each as a separate single-change mutation on a tester
baseline and record which node the SP session was built from:
- XSW1: the signed Assertion is moved and a forged Assertion
  with the same ID is placed where the application reads.
  Tests whether ID lookup or position wins.
- XSW2: the signed Assertion is nested inside the forged
  one, or the reverse. Tests recursive and descendant search.
- XSW3 and XSW4: the signed content is relocated into an
  Extensions, Advice, or wrapper element while a forged
  Assertion occupies the expected slot. Tests whether the
  verifier searches the whole document for its reference.
- XSW5 and XSW6: the Response signature and Assertion
  signature are separated, with one body carrying the valid
  signature and another carrying the consumed assertion.
  Tests response-versus-assertion level confusion.
- XSW7: an extra sibling element is added rather than a
  second Assertion, for example a second AttributeStatement
  or Subject. Tests element-level, not document-level, choice.
- XSW8: namespace or schema tricks make two elements share
  a local name while only one is in the SAML namespace.
  Tests whether selection is namespace-aware.

A robust SP defeats the whole family the same way: resolve
each Reference to exactly one node, require that node to be
the node the application consumes, reject duplicate IDs and
duplicate Assertions, and validate the structure against the
SAML schema before signature verification. Record which of
those four controls is present; partial controls explain
exactly which XSW variant remains open.

Signature placement rules for the baseline annotation:
- Enveloped signature inside the Assertion signs the
  Assertion. Enveloped signature inside the Response signs
  the Response. An enveloping signature wraps the content.
  Detached signatures are rare in SAML and always notable.
- If only the Response is signed, the Assertion inside it is
  protected only if the SP verifies that the consumed
  Assertion is the child covered by that signature. Swapping
  the inner Assertion while keeping the outer signature is
  the decisive test.
- If only the Assertion is signed, the Response-level fields
  (Destination, InResponseTo, Status) are unauthenticated
  unless the SP checks them independently. Test them.

## Deep dive: encryption, stripping, and NameID tricks
Encrypted assertions change the order of operations, and
order is where bugs live. The SP must decrypt with the
correct private key, then verify the signature inside or
outside the encryption according to the profile in use.

Assessment points for encrypted assertions:
- Note whether the signature is inside the EncryptedAssertion
  (sign-then-encrypt) or absent, with only transport trust.
  In the second case anyone who obtains a plaintext assertion
  shape and the SP's public encryption key can construct an
  encrypted blob; whether the SP then demands an inner
  signature is the whole question. Test it with a tester
  identity in the lab or staging trust only.
- Check the encryption algorithms in the EncryptedData and
  EncryptedKey elements. Legacy RSA PKCS#1 v1.5 key
  transport and CBC content encryption have known oracle
  history in XML Encryption. Report the algorithms observed;
  exploitation of padding oracles is out of scope for this
  skill and belongs to a dedicated cryptographic assessment.
- Test whether a plaintext Assertion is accepted where the
  metadata or policy says assertions are encrypted. Policy
  without enforcement is a reportable gap on its own.
- Confirm decryption failure produces the same generic error
  as signature failure. Divergent errors leak which stage
  rejected the message and guide further mutation.

Signature stripping, tested rigorously:
- Remove the Signature element from the Assertion only,
  from the Response only, and from both, as three separate
  tests. Libraries differ per level, and a pass at one level
  proves nothing about the others.
- Remove the signature but keep an empty or malformed
  Signature element. Some validators treat a present-but-
  broken signature differently from an absent one.
- Keep the signature but remove the KeyInfo, then keep
  KeyInfo but replace the embedded certificate with a
  tester-generated one. These separate "is it verified"
  from "against what is it verified".
- Acceptance of any stripped variant for a tester identity
  is a complete authentication bypass at that SP. Severity
  follows from the SP's privilege, not from the elegance
  of the mutation.

NameID and subject tricks:
- Comment injection: XML parsers differ on text content
  that contains comment nodes. A NameID whose text is split
  by a comment can be read one way by the signature layer,
  which canonicalizes comments away, and another way by
  the application, which concatenates or truncates at the
  comment. Construct the test value from two tester-owned
  identifiers only, for example a tester NameID with an
  injected comment followed by a second tester value, and
  record which full string the local session shows.
- Format confusion: send a persistent-format value in an
  emailAddress-format element and the reverse. Mapping code
  that branches on value shape rather than declared format
  will mis-map.
- Empty, whitespace-only, and case-varied NameIDs test the
  normalisation layer. The session's displayed account is
  the evidence for which normalisation, if any, happened.
- Recipient and Destination failures deserve separate
  proofs: post the same valid tester assertion to a second
  ACS path on the same SP, then to an ACS belonging to a
  different SP on the same host. Acceptance in either case
  shows the check is missing, not merely misconfigured.

## Deep dive: Golden SAML at technique level
Golden SAML is the post-compromise use of a stolen IdP
token-signing key to forge assertions for any user at any
SP trusting that IdP. It is assessed here at technique and
detection level so defenders and testers can reason about
prerequisites and evidence. Forging assertions for real
people is outside this skill's authorization boundaries;
lab demonstration uses a lab IdP and tester identities.

Prerequisites, each of which is its own control point:
- Read access to the token-signing private key. In AD FS
  that means the signing certificate's private key, which
  is protected by the Distributed Key Manager (DKM) keys
  stored in Active Directory, or an export from the AD FS
  configuration database. In a cloud or appliance IdP it
  means equivalent key export or key-use access.
- Knowledge of the target SP: its entity ID for the
  Audience value, its ACS URL for Recipient and
  Destination, and the NameID format and attributes it
  consumes. All of this is in federation metadata, which
  is usually not secret. Secrecy of metadata is not a
  control and must never be credited as one.
- A target identity expressed exactly as the SP maps it:
  the NameID value plus any group or role attributes the
  SP turns into privilege.

Forged assertion construction, conceptually: build an
Assertion with the real IdP as Issuer, the target SP as
Audience, a current validity window, the chosen NameID
and attributes, then sign it with the stolen signing key
so the digest and signature verify against the certificate
the SP already trusts. Because the signature is genuinely
valid, SP-side signature checks cannot distinguish it from
a real IdP assertion. That is the point of the technique
and the reason detection lives elsewhere.

Detection and hunting guidance:
- IdP and SP log mismatch is the primary signal. The SP
  records an assertion ID and authentication time for which
  the IdP has no corresponding authentication event. Any
  assessment that touches this technique must confirm both
  log sources exist and can be correlated by assertion ID.
- Assertions with AuthnInstant values that do not match
  any IdP session, SessionIndex values the IdP never
  issued, or attribute combinations the IdP never releases
  to that SP are corroborating signals.
- Key-use telemetry: signing operations outside the IdP
  service, exports of the token-signing certificate, and
  reads of DKM material are high-fidelity host and
  directory events. Record whether the environment logs
  them at all; absence of that logging is a finding.
- Defences that actually move the risk: hardware-backed
  or non-exportable signing keys, short assertion windows
  with enforced one-time use, SP-side anomaly checks on
  attributes, and rapid trust revocation by certificate
  rollover to a new key the attacker does not hold.

In a report, separate three claims that are often blurred:
the key could be exported (a configuration fact), a forged
tester assertion was accepted in the lab (a demonstrated
fact), and production detection would or would not fire
(a logging fact proven by the correlation exercise).

## Deep dive: AD FS assessment specifics
AD FS concentrates the federation risks above into one
Windows service, and adds its own configuration surface.

Trust and configuration checks:
- Enumerate relying party trusts and claims provider
  trusts. For each, record the identifiers (URLs), the
  signature verification setting, the encryption setting,
  and whether the trust was created from metadata, by
  URL, or by hand. Hand-built trusts drift furthest.
- Claims rules are authorization logic. Read the issuance
  transform rules for each relying party: which attributes
  pass through, which are transformed, and which are
  minted from group membership. A rule that issues a role
  or group claim from an unprivileged attribute is a
  federation privilege-escalation path.
- Token-signing and token-decryption certificates: record
  thumbprints, expiry, and whether automatic rollover is
  enabled. Expired signing certificates kept in the trust
  for compatibility extend the value of any old key leak.
- The Device Registration and workplace-join surface, the
  Web Application Proxy publishing rules, and any custom
  authentication providers each extend the trust boundary
  and belong on the trust map when enabled.

MFA and adapter weaknesses, at assessment depth:
- Record which MFA adapters are registered and which
  relying parties require MFA through access control
  policies. A strong adapter that no policy invokes is
  decoration; prove requirement by completing a tester
  login and reading the amr or AuthnContext values in the
  resulting assertion.
- Test whether a claims rule or policy exception lets a
  network location, device claim, or legacy protocol
  bypass the MFA requirement for a tester account.
- Legacy protocol endpoints (for example basic-auth
  capable services fronting the same directory) can mint
  the underlying credential session that federation then
  trusts. Note them as adjacent surface for the OAuth and
  credential-testing skills; do not conflate the findings.

AD FS logging that an assessment should verify exists:
the AD FS event log's authentication success and failure
events with correlation IDs, the security log's token
issuance events, and a path to join them to SP-side
assertion IDs. Golden SAML detection depends on this join.

## Deep dive: OIDC federation issues
OIDC replaces XML with JSON and signatures with JWTs, but
the federation questions are the same: who issued this,
for whom, and why does this party trust the key that
signed it. Apply each check per tenant, not per product.

Issuer confusion and discovery trust:
- The iss claim must equal the issuer obtained from the
  trusted configuration for that tenant, byte for byte.
  Trailing-slash and case variants, and issuers that embed
  a tenant segment, are where look-alike tenants slip in.
  Test with a token from a second tester tenant whose
  issuer differs only in the tenant segment.
- Discovery documents fetched from an issuer URL the user
  or tenant can influence are metadata poisoning in JSON
  form. Record whether the issuer list is an allow-list,
  whether discovery is fetched over verified TLS only,
  and whether the fetched document's issuer field is
  compared to the URL it came from.
- In multi-tenant providers one signing key set can serve
  many tenants. Tenant isolation then rests entirely on
  iss and audience validation. A token from tester tenant
  A presented to tenant B's RP is the decisive test.

JWKS handling:
- Record the jwks_uri source, the cache lifetime, and the
  behaviour on an unknown kid. A client that refetches
  keys on every unknown kid can be fed a tester key set in
  a test tenant; a client that never refetches fails
  rollover. Both behaviours are reportable in context.
- Test algorithm handling at the RP: none, symmetric
  algorithms with the provider's public key material, and
  algorithm values that differ from the discovery document.
  This overlaps JWT testing; run the deep token attacks
  under that skill and keep the federation-level result
  here: which keys and algorithms this trust accepts.
- Key rollover at the provider must not silently extend
  trust to retired keys at the RP. Compare the RP's
  accepted thumbprints before and after a test rollover.

Flow-specific leakage:
- Hybrid and implicit flows place ID tokens or codes in
  the front channel, where browser history, logs, and
  referrer leakage expose them. Record which response
  types the client requests and accepts; a client that
  accepts a response type it never requests has surplus
  attack surface.
- The nonce binds an ID token to the authentication
  request. A client that sends a nonce but does not verify
  it accepts replayed or injected tokens. Prove by
  replaying a tester token in a fresh flow.
- Front-channel logout and session management iframes
  leak or accept state across origins when misconfigured.
  Test logout from the provider and observe every RP.

Registration and claims:
- Dynamic client registration, where enabled, must require
  authorization and constrain redirect URIs, grant types,
  and requested claims. An anonymously registered tester
  client with a wildcard redirect is a standalone finding.
- Claims mapping mirrors SAML attribute mapping: groups,
  roles, and email claims drive local privilege. The
  email_verified rule is absolute: an email claim without
  a true verified flag must never link or provision an
  account. Test with a tester provider account whose
  email is deliberately unverified where the provider
  allows that state.

## Deep dive: WS-Federation and legacy protocols
WS-Federation still fronts older SharePoint, .NET, and
AD FS estates. It carries SAML 1.1 or 2.0 tokens inside
WS-Trust and WS-Federation passive-profile messages, so
both protocol layers need review.

Assessment notes:
- Identify the token type actually issued. SAML 1.1
  assertions lack the Conditions and SubjectConfirmation
  rigour of 2.0; an SP that accepts both must be tested
  with the weaker type, because the attacker chooses.
- The wsignin1.0 request carries wtrealm (the audience),
  wreply (where the token is posted), and wctx (state).
  A wreply accepted outside the realm's registered reply
  URLs is the WS-Federation form of ACS manipulation:
  tokens delivered to an attacker-chosen endpoint.
- WS-Trust active-profile endpoints that issue tokens
  from username or certificate credentials extend the
  surface beyond the browser. Record whether they are
  enabled, which credential types they accept, and whether
  their issuance is logged with the same fidelity as
  passive logins.
- Legacy estates often bridge WS-Federation to SAML or
  OIDC at a proxy. The bridge re-signs or re-issues, and
  the downstream party trusts the bridge. Test claim
  pass-through at the bridge: attributes the bridge adds,
  drops, or defaults decide the real authorization.

## Deep dive: cross-IdP attacks and account linking
The most damaging federation bugs are often not signature
bugs at all. They are identity-resolution bugs that appear
when a product accepts more than one IdP, or lets a
federated identity attach to an existing local account.

Account linking and pre-account takeover patterns:
- Silent linking on email match: a federated login whose
  email equals an existing local account is linked without
  fresh proof of control of that local account. An attacker
  who can obtain an IdP account carrying a victim's email
  at a loosely verified provider then inherits the local
  account on first login. Test only by linking two
  tester-owned accounts, then state the generalisation.
- Pre-account takeover: the attacker creates a local
  account, or a federated identity, for an email before
  the real owner arrives. When the owner later signs up
  or signs in, the flows merge into the attacker's
  prepared account, sometimes preserving the attacker's
  credentials or sessions. Test the full sequence with
  tester addresses in both orders: local-first and
  federated-first.
- Linking without re-authentication: a signed-in low-
  privilege session can attach a federated identity, or
  detach one, without fresh authentication. Session theft
  then becomes permanent account attachment. Require the
  fresh-auth check to be exercised, not assumed.
- Email-claim trust is the root cause in most cases. The
  fix pattern to recommend: link only on a stable subject
  identifier from a trusted IdP, or on an email that is
  verified by both sides plus an explicit user-confirmed
  linking step performed while freshly authenticated.

IdP-initiated SSO abuse:
- Unsolicited responses have no AuthnRequest context, so
  the SP cannot bind them with InResponseTo. That makes
  any stolen or minted assertion directly submittable,
  the federation form of login CSRF and token injection.
  Confirm whether IdP-initiated flow is a business need
  or an enabled-by-default leftover, with evidence.
- Where IdP-initiated flow is required, the compensating
  controls are short assertion windows, strict one-time
  use, and a landing page that never performs sensitive
  actions on arrival. Test each and report which exist.
- Home-realm discovery and identifier-first pages route
  by email domain. Test routing with tester domains that
  are subdomains, look-alikes, and mixed-case variants of
  a configured tenant domain; misrouting sends real users
  to the wrong IdP and can send assertions across tenants.

Cross-IdP attribute collisions:
- Two IdPs releasing the same attribute name with
  different semantics (one releases employee number, the
  other releases a free-text field) collide at an SP that
  maps by attribute name alone. Inventory attributes per
  IdP and test a tester value set at the weaker IdP.
- Group names are not namespaced by issuer in many SPs.
  A group value that means administrator at one IdP can
  be self-asserted at a second, weaker IdP. The test is
  a tester group value at the weak IdP; the session role
  at the SP is the evidence.

## Deep dive: IdP platform misconfigurations
IdP-side review assesses the configuration that SPs will
trust blindly. Cover the platform in scope; the patterns
below are the recurring high-value checks per platform.

Microsoft Entra ID (formerly Azure AD):
- Enterprise application and app registration settings:
  record assignment-required state, visible-to-users
  state, and the identifier URIs. An enterprise app that
  does not require assignment lets any tenant user obtain
  a token or assertion for it.
- SAML configuration on the enterprise app: the reply
  URLs, sign-on URL, logout URL, and whether the response
  and assertion are signed. Extra reply URLs are extra
  delivery addresses for assertions; each needs an owner.
- Claims configuration: user attributes and group claims,
  including whether group claims emit security group IDs,
  names, or role values, and whether the name claim can
  be influenced by the user's own profile fields.
- Tenant-wide switches: whether users can consent to
  applications, register applications, or add external
  IdPs. User consent plus a malicious application is a
  federation-adjacent takeover path and belongs in the
  trust map even when the SAML tests themselves pass.
- External identities settings: which external IdPs are
  trusted for guest access, and whether email one-time
  passcode or unverified domains can mint guest identities
  that SPs then accept.

Okta:
- Identity Providers configuration for inbound federation:
  the IdP's issuer, endpoints, and the subject mapping
  (match on Okta username, email, or a custom attribute).
  Match-on-email with unverified source email repeats the
  linking flaw inside the IdP itself.
- SAML applications: the audience URI, recipient and ACS
  URLs, NameID format, attribute statements, and group
  attribute statements with filters. A broad group filter
  that emits every group the user belongs to leaks and
  over-authorizes at SPs that trust group names.
- Authorization servers for OIDC: scopes, claims, access
  policies, and which clients each policy covers. A policy
  that allows any client to request privileged scopes is
  the OIDC form of the group-attribute problem.
- Event hooks, inline hooks, and token hooks execute
  during issuance. Record which external endpoints receive
  identity data during login; a hook endpoint is part of
  the trust boundary.

Keycloak:
- Realms are tenants. Record per-realm: identity provider
  definitions, the first-broker-login flow, and whether
  the broker flow auto-links by email or forces account
  review. The default first-broker behaviour is the
  setting that decides the linking risk.
- Client scopes and protocol mappers decide which claims
  and attributes leave the realm. A mapper that emits a
  privileged role from a user-editable profile attribute
  is self-service privilege escalation via federation.
- Identity provider mappers run on inbound assertions.
  A mapper that grants a realm role from an inbound
  attribute value must be tested with a tester value at
  the external IdP, exactly like an SP group test.
- Admin and account consoles exposed on the same realm
  as user federation widen the surface. Record their
  exposure and the authentication they require.

For every platform, export or screenshot the configuration
as evidence with secrets redacted, and test behaviour with
a tester login. Configuration claims without a behavioural
proof are review notes, not findings.

## Deep dive: SAML library CVE patterns
Library flaws repeat across products because products
embed the same parsers. Learn the mechanisms, not just
the identifiers, and always establish the library and
version in evidence before claiming a pattern applies.

- Signature verification bypass by parser differential,
  the ruby-saml CVE-2025-25291 class: the library verified
  a signature using one parsing path while the application
  consumed assertion content through another, so a crafted
  document could present verifiable signed content and
  different consumed content. The mechanism is the XSW
  family implemented by accident inside one library. The
  assessment response is not to cite the CVE at the target
  but to run the wrapping and duplicate-node tests above
  and record the library version from error pages,
  metadata, or the product's own disclosures. GitLab was
  among the products that shipped fixes for this class,
  which is why version evidence matters more than product
  reputation.
- Missing signature verification defaults: several
  frameworks historically treated signature checks as
  optional configuration. Products that enabled SSO by
  pasting metadata without enabling the check inherit a
  complete bypass. The stripped-signature tests detect
  this regardless of which library caused it.
- XML external entity and document type handling in older
  Java and .NET parsers: SAML endpoints were a recurring
  XXE vector because they accept attacker-influenced XML
  by design. Keep testing at the level of parser behaviour
  signals agreed in scope; the federation report needs the
  parser's resolution behaviour, not extracted files.
- Canonicalization and ID-handling bugs in single-
  implementation stacks (one library, one language) tend
  to affect every SP built on that stack at once. When a
  mechanism is proven at one tester SP, note the shared-
  stack blast radius explicitly; it is the federation
  breadth point from the Evidence section, with proof.

Reporting rule for this family: mechanism first, CVE
second, version evidence always. A finding that names a
CVE without demonstrating the mechanism at the target is
a scanner claim, not a federation finding.

## Deep dive: token exchange and on-behalf-of flows
Modern federation increasingly chains tokens instead of
presenting one assertion. OAuth 2.0 Token Exchange
(RFC 8693) and the on-behalf-of pattern let a middle tier
swap a user's token for a downstream token. Each swap is
a trust decision and a fresh place to lose the audience.

Assessment checks:
- Record every exchange: the subject token type, the
  requested token type, the actor (act) claim handling,
  and the audience of the issued token. An exchange that
  accepts any subject token type, including an ID token
  where an access token is expected, confuses identity
  proof with authorization proof.
- Audience widening is the core failure: a token minted
  for a low-value API exchanged for a token accepted by
  a high-value API, without additional policy. Test with
  tester tokens at both tiers and show both audiences.
- Delegation chain integrity: nested act claims record
  who acted for whom. A downstream API that authorizes
  on the original user's identity while ignoring the
  actor chain accepts a confused-deputy path. Record
  which claims the downstream service actually evaluates.
- Scope handling across the exchange: requested scopes
  must narrow or stay equal, never silently widen. Diff
  the scope sets before and after with tester clients.
- In SAML estates the equivalent is assertion forwarding
  and proxying (ProxyRestriction and proxy audiences).
  An SP that re-presents a received assertion downstream
  must be in the assertion's proxy audience list; test
  forwarding a tester assertion one hop beyond its list.

## Deep dive: metadata poisoning and rollover failures
Metadata is executable trust. Whoever controls the
metadata an SP loads controls the keys the SP believes.

Poisoning paths to review:
- Tenant-supplied metadata URL: the SP fetches whatever
  the tenant admin pastes. Review the fetch itself: scheme
  restrictions, private-address blocking, redirect
  handling, and size and content-type limits. A fetch that
  follows redirects into internal addresses is also a
  server-side request issue; report both dimensions.
- Unsigned metadata accepted from a feed that normally
  signs: test in staging by loading an altered copy with
  a tester IdP certificate and a tester entity ID. In
  production, review the verification code path and the
  failure logs instead of substituting live trust.
- Entity ID squatting in operator federations: a new
  member registering an entity ID close to an existing
  one. Review the operator's vetting evidence when the
  operator feed is in scope.
- Cache and failure behaviour: when a refresh fails, does
  the SP keep the last copy, fail closed, or fall back to
  an unsigned source? Keep-last-copy with alerting is the
  defensible pattern; silent fallback is a finding.

Rollover failure modes:
- Both-certs-forever: the old certificate is never removed
  after rollover, so a retired or leaked key stays valid.
  Evidence is the loaded metadata's certificate list with
  dates, compared against the IdP's current signing cert.
- Rollover breakage pressure: a rollover that breaks
  logins trains operators to disable verification or to
  accept any certificate. Ask for the last rollover's
  change record; the workaround chosen then is the
  configuration in force now.
- Clock and expiry coupling: metadata with a validUntil in
  the past that is still honoured shows expiry is not
  enforced anywhere in the chain. Test with an expired
  staging copy where available.

## Detection, logging, and replay windows
A federation assessment that only attacks is half done.
Verify the defender can see what the tests did, because
several findings (Golden SAML above all) are detectable
only in logs.

What each side's logs can prove:
- IdP logs prove authentication happened: user, time,
  method, MFA result, client, and the SP the assertion
  was issued for. They cannot prove the SP consumed it.
- SP logs prove consumption: assertion ID, issuer,
  NameID as mapped, local account and roles created, and
  the source address. They cannot prove the IdP issued
  it. Only the join of both proves a login end to end.
- Record for each test whether both sides logged it, with
  matching assertion IDs. A test invisible on either side
  is a detection finding alongside any bypass finding.

Minimum fields to recommend in the report:
assertion or response ID, issuer, subject in hashed or
pseudonymous form, audience, authentication instant,
validation outcome and failure reason, and a correlation
ID shared with the application session log. Full assertion
content must never be logged; it is a credential.

Replay windows, measured not assumed:
- The assertion validity window (NotOnOrAfter minus
  NotBefore) is the outer replay bound. Windows of hours
  where minutes suffice are a hardening finding.
- One-time-use enforcement needs an ID cache retained at
  least as long as the window plus allowed clock skew.
  Test replay at once, near window end, and, where the
  engagement window allows, after cache expiry.
- Clock skew allowance widens both ends. Measure the
  effective window by testing tester assertions dated
  minutes outside the nominal window in both directions
  and record the largest offset accepted.
- Session lifetime after login is a separate window.
  A five-minute assertion that mints a thirty-day session
  has moved the replay problem, not solved it.

## Lab tooling in depth: SAML Raider and Python
Tool fluency is what makes the mutations above repeatable.
The setups below use lab values throughout: a local SP at
https://sp.lab.local, a lab IdP entity ID of
https://idp.lab.local/saml, and tester accounts only.

Burp Suite SAML Raider, real workflow:
1. Install SAML Raider from the BApp Store (Extensions,
   BApp Store, SAML Raider, Install) and confirm the SAML
   Raider tab appears and SAML messages are highlighted
   in Proxy history.
2. Complete a legitimate tester login through Burp. In
   Proxy, HTTP history, right-click the POST carrying the
   SAMLResponse parameter and choose Send to SAML Raider.
3. In SAML Raider, use the decoded XML editor to apply
   exactly one mutation. The built-in XSW attack buttons
   (XSW1 through XSW8) restructure the document for the
   classic variants; the Sign with test certificate
   function re-signs with a certificate you generate in
   the extension's certificate manager, which is how the
   wrong-certificate and self-signed tests are run.
4. Send the mutated message from SAML Raider and record
   the SP response, then verify any session in a clean
   browser profile. SAML Raider acceptance alone is not
   the finding; the session is.
5. Keep one SAML Raider tab per mutation, named by the
   variant (for example xsw3-assertion-swap), so the
   baseline-versus-mutant diff stays auditable.
Related tooling in the same class: SAMLyze-style browser
extensions for decoding messages in place during manual
review, and EsPReSSO for message highlighting. Decoding
aids never replace the raw proxy capture as evidence.

Shell and OpenSSL commands used in every lab run:
```bash
# Decode a POST-binding SAMLResponse captured to a file
base64 -d saml_response.b64 | xmllint --format - > assertion.xml

# Decode a Redirect-binding message (base64 + raw deflate)
base64 -d saml_request.b64 | python3 -c \
  'import sys, zlib; sys.stdout.buffer.write(zlib.decompress(sys.stdin.buffer.read(), -zlib.MAX_WBITS))' \
  | xmllint --format -

# Inspect the IdP signing certificate from metadata
openssl x509 -in idp-signing.crt -noout -subject -issuer \
  -dates -fingerprint -sha256

# Generate a clearly labelled lab-only signing key pair
openssl req -x509 -newkey rsa:2048 -keyout lab-idp.key \
  -out lab-idp.crt -days 30 -nodes \
  -subj "/CN=lab-idp-tester/O=Muse-Red Lab"

# Fetch OIDC discovery and JWKS for a lab tenant
curl -s https://idp.lab.local/.well-known/openid-configuration \
  | python3 -m json.tool
curl -s https://idp.lab.local/oauth2/v1/keys | python3 -m json.tool

# Fetch SAML metadata the way the SP would, then verify
# its embedded XML signature against the federation cert
curl -s https://idp.lab.local/saml/metadata -o idp-metadata.xml
xmlsec1 --verify --pubkey-cert-pem federation-signing.crt \
  idp-metadata.xml
```

Python inspection script. Save as inspect_assertion.py.
It decodes a base64 SAMLResponse from a file, parses it
with lxml, and prints the fields the workflow requires.
It needs only lxml and the standard library, and it
refuses external entities by construction:
```python
#!/usr/bin/env python3
"""Inspect a base64-encoded SAMLResponse (lab use)."""
import base64
import sys
import zlib

from lxml import etree

NS = {
    "samlp": "urn:oasis:names:tc:SAML:2.0:protocol",
    "saml": "urn:oasis:names:tc:SAML:2.0:assertion",
    "ds": "http://www.w3.org/2000/09/xmldsig#",
}


def decode_message(path: str) -> bytes:
    raw = open(path, "rb").read().strip()
    data = base64.b64decode(raw)
    try:
        return zlib.decompress(data, -zlib.MAX_WBITS)
    except zlib.error:
        return data  # POST binding is not deflated


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: inspect_assertion.py <base64-file>")
        return 2
    xml_bytes = decode_message(sys.argv[1])
    parser = etree.XMLParser(resolve_entities=False,
                             no_network=True, dtd_validation=False)
    root = etree.fromstring(xml_bytes, parser=parser)
    print("Response ID:", root.get("ID"))
    print("Destination:", root.get("Destination"))
    print("InResponseTo:", root.get("InResponseTo"))
    for assertion in root.findall(".//saml:Assertion", NS):
        print("Assertion ID:", assertion.get("ID"))
        issuer = assertion.findtext("saml:Issuer", namespaces=NS)
        print("Issuer:", issuer)
        name_id = assertion.findtext(
            ".//saml:Subject/saml:NameID", namespaces=NS)
        print("NameID:", name_id)
        cond = assertion.find("saml:Conditions", NS)
        if cond is not None:
            print("NotBefore:", cond.get("NotBefore"))
            print("NotOnOrAfter:", cond.get("NotOnOrAfter"))
            for aud in cond.findall(
                    ".//saml:Audience", NS):
                print("Audience:", aud.text)
        sig = assertion.find("ds:Signature", NS)
        print("Assertion signature present:", sig is not None)
        for attr in assertion.findall(
                ".//saml:AttributeStatement/saml:Attribute", NS):
            values = [v.text for v in attr.findall(
                "saml:AttributeValue", NS)]
            print(f"Attribute {attr.get('Name')}: {values}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
Run it against the baseline capture and against every
mutant. The printed diff is the fastest check that a
mutation changed only the field the test intended.

Python mutation script. Save as strip_and_retarget.py.
It removes assertion signatures and rewrites the Audience
of a tester assertion, producing the two most common lab
mutants as new base64 files for Burp Repeater. It never
touches the input file:
```python
#!/usr/bin/env python3
"""Build stripped-signature and wrong-audience lab mutants."""
import base64
import copy
import sys

from lxml import etree

NS = {
    "saml": "urn:oasis:names:tc:SAML:2.0:assertion",
    "ds": "http://www.w3.org/2000/09/xmldsig#",
}


def load(path: str):
    data = base64.b64decode(open(path, "rb").read().strip())
    parser = etree.XMLParser(resolve_entities=False,
                             no_network=True)
    return etree.fromstring(data, parser=parser)


def save(root, path: str) -> None:
    encoded = base64.b64encode(etree.tostring(root))
    open(path, "wb").write(encoded)
    print("wrote", path)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: strip_and_retarget.py <base64-file>")
        return 2
    base = load(sys.argv[1])

    stripped = copy.deepcopy(base)
    for sig in stripped.findall(".//ds:Signature", NS):
        sig.getparent().remove(sig)
    save(stripped, "mutant-stripped.b64")

    retargeted = copy.deepcopy(base)
    for aud in retargeted.findall(".//saml:Audience", NS):
        aud.text = "https://other-sp.lab.local/saml"
    save(retargeted, "mutant-audience.b64")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
Send each mutant once, from Burp Repeater, against the
lab or in-scope SP, and record the session outcome next
to the script output. A mutant file without a recorded
outcome is unfinished work, not evidence.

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

## Worked walkthrough

Authorized lab example: a tester-owned IdP tenant and SP, test
accounts only. The walkthrough validates one good assertion, then
proves the SP rejects three tampered variants — the minimum negative
test set for any federation review.

1. **Capture a valid flow.** Sign in to the lab SP with a test
   account through the lab IdP; save the `SAMLResponse` (POST binding)
   from the browser or proxy. Decode it offline:

```bash
# POST binding: base64 only. Redirect binding adds raw DEFLATE.
python3 - <<'PY'
import base64, pathlib, sys
raw = pathlib.Path("samlresponse.b64").read_text().strip()
xml = base64.b64decode(raw).decode()
pathlib.Path("assertion.xml").write_text(xml)
for field in ("Issuer", "NameID", "Audience", "NotOnOrAfter",
              "Recipient", "InResponseTo"):
    print(field, "present:", field in xml)
print("Signature elements:", xml.count("Signature"))
PY
```

2. **Baseline acceptance.** Replay is expected to fail (replay
   protection); a fresh valid login succeeds. Record both: an SP
   that accepts the replay has a finding before tampering starts.
3. **Negative tests** (fresh login each time, one change per test):
   - Remove the `Signature` element: SP must reject.
   - Change `NameID` to another test account, signature untouched:
     SP must reject (digest mismatch).
   - Re-sign with a freshly generated lab key the IdP never issued:
     SP must reject (untrusted key; `KeyInfo` in the message must
     not become the trust anchor).

```bash
# Generate the clearly-labelled lab-only key for the re-sign test.
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout lab-untrusted.key -out lab-untrusted.crt \
  -days 1 -subj "/CN=lab-untrusted-signer"
```

4. **OIDC parallel checks** on the same tenant: fetch discovery and
   JWKS, confirm the ID token's `iss`, `aud`, `exp`, and `nonce`
   are validated by tampering one claim at a time in the lab client
   and observing rejection.

```bash
curl -s https://idp.lab.example/.well-known/openid-configuration \
  | python3 -m json.tool | grep -E 'issuer|jwks_uri|authorization_endpoint'
```

5. **Report.** One row per test: change made, SP response, expected
   response, verdict. Acceptance of any tampered variant is the
   finding; rejection of all three plus replay is the pass evidence.
   Delete captured assertions and lab keys after reporting.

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

## Sources & references
Primary specifications and vendor documentation behind
the techniques in this skill. Consult the source, not a
summary, before relying on any protocol detail in a report.

- IETF RFC 6749, The OAuth 2.0 Authorization Framework.
  https://www.rfc-editor.org/rfc/rfc6749
- IETF RFC 6750, The OAuth 2.0 Authorization Framework:
  Bearer Token Usage.
  https://www.rfc-editor.org/rfc/rfc6750
- IETF RFC 8693, OAuth 2.0 Token Exchange (basis for the
  token exchange and on-behalf-of checks).
  https://www.rfc-editor.org/rfc/rfc8693
- OpenID Connect Core 1.0, OpenID Foundation (discovery,
  ID token validation, hybrid flow, and claims rules).
  https://openid.net/specs/openid-connect-core-1_0.html
- OASIS, Assertions and Protocols for the OASIS Security
  Assertion Markup Language (SAML) V2.0, SAML core
  specification, including Conditions, SubjectConfirmation,
  and NameID definitions.
  https://docs.oasis-open.org/security/saml/v2.0/
- OASIS, SAML V2.0 Metadata specification and the SAML
  bindings and profiles specifications (metadata exchange,
  POST, Redirect, and Artifact bindings).
- W3C, XML Signature Syntax and Processing (Second
  Edition), and XML Canonicalization (C14N) specifications
  (Reference processing, transforms, and digest rules
  behind the wrapping analysis).
- Microsoft Learn, AD FS documentation: federation trusts,
  claims rules, token-signing certificates and Distributed
  Key Manager, MFA adapters, and AD FS event logging.
  https://learn.microsoft.com/en-us/windows-server/
  identity/ad-fs/
- Microsoft Learn, Microsoft Entra ID documentation:
  enterprise applications, SAML single sign-on
  configuration, claims mapping, and external identities.
  https://learn.microsoft.com/en-us/entra/identity/
- OWASP Cheat Sheet Series: SAML Security Cheat Sheet
  and the OAuth 2.0 and OpenID Connect cheat sheets
  (validation checklists and common failure modes).
  https://cheatsheetseries.owasp.org/
- CyberArk, Golden SAML research writeups (public
  research on token-signing key theft and forged SAML
  assertions, and the IdP and SP log mismatch detection
  pattern). https://www.cyberark.com/resources/blog
- GitHub Security Lab and the ruby-saml project advisories
  for CVE-2025-25291 (SAML signature verification bypass
  by parser differential) and related ruby-saml fixes.
  https://github.com/advisories
- Okta developer and product documentation: inbound
  federation, SAML applications, and authorization
  servers. https://developer.okta.com/docs/
- Keycloak Server Administration Guide: identity
  brokering, first broker login, and protocol mappers.
  https://www.keycloak.org/docs/latest/
  server_admin/

Additional verified references:

- IETF RFC 9700, *Best Current Practice for OAuth 2.0 Security* —
  exact redirect URI matching, PKCE, and open-redirector bans that
  current federation reviews are measured against.
  https://www.rfc-editor.org/rfc/rfc9700
- IETF RFC 7636, *Proof Key for Code Exchange by OAuth Public
  Clients* — code-verifier/challenge binding for authorization-code
  interception defence. https://www.rfc-editor.org/rfc/rfc7636
- OWASP Cheat Sheet Series, *SAML Security Cheat Sheet* — signature
  validation, KeyInfo distrust, schema validation, and
  signature-wrapping countermeasures.
  https://cheatsheetseries.owasp.org/cheatsheets/SAML_Security_Cheat_Sheet.html
- OWASP Web Security Testing Guide, *SAML Authentication*
  (WSTG-ATHN-12) — SP-side signature, wrapping, and protocol-rule
  tests with tester accounts.
  https://owasp.github.io/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/04-Authentication/12-SAML_Authentication
- W3C, *XML Signature Syntax and Processing (Second Edition)* —
  Reference/transform/digest processing behind wrapping analysis.
  https://www.w3.org/TR/xmldsig-core/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

identity-federation - SAML assertion analysis and XML signature wrapping.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/identity_federation.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py identity-federation --help
```

Sinopsis: `usage: identity_federation [-h] [--saml SAML] [--xsw] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py identity-federation --saml 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py identity-federation --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--saml SAML` | SAMLResponse base64 atau @file |
| `--xsw` | — |
| `--out OUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
