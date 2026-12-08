---
name: offensive-file-upload
description: Tests file upload features for extension bypass, polyglot and content-type abuse, and webshell risk in authorized assessments; use when an application accepts user-supplied files.
---

# File Upload Attacks
Systematic, authorized testing of file upload features for validation bypass, unsafe storage, and code-execution risk.

## Overview
Level: Operator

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

The goal is proof at the smallest safe scale. A harmless marker file
that executes a benign identifier, a polyglot that renders differently
in two parsers, or a stored file served with the wrong content type is
enough to establish a finding. Destructive payloads, persistence, and
data access beyond the agreed proof are out of scope for this skill.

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

Before any active step, record the following in the working notes.
No record means no upload, no bypass attempt, and no retrieval test.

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

Effective defences combine several layers; no single check suffices.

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
