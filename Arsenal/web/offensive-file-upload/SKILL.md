---
name: offensive-file-upload
description: Tests file upload features for extension bypass, polyglot and content-type abuse, and webshell risk in authorized assessments; use when an application accepts user-supplied files.
---

# File Upload Attacks
Systematic, authorized testing of file upload features for validation bypass, unsafe storage, and code-execution risk.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

File upload is one of the highest-impact web features to test because it
sits at the boundary between untrusted input and server-side storage,
processing, and sometimes execution. A single weak check can turn an
avatar upload, a document portal, a bulk import, or an attachment flow
into stored cross-site scripting, server-side code execution, path
traversal, denial of service, or malware distribution to other users.

This skill covers the full upload attack surface in a disciplined order:

- How the application decides what a file is: filename, extension,
  Content-Type header, magic bytes, and parsed content.
- Where the file lands: web-accessible directory, object storage,
  temporary folder, processing queue, or archive extraction path.
- What happens next: image re-encoding, document conversion, virus
  scanning, thumbnail generation, indexing, and preview rendering.
- Who can reach the stored file afterwards, and under what content
  type and content disposition the server returns it.

> **The principle:** The goal is proof at the smallest safe scale. A harmless marker file that executes a benign identifier, a polyglot that renders differently in two parsers, or a stored file served with the wrong content type is enough to establish a finding. Destructive payloads, persistence, and data access beyond the agreed proof are out of scope for this skill.

Key concepts to hold throughout:

- Client-side checks are not security controls. Anything enforced only
  in the browser can be bypassed by sending the request directly.
- Extension, MIME type, and content are three separate claims about a
  file. A robust upload pipeline verifies all three consistently.
- Storage location decides impact. The same file is low risk in an
  isolated bucket with forced download and critical in a web root
  that the application server executes.
- Processing pipelines are part of the attack surface. Converters,
  image libraries, archive extractors, and antivirus engines have
  their own parser bugs and their own trust assumptions.

## When to use

Use this skill when any of the following is true in an authorized test:

- The application accepts files through a form, API, drag-and-drop
  widget, chunked uploader, or resumable upload endpoint.
- Users can set or change an avatar, cover image, attachment,
  certificate, invoice, spreadsheet, or media file.
- An import feature accepts CSV, XLSX, JSON, XML, ZIP, or archives.
- Uploaded files are later displayed, downloaded, previewed, shared,
  embedded, or processed by a worker or a third-party service.
- Code review shows upload handling, multipart parsing, image
  processing, or storage configuration in scope.
- A previous finding mentions unrestricted upload, stored XSS via
  files, or suspicious files already present in an upload directory.

Do not use this skill when:

- There is no file acceptance feature in the agreed scope.
- The target is a pure static host with no server-side handling.
- Testing would require uploading real malware to a shared or
  production environment without explicit written agreement.
- The engagement forbids active upload testing; in that case limit
  work to code and configuration review and record that limitation.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the following in the working notes. No record means no upload, no bypass attempt, and no retrieval test.

| Item | What to record |
|---|---|
| Target | Base URL, upload endpoint paths, storage hostnames |
| Scope | In-scope hosts, accounts, roles, and file categories |
| Permission | Who authorized the test, date, and reference or ticket |
| Environment | Production, staging, or isolated lab; data sensitivity |
| Allowed proofs | Marker execution, metadata read, or display-only |
| Forbidden actions | Persistence, data exfiltration, destructive files |
| Cleanup plan | How test files will be listed and removed afterwards |
| Rate and size limits | Maximum file size and request rate agreed |

Authorization rules for this skill:

- Test only with accounts and roles named in the scope. If upload is
  restricted to a privileged role, use only a provided test account
  for that role; do not escalate to obtain upload access.
- Agree the proof ceiling in advance. The default ceiling is a benign
  marker: a file that, if executed, returns a fixed harmless string
  or a unique identifier and nothing else.
- Never upload real malware, credential stealers, or destructive
  scripts. Lab samples for scanner testing require a separate,
  explicit agreement and an isolated environment.
- Treat other users' uploaded files as out of scope data. Do not
  download, open, or enumerate them beyond what the proof requires.
- If an uploaded test file is unexpectedly reachable by the public
  internet, note the exposure, complete the minimal proof, and move
  to cleanup and reporting without expanding access.
- Stop and re-confirm scope if the upload path leads to a different
  host, bucket, tenant, or internal service than the one recorded.

## Workflow

```mermaid
flowchart LR
    A["1 · Map the upload surface"] --> B["2 · Characterize validation"] --> C["3 · Extension and naming tests"] --> D["4 · Content and polyglot tests"] --> E["5 · Storage and retrieval tests"] --> F["6 · Processing pipeline tests"] --> G["7 · Webshell risk proof (methodology level)"] --> H["8 · Cleanup and verification"]
```

### Phase 1 - Map the upload surface

1. Enumerate every upload entry point: forms, API endpoints, profile
   editors, chat attachments, import wizards, and admin panels.
2. Record for each entry point the HTTP method, parameter name,
   authentication required, role required, and size limits shown.
3. Capture a baseline legitimate upload for each file category the
   feature claims to support, using a small valid file.
4. Note the full response: status code, returned URL or file ID,
   renamed filename, error messages, and any asynchronous job ID.
5. Retrieve the stored file and record how it is served: final URL,
   Content-Type, Content-Disposition, cache headers, and whether
   authentication is required to fetch it.
6. Identify the storage model: same-origin web root, separate upload
   subdomain, object storage bucket, CDN path, or database blob.

### Phase 2 - Characterize validation

1. Change one variable at a time from the baseline: extension only,
   Content-Type only, magic bytes only, filename only, size only.
2. Record for each variation whether it was accepted, rejected,
   renamed, re-encoded, quarantined, or silently stripped.
3. Distinguish where rejection happens: browser script, reverse
   proxy or WAF, application code, storage layer, or scanner.
4. Test empty files, files with no extension, very long filenames,
   duplicate uploads of the same name, and concurrent uploads.
5. Observe timing: an upload that returns slowly or via a delayed
   job suggests scanning or conversion in a processing pipeline.
6. Build a validation matrix per endpoint before attempting bypass;
   bypass attempts without a baseline produce uninterpretable noise.

### Phase 3 - Extension and naming tests

1. Work through the extension variant table in Techniques, one
   family at a time, starting with case and separator variations.
2. For each accepted variant, retrieve the file and check whether
   the server executes it, serves it as code, or serves it inert.
3. Test filename handling separately: path separators, dot segments,
   trailing dots and spaces, Unicode normalization, and null-like
   truncation behaviours where the stack historically supports them.
4. Test overwrite behaviour: upload the same name twice and check
   whether the second file replaces, versions, or is rejected.
5. Test predictable naming: sequential IDs, timestamps, original
   names preserved, and whether another user's file can be guessed.
6. Record the exact stored name and path for every accepted test.

### Phase 4 - Content and polyglot tests

1. Send files whose extension, declared type, and actual content
   disagree, and observe which claim the server trusts.
2. Test image files with appended or embedded secondary content in
   metadata fields and trailing data, at marker level only.
3. Test archive uploads for extraction behaviour: nested archives,
   path entries inside the archive, symlinks, and large ratios.
4. Test structured formats the feature accepts (SVG, HTML, XML,
   office documents) for active content handling on retrieval.
5. Test parser differentials: a file that one component treats as
   an image and another component treats as markup or code.
6. For every polyglot, verify both interpretations with harmless
   markers; never rely on a scanner verdict alone as proof.

### Phase 5 - Storage and retrieval tests

1. Request the stored file with and without authentication, with a
   different test account, and with no cookies, to test access control.
2. Check whether the response content type can be influenced by the
   filename, an extension, or a query parameter.
3. Check for content sniffing risk: files served without a
   nosniff header from an origin that also serves the application.
4. Test direct access versus mediated access: does the application
   check authorization per download, or is the storage URL enough?
5. Test range, preview, thumbnail, and conversion endpoints for the
   same file; each is a separate retrieval path with separate checks.
6. Note caching: whether CDNs or browsers cache the file beyond the
   application's intended audience or retention period.

### Phase 6 - Processing pipeline tests

1. Identify processors: image resizer, thumbnailer, document
   converter, media transcoder, antivirus, and text indexer.
