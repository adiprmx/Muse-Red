---
name: offensive-deserialization
description: Test web applications for insecure deserialization across Java, PHP and .NET stacks: fingerprint serialized formats, map gadget chains, and prove impact safely in authorized engagements.
---

# Insecure Deserialization

Find, fingerprint and prove unsafe deserialization of attacker-controlled data in Java, PHP and .NET applications, at proof-of-concept level, under explicit authorization.

## Overview
Level: Advanced

Deserialization is the process of turning a byte stream back into live objects.
Serialization formats are not passive data formats: many of them carry type
information, and the runtime reconstructs objects of whatever class the stream
names. When an application deserializes bytes an attacker can influence, the
attacker effectively chooses which classes get instantiated and which fields
get populated. That is the whole vulnerability class in one sentence.

Three properties make this class dangerous:

- Type control: the stream names classes, so the attacker picks the objects.
- Lifecycle hooks: many runtimes call magic methods during reconstruction
  (readObject, __wakeup, __unserialize, property setters, finalizers), and
  those hooks run before the application validates anything.
- Gadget chains: individually harmless classes in the application's classpath
  can be composed into a chain that ends in code execution, file access,
  authentication bypass or denial of service.

The vulnerability is rarely "the parser is broken". It is almost always "the
parser was fed untrusted input". Your job in an engagement is therefore:

1. Find every place serialized data crosses a trust boundary.
2. Identify the format and the runtime that will consume it.
3. Determine whether the data is integrity-protected (signed, encrypted) and
   whether that protection is actually verified before parsing.
4. Prove impact with the smallest safe demonstration the scope allows.

Deserialization flaws appear in more places than developers expect: session
cookies, remember-me tokens, hidden fields, API payloads, message queues,
cache entries, RPC frameworks, view-state blobs, tokens whose signature is
checked after parsing, and inter-service traffic assumed to be internal.

A key mindset: the serialized blob is an API. Map it, mutate it, and observe
what the server does with each change. Stack traces, timing differences and
error messages are your primary recon signals before any chain is attempted.

## When to use

Use this skill when any of the following is true:

- A request, cookie, header or message contains an opaque blob that looks
  encoded, compressed or binary rather than plain JSON or form data.
- The application is Java, PHP or .NET and passes state between client and
  server in tokens, view state or serialized session objects.
- Source review or dependency inventory shows a known deserialization sink:
  ObjectInputStream, readObject, unserialize, BinaryFormatter, NetDataContractSerializer,
  JavaScriptSerializer, pickle-style loaders, or YAML object loaders.
- Error messages mention serialization, class names, stream magic, or
  "cannot deserialize" style failures.
- A signed or encrypted token exists and you need to verify the signature is
  checked before, not after, object reconstruction.
- A previous finding (XXE, SSRF, file upload, cache poisoning) may feed data
  into a deserializer downstream.

Do not use this skill as the first move on an application with no serialized
surface; run general web recon first and come back when a blob, a sink or a
stack trace points here.

## Authorization & scope

Gate: before any active step, record the target, the scope and the permission.
No exceptions, no "just one probe first".

Record, in writing, in the engagement notes:

| Field | What to record |
|---|---|
| Target | Hostnames, IPs, application names, environments (prod / staging) |
| Scope | In-scope URLs, APIs, queues and services; explicit out-of-scope items |
| Permission | Who authorized the test, in what document, valid for which dates |
| Accounts | Test accounts provided, their roles, and any shared credentials |
| Data rules | What may be read, what must never be exfiltrated, retention limits |
| Impact limits | Whether code-execution proof is allowed, or detection-only |
| Stop conditions | Errors, instability, or real-user impact that halt testing |
| Contacts | Who to call if the application degrades during testing |

Rules that follow from the gate:

- Authorized use only. If permission is verbal, get it written before probing.
- Gadget-chain work can crash applications. A malformed chain is a denial of
  service even when you did not intend one. Test destructive-leaning payloads
  on staging first whenever staging exists.
- Proof-of-concept level only: demonstrate the sink and the controlled effect
  (a DNS lookup to a collaborator domain you control, or a harmless marker
  command agreed in scope). Never deploy persistence, never harvest real user
  data, never pivot beyond the agreed demonstration.
- Serialized session blobs may contain other users' data. Handle captured
  blobs as sensitive evidence: redact, store encrypted, delete at close.
