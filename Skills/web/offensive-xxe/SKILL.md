---
name: offensive-xxe
description: Test XML parsers for external entity injection, blind and out-of-band exfiltration, and parser hardening gaps on authorized targets.
---
# XML External Entity

Probe XML, SOAP, SVG, and document-upload parsers for XXE, then prove impact safely with in-band, error-based, and out-of-band techniques.

## Overview
Level: Operator

XML External Entity (XXE) injection occurs when an application parses
XML input with a parser that resolves external entities defined in a
Document Type Definition (DTD). The attacker controls part or all of
the XML document and uses a `SYSTEM` entity to make the server-side
parser fetch a local file, an internal URL, or an attacker-controlled
resource.

The core problem is parser configuration, not XML itself. A hardened
parser rejects DTDs entirely, or at minimum disables external general
entities, external parameter entities, and network access during
parsing. A vulnerable parser does the opposite by default, which is
still common in older Java, PHP, .NET, and Python stacks and in
libraries that wrap them.

XXE matters because its impact spans several categories at once:

- Local file disclosure, when the parsed result is reflected or stored.
- Server-side request forgery (SSRF), when the parser fetches an
  internal URL supplied by the entity.
- Blind data exfiltration, when no output is returned but the parser
  can be made to encode data into an outbound request.
- Denial of service, through entity expansion - noted here only as a
  risk to avoid triggering, never as a technique to deploy.
- Authentication and network boundary bypass, when the parser runs
  with higher network privilege than the web request itself.

This skill works at proof-of-concept level. The goal is to prove that
the parser resolved an external entity under attacker control, and -
where authorized - to retrieve a single benign marker or a known
non-sensitive file, not to harvest credentials, keys, or bulk data.

Three response patterns shape every XXE engagement:

| Pattern | Output visible? | Primary proof method |
|---|---|---|
| In-band (reflected) | Yes, entity value appears in response | Entity resolves to a controlled string |
| Stored / second-order | Later, in another view or export | Entity resolves when a second feature parses it |
| Blind | No direct output | Error messages or out-of-band interaction |

Treat blind as the default assumption. Most real parsers do not echo
the parsed document back, so a test plan that only checks reflection
will miss most vulnerable instances.

## When to use

Use this skill when any of the following are in scope:

- An endpoint accepts `application/xml`, `text/xml`, or SOAP envelopes.
- A file upload accepts SVG, DOCX, XLSX, PPTX, ODF, EPUB, KML, GPX,
  RSS, Atom, SAML assertions, or other ZIP-or-text formats that embed
  XML parts.
- A parameter, header, or JSON field is converted server-side into XML
  before processing (for example, an XML export, import, or signing
  step).
- An API accepts XML after content-type switching: the same endpoint
  behaves differently when the request body is re-sent as XML.
- A legacy integration, webhook receiver, or federation endpoint
  (SAML SSO, WS-Security, XML-RPC) parses attacker-influenced XML.
- Source review or configuration review shows DTD processing, entity
  resolution, or an XML parser whose defaults are unknown.

Do not use this skill when:

- The target accepts no XML in any form and no upload format embeds
  XML - confirm this first instead of assuming it.
- The only XML surface belongs to a third party outside the written
  scope, even if the in-scope application embeds or proxies it.
- The test window forbids outbound callbacks and no in-band or
  error-based channel is available; record the limitation instead of
  improvising an unauthorized callback destination.

## Authorization & scope

Before any active step, record all of the following:

- Target: hostnames, endpoints, upload features, and parser locations
  in scope, named individually.
- Scope: which file paths, internal services, and callback domains may
  be touched during proof, and which are explicitly excluded.
- Permission: the written authorization, its owner, its expiry, and
  the permitted testing window.
- Callback infrastructure: the out-of-band domain or collaborator
  server you are permitted to use, and who operates it.
- Data limits: the single marker file or benign value agreed as proof;
  no credential stores, private keys, or production secrets.
- Stop conditions: parser instability, repeated 5xx responses, signs
  of entity-expansion resource strain, or any effect on other tenants.

Rules that apply throughout:

- Authorized use only. No payload is sent before the gate above is
  recorded and complete.
- Prove resolution with a unique, self-generated marker first. Only
  escalate to a file read after the marker proves control, and only
  to the file agreed in scope.