2. Submit boundary files for each processor: minimal valid file,
   truncated file, oversized dimensions, and malformed headers.
3. Watch for server-side request behaviour only where the rules of
   engagement allow out-of-band confirmation and the target of any
   callback is infrastructure the tester controls.
4. Test decompression limits with a small archive that expands
   disproportionately, only if denial-of-service testing is in scope.
5. Record processor error messages; they often disclose library
   names, versions, internal paths, and temporary directories.

### Phase 7 - Webshell risk proof (methodology level)

1. Only if earlier phases show an executable extension or an
   executable storage location, attempt the agreed benign proof.
2. The proof file contains the minimum logic needed to return a
   fixed marker string or evaluate a harmless arithmetic expression
   whose result is unpredictable enough to prove execution.
3. Request the file once, capture the marker response as evidence,
   and record the exact URL, time, and account used.
4. Do not use the proof to list directories, read configuration,
   access credentials, or run further commands; that expansion
   belongs to a separately authorized post-exploitation scope.
5. If the file does not execute, record that result; an upload that
   is accepted but never executed is a storage finding, not RCE.
6. Proceed immediately to cleanup once the proof is captured.

### Phase 8 - Cleanup and verification

1. Delete every test file through the application's own delete
   function where one exists, and verify deletion by re-requesting.
2. List any test files that cannot be deleted and hand the exact
   paths to the client in the report as a cleanup action for them.
3. Re-run one baseline legitimate upload to confirm the feature
   still works after testing.
4. Confirm no test file remains publicly reachable; if one does,
   escalate that fact in the report rather than testing further.

## Techniques

### Extension bypass variants

| Variant | Example pattern | Condition that enables it | Signal of success |
|---|---|---|---|
| Case variation | file.PhP, file.pHp | Case-sensitive blocklist, case-insensitive filesystem or server | Accepted and stored with mixed case intact |
| Double extension | file.php.jpg | Only final extension checked; server maps inner extension | Stored name keeps both extensions; execution on retrieval |
| Trailing extension | file.jpg.php | Only first extension checked by validator | Accepted as image, stored as code type |
| Null-byte style truncation | Legacy stacks only | Old runtime or library truncates name at null | Historical; note stack version if observed |
| Trailing dot or space | file.php. / file.php(space) | Windows-style name normalization strips suffix | Stored name loses trailing character |
| Semicolon separator | file.php;.jpg | Some servlet containers parse path parameters | Server resolves inner extension |
| Alternate executable extension | .phtml, .php5, .phar, .shtml, .cgi, .pl, .asp, .aspx, .jsp, .jspx, .cfm | Blocklist covers only the most common extension | Alternate type accepted and handled by server |
| Short extension | .php3, .php4, .php7 | Handler maps versioned extensions | Same as above |
| Non-code dangerous type | .svg, .html, .htm, .xml, .xsl | Validator blocks code but allows active content | File served and script context executes in browser |
| Config file type | .htaccess style, web.config style | Upload directory honours per-directory config | Later uploads or requests change handler behaviour |
| Archive extension | .zip, .tar, .gz, .7z, .rar | Archive auto-extracted on upload or on access | Extracted inner files appear in storage |
| No extension | filename with no dot | Validator requires an extension match loosely | File stored; server guesses type on serve |
| Double dot | file..php | Naive string replace removes one occurrence | Stored name collapses to single dot form |

### Content-Type and MIME confusion

| Technique | How it works | What to observe | Edge case |
|---|---|---|---|
| Declared type spoof | Set multipart Content-Type to an allowed type while body is different | Whether server trusts the header over content | Some frameworks ignore the part header entirely |
| Magic-byte spoof | Prepend allowed file signature to a different payload | Whether only the first bytes are inspected | Re-encoding destroys appended content but keeps header |
| Extension-content mismatch | Valid image bytes with a code extension, and the reverse | Which claim wins at storage and at serve time | Servers that sniff on serve reintroduce risk |
| Charset confusion | Declare an unusual charset for text-based uploads | Whether preview renders content as markup | Matters most for SVG, HTML, and plain text |
| Multipart boundary tricks | Duplicate filename fields, mixed parameter order | Which value the framework binds | Frameworks differ: first wins vs last wins |
| Filename in Content-Disposition | Crafted disposition filename vs separate name field | Which name is persisted | Mismatch can hide the true stored extension |
| Empty Content-Type | Omit the part content type | Default handling: reject, guess, or accept | Guessing on serve is the risky outcome |

### Filename and path handling

| Issue | Test idea | Risk if present | Signal |
|---|---|---|---|
| Path traversal in name | Name containing ../ segments | File written outside upload directory | File appears at an unexpected path or error reveals path |
| Absolute path | Name that is a full local path | Overwrite of application or config files | Stored path equals supplied path |
| Separator confusion | Mixed forward and back slashes | Filter checks one separator only | Traversal succeeds with the other separator |
| Unicode normalization | Overlong or compatibility characters | Filter and filesystem normalize differently | Stored name differs from displayed name |
| Reserved names | OS device or reserved names | Write failures or unexpected handling | Errors, hangs, or silent rename |
| Long name truncation | Name near filesystem limits | Extension silently dropped or changed | Stored name is a truncated form |
| Overwrite | Same name uploaded by two users | One user replaces another user's file | Second fetch returns second content |
| Predictable storage name | Timestamp or sequence based names | Guessing other users' file URLs | Pattern confirmed across own uploads |

### Polyglot and dual-use files

| Polyglot type | Construction idea | First parser sees | Second parser sees |
|---|---|---|---|
| Image plus markup | Valid image header with markup in comment or trailing data | Image | HTML when sniffed or served as text |
| Image plus script marker | Image with a benign marker string in metadata | Image | Marker proves content survives re-encoding or not |
| GIF plus archive | File valid as both image and archive format | Image | Archive listing shows entries |
| PDF plus HTML | Document that browsers may render either way | PDF | Markup in some viewers |
| SVG with active content | Vector image containing script or external reference | Image | Script execution or external fetch on render |
| Office document with macros | Document format that supports embedded logic | Document | Macro warning or execution in desktop apps |
| CSV with formula cells | Spreadsheet starting cells with formula syntax | Data import | Formula evaluation when opened in a spreadsheet |
| Archive with traversal entries | ZIP entries containing ../ paths | Archive | Files written outside extraction directory |
| Archive with symlink entries | ZIP or TAR entries that are links | Archive | Extractor follows link on write or read |
| Nested archive | Archive inside archive | Single file | Recursive extraction multiplies content |

Polyglot testing rules:

- Build polyglots from valid files of the allowed type and add the
  smallest possible marker; malformed files only test error handling.
- Verify what the application does to the file: if it re-encodes
  images, most embedded content is stripped and the risk drops.
- A polyglot is a finding only when both interpretations are shown:
  accepted as type A and actually treated as type B somewhere real.
- Record the exact byte construction in the evidence so the client
  can reproduce without needing the tester's local files.

### Active content formats

| Format | Active behaviour to test | Safe marker approach | Notes |
|---|---|---|---|
| SVG | Script elements, event handlers, external references | Harmless element that changes a label text | Serving SVG from the app origin is the key risk factor |
| HTML / HTM | Full markup upload | Static page with a unique marker heading | Dangerous when served inline from a trusted origin |
| XML / XSL | Entity expansion and stylesheet transforms | Benign entity that expands to a marker word | Overlaps with XXE testing; coordinate scope |
| PDF | Embedded JavaScript, launch actions, external links | Document with a visible marker and no script first | Viewer behaviour varies; server-side rendering differs |
| PostScript / EPS | Programmable page description | Minimal valid file only | Risk concentrates in converter pipelines |
| Markdown / rich text | Raw HTML passthrough on render | Marker emphasis that only renders as HTML if passed through | Often an upload-adjacent preview issue |
| EML / MSG | Message files rendered by webmail previews | Plain message with marker subject | Preview rendering is the execution context |

### Archive and extraction attacks