- If the flaw is reachable by unauthenticated internet users in production,
  prioritize reporting it over exploiting it further.

## Workflow

### Phase 1 - Inventory the serialized surface

1. Walk the application as a normal user and log every request and response.
2. Flag every value that is not human-readable: long base64 strings, values
   starting with recognizable magic prefixes, URL-encoded binary, hex blobs.
3. Check cookies, authorization headers, hidden fields, JSON bodies with
   embedded encoded fields, WebSocket messages and file uploads.
4. Note server technology from headers, error pages, file extensions and
   framework fingerprints; the runtime determines the format family.
5. Record each candidate: location, direction (request/response/both),
   approximate size, whether it changes per request, and whether it appears
   signed (a separate signature field or a two-part token).

### Phase 2 - Fingerprint the format

1. Decode candidates layer by layer: URL-decode, then base64-decode, then
   check for compression (gzip/zlib magic bytes), then inspect raw bytes.
2. Match magic bytes and structure against the format tables in Techniques.
3. Send the value back unchanged to confirm the server accepts it (baseline).
4. Mutate one byte at a time in non-critical positions and observe: silent
   acceptance, generic error, detailed stack trace, or connection drop.
5. Truncate the value at several lengths. Parsers often reveal their identity
   in truncation errors ("unexpected end of stream" wording differs per stack).
6. If a signature exists, flip a byte in the payload only. If the server still
   processes it, integrity is not enforced before parsing - a critical signal.

### Phase 3 - Identify the sink and trust boundary

1. From errors and behavior, determine which deserializer consumes the blob:
   native Java serialization, a JSON type-handling library, PHP unserialize,
   a .NET formatter, or a custom scheme.
2. Determine when parsing happens relative to authentication and signature
   verification. Parse-before-auth and parse-before-verify are the worst case.
3. Check whether the same blob is consumed by more than one service (a token
   minted by the web tier may be parsed by a worker, queue consumer or admin
   tool with higher privileges), and review source, dependency lists and error
   output for libraries known to ship usable gadget chains.

### Phase 4 - Prove reachability with benign probes

1. Start with malformed-but-harmless input: wrong magic, unknown class name,
   valid envelope with an empty object. Record exact server responses.
2. Use a detection probe appropriate to the stack: a chain or object that
   causes only a DNS or HTTP callback to a collaborator server you control,
   or a measurable sleep, with no code execution.
3. Confirm the callback originates from the target server, not from your own
   tooling, a proxy, or a scanner in the path.
4. Repeat the probe twice to rule out coincidence and caching artifacts.
5. If detection succeeds, stop and assess: does scope allow escalation to a
   minimal code-execution proof, or is detection the agreed end state?

### Phase 5 - Controlled impact demonstration (only if scope allows)

1. Prefer the least powerful demonstration that proves the point: a marker
   file in a temp directory, a harmless command echoing a fixed string, or a
   callback carrying a unique token.
2. Never demonstrate with destructive commands, data reads of real users, or
   anything that persists after the test.
3. Record the exact payload, request and observed effect with timestamps,
   then remove any marker artifacts you created and note the cleanup.

### Phase 6 - Validate, document, hand over

1. Re-run the baseline request to confirm the application still behaves
   normally after your probes.
2. Write up each finding in the Evidence -> Finding -> Path format.
3. Include remediation guidance matched to the stack (see Defence notes).
4. Flag any place where the same pattern likely repeats (shared token code,
   shared session handling) so the client fixes the class, not the instance.

## Techniques

### Format fingerprinting

Serialized formats announce themselves. Learn the magic bytes and prefixes.

| Format | Magic / prefix | Typical encoding | Runtime |
|---|---|---|---|
| Java native serialization | AC ED 00 05 | Raw binary, often base64 | Java |
| Java base64 form | rO0AB... | Base64 of AC ED stream | Java |
| PHP serialize | O:, a:, s:, i:, d:, b:, N; | Plain text structure | PHP |
| PHP object | O:8:"stdClass" style header | Plain text with class name and length | PHP |
| .NET BinaryFormatter | AA EAAAD... / 00 01 00 00 00 FF FF FF FF | Base64 or raw binary | .NET |
| .NET ViewState | /wE... | Base64, often MAC-protected | ASP.NET WebForms |
| .NET LosFormatter / ObjectStateFormatter | /wE style tokens | Base64 | ASP.NET |
| JSON with type metadata | "$type" property | JSON text | .NET (Json.NET TypeNameHandling) |
| JSON polymorphic (Jackson) | "@class" or wrapper arrays | JSON text | Java (Jackson default typing) |
| Java XMLDecoder | <java> root element | XML text | Java |
| XStream | Class-name XML elements | XML text | Java |
| YAML object tags | !!fully.qualified.ClassName | YAML text | Java (SnakeYAML), others |

