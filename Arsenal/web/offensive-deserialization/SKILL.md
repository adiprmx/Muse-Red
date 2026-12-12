---
name: offensive-deserialization
description: Test web applications for insecure deserialization across Java, PHP and .NET stacks: fingerprint serialized formats, map gadget chains, and prove impact safely in authorized engagements.
---

# Insecure Deserialization

Find, fingerprint and prove unsafe deserialization of attacker-controlled data in Java, PHP and .NET applications, at proof-of-concept level, under explicit authorization.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** A key mindset: the serialized blob is an API. Map it, mutate it, and observe what the server does with each change. Stack traces, timing differences and error messages are your primary recon signals before any chain is attempted.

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

> [!WARNING]
> Do not use this skill as the first move on an application with no serialized surface; run general web recon first and come back when a blob, a sink or a stack trace points here.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope and the permission. No exceptions, no "just one probe first".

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

```mermaid
flowchart LR
    A["1 · Inventory the serialized surface"] --> B["2 · Fingerprint the format"] --> C["3 · Identify the sink and trust boundary"] --> D["4 · Prove reachability with benign probes"] --> E["5 · Controlled impact demonstration (only if scope allows)"] --> F["6 · Validate, document, hand over"]
```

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

> [!TIP]
> Use ordinary tooling well; this class rewards careful observation over exotic tooling.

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

## Deep-dive: detecting serialization formats in traffic

Magic bytes are the fastest signal, but real traffic hides formats under
layers of encoding, compression and framing. Work outward-in, record each
layer you peel, and never conclude a format from the outermost layer alone.

### Layer-by-layer detection workflow

| Step | Action | What it reveals |
|---|---|---|
| 1 | Record the raw value exactly as sent, with its location and `Content-Type` | The framing the application itself claims |
| 2 | URL-decode, then try base64 / base64url decode; note padding and alphabet | Whether the blob is transported as text-safe binary |
| 3 | Check the first decoded bytes for compression magic (`1F 8B` gzip, `78 9C` / `78 DA` zlib, `42 5A 68` bzip2) and decompress if present | Formats are often compressed before encoding |
| 4 | Match the decompressed prefix against the signature table below | The candidate format family |
| 5 | Search the decoded bytes for readable class / type names | Class names confirm type-bearing formats and name the classpath |
| 6 | Note entropy: near-random bytes with no structure suggest encryption, not serialization | Encrypted blobs need an integrity / oracle angle, not a gadget angle |
| 7 | Re-encode your decoded value and compare byte-for-byte with the original | Confirms you fully understood the encoding stack before mutating |

### Signature and prefix reference

| Format | Raw prefix | Common base64 prefix | Readable markers inside |
|---|---|---|---|
| Java native serialization | `AC ED 00 05` | `rO0AB` | Class names in plain text, `TC_OBJECT` / `TC_CLASSDESC` structure |
| Java (compressed stream) | gzip magic, then `AC ED` after inflation | `H4sIA` (gzip of Java stream varies) | Same as above after decompression |
| PHP serialized | `O:`, `a:`, `s:`, `i:`, `d:`, `b:`, `N;` | Rarely base64; if so decodes to those tokens | Class name and property names in plain text |
| .NET BinaryFormatter | `00 01 00 00 00 FF FF FF FF` | `AAEAAAD/////` | Assembly-qualified type names in plain text |
| ASP.NET ViewState | BinaryFormatter-derived, MAC appended when enabled | `/wE` | Control state names; trailing MAC bytes when enabled |
| Python pickle (protocol 2+) | `80 02` to `80 05` | `gAJ` / `gAR` / `gAU` depending on protocol | Module and callable names such as `__builtin__`, `builtins`, `posix` |
| Python pickle (protocol 0) | ASCII opcodes, no `80` header | Plain text if not encoded | Lines such as `cposix\nsystem\n`, `(dp0`, `S'...'` |
| Ruby Marshal | `04 08` | `BAh` | Symbol table (`:` names), class names, `I`, `o`, `;` markers |
| Ruby / generic YAML | `---` document start | Plain text | `!ruby/object:ClassName`, `!!` tags |
| Java / SnakeYAML | `---` document start | Plain text | `!!fully.qualified.ClassName` global tags |
| JSON with type metadata | `{` | Plain text | `$type`, `@class`, `@type`, `$id` / `$values`, `__type` properties |
| MessagePack | `80`–`8F` (fixmap), `DC` / `DD` (array), `C0`–`DF` type bytes | Varies | Usually no type names unless an extension type carries them |
| Java Hessian / Kryo | Implementation-specific headers | Varies | Class names in Hessian; schema-dependent in Kryo |