| Variant | Condition | Impact if unhandled | Detection signal |
|---|---|---|---|
| Zip slip traversal | Extractor joins entry names to a base path without checks | Arbitrary file write within process permissions | Marker file lands outside the extraction folder |
| Symlink following | Extractor preserves links then writes through them | Write or read outside intended directory | Linked marker resolves outside the folder |
| Decompression bomb | Small archive expands to very large output | Disk or memory exhaustion | Expansion ratio and processor resource use |
| Nested bomb | Many layers of small archives | CPU exhaustion in recursive scanners | Processing time grows sharply per layer |
| Entry count flood | Archive with very many small entries | Inode or listing exhaustion | Extraction slows or fails partway |
| Duplicate entry names | Two entries with the same path | Last-wins overwrite inside extraction | Final content equals the second entry |
| Absolute entry paths | Entries beginning with a root path | Write to absolute location | Marker at absolute path in a lab environment |
| Encrypted archive | Password-protected entries | Scanner cannot inspect content | Scanner passes what it cannot read |

### Storage and serving weaknesses

| Weakness | Why it matters | How to confirm |
|---|---|---|
| Web-accessible upload directory | Uploaded code may be executed by the server | Benign marker file requested directly returns output |
| Execution enabled in upload folder | Per-directory config allows handlers | Same proof as above, plus config review |
| Original filename preserved | Attacker controls extension and path fully | Stored name matches supplied name exactly |
| Missing authorization on download | Anyone with the URL reads the file | Unauthenticated request returns the file |
| Guessable file URLs | Enumeration of other uploads | Pattern in own file IDs predicts neighbours |
| Wrong serve Content-Type | Code or markup served as trusted type | Response header differs from safe expectation |
| Missing nosniff header | Browser sniffs content as HTML | Legacy behaviour; still relevant for old clients |
| Inline disposition for user files | Browser renders instead of downloading | Content-Disposition absent or inline |
| Public bucket policy | Storage readable by anyone | Direct bucket URL works without credentials |
| Long-lived signed URLs | Leaked URL works for months | Expiry value in the signed parameters |
| CDN caching of private files | Private upload cached at edge | Cache headers show shared caching on a private file |

### Processing and race conditions

| Technique | Idea | Window | Signal |
|---|---|---|---|
| Upload-then-access race | Request the file during scanning or before move to quarantine | Between write and validation completing | File reachable before the verdict arrives |
| Temporary file guessing | Predict temp names used during processing | While conversion runs | Temp file served or listed in errors |
| Replace during processing | Upload same name twice while first is processed | Processor reads the second version | Output corresponds to the second file |
| Slow upload holding | Very slow multipart body keeps temp file alive | Duration of the upload | Temp storage growth or timeouts |
| Chunked upload assembly | Manipulate chunk order or final assembly step | Resumable upload flows | Assembled file differs from any single chunk set |
| Double-submit import | Submit the same import job twice concurrently | Job-based imports | Duplicate records or overwritten outputs |

### Scanner and validation evasion (assessment view)

| Control | What testers check | Weak pattern | Strong pattern |
|---|---|---|---|
| Antivirus scan | Whether unscannable or oversized files are passed | Fail-open on error or timeout | Fail-closed with quarantine |
| Size limit | Enforced before, during, or after full upload | Checked only after storing | Enforced at proxy and app layers |
| Image re-encoding | Whether uploads are re-rendered from pixels | Metadata-only check | Full decode and re-encode |
| Allowlist | Whether only named types pass | Blocklist of bad types | Short allowlist of business types |
| Random renaming | Whether stored names are unpredictable | Original or hashed-content names | Random ID plus server-side mapping |
| Extension stripping | Whether dangerous parts are removed | Single-pass replace | Parse, validate, then rebuild the name |

## Tooling

| Tool | Role in this skill |
|---|---|
| Browser with developer tools | Baseline uploads, inspecting forms, observing storage URLs and response headers |
| Burp Suite via Burp MCP | Intercepting and replaying multipart requests, mutating filename, extension, and part headers one variable at a time, and recording request/response evidence |
| Terminal with curl | Scripted upload variations, unauthenticated retrieval checks, and header inspection |
| Text editor / hex viewer | Building minimal test files, inspecting magic bytes, and constructing polyglot markers byte-precisely |
| Python interpreter | Generating structured test files (images, archives, documents) with controlled metadata and entry names |
| Image tools (for example ImageMagick identify) | Verifying that a crafted image is genuinely valid and checking what re-encoding changed |
| Archive tools (zip, tar, unzip -l) | Building archives with crafted entry names and verifying extraction listings |
| Hash utilities (sha256sum) | Proving file identity before upload and after retrieval, and evidencing overwrite |
| HTTP header inspection (curl -I, browser network panel) | Confirming Content-Type, Content-Disposition, and cache behaviour on retrieval |

Tooling notes:

- Keep a dedicated test-file directory for the engagement with one
  file per test case, named after the case, so evidence maps cleanly.
- Generate test files locally; never download sample webshells or
  malware packs onto the target or the test machine for this skill.
- Use Burp Repeater-style replay for single-variable changes; use a
  script only when a matrix is too large to run by hand, and keep
  the script's request rate inside the agreed limits.
- Record tool versions when a result depends on parser behaviour;
  image and archive library versions change polyglot outcomes.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format.

Evidence (collect for each case):

- The exact request sent: method, path, part names, filename,
  declared Content-Type, and file size and hash.
- The exact response: status, returned file ID or URL, stored name.
- Retrieval evidence: URL requested, authentication state, response
  headers, and the marker output or file hash returned.
- Screenshots or saved responses for execution proofs, with time,
  account, and target host visible.
- The validation matrix row that the case belongs to, so accepted
  and rejected variants can be compared side by side.
- Cleanup evidence: deletion response or re-request showing the
  test file is gone.

Finding (state clearly):

- Which check failed or was missing: extension, content, storage,
  authorization, serving, or processing.
- The concrete impact at the proven level: for example, a file with
  an executable extension was stored in a web-accessible folder and
  executed a benign marker when requested.
- Preconditions: role required, file category, and any user
  interaction needed for stored-content findings.
- Severity reasoning tied to storage location and reachability,
  not to hypothetical payload power beyond the proof.

Path (show the chain):

- Entry point -> validation gap -> storage location -> retrieval
  or execution step -> observed result.
- Example shape: avatar upload -> double extension accepted ->
  file stored under the web root with inner extension intact ->
  direct request executed the marker -> code execution in the
  context of the web server account, at proof level.

Reporting rules:

- Separate "accepted but inert" from "accepted and executed";
  they are different severities and different fixes.
- Include at least one rejected control case in the report so the
  client can see what correct validation looks like on their system.
- List every test file left behind, with its path, if cleanup via
  the application was not possible.
- Never attach a working proof file with more capability than the
  agreed marker; describe construction instead when in doubt.

## Defence notes

> [!TIP]
> Effective defences combine several layers; no single check suffices.

| Layer | Defensive practice |
|---|---|
| Allowlist | Accept only file types the business feature genuinely needs |
| Content verification | Inspect magic bytes and fully parse the file; do not trust headers or extensions |
| Re-encoding | Re-render images and documents from decoded content to strip embedded payloads |
| Renaming | Store under a random server-generated name; keep the original name as metadata only |
| Storage isolation | Store uploads outside the web root or in a separate bucket and origin |
| No execution | Disable script handlers and per-directory config overrides in upload locations |
| Serving controls | Serve with a safe Content-Type, Content-Disposition attachment where suitable, and nosniff |
| Authorization | Check per-file access rights on every download, preview, and thumbnail request |
| Scanning | Scan with antivirus and content checks, failing closed into quarantine on errors |
| Limits | Enforce size, count, dimension, and decompression limits at several layers |
| Archive handling | Extract in a sandbox, reject traversal and link entries, cap total expanded size |
| Logging | Log uploader, hash, verdicts, and storage path for every file for later hunting |

Additional notes for defenders:

- Treat SVG and HTML as active content, not images or documents;
  sanitize SVG or serve it with a non-rendering disposition.
- Apply the same validation to every entry point, including APIs,
  mobile backends, admin imports, and resumable upload completion.
- Validate again after any transformation: a converter output file
  deserves the same scrutiny as the original upload.
- Review storage bucket policies and CDN behaviour whenever the
  application changes; upload findings often live in configuration.
- Keep upload directories out of backups and code deployments so a
  stored file cannot reappear after remediation.

## Common mistakes