Fingerprinting signals beyond magic bytes: an error naming a class you sent
confirms type control; a "class not found" error means the parser tried to
load your class (type control again, wrong classpath entry); "invalid stream
header" means wrong format family; a 500 only on malformed input means parser
exceptions are unhandled, which is a good recon channel.

### Java native deserialization

The classic case. ObjectInputStream.readObject() reconstructs any Serializable
class on the classpath and runs its readObject, readResolve and finalization
logic during parsing.

Key concepts:

| Concept | Meaning for testing |
|---|---|
| Gadget | A class whose deserialization-time behavior does something useful to an attacker when its fields are attacker-set |
| Gadget chain | A sequence of gadgets where one hook invokes the next, ending in a sink |
| Sink | The final dangerous operation: method invocation via reflection, JNDI lookup, file write, script evaluation |
| Classpath dependency | Chains exist only if the vulnerable libraries are actually on the application's classpath |
| Lookahead / filtering | Some apps use a filtering ObjectInputStream that allowlists classes; test whether the filter is complete |

Common chain families (know them by shape, not by memorized payload):

| Chain family | Typical carrier library | Final effect class |
|---|---|---|
| Commons Collections functor chains | Apache Commons Collections 3.x / 4.x | Reflective method invocation ending in runtime command execution |
| Commons BeanUtils chains | Commons BeanUtils | Property access chains reaching class-loading or invocation sinks |
| Spring-related chains | Spring core / AOP jars | JNDI lookup or reflective invocation |
| JRE built-in chains | JDK classes only (for example JRE8u20-style) | RMI/JNDI related effects, no third-party library needed |
| JNDI reference chains | Any chain ending in a naming lookup | LDAP/RMI lookup to attacker server, then secondary loading |

Testing notes for Java:

- A URLDNS-style detection chain (JDK built-in classes only) triggers a DNS
  lookup without executing code. It is the standard first proof because it
  needs no third-party gadget library on the classpath.
- If the DNS probe fires but code-execution chains fail, the classpath likely
  lacks the carrier library, or a filter is allowlisting the detection classes
  only. Record which; do not brute-force every public chain.
- JNDI effects depend heavily on JDK version: newer JDKs restrict remote
  codebase loading by default. A failed JNDI chain on a modern JDK is expected
  behavior, not proof the sink is safe.
- RMI registries, JMX endpoints, JMS consumers, Hessian/Burlap/Kryo endpoints
  and serialized objects in session-replication caches are Java deserialization
  surfaces too, not just HTTP. Enumerate them when internal scope allows.

### PHP object injection

PHP's unserialize() on user input is the sink. The serialized string names the
class and supplies property values; magic methods do the rest.

Anatomy of the format:

| Token | Meaning |
|---|---|
| O:len:"Class":n:{...} | Object of named class with n properties |
| a:n:{...} | Array with n elements |
| s:len:"..." | String |
| i:n; | Integer |
| d:n; | Float |
| b:0; / b:1; | Boolean |
| N; | Null |
| r:n; / R:n; | Reference to an earlier value |

Visibility encoding in property names matters when crafting input by hand:

| Property type | Encoding in serialized form |
|---|---|
| Public | Plain property name |
| Protected | Name prefixed with a null byte, asterisk, null byte |
| Private | Name prefixed with null byte, declaring class name, null byte |

Magic methods that turn property control into impact:

| Method | When it fires | Typical abuse |
|---|---|---|
| __wakeup | During unserialize | Reinitialize state, sometimes bypassable via property count tricks in old versions |
| __unserialize | During unserialize (newer PHP) | Same role as __wakeup in modern code |
| __destruct | At object destruction / request end | File deletion, logging with controlled paths, secondary calls |
| __toString | When object is used as a string | File read, path disclosure, chained calls |
| __get / __set | On access to inaccessible property | Property chains into other objects |
| __call / __callStatic | On inaccessible method call | Dispatch into controlled behavior |
| __isset / __unset | On isset/unset of properties | Branch control in application code |