### Traffic locations that hide serialized data

| Location | Why testers miss it | What to check |
|---|---|---|
| Session cookie | Looks like a random session id | Decode it; Java and PHP session blobs are often whole serialized objects |
| Remember-me / auth token | Assumed to be a signed JWT | Check for non-JWT structure, two-part signed blobs, serialized principals |
| Hidden form field / ViewState | Part of normal page HTML | Baseline its size and prefix across pages and roles |
| JSON field containing a string | Outer format is plain JSON | Decode string fields recursively; nested base64 is a common carrier |
| WebSocket / STOMP / SignalR message | Not in HTTP logs by default | Capture live frames in the browser and inspect binary payloads |
| Queue message (visible via an API or error) | Producer and consumer are different services | Note the consumer's runtime, not just the producer's |
| Cache key value in a shared store | Treated as internal-only | Any write primitive (SSRF, injection, upload) may become a poison primitive |
| File download / export | Treated as a document | Exports are often native serialized graphs re-imported elsewhere |

## Deep-dive: Java native serialization and gadget-chain anatomy

### The stream itself

A Java native stream is a typed, self-describing graph format. Understanding
its layout lets you read a captured blob before reaching for any generator.

| Stream element | Bytes / marker | Meaning |
|---|---|---|
| Stream magic | `AC ED` | Identifies a Java serialization stream |
| Stream version | `00 05` | Protocol version 5; other values mean a different family |
| `TC_OBJECT` | `73` | Start of an object instance |
| `TC_CLASSDESC` | `72` | Class description: name, `serialVersionUID`, field layout |
| `TC_STRING` | `74` | A string value |
| `TC_ARRAY` | `75` | An array value |
| `TC_REFERENCE` | `71` | Back-reference to an earlier handle in the same stream |
| `TC_NULL` | `70` | Null reference |
| `TC_ENDBLOCKDATA` | `78` | End of optional / block data for a class |

Class descriptions appear in the stream in plain text. Extracting the strings
from a decoded blob therefore gives you a free inventory: every class the
sender serialized, its field names and often its `serialVersionUID`. Compare
that inventory with the libraries the application ships before assuming any
chain exists.

### Hooks that fire during reconstruction

| Hook | When it fires | Why it matters |
|---|---|---|
| `readObject` | Per class, during stream reading | Custom logic runs on attacker-set fields before validation |
| `readObjectNoData` | When no field data is present for a class | Edge case in custom deserialization logic |
| `readResolve` | After an object is fully read | Can replace the object with a different one |
| `validateObject` | Via `ObjectInputValidation` registration | Validation callbacks can themselves call application logic |
| `finalize` | At garbage-collection time, unpredictably | Historically abused; timing makes it unreliable as a primary vector |
| `equals` / `hashCode` / `compareTo` | When a deserialized object is placed in a map, set or sorted structure | Often the trigger that starts a chain after parsing finishes |

### Gadget-chain anatomy

Every published Java chain has the same three-part shape. Naming the parts in
a target's own classpath is the whole chain-building skill; the payload is
only the encoding of a path you have already reasoned out.

| Part | Role | What to look for in source / bytecode |
|---|---|---|
| Source (entry gadget) | A hook from the table above that deserialization invokes automatically | `readObject`, `hashCode`, `equals`, `compareTo` implementations that call further methods on field values |
| Bridge gadgets | Intermediate classes that transform one call shape into another | Proxies, comparators, transformers, property getters, lazy maps, functors that invoke a stored callback |
| Sink | The operation that gives impact | Reflective `Method.invoke`, `Templates` / bytecode loading, JNDI `lookup`, script-engine evaluation, file or network access |
| Trigger container | The collection or wrapper that causes the source hook to fire | `HashMap`, `HashSet`, `PriorityQueue`, `BadAttributeValueExpException`-style carriers whose `toString` / hashing path reaches the source |