| Mistake | Why it weakens the test | Better approach |
|---|---|---|
| Testing only the main form | APIs and mobile endpoints often validate less | Map every entry point first |
| Changing several variables at once | Results cannot be attributed to one gap | One variable per request, matrix first |
| Assuming rejection in UI means rejection on server | Client checks are bypassable | Replay the request directly without the browser |
| Using a destructive or full-featured proof file | Exceeds proof ceiling and creates risk | Benign marker only, captured once |
| Claiming RCE from acceptance alone | Stored does not mean executed | Prove execution or report storage risk only |
| Ignoring retrieval headers | Impact often lives in serving, not upload | Always record serve Content-Type and disposition |
| Forgetting other retrieval paths | Previews and thumbnails bypass download checks | Test every path that returns the file |
| Skipping access-control checks on files | Private uploads may be world-readable | Fetch with other accounts and no session |
| Leaving test files behind | Pollutes the target and may be abused | Delete and verify, or list leftovers in the report |
| Testing archives without scope for DoS | Bombs can harm shared environments | Confirm denial-of-service scope before ratio tests |
| Reporting scanner evasion without proof | A pass verdict is not user impact | Show what the unscanned file actually does |
| Re-testing after a fix with new accounts | Breaks comparability | Reuse the same accounts, files, and matrix |

## Validation-layer taxonomy

An upload pipeline is not one check. It is a chain of independent
decisions made by different components, often at different times,
and a finding exists wherever two components in the chain disagree
about what the file is. Test each layer in isolation before chaining
them; a bypass that works at one layer but is stopped at the next is
still evidence about that layer, and it becomes exploitable the day
the downstream layer is reconfigured.

### The eight layers, in request order

| # | Layer | Where it runs | What it actually inspects | Typical failure mode |
|---|---|---|---|---|
| 0 | Client-side validation | Browser JavaScript, HTML `accept` attribute | Filename string and browser-reported MIME type | Treated as a security control; bypassed by replaying the request directly |
| 1 | Edge / WAF / reverse proxy | CDN rule, ModSecurity-style ruleset, proxy body filter | Raw multipart body, part headers, filename bytes | Rules match on one representation; the origin parses another |
| 2 | Framework multipart parser | Servlet, PHP SAPI, Express/multer, Django, Rails, ASP.NET | Boundaries, part names, `filename`, part `Content-Type` | Duplicate parts, missing fields, or odd encodings bind differently than the validator expects |
| 3 | Application extension check | Application code | Filename suffix, sometimes the whole name | Blocklist instead of allowlist; checks a different suffix than the server later uses |
| 4 | Application MIME check | Application code, sometimes a sniffing library | Declared `Content-Type`, or type guessed from bytes | Trusts the client-declared header; or sniffs only the first bytes |
| 5 | Content inspection | Magic-byte check, full parser, image decoder, AV engine | File bytes, structure, metadata, embedded content | Checks only a signature prefix; parser accepts files the validator rejected and vice versa |
| 6 | Transformation | Image re-encoder, thumbnailer, document converter, archive extractor | Decoded content, then writes a new file | Output keeps attacker-controlled name, metadata, or trailing data; extraction writes outside its root |
| 7 | Storage and serving | Filesystem, object storage, web server, CDN | Stored name, stored metadata, request path | Stored file is executed, sniffed, or served inline under an attacker-influenced type |

### What each layer can and cannot prove

| Layer result | What it proves | What it does not prove |
|---|---|---|
| Client check bypassed | Nothing on its own; expected behaviour | That the server is vulnerable |
| Edge rule bypassed, app rejects | The edge and app disagree on representation | A stored-file finding |
| Extension check bypassed, file quarantined | Extension validation is weak in isolation | That the file is reachable or executable |
| Magic-byte check passed by a polyglot | The check reads a prefix, not the whole file | That any downstream parser treats it as the second type |
| Re-encoding strips a marker | That processor, at those settings, removes that class of embedded content | That all metadata, trailing data, and chunk types are stripped |
| File stored in a web root | Location risk | Execution; that requires a handler mapping and a retrieval proof |
| File executed once on retrieval | Code execution at proof level, at that time | Persistence, privilege level beyond the server account, or data access |

### Validation decision matrix to build per endpoint

For every endpoint, fill one row per test file and one column per
layer. Empty cells are untested layers, not safe layers.

| Test file property | L1 edge | L3 extension | L4 MIME | L5 content | L6 transform | L7 serve |
|---|---|---|---|---|---|---|
| Valid allowed file (baseline) | pass | pass | pass | pass | re-encoded or stored as-is | record type + disposition |
| Allowed extension, wrong magic bytes |  |  |  |  |  |  |
| Wrong extension, valid allowed magic bytes |  |  |  |  |  |  |
| Allowed extension, declared type spoofed |  |  |  |  |  |  |
| Double extension, inner = executable |  |  |  |  |  |  |
| No extension, valid allowed content |  |  |  |  |  |  |
| Oversize by 1 byte over stated limit |  |  |  |  |  |  |
| Valid image, marker in metadata |  |  |  |  | survives? |  |
| Valid image, marker after logical end of file |  |  |  |  | survives? |  |

## Bypass classes per validation layer

Bypasses cluster by the layer they defeat. Naming the layer in the
finding matters because the fix lives at that layer: patching the
extension check does not fix a serving misconfiguration, and the
report should never imply that it does.

### Extension-layer bypass classes