PHP chain-building notes:

- Chains in PHP are application-specific far more often than in Java: you
  compose the target application's own classes (and its framework's classes)
  rather than relying on one universal chain.
- Frameworks ship rich magic-method surfaces: ORM models, mailers, template
  engines, logging and file-handling classes are the usual building blocks.
  Read errors carefully: type-error messages confirm your object was built
  and reached application code.
- phar:// is a second-order deserialization vector: uploading or referencing a
  PHAR archive causes its metadata to be unserialized when file functions touch
  the phar path. If the app accepts uploads and later processes file paths,
  test whether a crafted archive's metadata is ever parsed. Keep this
  detection-level unless scope explicitly allows more.
- Session handling: if sessions use PHP serialized format and any other bug
  lets you write session data, session deserialization becomes reachable.
  Serializer mismatches (php_serialize vs php vs php_binary) are findings too.

### .NET deserialization

.NET has several formatters; their safety differs sharply.

| Formatter / feature | Type control | Risk posture |
|---|---|---|
| BinaryFormatter | Full type names in stream | Unsafe by design for untrusted data; deprecated by Microsoft for this reason |
| NetDataContractSerializer | Full type information | Same risk class as BinaryFormatter |
| SoapFormatter | Full type information | Same risk class |
| LosFormatter / ObjectStateFormatter | Type-bearing | Risky; ViewState relies on MAC for safety |
| XmlSerializer | Limited, expected-type driven | Safer, but check constructors and setters |
| DataContractSerializer | Expected-type driven | Safer unless known-type lists are broad |
| Json.NET with TypeNameHandling | "$type" drives instantiation | Unsafe when set to Objects, Arrays, All or Auto on untrusted JSON |
| JavaScriptSerializer with SimpleTypeResolver | Type names in JSON | Unsafe on untrusted input |
| ViewState without MAC | Attacker-controlled state | Historically a direct route to formatter abuse |
| ViewState with known machineKey | MAC forgeable | Key disclosure converts to deserialization risk |

Testing notes for .NET:

- Look for "$type" in JSON responses the API echoes back; if the API accepts
  the same shape on input, test whether a substituted type name is honored.
- Gadget families revolve around types whose setters or serialization callbacks
  perform work: data-set style types that load embedded content, XAML/object-
  building types, and remoting-related types. Know the shapes; generate proof
  payloads only at the agreed impact level.
- ViewState: establish whether MAC is enabled and validated. An unsigned
  ViewState accepted by the server is a finding before any gadget work.
- Leaked or default machineKey values (config exposure, source leaks, product
  defaults) make MAC'd blobs forgeable. Report key exposure as its own finding.
- .NET Remoting endpoints (TCP/HTTP channels with formatter sinks) are legacy
  but still found in internal estates; include them in internal-scope sweeps.

### JSON and YAML polymorphic deserialization

Not all dangerous deserialization is binary.

| Stack feature | Marker in data | Risk |
|---|---|---|
| Jackson default typing (older versions) | "@class" property or [ "class", {...} ] wrapper | Class instantiation from JSON; many historical blocklist bypasses |
| Jackson @JsonTypeInfo | Type id property named in annotations | Risk depends on allowed subtypes |
| SnakeYAML load() with global tags | !!class.name tags | Arbitrary class construction; load() vs safe loader is the whole question |
| XStream fromXML | XML elements named by class | Converter-driven object building; check allowlist configuration |
| Java XMLDecoder | <java><object class=...> | Effectively a code-description format; never feed it untrusted XML |

For these: confirm the type field is honored (send a harmless known class),
check whether a blocklist or allowlist is enforced, and test one or two
documented bypass shapes (a blocked class reached via a subclass or an
alternate type-id spelling) at detection level only.

### Integrity, signing and encryption checks

A serialized blob is only safe to expose to clients if integrity is enforced
before parsing. Test the order of operations, not just the presence of crypto.