Established chain families, by shape rather than by payload:

| Family | Bridge idea | Typical sink | Notes |
|---|---|---|---|
| Commons Collections functor chains | `Transformer` objects stored in a lazy or chained map invoke each other in sequence | Reflective invocation, classically ending in runtime command execution | Requires Commons Collections 3.x / early 4.x shapes on the classpath; later versions changed the functor classes |
| Commons BeanUtils chains | Property introspection reads attacker-named properties through getters in priority order | Class-loading or invocation reachable through a getter | Built around `BeanComparator` and property access, so a sorted container is the usual trigger |
| Spring chains | AOP / remoting support classes connect a deserialized object to a naming or invocation call | JNDI lookup or reflective invocation | Depends on which Spring modules are present, not just Spring core |
| JRE-only chains | JDK classes only: RMI / JMX support types and `equals`-driven triggers | RMI / JNDI interaction with an attacker server | No third-party library needed, but strongly JDK-version dependent |
| URLDNS (detection only) | `URL` object inside a `HashMap` resolves its host when hashed | DNS lookup only, no code execution | JDK built-in classes only; the standard safe first proof |

Two hard limits govern every Java chain:

- Classpath reality: a chain is not present because it is famous. It is
  present only if every class in the path is loadable by the consuming JVM,
  at a compatible version, and not excluded by a filter.
- Filter reality: JEP 290 filters and lookahead `ObjectInputStream`
  subclasses can allowlist classes per stream, per class or globally. A
  filter that rejects your detection class but would allow a business class
  is a partial control, and the report should say exactly that.

## Deep-dive: PHP object injection and magic methods

### How property control becomes behaviour

`unserialize()` rebuilds the named class without calling its constructor.
Fields come straight from the string, including values the constructor would
never have allowed. Behaviour arrives later, when a magic method or an
application code path uses those fields.

| Stage | What happens | Tester focus |
|---|---|---|
| Parse | Class is loaded, properties are populated from the string, references (`r:` / `R:`) are resolved | Can you name classes that are not normally reachable? |
| Wake-up | `__wakeup()` (or `__unserialize()` on modern PHP) runs per object | Does it re-derive or overwrite a field you set? Does it trust a field for a path, role or flag? |
| Use | Application code reads properties, compares the object, casts it to string, or calls methods on it | `__toString`, `__get`, `__call`, `__isset` fire here and chain into other objects |
| Destruction | `__destruct()` runs at request end or on garbage collection | File, logging, HTTP-client and database objects with attacker-set fields are the classic end points |

### Chain sources in real PHP applications

| Source of gadgets | Typical useful behaviour | Notes |
|---|---|---|
| The application itself | Destructors and string conversions in app classes touching files, paths or queries | App-specific chains are the norm; read the app's own classes first |
| Framework core classes | ORM, routing, mail, queue and template classes with rich magic methods | Present in almost every install of that framework version |
| Logging / HTTP / filesystem libraries | Objects that write, send or delete using property values at destruction or flush time | Frequent final links because they act without further app code |
| `phar://` metadata | A PHAR archive's metadata is unserialized when file functions touch the archive path | Needs an upload or path-control primitive plus a file operation on the phar path |

Property-count and format details matter when building input by hand:
protected properties are encoded with a null byte, `*`, null byte prefix,
private properties with a null byte, declaring-class name, null byte prefix,
and a length field that disagrees with the actual string content is a parse
error, not a bypass. Historical `__wakeup` bypasses based on property-count
mismatch were version-specific parser bugs (fixed years ago); treat any such
claim as unproven until reproduced on the target's exact PHP version.

## Deep-dive: .NET type handling

### BinaryFormatter-family streams

`BinaryFormatter`, `NetDataContractSerializer` and `SoapFormatter` record
assembly-qualified type names and reconstruct whatever the stream names,
running setters, serialization constructors and callbacks on the way. There
is no safe mode for untrusted input in this family; Microsoft's own guidance
is that `BinaryFormatter` is dangerous and cannot be made secure, and the
type was obsoleted and progressively disabled in modern .NET releases.