- Never deploy entity-expansion or recursive-entity payloads. Their
  only effect is resource exhaustion, which is destructive.
- Never use an out-of-band payload to pull data from a system or
  network segment that the scope does not name.
- If a payload unexpectedly returns sensitive material, stop, do not
  repeat it, preserve the evidence securely, and report immediately.

## Workflow

1. Phase 1 - Inventory XML surfaces.
   - List every endpoint, upload, import, webhook, and federation flow
     that may parse XML, including indirect and second-order ones.
   - Record content types accepted, size limits, and authentication
     required for each surface.
   - Note file formats that are containers (OOXML, ODF, EPUB) and the
     XML parts inside them.

2. Phase 2 - Establish a benign baseline.
   - Send a well-formed XML document with no DTD and confirm the
     normal success response, status code, and timing.
   - Send a malformed document and record the error format; verbose
     parser errors are themselves a test channel later.
   - Repeat the baseline authenticated and unauthenticated if both
     states are in scope.

3. Phase 3 - Test DTD acceptance.
   - Send an internal DTD subset defining a harmless internal entity
     and reference it in an element the application processes.
   - If the entity value appears in output, storage, or a downstream
     export, DTD processing is enabled.
   - If it does not appear, do not conclude safety; move to blind
     techniques, because resolution may still occur silently.

4. Phase 4 - Test external entity resolution (in-band).
   - Define an external entity pointing at a URL on your permitted
     callback infrastructure serving a unique marker string.
   - Reference the entity and check both the application response and
     the callback log.
   - A callback hit alone proves the parser made the request; a marker
     in the response proves in-band disclosure is possible.

5. Phase 5 - Test local file access (scoped proof only).
   - Only if authorized, define an external entity for the single
     agreed benign file (for example a test file planted by the owner,
     or a well-known non-sensitive system file named in scope).
   - Confirm disclosure in the response, an error, or a stored view.
   - Do not chain this into credential files, configuration secrets,
     or environment dumps; one file is the proof.

6. Phase 6 - Test blind channels.
   - If no output returns, use error-based payloads that fold the
     target value into a parser error message.
   - If errors are suppressed, use out-of-band parameter-entity
     payloads that encode a value into a callback URL.
   - Change one variable at a time so a positive signal is attributable
     to a specific technique.

7. Phase 7 - Test parser-adjacent surfaces.
   - Repeat the key tests through uploads (SVG, OOXML parts), SAML or
     SOAP flows, and any XML import that runs asynchronously.
   - Check second-order parsing: a document accepted by one feature
     may only be parsed when exported, converted, or previewed.
   - Record which surface resolved the entity, not just that one did.

8. Phase 8 - Characterize impact and stop.
   - Classify the result: in-band file disclosure, blind exfiltration,
     SSRF-only, error-based disclosure, or no resolution.
   - Note the parser identity and version if errors or behaviour reveal
     it, because hardening advice differs per parser.
   - Stop active testing once proof is captured; do not enumerate the
     filesystem or internal network further.

9. Phase 9 - Report and retest.
   - Write the finding in Evidence -> Finding -> Path format.
   - Include the exact payload class, the surface, and the observed
     signal for each claim.
   - After a fix, retest the same payloads: a correct fix rejects the
     DTD or disables external resolution on every surface, not one.

## Techniques

### In-band external entity resolution

The simplest case: the application returns the parsed value.

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Basic file entity | Parser allows external general entities | File content in response | Content with XML metacharacters may break output |
| HTTP entity to marker URL | Parser allows network access | Marker string in response | Egress proxy may rewrite or block the fetch |
| Entity in element text | Field is echoed in a view or export | Marker appears on render | Value may be escaped on output but stored raw |
| Entity in attribute value | Parser expands entities in attributes | Behaviour or error changes | Attribute entities have stricter grammar rules |
| Repeated reference | Entity referenced several times | Value appears multiple times | Some parsers expand only the first reference |

Notes:

- A response that escapes the value still proves resolution if the
  escaped content is the fetched content.
- Distinguish parser fetching from application fetching: a preview or
  thumbnail feature may fetch URLs for unrelated reasons.

### Internal entities and DTD acceptance probes

Before attempting external resolution, establish whether DTDs and
internal entities are processed at all.