| Design | Test | Failure meaning |
|---|---|---|
| Payload + HMAC signature field | Flip payload byte, keep signature | Accepted = signature not verified or verified after parse |
| Signed-then-parsed token | Submit payload with signature stripped | Accepted = verification optional |
| Encrypted blob | Flip ciphertext bytes | Padding or format errors reveal oracle behavior; parse errors reveal decrypt-then-parse |
| Two-part token (body.signature) | Swap bodies between two valid tokens | Accepted = signature not bound to this body |
| Compressed + signed | Mutate after decompression boundary | Confusion about which layer is authenticated |
| Key in client reach | Check JS, mobile app, public repos for keys | Client-held key = no integrity against the client |

### Second-order and stored deserialization

The parser does not have to be reachable in the same request that delivers
the payload. Map these carriers:

| Carrier | How the payload travels | Where it detonates |
|---|---|---|
| Message queue | Producer accepts input, consumer deserializes | Worker / backend service |
| Cache entry | One request poisons a cached serialized value | Every later reader of that key |
| Database column | App stores serialized blob from user input | Reports, admin tools, batch jobs |
| Session store | Shared session backend across apps | The weakest app parsing the session |
| Log or audit pipeline | Serialized events shipped to processors | Analytics / SIEM consumers |
| File upload (PHAR, serialized exports) | File stored, later processed | Import jobs, media processors |
| SSO / federation metadata | Serialized assertions or objects | Identity consumers |

Second-order cases are high value: the detonating service often runs with
more privilege and less input validation than the web tier. Parser resource
exhaustion (nested graphs, expansion attacks, oversized declared lengths) is
reported at analysis level only, never unleashed outside agreed load rules.

## Tooling

Use ordinary tooling well; this class rewards careful observation over exotic
tooling.

| Tool | Use in this skill |
|---|---|
| Terminal (curl, xxd, base64, python3) | Decode/encode blobs, inspect magic bytes, script mutations, diff responses |
| Browser developer tools | Capture cookies, tokens and hidden fields in real flows |
| Burp Suite (via Burp MCP) | Intercept and replay requests, mutate blobs systematically, compare responses |
| Burp Repeater | Manual one-variable-at-a-time payload iteration |
| Burp Intruder | Fuzz length fields, class names and signature positions across many requests |
| Burp Collaborator | Out-of-band detection: DNS/HTTP callbacks from URLDNS-style and JNDI-style probes |
| Language runtimes (java, php, dotnet) | Build local harnesses: deserialize your own payloads locally to verify shape before sending |
| ysoserial-style generators | Generate known Java chains for authorized proof where scope permits; verify locally first |
| PHPGGC-style generators | Generate known PHP framework chains for authorized proof; verify against local copies |
| Hex editor | Inspect and patch binary formats (Java streams, BinaryFormatter output) byte-precisely |
| Dependency inventory tools | List application libraries (jar listings, composer manifests, assembly lists) to judge chain availability |
| Decompiler / bytecode viewer | Read target application classes to find magic methods and build app-specific chains |

Tooling discipline:

- Always validate a generated payload against a local harness of the same
  runtime version before sending it. A malformed chain teaches you nothing
  and may crash the target.
- Keep a payload log: payload hash, target, timestamp, response.
- Use unique Collaborator subdomains per probe so each callback maps to
  exactly one test case, and keep request rates modest: deserialization
  endpoints are often fragile under load.

## Evidence & reporting

Report every issue in Evidence -> Finding -> Path format.

Evidence (attach, do not paraphrase):

- The original request and response pair showing the serialized value in place.
- The decoded blob (hex/base64) with magic bytes annotated.
- Mutation results: baseline accepted, byte-flip result, truncation errors,
  stack traces captured verbatim.
- For callback proofs: Collaborator log with timestamps, source IP and the
  unique token tying callback to probe.
- For impact proofs: exact payload, carrying request, observed effect, times.
- Environment facts: runtime and library versions as evidenced by errors,
  headers or dependency inventory.

Finding (one per sink, written plainly):

- Title: stack + sink + data source, for example "Unauthenticated Java native
  deserialization of the session cookie via ObjectInputStream".
- Which deserializer, which classes/chains were proven reachable, and whether
  proof stopped at detection or reached controlled execution.
- Preconditions: authentication required or not, signature present or not,
  network position required.
- Impact stated conservatively: what was demonstrated, then what it plausibly
  enables, clearly separated.