| Stream / feature | Marker | Testing note |
|---|---|---|
| BinaryFormatter blob | Base64 beginning `AAEAAAD/////` | Extract readable type names to inventory the graph |
| `ISerializable` constructor | Type implements `GetObjectData` / serialization constructor | That constructor runs during parsing with attacker values |
| `OnDeserializing` / `OnDeserialized` callbacks | Callback attributes on the type | Callbacks are .NET's equivalent of lifecycle hooks |
| Surrogates and binders | Custom `SerializationBinder` | A strict binder that allowlists types is the only mitigating pattern; test whether it rejects an unexpected type |
| Remoting channels | TCP / HTTP channel endpoints in legacy services | Formatter sinks behind remoting are unauthenticated by default in old deployments |

### Json.NET type handling

| `TypeNameHandling` setting | Behaviour | Risk on untrusted JSON |
|---|---|---|
| `None` | No type information read or written | Safe setting; `$type` is ignored as data |
| `Objects` | `$type` honoured for object properties | Attacker chooses the instantiated type |
| `Arrays` | `$type` honoured for array items | Same, through collection elements |
| `Auto` | `$type` honoured when the declared type does not match | Easy to miss in review; still attacker-controlled |
| `All` | `$type` honoured everywhere | Full type control |

Related markers to test in JSON bodies: `$type` (type selection), `$id`,
`$ref` and `$values` (reference and collection preservation that can smuggle
type information), and `__type` in older Microsoft JSON serializers. The
detection test is always the same shape: submit a harmless, known, benign
type name the application would never normally emit, and see whether the
error or the response shows it was instantiated rather than rejected.

Known .NET gadget shapes revolve around types whose setters or callbacks
perform work when populated: data-set types that load embedded XML,
object-building / XAML-adjacent types, identity and claims types with
deferred resolution, and remoting-related types. As with Java, name the
shape and the required type's presence; do not assume a gadget exists
because the formatter is unsafe.

## Deep-dive: Python pickle data flow

Python is not in the original three-stack scope of many test plans, but
pickle-backed cookies, cache entries and queue messages are common in
Python services and in ML tooling, where model and pipeline files are
routinely pickle-based.

### Why pickle is code execution by design

Pickle is a stack-based virtual machine, not a data format. The stream is a
program: opcodes push values, load named callables from modules, call them
and build objects. Unpickling untrusted data is therefore equivalent to
running untrusted code, which is the Python documentation's own warning.

| Opcode / construct | Meaning | Why it matters |
|---|---|---|
| `GLOBAL` (`c`) | Push a named callable / class from a module | Names the callable the stream will use; readable in protocol 0 |
| `STACK_GLOBAL` | Same, with names taken from the stack | Protocol 4 style; hides names from naive string scanning |
| `REDUCE` (`R`) | Call the callable on the stack with the arguments on the stack | The actual invocation step in most exploit-shaped streams |
| `BUILD` (`b`) | Apply a state dict to an object, via `__setstate__` or `__dict__` update | Populates an object without its constructor, like other runtimes |
| `OBJ` / `INST` / `NEWOBJ` | Construct an instance of a class named by the stream | Type control, as in Java / .NET |
| `PERSID` / persistent load | Resolve an external reference through the unpickler | Application-defined resolution can reach files or databases |

### The data flow to trace

| Stage | Question to answer |
|---|---|
| Producer | Who pickles: the web app, a worker, a cache layer, an ML pipeline, a third-party tool? |
| Carrier | Cookie, Redis / memcached entry, message-queue body, shared file, model artefact? |
| Consumer | Which process calls `pickle.loads` / `Unpickler.load`, and with what privileges? |
| Callable surface | Does the application restrict `find_class` on a custom `Unpickler`, or use the default global loader? |
| Adjacent loaders | Same question for `marshal.loads`, `shelve`, `dill.loads`, `yaml.load` without a safe loader, and `jsonpickle` decoding |