| Probe | Purpose | Interpretation |
|---|---|---|
| Internal entity, echoed field | Tests basic DTD support | Expansion means DTDs are on |
| Internal entity, non-echoed field | Tests silent processing | Use error or timing side effects |
| DTD with unused entity definition | Tests parse tolerance | Rejection hints DTDs are blocked |
| DOCTYPE without entities | Tests DOCTYPE filtering | Some filters block only SYSTEM keyword |
| Entity in a comment-adjacent field | Tests field selection | Only some fields reach the parser raw |


### Blind XXE - error-based extraction

When output is not returned, parser errors can carry the data.

| Variant | Condition | Signal | Limitation |
|---|---|---|---|
| File path in error | Parser reports the failing URI | Error names internal paths | Errors may be generic in production |
| Content folded into entity name | Parser errors on invalid URI built from file content | Error text contains file content | One short line per request typically |
| Parameter entity error chain | External DTD triggers a deliberate error | Error leaks the evaluated value | Requires external DTD loading |
| Malformed-XML differential | Valid vs invalid entity references | Distinct error codes or messages | Needs a stable baseline from Phase 2 |

Error-based work is slow and noisy. Use it to prove the channel with
one short, agreed value, then stop; do not script bulk extraction.

### Blind XXE - out-of-band (OOB) exfiltration

The core blind technique. An external DTD hosted on permitted callback
infrastructure defines parameter entities that read a value and then
build a URL containing it, which the parser requests.

How the chain works, conceptually:

1. The submitted XML declares an external parameter entity pointing
   at the attacker-hosted DTD.
2. The parser fetches and evaluates that DTD.
3. Inside the DTD, a parameter entity reads the target file or value.
4. A second parameter entity constructs a callback URL embedding the
   value (URL-encoded).
5. A third entity forces the parser to request that URL, delivering
   the value to the callback log.

| Variant | Data carried | Condition | Signal |
|---|---|---|---|
| Direct GET exfiltration | Short single-line value in URL path or query | Parser allows external DTD + network | Callback log shows encoded value |
| DNS-only exfiltration | Short value as a subdomain label | Only DNS egress allowed | DNS query log shows the label |
| Error-plus-OOB hybrid | Value in a failing callback URL | HTTP blocked, errors logged server-side | Server error names the URL |
| Multi-request chunking | Longer value split across callbacks | Value exceeds URL limits | Ordered callback sequence |
| Internal-host OOB | No data; proves SSRF reachability | Parser can reach an internal marker host | Internal marker records the hit |

OOB discipline:

- Host the external DTD only on infrastructure named in the scope
  gate, over a scheme the parser supports (usually HTTP).
- Give every test a unique token in the DTD URL so callback hits map
  to exactly one payload and one target surface.
- Expect partial evaluation: some parsers fetch the DTD but refuse to
  expand nested parameter entities inside declarations; a DTD fetch
  with no exfiltration callback still proves external resolution.
- URL-encode aggressively; spaces, slashes, and newlines in file
  content break naive URL construction and are the most common cause
  of false negatives.
- Multi-line files rarely survive a single URL. Proof with the first
  line or an agreed marker is sufficient; bulk extraction is out of
  scope for a proof-of-concept engagement.

### Parameter entities vs general entities

Understanding the two entity kinds explains most parser differences.

| Property | General entity (`%` absent) | Parameter entity (`%` present) |
|---|---|---|
| Declared in | DTD | DTD |
| Referenced in | Document content | DTD itself |
| Typical use in XXE | In-band file disclosure | Blind and OOB chains |
| Parser restrictions | Often blocked first | Sometimes left enabled alone |
| External DTD needed | No | Usually, for blind chains |

A parser that blocks external general entities but still loads
external DTDs and evaluates parameter entities remains exploitable
blind. Test both families independently and report them separately.

### Local and internal DTD reuse

Some parsers can be influenced by DTD files already present on the
host or inside installed libraries. This is an advanced, parser-
specific family and is only relevant where the scope permits it.

| Variant | Idea | When it applies |
|---|---|---|
| Local DTD redefinition | Redefine an entity from a known local DTD file | Certain Java and document parsers |
| Internal subset override | Internal subset redefines external DTD entities | Parsers that merge subsets permissively |
| Library DTD inclusion | Trigger a bundled schema or catalog file | Document and office-format parsers |