| Class | Mechanism | Preconditions | Notes for the tester |
|---|---|---|---|
| Blocklist gap | An executable extension the list never named (`.phtml`, `.php5`, `.phar`, `.shtml`, `.jspx`, `.cfm`, `.ashx`) is accepted | Server actually has a handler for that extension | Acceptance alone is not execution; check the handler mapping on retrieval |
| Case mismatch | Validator compares case-sensitively; filesystem or handler compares case-insensitively | Mixed-case name survives storage unchanged | Record the stored name byte-for-byte, not as displayed |
| Double extension, validator-first | Validator reads the first suffix; server reads the last, or the reverse | The two readers disagree on which suffix counts | Test both orders: `file.php.jpg` and `file.jpg.php` |
| Separator confusion | A character the validator treats as part of the name (`;`, `/`, `\`, additional dot) is treated as a delimiter by the server or container | Container-specific path parsing | Classic in servlet containers with path parameters; verify on the actual stack, do not assume |
| Trailing dot / trailing space | Name normalisation on Windows-style filesystems strips a trailing `.` or space after the validator has seen it | Windows storage or a compatibility layer | Stored name differs from submitted name; capture both |
| Null-byte truncation (historical) | Very old runtimes and C-backed libraries terminated the filename at a null byte, so `file.php%00.jpg` was checked as `.jpg` and stored as `.php` | Pre-5.3.4 PHP and comparable legacy stacks only | Modern runtimes reject or encode the null; report as historical context unless the target stack is genuinely that old |
| Extension stripping, single pass | Code removes one occurrence of a blocked substring, so a doubled form collapses to the blocked form after one pass (`file.phpphp` style constructions and `file.p.phphp` variants) | Naive `replace` based filter | Test the exact transformation the code performs; do not generalise to stacks that parse instead of replace |
| Unicode and normalisation | Compatibility characters, overlong forms, or right-to-left marks change how the name displays versus how it is stored | Filter and filesystem normalise at different stages | Compare submitted, stored, and displayed names as three separate values |
| Content-type-derived extension | Server or framework derives the stored extension from the declared MIME type, not the submitted name | Upload library configured to generate names from type | Spoofing the header then changes the stored suffix directly |

### MIME-layer bypass classes

| Class | Mechanism | What to record |
|---|---|---|
| Declared-type trust | Application reads the multipart part `Content-Type` and never inspects bytes | The request showing an allowed declared type over disallowed content, accepted |
| Sniffer disagreement | Application sniffs with one library; browser or server sniffs with another on retrieval | Both type verdicts, with the tool or library named where known |
| Parameter injection | Declared type carries parameters (`text/plain; charset=...`, boundary-like extras) that one parser honours and another ignores | Raw part header exactly as sent |
| Missing-type default | Part sent with no `Content-Type` falls through to a permissive default | Whether the default was reject, `application/octet-stream`, or a guess from the extension |
| Type confusion on serve | Stored metadata type is taken from the upload, then replayed verbatim in the download response | Response `Content-Type` equal to the attacker-supplied value |

### Magic-byte and content-layer bypass classes

| Class | Mechanism | Limits |
|---|---|---|
| Signature prefix only | File begins with a valid image or document signature; the remainder is unrelated content | Defeated by any full decode; survives only prefix checks |
| Valid container, hostile member | A genuinely valid ZIP-based format (DOCX, XLSX, JAR, APK-style containers) carries an unexpected member file or path | The container is valid; the risk is in extraction or member handling, not the signature |
| Metadata residence | Marker or active content lives in EXIF, XMP, comment chunks, or document custom properties | Often stripped by re-encoding; test survival, do not assume it |
| Trailing data | Content appended after the logical end marker of an image or PDF | Many parsers ignore trailing data; some indexers and sniffers do not |
| Chunk / segment abuse | Format-legal chunks with unusual types, order, or declared lengths confuse one parser but not another | Parser differential; name both parsers in the evidence |
| Format confusion pair | One file is simultaneously valid in two formats (GIF/AR-style and image/archive pairs are the long-standing examples) | A finding only when the application actually invokes both parsers somewhere |

### Image re-encoding: what it does and does not settle

Re-encoding is the strongest common content control for images, but
its coverage is specific. Test it as a spectrum, not a binary.

| Re-encoding behaviour | Marker in pixels | Marker in metadata | Marker in trailing data | Active content (SVG) |
|---|---|---|---|---|
| Full decode and re-encode to same format | Destroyed if not part of the image | Usually stripped | Usually stripped | Not applicable: SVG is XML text, not rasterised by an image re-encoder |
| Decode and convert to a different format (e.g. to WebP or JPEG) | Destroyed | Stripped | Stripped | SVG must be rasterised explicitly, otherwise it passes through unchanged |
| Metadata strip only (no re-encode) | Survives | Stripped | Survives | Survives |
| Resize / thumbnail generation only for previews | Original often kept intact | Original kept | Original kept | Original kept; only the thumbnail is safe |
| Header check plus storage as-is | Survives | Survives | Survives | Survives |

Key consequences for testing:

- Always retrieve the *original* stored file, not only the thumbnail
  or preview. Many pipelines re-encode derivatives and serve the
  untouched original on the main download path.
- An SVG upload is never neutralised by an image pipeline that only
  handles raster formats. SVG requires XML parsing, script and
  external-reference removal, or serving with a non-rendering
  disposition from a separate origin.
- Re-encoding does not fix storage location. A re-encoded file in an
  executable directory with an attacker-controlled name is still a
  naming and storage finding.
- Re-encoding can introduce its own risk: decoder libraries are a
  recurring source of memory-safety vulnerabilities, so boundary and
  malformed files belong in the processing test phase, in scope.

### Archive extraction attack classes

Archives move the attack from the uploaded file to every entry
inside it. The extractor, not the upload validator, decides where
each entry lands.

| Class | Mechanism | Safe proof | Primary defence |
|---|---|---|---|
| Zip Slip (path traversal entries) | Entry names contain `../` segments; a naive extractor joins the name to the target directory without canonicalising | One entry whose name places a marker text file one directory above the extraction root, inside the lab area | Canonicalise each entry path and reject any result outside the extraction root |
| Absolute-path entries | Entry name begins with `/` or a drive-style prefix and is used as-is | Same marker approach, absolute path only inside an agreed lab directory | Reject absolute entry names outright |
| Symlink entry, then file through the link | Archive contains a symlink entry pointing outside, followed by a file entry whose path goes through that link | Link plus marker file; check where the marker resolved | Extract links as links never, or reject link entries; do not follow links while writing |
| Hardlink entries (TAR) | Entry is a hardlink to a path outside the root | Marker read/write only where scope allows | Reject hardlink entries in untrusted archives |
| Decompression bomb (flat) | One entry expands at an extreme ratio (the classic nested `42.zip`-style construction is the well-known public example) | Only with explicit DoS scope: a modest-ratio archive and measured expansion, never a maximum-ratio bomb on a shared system | Cap total expanded bytes and per-entry ratio during streaming extraction |
| Nested / recursive bomb | Many layers of archives each expanding moderately, multiplying across layers | Processing-time measurement on a two- or three-layer sample | Cap recursion depth and cumulative expanded size across layers |
| Entry-count and name flood | Tens of thousands of tiny entries, or extremely long entry names | Small-scale version plus timing | Cap entry count and entry-name length |
| Duplicate entry overwrite | Two entries share one path; the later overwrites the earlier during extraction | Two entries with different marker contents; record which survives | Reject duplicate paths or extract entries in isolation |
| Case-collision overwrite | Entries differ only by case and collide on a case-insensitive filesystem | Two marker entries differing only by case | Normalise and check collisions before writing |
| Special-file entries | Device, FIFO, or socket entries in TAR are recreated by a privileged extractor | Listing evidence only (`tar -tv`); do not extract as root | Reject non-regular, non-directory entry types |
| Encrypted / unscannable archive | Password-protected entries pass scanning because the scanner cannot read them | Note the scanner verdict on a protected archive containing a marker | Fail closed: unscannable archives are quarantined, not delivered |
| Parser differential in listings | The scanner's archive library and the extractor's library disagree on entry names or count | Listing from both tools showing the disagreement | Scan with the same library that extracts, or extract first in a sandbox and scan the result |

Extraction testing rules:

- Build crafted archives locally with Python `zipfile` / `tarfile`
  or command-line tools so entry names are byte-exact; GUI archive
  tools silently normalise traversal names away.
- Inspect with a listing command first. Extraction is the active
  step and needs the traversal destination to be inside the agreed
  test area.
- Record the extractor's identity where error messages or behaviour
  reveal it; Java, Python, .NET, and OS-native extractors have
  historically differed in default traversal protection, and several
  major libraries only added default checks after public Zip Slip
  disclosures in 2018.

## Server parsing quirks

These are documented, long-standing behaviours of real server
stacks. Each is conditional: it matters only when the matching
configuration is present. The tester's job is to establish whether
the condition holds on the target, not to assert that it must.

### Apache httpd

| Behaviour | Condition | Upload relevance |
|---|---|---|
| Multi-view / multiple extensions | A name like `file.php.123test` can be handled as PHP when the final suffix is unknown to Apache's mime mapping and an earlier suffix maps to a handler, under the classic `FilesMatch` / handler configuration style | A validator that checks only the final extension disagrees with the server about the file's type |
| Per-directory config (`.htaccess`) | `AllowOverride` permits overrides in the upload directory | An uploaded config file changes handler or MIME behaviour for that directory, affecting every later upload |
| `mod_mime` extension stacking | Apache treats each dot-separated segment as metadata (language, encoding, type) until it meets an unknown segment | Names with several suffixes are interpreted segment by segment, not as one extension |
| Handler vs type mapping | `AddHandler` and `AddType` configurations differ in which suffix position triggers execution | Explains why one double-extension form executes and another does not on the same host |

### nginx with PHP-FPM

| Behaviour | Condition | Upload relevance |
|---|---|---|
| Path-info style interpretation | A location block passes the request path to PHP-FPM in a way that lets a stored file be requested with a trailing path segment (the long-documented `.../file.jpg/x.php`-style pattern and the related `cgi.fix_pathinfo` behaviour on the PHP side) | An inert stored image is executed as code because the interpreter, not the filename, decided |
| Regex location precedence | A broad regex location for one interpreter matches paths the operator intended for static serving | Upload directory falls under the interpreter location despite a separate static location existing |
| `try_files` and fallback routing | Fallback routes unknown paths to the application front controller | Requests for stored files reach application code with the filename as a parameter, changing access-control assumptions |

> [!WARNING]
> Safe testing note: for interpreter-interpretation issues, the proof is a benign marker file executed via the crafted request path, once. Do not generalise a positive result to other hosts; the behaviour is a product of that exact configuration.

### Microsoft IIS

| Behaviour | Condition | Upload relevance |
|---|---|---|
| Semicolon path parameter | Historically, IIS treated a `;` in the path as a parameter delimiter, so a name in the form `file.asp;.jpg` could be checked as one type and executed as another on old versions | Legacy-stack finding; verify version before reporting relevance |
| Trailing dot / trailing space normalisation | Windows filesystem semantics strip trailing dots and spaces from names | Validator sees `file.asp.` or `file.asp `; the stored and executed name loses the trailing character |
| Alternate data stream syntax (historical) | NTFS `::$DATA` suffix on old IIS versions changed type handling | Historical context only on modern supported IIS; do not present as current behaviour |
| Short (8.3) filename behaviour | Legacy 8.3 name generation can expose or collide names in some configurations | Relevant to enumeration discussions, not a primary upload bypass on modern stacks |
| `web.config` in a writable directory | IIS honours per-directory configuration where the directory is writable and configuration delegation allows it | An uploaded configuration file can alter handler mappings for that folder, comparable to the Apache per-directory case |

### Servlet containers and application servers

| Behaviour | Condition | Upload relevance |
|---|---|---|
| Path parameter handling (Tomcat-class) | Container strips `;jsessionid`-style path parameters when resolving a resource | A name carrying a semicolon segment may resolve to a different suffix than the validator computed |
| Case sensitivity differences | Container on a case-insensitive filesystem resolves extension case differently from a case-sensitive validator | Mixed-case executable extensions resolve to the handler |
| Double URL encoding in filters | A security filter decodes once; the container decodes again before resolving the file | Encoded separators or dots appear only after the filter has passed the request |
| Welcome-file and default servlet mapping | Stored file names that match application route patterns are dispatched to code instead of static serving | Retrieval behaviour differs by stored name, not just by extension |

### Cross-stack parsing differentials worth one test each

| Differential | Test | Why it matters |
|---|---|---|
| Which duplicate multipart field wins | Send two `filename` values or two file parts with the same name | Validator may check the first while storage uses the last |
| Backslash as separator | Filename containing `\` segments | Windows-backed storage treats it as a path separator; a Linux-based filter may not |
| Trailing slash on retrieval | Request the stored file with and without a trailing path segment | Reveals path-info style interpreter behaviour |
| URL-encoded dot in extension | Extension containing an encoded dot in the request path on retrieval | Filter and server decode at different stages |
| Content-Type stored vs sniffed | Compare the response type with the stored metadata type | Shows whether serving trusts upload-time metadata or re-derives the type |

## Storage and serving mistakes (deep dive)

Most upload findings with real impact are decided here, after every
validator has passed. A perfectly validated file can still be a
finding if it is stored, named, or served wrongly.

### User-controlled storage paths

| Mistake | How it happens | Consequence | Test |
|---|---|---|---|
| Original filename used as storage key | Developer stores under the client-supplied name for convenience | Attacker controls extension, collisions, and sometimes directories | Upload two files with the same name; upload a name with separators |
| Filename concatenated into a path without canonicalisation | `uploadDir + "/" + filename` with no check on the joined result | Traversal out of the upload directory | Marker name with `../` aimed at an agreed test directory |
| User ID or tenant taken from a request field | Storage path built from a form field instead of the session | Cross-tenant overwrite or read | Change the field to another test account's identifier |
| Predictable generated names | Timestamp, sequence, or hash-of-content names | Other users' files are guessable; content-hash names also confirm whether a known file exists | Upload twice and compare names; check name entropy across uploads |
| Overwrite without ownership check | Same-name upload replaces any existing file | One user replaces another user's avatar, document, or evidence file | Account A uploads a name; account B uploads the same name; fetch and compare |

### Serving mistakes

| Mistake | Mechanism | Impact |
|---|---|---|
| Uploads served from the application origin | Stored SVG, HTML, or sniffed content runs with the app's cookies and origin trust | Stored XSS in the application's security context |
| Missing `Content-Security-Policy: sandbox` or `Content-Disposition: attachment` on user files | Browser renders the file inline as a document | Same-origin script execution for active formats |
| Missing `X-Content-Type-Options: nosniff` combined with a wrong or generic stored type | Older and permissive sniffing behaviour upgrades content to HTML | Markup in a nominally inert file executes |
| Stored `Content-Type` replayed from upload metadata | Attacker chose the type at upload time | Any uploaded file can be served as `text/html` on demand |
| Extension-based type chosen at serve time from an attacker-controlled stored name | Renaming via a second feature changes the served type | A file validated as an image is later served as markup |
| CDN caches an authenticated file at a shared URL | Cache key ignores cookies; cache headers allow shared caching | Private uploads leak to unauthenticated requesters through the edge |
| Signed URLs with excessive lifetime or no binding | Leaked URL remains a bearer capability | Long-term unauthorised access after a single leak |
| Range / preview / thumbnail endpoints skip the download authorisation check | Each retrieval path implemented separately | Private file readable through the one unchecked path |
| Directory listing enabled on the upload location | Server auto-index is on | Enumeration of every stored filename |

### CDN and content-type sniffing, stated precisely

- A CDN does not create a sniffing risk by itself. The risk appears
  when the CDN or origin returns user content with a type that does
  not match the bytes, from an origin the browser trusts, without
  `nosniff`. Test the exact response a browser receives through the
  CDN, not the origin response in isolation; the two can differ.
- Serving user files from a *separate* hostname that holds no
  session cookies is a recognised strong control (the pattern used
  by large providers for user content). Record whether the target
  does this; it changes the severity of every active-content finding.
- `Content-Disposition: attachment` prevents inline rendering in
  browsers that honour it, but does not stop a determined user from
  opening the downloaded file locally. Report it as a browser-context
  control, not a content control.

## Race-to-execution patterns

Race findings depend on the pipeline having a window in which the
file exists in a reachable state before its final verdict or final
location is applied. Establish that the window exists before trying
to use it; on a synchronous pipeline there is no window and the test
result should say so.

| Pattern | Pipeline shape that creates the window | How the test works | Evidence |
|---|---|---|---|
| Validate-after-store | File is written to its final web-accessible path, then scanned; a failing verdict deletes it afterwards | Upload a marker file and request its predictable URL repeatedly during and immediately after upload | A response captured inside the window, with timestamps for upload, verdict, and access |
| Async scanner queue | Upload returns success; scanning happens in a worker seconds later | Fetch the file in the interval between the upload response and the scan verdict appearing in the UI or API | Status field or UI state showing "pending" while the file is already downloadable |
| Move-after-processing | File lands in a staging path, then is moved to storage after conversion | Guess or learn the staging path pattern from error messages; request the file there during processing | Staging URL response for a large or slow-processing test file |
| Thumbnail-before-check | Preview or thumbnail is generated and published before the main file is approved | Request the preview URL for an unapproved upload | Preview reachable while the original shows as pending or rejected |
| Replace-during-read | Processor reads a file by name while a second upload with the same name is in flight | Upload a slow second version while an import or conversion of the first is running | Processor output matching the second file's marker |
| Chunked-assembly gap | Resumable upload exposes partially assembled files, or the completion step trusts client-supplied final metadata | Complete an upload with final metadata that differs from the chunks' properties | Stored file whose name or type matches the completion request, not the chunks |
| Delete-race on cleanup | Rejected file's URL remains valid until an asynchronous cleanup job runs | Request a rejected file's URL over the following minutes | Post-rejection response captured with its timestamp |

Race testing discipline:

- Use only benign marker files; a race proof needs timing evidence,
  not a stronger payload.
- Automate the request loop at a modest rate agreed in scope, and
  log every attempt with timestamps so the window is measurable.
- A race that requires winning against a sub-second window on a
  remote system may be real but unreliable; report the observed
  window size and success rate honestly instead of claiming
  dependable exploitation.
- If names are random and unguessable, a validate-after-store race
  is usually not exploitable without a separate information leak of
  the URL. Say so when that is the case.

## Per-stack walkthroughs

Short, ordered test sequences per common stack. Each assumes the
mapping phases are done and a baseline upload exists. Stop at the
first proof level agreed in scope.

### PHP on Apache

1. Baseline: upload a valid image; record the stored name and URL.
2. Extension family: mixed case, double extension in both orders,
   alternate PHP extensions (`.phtml`, `.php5`, `.phar` where the
   application might accept them), trailing dot.
3. Multi-extension interpretation: a name with an executable suffix
   followed by an unknown suffix, requested directly, to test the
   classic Apache segment behaviour under the target's configuration.
4. Per-directory config: if a config-style filename is accepted into
   the upload directory, check whether later requests to that
   directory change behaviour. Treat acceptance alone as a finding;
   do not chain it further without scope.
5. Retrieval: request the stored marker directly; distinguish
   "served as text", "served as image", and "executed" outcomes.
6. Record the handler evidence (response body shape) for the report.

### PHP on nginx / PHP-FPM

1. Baseline and stored-path discovery as above.
2. Extension family as above, expecting most interpreter tricks to
   fail at the filename level on a well-configured stack.
3. Path-info test: request the stored benign image with a trailing
   path segment ending in an executable suffix, and compare the
   response with the plain request. A change in how the body is
   processed indicates interpreter interpretation of the path.
4. Location precedence: request stored files under several path
   shapes (subdirectories, encoded separators) and note any shape
   that reaches the interpreter instead of static serving.
5. If no interpretation is observed, report the upload findings at
   storage level only; do not claim the path-info class applies.

### ASP.NET on IIS

1. Baseline: valid document or image upload; record stored naming —
   whether the application preserves names or generates GUID-style
   names changes which tests matter.
2. Extension family: `.asp`, `.aspx`, `.ashx`, `.asmx`-class names
   only where the feature's allowlist might miss them; mixed case;
   trailing dot and trailing space forms.
3. Semicolon form on older stacks only, and only after the version
   is established; on current IIS treat a negative result as final.
4. Per-directory configuration: test whether a `web.config`-style
   file is accepted into a writable served directory, and report
   acceptance as a configuration finding.
5. Check serving: whether uploaded files are served by the static
   file middleware with a type derived from the extension, and
   whether active formats are served inline from the app origin.
6. Check authorisation on the download action versus direct static
   access to the same file where a path is predictable.

### Java servlet containers (Tomcat-class)

1. Baseline upload and stored-name recording.
2. Extension family: `.jsp`, `.jspx`, and archive types (`.war` is
   normally a deployment action, not an upload outcome — test only
   whether an upload path can reach a deployment directory, and
   report the path evidence rather than attempting deployment).
3. Path-parameter form: semicolon segment in the stored name and in
   the retrieval path; compare resolution.
4. Archive handling: if the application extracts ZIP/JAR-style
   uploads, run the full extraction table (traversal, links,
   duplicates) — Java extraction code written with raw
   `ZipInputStream` and string concatenation is the historical home
   of Zip Slip.
5. Serving: check whether stored files are served by the default
   servlet, a Spring-style resource handler, or the application,
   since each applies different type and authorisation logic.

### Node.js (Express-class) applications

1. Baseline: identify the multipart library from behaviour and error
   messages (field-name errors and limits are characteristic).
2. Filename handling: test names with separators and dot segments
   against the storage code pattern — direct use of the client's
   original filename in a path join is the common failure.
3. Duplicate-field behaviour: send repeated fields and file parts;
   libraries differ on single value versus array binding, and
   validation written for one shape can be bypassed with the other.
4. Static serving: check the static middleware's handling of the
   upload directory — dotfile handling, index behaviour, and whether
   the served type comes from the stored extension via a mime table.
5. Template and preview rendering: uploaded text, Markdown, or SVG
   rendered by server-side templates is the usual active-content
   path on this stack; test with a text-only marker.

### Python (Django / Flask-class) applications

1. Baseline: record whether storage is local media storage or an
   object-storage backend; the serving path differs completely.
2. Name handling: framework storage layers typically sanitise names
   and append suffixes on collision — verify collision behaviour and
   whether the final name is predictable.
3. Development-mode serving trap: media files served by the
   framework's development helper in a deployment that was never
   switched off are served with framework type guessing and no
   authorisation; check whether that route is live.
4. Image handling: where an imaging library validates on save,
   malformed-image handling and decompression limits (pixel-count
   caps) are the relevant processing tests.
5. Archive extraction in Celery-style workers: test the extraction
   table against the worker's output directory, and record the delay
   between upload and extraction as part of the race assessment.

## Defence configuration table

Concrete configuration intent per stack, for the report's
remediation section. These are directions to verify against the
vendor's current documentation, not drop-in files.

| Stack / layer | Control | Configuration intent |
|---|---|---|
| Apache httpd | No execution in upload directory | Remove handler and type mappings for script extensions in that directory (`RemoveHandler` / `RemoveType` style) and set `php_admin_engine off` equivalents per module in server config, not in a user-writable file |
| Apache httpd | No per-directory override from uploads | `AllowOverride None` on the upload directory so an uploaded config file has no effect |
| nginx | Static-only upload location | A dedicated `location` for the upload path that serves files directly and never passes to the application interpreter, with an explicit type table |
| nginx + PHP-FPM | No path-info execution | Pass only real files to the interpreter (`try_files` with a not-found result before the PHP location) and set `cgi.fix_pathinfo=0` on the PHP side |
| IIS | Handler restrictions | Remove script handlers for the upload virtual directory and deny configuration delegation to that directory |
| IIS | Request filtering | Deny the executable extension set at the request-filtering layer as defence in depth behind the application allowlist |
| Object storage (S3-class) | Private by default | Bucket policy denies public read; access only through the application or short-lived signed URLs; stored `Content-Type` set by the server from verified content, never copied from the upload request |
| Object storage | Safe disposition | User files served with `Content-Disposition: attachment` (or a sandbox CSP) and `X-Content-Type-Options: nosniff` via response-header overrides |
| CDN | Cache separation | Authenticated or per-user file URLs excluded from shared caching; cache key includes authorisation context where files are not public |
| Application (any stack) | Name generation | Random identifier (UUID or equivalent) as the storage key; original filename kept only as display metadata; extension chosen by the server from the verified type |
| Application (any stack) | Allowlist enforcement | One allowlist of business-required types enforced identically at every entry point, including API, mobile, import, and resumable-completion handlers |
| Application (any stack) | Content verification | Magic-byte check plus full parse by a maintained library; images re-encoded from decoded pixels; SVG sanitised as XML or rejected |
| Application (any stack) | Archive policy | Extract only in a sandbox directory, reject traversal, absolute, link, and duplicate entries, cap entries, ratio, and total expanded size, fail closed on encrypted archives |
| Application (any stack) | Serving origin | User files served from a separate hostname with no session cookies, or from the app origin only with attachment disposition, `nosniff`, and a sandbox CSP |
| Platform | Limits and scanning | Size and rate limits at proxy and application; AV/content scanning that fails closed into quarantine; verdict recorded before the file becomes reachable |
| Platform | Race closure | Files unreachable until validation and scanning complete: store to a private staging location, publish by an atomic move or a status flag checked on every retrieval path |

Remediation verification checklist for the retest:

| Fix claimed | Retest that settles it |
|---|---|
| Allowlist added | Replay the full extension variant table; only business types accepted |
| Re-encoding enabled | Marker-in-metadata and trailing-data files retrieved after upload no longer contain the marker, on the original-file path, not only thumbnails |
| Storage moved out of web root | Direct request to the old upload URL returns not-found; retrieval only through the authorised download path |
| Random renaming | Two uploads of the same name produce unrelated storage keys; old predictable URLs stop working |
| Extraction hardened | The crafted traversal, link, duplicate, and absolute-path archives are all rejected with no file written outside the sandbox |
| Serving headers fixed | Retrieval responses show the safe type, attachment disposition where intended, and `nosniff`, through the CDN as well as at the origin |
| Race closed | A marker upload requested continuously during processing is never returned before its validation verdict is recorded |

## Worked walkthrough

Local lab, standard library only: an upload endpoint in a deliberately
weak mode and a fixed mode, exercised with benign marker files. The proof
ceiling is a text marker read back — never code execution, never a real
webshell, on any target.

> [!CAUTION]
> Run this only on your own machine or an authorised test environment.
> On a client system the same matrix runs with agreed benign markers,
> minimum requests, and verified cleanup.

### Step 1 - Start the lab server

```python
#!/usr/bin/env python3
"""Upload lab: MODE=weak trusts the client name and type;
MODE=fixed allowlists extension, renames, and serves safely."""
import os
import re
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

MODE = os.environ.get("MODE", "weak")
STORE = {}  # name -> (content_type, bytes)

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/upload":
            return self.reply(404, b"not found", "text/plain")
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        # Minimal multipart parse for the single lab file field.
        match = re.search(
            rb'filename="([^"]*)"\r\nContent-Type: ([^\r\n]+)\r\n\r\n(.*?)\r\n--',
            body, re.S)
        if not match:
            return self.reply(400, b"bad multipart body", "text/plain")
        filename = match.group(1).decode()
        declared = match.group(2).decode().strip()
        data = match.group(3)
        if MODE == "fixed":
            ext = os.path.splitext(filename)[1].lower()
            if ext not in {".txt", ".png", ".jpg"}:
                return self.reply(400, b"extension not allowed", "text/plain")
            if b"<script" in data.lower() or b"<?php" in data.lower():
                return self.reply(400, b"active content rejected", "text/plain")
            name = secrets.token_hex(8) + ext  # server-generated name
            STORE[name] = ("application/octet-stream", data)
        else:
            name = filename  # weak: client controls the storage name
            STORE[name] = (declared, data)  # weak: client controls type
        return self.reply(201, f"/files/{name}".encode(), "text/plain")

    def do_GET(self):
        if not self.path.startswith("/files/"):
            return self.reply(404, b"not found", "text/plain")
        entry = STORE.get(self.path.removeprefix("/files/"))
        if entry is None:
            return self.reply(404, b"not found", "text/plain")
        content_type, data = entry
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        if MODE == "fixed":
            self.send_header("Content-Disposition", "attachment")
            self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def reply(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    print(f"Upload lab on http://127.0.0.1:8792 mode={MODE}")
    HTTPServer(("127.0.0.1", 8792), Handler).serve_forever()
```

```bash
MODE=weak python3 upload_lab.py &
printf 'MUSE-RED-LAB-MARKER\n' > marker.txt
printf '<script>document.title="lab-marker"</script>\n' > marker.html
```

### Step 2 - Baseline and validation matrix (weak mode)

```bash
# Baseline legitimate upload and retrieval.
curl -s -F "file=@marker.txt;type=text/plain" http://127.0.0.1:8792/upload
curl -s http://127.0.0.1:8792/files/marker.txt

# Active content under its real name: weak mode accepts and serves it
# back with the client-declared type. Record status and headers.
curl -s -F "file=@marker.html;type=text/html" http://127.0.0.1:8792/upload
curl -s -D - http://127.0.0.1:8792/files/marker.html -o /dev/null

# Same bytes, image name and declared type: name/type confusion check.
curl -s -F "file=@marker.html;filename=avatar.png;type=image/png" \
  http://127.0.0.1:8792/upload
curl -s -D - http://127.0.0.1:8792/files/avatar.png -o /dev/null
```

### Step 3 - Identical requests against fixed mode

```bash
kill %1
MODE=fixed python3 upload_lab.py &
curl -s -F "file=@marker.txt;type=text/plain" http://127.0.0.1:8792/upload
curl -s -w "\n%{http_code}\n" -F "file=@marker.html;type=text/html" \
  http://127.0.0.1:8792/upload
curl -s -w "\n%{http_code}\n" \
  -F "file=@marker.html;filename=avatar.png;type=image/png" \
  http://127.0.0.1:8792/upload
kill %1
```

Fixed mode accepts the text marker under a generated name, rejects the
HTML extension, and rejects script content hiding behind a `.png` name.
Retrieval of the accepted file carries attachment disposition and
`nosniff`, verified from response headers, not assumed from code.

### Step 4 - Generalise and clean up

Extend the matrix per endpoint: double extensions, case variants,
archive entries with traversal names, oversized files, and retrieval by
a second user. Each cell records accepted or rejected, stored name,
served type, and headers. Delete every test file and verify deletion by
requesting each stored path again; list any survivor in the report.

| Case | Weak mode | Fixed mode | Layer proven |
|---|---|---|---|
| marker.txt, text/plain | Stored as named, served inline | Generated name, attachment + nosniff | Naming and serving |
| marker.html, text/html | Accepted, served as text/html | 400 extension rejected | Extension allowlist |
| HTML bytes as avatar.png | Accepted under image name | 400 active content rejected | Content check |
| Retrieval headers | Client-declared type trusted | Safe type, disposition, nosniff | Serving controls |

## Sources & references

- OWASP Cheat Sheet Series, "File Upload":
  https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
  — allowlists, content validation, storage, and serving controls; no
  single technique is sufficient.
- MITRE CWE-434 Unrestricted Upload of File with Dangerous Type — the
  weakness classification, consequences, and mitigations for reports.
- OWASP Web Security Testing Guide, business logic tests WSTG-BUSL-08
  (unexpected file types) and WSTG-BUSL-09 (malicious files of allowed
  types): https://wstg.owasp.org/latest/ — the test split this skill's
  matrix follows.
- Apache httpd mod_mime documentation — multiple-extension handling and
  handler mapping behind double-extension behaviour.
- nginx and PHP-FPM configuration documentation — path-info handling
  that decides whether an uploaded file can be reached as code.
- Microsoft IIS and ASP.NET documentation — handler mappings for
  executable extensions and request filtering.
- RFC 7578, "Returning Values from Forms: multipart/form-data" — the
  upload encoding itself, including filename and Content-Type fields
  the client controls.
- RFC 9110, "HTTP Semantics" — Content-Type, Content-Disposition, and
  the response-header basis for safe serving; pair with the
  X-Content-Type-Options nosniff guidance in fetch standards.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| CWE-434: Unrestricted Upload of File with Dangerous Type | https://cwe.mitre.org/data/definitions/434.html | Weakness classification, consequences and mitigations |
| Apache Module mod_mime | https://httpd.apache.org/docs/current/mod/mod_mime.html | Extension-to-handler mapping and multiple-extension behaviour |
| RFC 7578: Returning Values from Forms: multipart/form-data | https://www.rfc-editor.org/rfc/rfc7578 | Client-controlled filename/Content-Type in upload encoding |
| RFC 9110: HTTP Semantics | https://www.rfc-editor.org/rfc/rfc9110 | Content-Type/Content-Disposition basis for safe serving |
| File upload vulnerabilities — PortSwigger Web Security Academy | https://portswigger.net/web-security/file-upload | Extension/MIME/magic-byte bypass taxonomy |
| nginx ngx_http_core_module | https://nginx.org/en/docs/http/ngx_http_core_module.html | Location/try_files handling deciding code reachability |
| PHP Manual: Handling file uploads | https://www.php.net/manual/en/features.file-upload.php | $_FILES handling and move_uploaded_file semantics |
| IIS Request Filtering — Microsoft Learn | https://learn.microsoft.com/en-us/iis/configuration/system.webserver/security/requestfiltering/ | Executable-extension/handler request filtering |
| OWASP WSTG (latest): Upload of Unexpected File Types (WSTG-BUSL-08) | https://wstg.owasp.org/latest/14-Business_Logic/08-Upload_of_Unexpected_File_Types/ | Unexpected-type upload test split |
| CWE-22: Improper Limitation of a Pathname to a Restricted Directory ('Path Traversal') | https://cwe.mitre.org/data/definitions/22.html | Archive/filename traversal on extraction and storage |

## Self-check

- [ ] Target, scope, permission, and proof ceiling recorded before
      the first upload was sent.
- [ ] Every upload entry point in scope was mapped, not just the
      most visible form.
- [ ] A baseline legitimate upload and retrieval was captured for
      each file category tested.
- [ ] A validation matrix exists showing accepted, rejected, and
      renamed variants per endpoint.
- [ ] Extension, Content-Type, magic-byte, and filename handling
      were each varied independently.
- [ ] Polyglot claims are backed by both interpretations being
      demonstrated with harmless markers.
- [ ] Storage location, serve headers, and access control on
      retrieval were tested for every accepted file type.
- [ ] Archive extraction behaviour was tested where archives are
      accepted, including traversal and link entries.
- [ ] Any execution proof used only the agreed benign marker and
      was requested the minimum number of times.
- [ ] No real malware or destructive file was uploaded at any point.
- [ ] All test files were deleted and verified gone, or leftover
      paths are listed in the report for client cleanup.
- [ ] Findings are written as Evidence -> Finding -> Path with
      accepted and rejected cases distinguished.
- [ ] Defence notes map each finding to a specific layered control.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-file-upload - upload bypass operator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_file_upload.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py file-upload --help
```

Sinopsis: `usage: offensive_file_upload [-h] [--url URL] [--gen GEN] [--field FIELD] [--base BASE] [--form [FORM ...]] [--callback CALLBACK] [--verify] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py file-upload --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py file-upload --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | endpoint upload |
| `--gen GEN` | folder untuk generate payload saja |
| `--field FIELD` | — |
| `--base BASE` | URL publik tempat file mendarat |
| `--callback CALLBACK` | — |
| `--verify` | — |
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