Detection signatures: protocol 2+ streams start with `80 02`–`80 05` and
base64 forms commonly start `gAJ`, `gAR` or `gAUS`; protocol 0 streams are
ASCII and often contain readable module paths. A class or callable normally
reduces through `__reduce__` / `__reduce_ex__`, which is the method that
tells pickle how to reconstruct an object — and the method whose return
value (callable plus arguments) defines the call that will happen at load
time. The safe detection proof mirrors other stacks: a stream whose only
effect is a DNS / HTTP callback or a marker, built and verified in a local
interpreter of the same major version first.

Safe patterns to recommend for Python: sign pickle data and verify before
loading if legacy use is unavoidable, override `find_class` with a strict
allowlist of modules and names, and prefer data-only formats (JSON,
MessagePack without custom extension types, schema-defined buffers) for
anything crossing a trust boundary. Loading pickle-based model artefacts
from untrusted sources carries the same risk and should be called out in
ML-heavy estates.

## Deep-dive: Ruby Marshal and friends

Ruby's `Marshal.load` restores objects named by the stream, allocating them
without calling `initialize` and then applying marshalled state, with
`marshal_load` / `Marshal` restore hooks running on the restored objects.
Feeding attacker bytes to `Marshal.load` is the Ruby equivalent of the Java
and pickle cases: type control plus lifecycle hooks.

| Element | Detail |
|---|---|
| Stream header | Bytes `04 08` (Marshal format version 4.8) |
| Base64 form | Commonly begins `BAh` when a Marshal blob is stored in a cookie |
| Type markers | Single-character codes for object (`o`), instance-variable wrapper (`I`), symbol (`:` / `;`), string (`"`), hash (`{`) and others |
| Restore hooks | `marshal_load` on restored objects; application and gem classes with side-effecting restore or accessor logic form the gadget surface |
| Session relevance | Older Rails deployments used Marshal for cookie / session serialization; modern Rails defaults to JSON-based serializers, so finding Marshal implies legacy or custom configuration |
| Adjacent loaders | `YAML.load` (Psych) with `!ruby/object` tags, and `Oj.load` in object mode, give comparable type control and must be inventoried alongside Marshal |

Ruby gadget research established that chains can be assembled from classes
in the standard library and common gems alone, ending in template rendering
or file operations, without any application class being involved. As with
every ecosystem here: verify the exact classes exist in the target's gem
set, prove reachability with a callback-level probe first, and treat a
`Marshal.load` sink on user input as a finding even before a chain is
demonstrated, because the sink itself is the defect.

Other loaders worth one line each in an inventory: Go `encoding/gob` is
type-driven but decodes into an expected type (risk concentrates in
interface fields), Node.js `node-serialize`-style `unserialize` historically
allowed immediate function invocation in JSON payloads, and Rust
`bincode` / serde formats decode into expected types and are not type-
selecting by design. Record which model — type-selecting or
expected-type — each loader in scope follows; that single fact predicts
most of its risk.

## Chain-building methodology (conceptual)

Chains are built by reasoning over code, not by trying payloads until one
works. The method below applies to every ecosystem in this skill.

| Step | Work | Output |
|---|---|---|
| 1. Inventory | List every class / type reachable by the deserializer: classpath jars, Composer packages and autoload map, assemblies, Python modules, Ruby gems | A searchable list of candidate classes with versions |
| 2. Find sources | Grep / decompile for lifecycle hooks: `readObject`, `__destruct`, `__toString`, setters, callbacks, `marshal_load`, `__setstate__`, `__reduce__` | Hook list with the fields each hook trusts |
| 3. Find sinks | Search for reflective invocation, naming lookups, template / script evaluation, file write / delete, HTTP requests built from fields, query construction | Sink list with the argument shape each sink needs |
| 4. Build the call graph | For each hook, note what it calls on which field; for each called method, note whether its receiver or arguments can be another deserialized object | A directed graph from hooks toward sinks |
| 5. Walk backwards | Start at a sink and ask what object state makes it fire with controlled arguments; repeat until you reach a hook deserialization triggers automatically | A candidate path, expressed as nested objects and field values |
| 6. Check constructibility | For every class on the path, confirm it is serializable / loadable by the target format and has no constructor or invariant the stream cannot satisfy | A path that can actually be encoded |
| 7. Build locally | Assemble the object graph in a local harness of the same runtime and library versions; serialize it there | A payload whose shape you have already seen parse |
| 8. Prove in stages | Detection effect first (callback / timing), then the minimum impact the scope allows | Evidence at each stage, with the option to stop after detection |
| 9. Record dead ends | Note paths blocked by filters, missing classes or version differences | Prevents re-testing and sharpens the residual-risk statement |