Treat any success here as parser-specific: record the exact parser,
version, and local file involved, because the result does not
generalize to other stacks.

### XXE through file uploads and embedded XML

Many real XXE findings arrive through files, not raw XML bodies.

| Format | XML part to test | Typical processing moment |
|---|---|---|
| SVG | The SVG document itself | Render, thumbnail, or avatar processing |
| DOCX / XLSX / PPTX | `document.xml` and sibling parts inside the ZIP | Import, preview, conversion |
| ODF | `content.xml` inside the container | Import or indexing |
| EPUB | OPF and XHTML content documents | Ingestion or preview |
| KML / GPX | The uploaded file itself | Map import or track processing |
| RSS / Atom import | The fetched or pasted feed | Feed refresh, often asynchronous |
| SAML assertion | The assertion XML | SSO login, often before authentication |
| SOAP attachment flows | Envelope and referenced parts | Service invocation |

Upload-specific checks:

- Test whether the file is parsed on upload, on preview, on download
  conversion, or on a scheduled job; the vulnerable moment may be
  hours after upload and invisible in the upload response.
- Use your callback log as the primary detector for asynchronous
  parsing; the absence of an immediate response change proves nothing.
- A format that is validated by extension but parsed by content can
  sometimes be reached by renaming; record exactly what was accepted.
- For ZIP-based formats, keep every other part valid and change only
  the one XML part under test, so a rejection is attributable.

### XXE as SSRF

An external entity is a server-side request chosen by the attacker.

| Target class | Proof approach | Caution |
|---|---|---|
| Callback host (external) | Unique-token URL | Proves egress only |
| Internal marker host in scope | URL to an agreed internal listener | Proves internal reachability |
| Cloud metadata endpoint | Do not fetch by default | Only if explicitly authorized; high sensitivity |
| Internal application ports | Response or timing differences | Port probing drifts out of scope fast |
| File protocol handlers | Agreed test file only | Handler support varies by parser and OS |

Report SSRF-via-XXE by what was proven reachable, not by what might
be reachable. One marker hit is proof; a port sweep is a different
engagement.

### Content-type and parser-switching tricks

Applications sometimes parse XML only under specific conditions.

| Trick | Why it works |
|---|---|
| Re-send a JSON endpoint's body as XML with an XML content type | Framework content negotiation switches parsers |
| Add an XML declaration to a plain-text field | Downstream converter builds XML from the value |
| Submit XML to a form field documented as text | Export or signing step re-parses it as XML |
| Charset variation in the XML declaration | Filter and parser disagree on encoding |
| BOM or whitespace before the declaration | Naive filters miss the document start |

Each variation must stay within the recorded scope; a parser reached
through an undocumented route is still an in-scope finding only if
the host and feature are in scope.

### Denial-of-service risk (avoidance only)

Entity expansion attacks (recursive or exponential entity definitions)
can exhaust parser memory and CPU. This skill does not use them.

- Never send recursive entity definitions or large-entity payloads.
- If a normal test payload causes visible slowdown, stop that line of
  testing and note the parser's apparent lack of expansion limits as
  a configuration observation, without reproducing the effect.
- A parser with no entity-expansion limit can be reported from vendor
  documentation or configuration review instead of live proof.

## Tooling

Use ordinary, realistic tooling; no specialized local setup is assumed.

- Terminal: `curl` for hand-built XML requests with explicit content
  types, headers, and raw bodies; a text editor for payload files.
- Browser: the application's own upload, import, preview, and export
  flows for second-order and stored cases; developer tools to inspect
  requests and responses.
- Burp Suite via Burp MCP: intercept and replay XML requests, mutate
  one field at a time, use Repeater for payload variants, and use a
  Collaborator-style out-of-band listener for DNS and HTTP callbacks
  where available.
- Out-of-band infrastructure: a domain and lightweight HTTP/DNS
  listener you control and are authorized to use, logging timestamp,
  source, full path, and query for every hit.
- Archive tools: a ZIP utility to inspect and rebuild OOXML, ODF, and
  EPUB containers, changing one XML part at a time.
- Local parser lab: a small local test harness in the language under
  review, used to check how a specific library behaves with a payload
  before sending it to the target.
- Notes and evidence store: one case file per target recording the
  scope gate, payloads sent, callback tokens, and responses.

Tooling rules:

- Prefer replaying a captured legitimate request over constructing
  one from scratch; real requests carry the headers parsers key on.
- Keep a payload-to-token map; an unattributed callback hit is not
  evidence.
- Do not install target-side agents or leave hosted DTDs reachable
  after the test window closes.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format.

Evidence (raw, attributable):

- The exact request (method, path, content type, payload class) and
  the surface it was sent to.
- The response status, relevant body excerpt, or error message.
- The callback log entry: timestamp, token, source, and the full
  requested URL or DNS label.
- The baseline response for the same surface without the payload.
- For uploads: the file format, the part changed, and when parsing
  was observed.

Finding (interpretation):

- Which entity family resolved (general, parameter, external DTD).
- Which channel carried data: in-band, error, HTTP OOB, or DNS OOB.
- The classification: file disclosure, blind exfiltration, SSRF-only,
  or resolution without disclosure.
- The parser and configuration facts actually observed, separated
  from inferences about the wider stack.

Path (how the result was reached and what follows):

- The sequence from surface discovery to proof, step by step.
- The business-relevant impact, stated at the level proven.
- The remediation pointer (see Defence notes) and the retest payloads
  that should fail after the fix.

Severity guidance:

- In-band disclosure of readable files is typically high.
- Blind OOB exfiltration is typically high, because data leaves
  despite the lack of a visible response.
- SSRF-only resolution is rated by the reachability proven.
- DTD acceptance with no external resolution is informational to low,
  reported as hardening debt.

Never inflate: a callback hit proves a request was made; it does not
by itself prove file content was readable unless content arrived.

## Defence notes

For the report's remediation section and for retest criteria:

- Disable DTDs entirely where the format allows it; this is the
  strongest fix and removes the whole class.
- Where DTDs are required, disable external general entities,
  external parameter entities, and external DTD loading, and block
  network access during parsing.
- Configure each parser explicitly; safe behaviour is a per-library
  setting in Java, PHP, .NET, Python, and JavaScript stacks, and
  defaults differ by version.
- Set entity-expansion and document-size limits as a backstop, not as
  the primary control.
- Validate uploaded containers by parsing every embedded XML part
  with the same hardened configuration, not just the outer file.
- Prefer a maintained parser and data format (for example JSON) where
  XML features are not genuinely needed.
- Log and alert on DOCTYPE declarations in inbound XML where the
  business format never uses them.
- Retest must cover every surface in the inventory, including
  asynchronous and second-order parsers, not only the reported one.

## Common mistakes

- Testing only for reflected output and declaring blind surfaces safe.
- Concluding a parser is safe because one field escaped the payload,
  while another field or an upload reaches the parser raw.
- Using a shared or reused callback token, making hits unattributable.
- Claiming file disclosure from a callback hit that carried no file
  content.
- Sending entity-expansion payloads to "check limits" and degrading
  a shared service.
- Reading beyond the agreed proof file once disclosure is confirmed.
- Probing internal ports or metadata endpoints that the scope never
  named, on the strength of an SSRF signal.
- Forgetting asynchronous parsing: closing the case before scheduled
  import or conversion jobs have run.
- Testing only the raw XML endpoint and missing SVG, OOXML, SAML, and
  feed-import surfaces.
- Reporting the payload that worked without the baseline, the token
  map, or the surface it was sent to.
- Treating a keyword filter bypass as the finding, instead of the
  underlying enabled external resolution that made it possible.
- Leaving a hosted external DTD online after the engagement ends.

## Self-check

- [ ] Target, scope, permission, callback infrastructure, data
      limits, and stop conditions were recorded before any payload.
- [ ] Every XML surface, including uploads and second-order flows,
      was inventoried.
- [ ] A benign baseline and an error baseline were captured first.
- [ ] DTD acceptance was tested separately from external resolution.
- [ ] In-band, error-based, and out-of-band channels were each tried
      before any surface was called safe.
- [ ] General entities and parameter entities were tested and
      reported separately.
- [ ] Every callback used a unique token mapped to one payload.
- [ ] File access stopped at the single agreed proof file.
- [ ] No entity-expansion or otherwise destructive payload was sent.
- [ ] SSRF claims match only the reachability actually proven.
- [ ] Findings are written as Evidence -> Finding -> Path, with
      baselines and callback logs attached.
- [ ] Hosted DTDs and callback artefacts were removed at close.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