Path (the route an attacker takes, step by step):

1. Where the attacker obtains or crafts the blob, and which endpoint or
   service consumes it.
2. What happens during parsing (hook or chain) in the order it fires.
3. The resulting capability and its limits.
4. What a defender would observe at each step (logs, errors, callbacks).

Severity guidance:

| Demonstrated level | Typical severity |
|---|---|
| Unauthenticated parse of attacker bytes, callback proof, common chain libraries present | Critical |
| Authenticated parse, callback proof, code execution demonstrated at PoC level | High to Critical |
| Parse confirmed, no chain found, strong filter suspected | Medium, with residual-risk note |
| Signed blob, signature verified before parse, no bypass found | Informational / not a finding |
| Parser resource-exhaustion shape confirmed by analysis only | Low to Medium |

## Defence notes

Recommend fixes matched to the root cause: untrusted input reaching a
type-driven parser.

- Do not deserialize untrusted data with native/type-bearing formats. Prefer
  plain data formats (JSON without type metadata, protobuf-style schemas)
  where fields are mapped explicitly onto expected types.
- Java: avoid ObjectInputStream on untrusted input entirely. If legacy use is
  unavoidable, apply a strict class allowlist filter (JEP 290 style /
  lookahead deserialization) and keep gadget-rich libraries off the classpath.
- PHP: never call unserialize() on user input; use json_decode. If legacy
  unserialize is unavoidable, pass an allowed_classes allowlist and treat the
  data as hostile anyway.
- .NET: never use BinaryFormatter, NetDataContractSerializer or SoapFormatter
  on untrusted data. Disable TypeNameHandling in Json.NET (set it to None),
  keep ViewState MAC enabled with a strong, secret, per-application machineKey.
- Sign serialized state with a server-side key and verify the signature BEFORE
  parsing. Encryption without integrity is not a substitute.
- Keep keys out of clients, source repos and default product configurations;
  rotate any key that has ever shipped.
- Reduce the gadget surface: remove unused libraries, keep frameworks patched,
  and prefer safe loader variants (safe YAML loaders, allowlist configs).
- Add detection: log deserialization failures with class names, alert on
  unknown-class errors, and monitor outbound DNS/LDAP lookups from app servers.
- Treat stored serialized data as untrusted on read, not just on receipt:
  queues, caches and session stores cross trust boundaries too.

## Common mistakes

- Declaring a blob "just base64" and moving on; decode it and inspect the bytes.
- Assuming a signed token is safe without testing whether verification happens
  before parsing, or happens at all.
- Sending a full code-execution chain as the first probe. Detection probes
  (DNS callback, timing) prove the sink with a fraction of the risk.
- Brute-forcing every public gadget chain against production. Each failed
  chain is still a malformed object graph hitting a live parser.
- Ignoring second-order consumers: fixing the web tier while the queue worker
  parses the same blobs with the same libraries.
- Confusing "class not found" with "not vulnerable", or a failed JNDI chain
  on a modern JDK with "safe". Type control is already proven in the first
  case, and other chain families may still apply in the second.
- Forgetting PHP property visibility encoding and concluding a hand-built
  payload "does not work" when it was merely malformed.
- Writing up "deserialization" generically without naming the deserializer,
  the data source and the demonstrated level - an unactionable finding.
- Leaving marker files, test objects or poisoned cache entries behind after proof.

## Self-check

- [ ] Target, scope and permission were recorded before the first active probe.
- [ ] Every opaque blob in the tested flows was decoded and format-checked,
      with magic bytes / structure matched to a named format, not guessed.
- [ ] Baseline, byte-flip and truncation behavior were recorded per candidate.
- [ ] Signature presence AND verification order were tested, not assumed, and
      the consuming deserializer was identified by name for each finding.
- [ ] Detection-level proof (callback or timing) was attempted before any
      code-execution proof, which stayed at the scope-agreed minimal marker.
- [ ] Second-order consumers (queues, caches, workers, admin tools) were
      considered for each blob, the payload log is complete, and marker
      artifacts created during proof were removed with cleanup noted.
- [ ] Each finding is written in Evidence -> Finding -> Path format, with
      demonstrated and plausible impact stated separately.
- [ ] Defence notes name the stack-specific fix, not generic advice, and no
      real user data from captured blobs appears in the report.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