Judgement rules that keep this work honest:

- A chain that needs a class the target does not ship is not a finding
  about that target; report the sink and the missing precondition instead.
- Public generators encode other people's completed step 5. Use them to
  save time, but verify the encoded path against the target's inventory
  (step 1) before sending anything.
- Prefer the shortest path to a detection effect. Long chains are fragile,
  more likely to crash the target, and add no evidentiary value.
- If source is unavailable, errors are your decompiler: class-not-found,
  type-mismatch and property errors each confirm one step of the graph.

## Per-ecosystem defence tables

### Java

| Control | Concrete form | Residual risk if it is the only control |
|---|---|---|
| Avoid the format | Replace native serialization with JSON / schema-based formats mapped onto expected types | Other endpoints may still accept the native format |
| Class filtering | JEP 290 filter or lookahead stream with a strict allowlist of the exact classes the feature needs | Allowlisted business classes can still carry usable hooks |
| Integrity before parse | HMAC / signature verified before `readObject` is called, key held server-side only | Key disclosure reopens the sink completely |
| Classpath hygiene | Remove unused gadget-rich libraries; patch the ones that remain | App classes alone can still form chains |
| Safer libraries | Prefer data-binding configurations with default typing disabled and explicit allowed subtypes | Misconfiguration quietly re-enables type control |

### PHP

| Control | Concrete form | Residual risk if it is the only control |
|---|---|---|
| Avoid the sink | `json_decode` / JSON APIs instead of `unserialize()` on any user-influenced string | Stored serialized data may still be parsed elsewhere |
| Allowlist classes | `unserialize($data, ['allowed_classes' => [...]])` with the smallest workable list | Allowed classes keep their magic methods |
| Integrity before parse | Sign serialized session / token data and verify before `unserialize()` | Only as strong as key storage and verification order |
| PHAR hygiene | Validate uploads by content, never pass user paths to file functions that resolve `phar://`, disable PHAR parsing where unused | Other wrappers and path tricks may remain |
| Session serializer consistency | One serializer (`php_serialize`) across all apps sharing a session store | A second app with a weaker parser reintroduces the flaw |

### .NET

| Control | Concrete form | Residual risk if it is the only control |
|---|---|---|
| Remove unsafe formatters | No `BinaryFormatter`, `NetDataContractSerializer` or `SoapFormatter` on untrusted data; follow Microsoft's migration guidance | Legacy endpoints and remoting channels are easily forgotten |
| Disable JSON type handling | Json.NET `TypeNameHandling = None`; reject unexpected `$type` properties | A single endpoint set to `Auto` / `All` reopens type control |
| Strict binder where formatters remain | `SerializationBinder` that allowlists exact types and rejects everything else | Binder bugs or broad entries weaken it silently |
| ViewState hygiene | MAC enabled, strong per-application `machineKey`, never a published or default key | Key exposure converts directly into forgery |
| Expected-type serializers | `DataContractSerializer` / `XmlSerializer` with narrow known-type lists | Broad known-type lists approximate the unsafe formatters |

### Python

| Control | Concrete form | Residual risk if it is the only control |
|---|---|---|
| Avoid pickle across trust boundaries | JSON / MessagePack / schema buffers for cookies, queues and cache values | Internal pickle use remains reachable via any write primitive |
| Restricted unpickler | Subclass `Unpickler`, override `find_class` with an exact module-and-name allowlist | An allowlisted callable can still be dangerous |
| Integrity before load | Sign pickle payloads server-side and verify before `pickle.loads` | Key disclosure reopens it; does not help for third-party artefacts |
| Safe YAML | `yaml.safe_load` or a loader with an explicit tag allowlist | Other loaders (`marshal`, `dill`, `shelve`) bypass the policy |
| Artefact provenance | Only load pickle-based model files from trusted, verified sources | Supply-chain substitution defeats provenance-free loading |

### Ruby

| Control | Concrete form | Residual risk if it is the only control |
|---|---|---|
| Avoid Marshal on input | JSON session / message formats; never `Marshal.load` on cookie or request data | Legacy code paths and gems may still call it |
| Safe YAML | Psych safe loading with an explicit permitted-class list | `Oj` object mode and other loaders sit outside the policy |
| Integrity before load | Signed / encrypted cookie stores with server-side keys, verified before any restore | Key exposure reopens every loader behind it |
| Gem hygiene | Remove unused gems; the gadget surface is the installed gem set | Stdlib-only chains mean hygiene reduces, not eliminates, risk |

### Cross-ecosystem controls that always apply

| Control | Why it applies everywhere |
|---|---|
| Verify integrity before parsing, in that order | A signature checked after reconstruction protects nothing |
| Treat stored data as untrusted on read | Queues, caches and session stores are written by the weakest producer |
| Log and alert on parse failures with class names | Unknown-class errors are an early, cheap attack signal |
| Keep deserialization out of unauthenticated reach where possible | Authentication does not fix the sink, but it shrinks the attacker set |
| Test the fix with the original payload | A remediation claim without a re-test is an assumption |


## Worked walkthrough

End-to-end authorised lab example: fingerprint an opaque blob,
refuse the native-deserialization path, and prove the safe
replacement — HMAC-verified JSON — with tester-owned data only. No
gadget chain is built and no application is attacked.

> [!CAUTION]
> Lab data only. The blob below is a harmless marker used to show
> format fingerprinting; never feed untrusted native-serialized
> data to a real deserializer to "see what happens".

### Step 1 — Record scope

| Field | Lab value |
|---|---|
| Target | Synthetic blob and lab JSON payload |
| Prohibited | Deserializing untrusted native formats; gadget construction |
| Pass condition | Format identified by magic bytes; tampered JSON rejected |

### Step 2 — Fingerprint, then verify-then-parse

Save as `lab_deser.py`:

```python
#!/usr/bin/env python3
"""Fingerprint a blob; accept only HMAC-verified JSON state."""
import base64
import hashlib
import hmac
import json

MAGIC = {bytes.fromhex("aced0005"): "Java native serialization stream"}

def fingerprint(blob):
    for magic, name in MAGIC.items():
        if blob.startswith(magic):
            return name
    return "unknown format"

def sign(key, payload):
    return hmac.new(key, payload, hashlib.sha256).hexdigest()

def load_state(key, payload, signature):
    if not hmac.compare_digest(sign(key, payload), signature):
        raise ValueError("integrity check failed: refuse to parse")
    return json.loads(payload)

if __name__ == "__main__":
    blob = base64.b64decode("rO0ABXQABHRlc3Q=")  # harmless lab marker
    print("blob format:", fingerprint(blob))
    print("decision: do not deserialize native format from untrusted source")
    key = b"lab-only-key"
    payload = b'{"role": "viewer"}'
    print("verified state:", load_state(key, payload, sign(key, payload)))
    try:
        load_state(key, b'{"role": "admin"}', sign(key, payload))
    except ValueError as exc:
        print("tampered state rejected:", exc)
```

```bash
python3 -m py_compile lab_deser.py
python3 lab_deser.py
```

Expected output:

```text
blob format: Java native serialization stream
decision: do not deserialize native format from untrusted source
verified state: {'role': 'viewer'}
tampered state rejected: integrity check failed: refuse to parse
```

### Step 3 — Findings and closure

| Evidence | Finding | Path |
|---|---|---|
| Blob magic bytes `ac ed 00 05` identify a Java native stream | Format identification needs no deserialization | Fingerprint first; identify the consuming deserializer by name before any proof |
| Tampered JSON failed HMAC verification before parsing | Integrity checking before parsing removes the tamper path | Data-only format plus schema validation; sign state that must round-trip |

Record blob hash, fingerprint method and decision in evidence;
delete lab files; and state plainly what was not tested. Detection
proof precedes any code-execution proof, which stays at the
scope-agreed minimal marker.

## Sources & references

> **How to read this list:** vendor and standards text governs what a
> deserializer actually does; OWASP and CWE govern classification and
> defence priority. Where a blog or tool README disagrees with the
> language vendor, the vendor wins and the disagreement is a finding
> about the tool, not about the language.

| Source | What it establishes here | URL |
|---|---|---|
| OWASP Cheat Sheet Series, *Deserialization* | Language-by-language safe-deserialization guidance: PHP `unserialize()` review, Python `pickle` and unsafe YAML loaders, Java serialization filters and class allowlists | https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html |
| OWASP Top 10:2025, *A08 Software or Data Integrity Failures* | Current category placement; names CWE-502 among its notable CWEs and gives an insecure-deserialization scenario | https://top10.owasp.org/2025/A08_2025-Software_or_Data_Integrity_Failures/ |
| MITRE CWE-502, *Deserialization of Untrusted Data* | Weakness definition, consequences (data modification, unexpected state, resource consumption, context-dependent impact) and mitigations including signing/sealing and populating a new validated object | https://cwe.mitre.org/data/definitions/502.html |
| Python documentation, *pickle — Python object serialization* | Vendor warning in plain terms: pickle is not secure, malicious pickle data can execute arbitrary code during unpickling, never unpickle untrusted or tampered data; consider HMAC signing or JSON | https://docs.python.org/release/3.14.3/library/pickle.html#module-pickle |
| Microsoft Learn, *Deserialization risks in use of BinaryFormatter and related types* | `BinaryFormatter` is dangerous, insecure and cannot be made secure; `Deserialize` on untrusted input is never safe; from .NET 9 the in-box implementation throws on use | https://learn.microsoft.com/en-us/dotnet/standard/serialization/binaryformatter-security-guide |
| PHP Manual, *unserialize* | Do not pass untrusted user input to `unserialize()` regardless of `allowed_classes`; object instantiation and autoloading can load and execute code; prefer JSON, or HMAC-validate externally stored data | https://www.php.net/unserialize |
| Oracle Java documentation, *Serialization Filtering* | Serialization filters screen classes before deserialization and bound graph size/complexity (JEP 290, JEP 415); filtering is **not** enabled by default and must be configured via `jdk.serialFilter` or `ObjectInputFilter` | https://docs.oracle.com/en/java/javase/25/core/java-serialization-filters.html |
| Ruby documentation, *security* (`Marshal.load`) | Never use `Marshal.load` on untrusted or user-supplied data; it can deserialize almost any Ruby object and craft payloads that execute code shortly after deserialization; use JSON for primitive types | https://ruby-doc.org/4.0.6/security/security_rdoc.html |
| CISA Known Exploited Vulnerabilities Catalog (alerts index) | Exploitation-status evidence for prioritising a confirmed deserialization sink; KEV listing is evidence of active exploitation, not a severity score by itself | https://www.cisa.gov/known-exploited-vulnerabilities-catalog |

Notes on using these sources in a report:

- Cite the vendor page for the exact runtime in scope, with version.
  A Python 3.14 pickle warning does not prove a Java filter state.
- Cite OWASP A08:2025 for category, CWE-502 for weakness identity,
  and keep the two separate: a category is not a root cause.
- Treat "filter present" claims as unproven until the filter pattern,
  its placement (JVM-wide versus stream-specific) and a rejected-class
  test are all in evidence; Oracle states filtering is off by default.
- Treat `allowed_classes`, binders and allowlists as risk reduction,
  not as permission to deserialize untrusted input: PHP and Microsoft
  both warn against the untrusted-input pattern itself.
- Record the date each source was checked. Top 10 editions, KEV
  entries and runtime deprecations move; a stale citation can quietly
  turn a correct finding into a wrong remediation instruction.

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-deserialization - payload factory and detector.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_deserialization.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py deserialization --help
```

Sinopsis: `usage: offensive_deserialization [-h] [--detect DETECT] [--build {all,pickle,php,java,dotnet}] [--cmd CMD] [--gadget GADGET] [--send SEND] [--header HEADER] [--raw] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py deserialization --detect 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py deserialization --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--detect DETECT` | blob atau @file untuk dideteksi |
| `--build {all,pickle,php,java,dotnet}` | — |
| `--cmd CMD` | — |
| `--gadget GADGET` | — |
| `--send SEND` | URL dengan FUZZ |
| `--header HEADER` | kirim lewat header ini, bukan URL |
| `--raw` | — |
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
