---
name: offensive-vuln-classes
description: Classify vulnerabilities in authorized research using a consistent taxonomy of defect classes, real-world examples, and impact criteria so findings are comparable, searchable, and fixable.
---

# Vulnerability Classes

A class name is a promise: it tells the reader what broke, why it broke, and what kind of fix will actually close the hole.

## Overview
Level: Foundations

Vulnerability classification is the shared language between the person who
finds a bug, the engineer who fixes it, and the organization that tracks
risk over time. Without a taxonomy, the same defect gets reported under
five names, counted three times, and fixed once, badly.

This skill provides a working taxonomy for authorized offensive research:
the major vulnerability classes, how to recognize each one, what real-world
incidents taught about it, how to decide which class a specific finding
belongs to, and how to record the classification so it survives review.

Classification answers four questions: what kind of defect this is at the
level of its root cause; what an attacker gains by triggering it under a
stated threat model; what preconditions, privileges, and reach triggering
it requires; and which class-level defence removes it rather than patching
one instance.

Core principles: classify by root cause, not by symptom (a crash is a
symptom, an out-of-bounds write is a cause, a missing length check is the
reason); give each finding one primary class and record secondary traits
as attributes; remember that a class is not a severity, which comes from
reachability, impact, and preconditions in a specific deployment; where
two taxonomies disagree, record both mappings rather than silently picking
one; and treat classification itself as a claim that must be defensible
from evidence, exactly like the finding it labels.

How this taxonomy relates to public ones:

| Public scheme | What it is good for | Limitation to keep in mind |
|---|---|---|
| CWE | Root-cause defect taxonomy, very granular | Deep tree; sibling classes are easy to confuse |
| CVE | Identifier for a specific disclosed instance | Identifies an instance, never a class |
| OWASP Top 10 | Awareness ranking for web risk categories | Broad categories, not a defect taxonomy |
| CAPEC | Attack pattern descriptions | Describes attacker behaviour, not the defect |
| CVSS | Severity scoring inputs and vector | Scores impact; does not classify the defect |
| Vendor advisories | Instance detail and affected versions | Terminology varies by vendor and era |

Use CWE identifiers as the primary cross-reference where a clear match
exists, because they are stable, public, and understood by engineers.
Use plain-language class names as the primary label, because reports are
read by humans first.

The taxonomy is organized in families: memory safety (spatial, temporal,
type, and initialization defects); numeric errors; injection; access
control; input handling; state and logic; cryptography; configuration
and exposure; resource management; and supply chain defects.

A finding that fits no family cleanly is still classified: record the
nearest class, mark the fit as approximate, and describe the mismatch.
An honest approximate label beats a confident wrong one.

## When to use

Use this skill when writing a finding that needs a defensible class label
and CWE mapping; triaging a batch of reports, crashes, or scanner results
for duplicates; deciding whether two reports describe the same root cause;
building a vulnerability database, dashboard, or trend report; comparing
findings across products, teams, languages, or years; reviewing an advisory
and placing it in context; prioritizing fixes by class-level risk;
designing defences, since class-level fixes need class-level counts;
checking whether a patch closed a class or only one instance; or teaching
new analysts a stable vocabulary for defects.

Do not use classification as a substitute for confirming that a bug
exists (classification follows confirmation), for severity assessment,
which needs deployment-specific evidence, for legal or regulatory
determinations about an incident, or for disclosure decisions, which
belong to the authorization and the owner.

## Authorization & scope

Record target, scope, and permission BEFORE any active step. Classification
work often looks passive, because it starts with reading reports and code,
but it regularly leads to building triggers, testing a deployed version,
or handling embargoed details. Those steps need authorization first.

Before starting, write down:

| Item | What to record |
|---|---|
| Target | Product, component, codebase, and version or commit range |
| Owner | Who owns the target and who authorized the work |
| Permission | Engagement, programme policy, licence basis, or internal mandate |
| Scope in | Classes, components, and versions the review covers |
| Scope out | Anything excluded, including third-party and production systems |
| Sources | Reports, advisories, code, and data you are cleared to use |
| Handling | Who may see classified findings, and any embargo terms |
| Disclosure | Agreed path, timeline, and recipients for new findings |
| Stop conditions | Events that pause work, such as encountering live user data |

Authorization rules: classifying a public advisory from public sources is
reading, but testing whether the pattern exists in a system you do not
own is not; a bug bounty policy authorizes only its listed assets and
methods, and classifying someone else's report does not extend it;
embargoed findings stay inside the agreed handling list and are never
entered into shared or external tools without approval; real-world
examples cite public disclosures only; triggers are tested only in an
environment you are cleared to use; a newly uncovered defect stops the
classification work and goes through the disclosure path; and a working
log records source, date, class assigned, and reasoning throughout.

Write the scope statement before the first report is opened: target,
version, authorized by, date, in scope, out of scope, permitted methods
(review, local build, local trigger, staging test), data handling,
disclosure path, and stop conditions. Blank items mean the active work
has not legitimately started.

## Workflow

### Phase 1 - Intake

1. Record authorization, scope, and handling rules.
2. Gather the material to classify: reports, crashes, code, advisories.
3. Anchor every item to a product, version, and component.
4. Remove exact duplicates by instance: same defect, same location.
5. Preserve raw material unchanged; classify on copies or references.

### Phase 2 - Root cause determination

6. For each item, state the defect in one sentence without class jargon.
7. Identify the broken assumption: size, type, lifetime, privilege,
   encoding, state, freshness, or origin.
8. Trace the path from attacker-controlled input to the defect site.
9. Separate root cause from trigger and from observed impact.
10. Mark items whose root cause is not yet established as unclassified,
    with the missing evidence named. Never force a label.

### Phase 3 - Class assignment

11. Match the root cause against the taxonomy in the Techniques section.
12. Choose one primary class per finding.
13. Record secondary attributes separately: attack vector, privileges
    required, user interaction, affected asset, and impact type.
14. Add the CWE cross-reference where a clear match exists.
15. Note the fit honestly: exact, approximate, or contested.
16. Where an item spans two classes, classify by the earliest broken
    assumption in the path, and note the second class in the record.

### Phase 4 - Real-world anchoring

17. Compare the finding with public examples of the same class.
18. Check whether the example's preconditions match this finding's.
19. Use examples to test the classification, not to inflate it: a famous
    incident in the same class does not raise this finding's severity.
20. Record which public example, if any, most closely matches, and why.

### Phase 5 - Severity and priority inputs

21. Record reachability: remote or local, authenticated or not.
22. Record impact actually demonstrated: confidentiality, integrity,
    availability, privilege, or a combination, with evidence.
23. Record preconditions and mitigating controls in place.
24. If a score is produced, record its inputs alongside the score.
25. Keep class, severity, and fix priority as three separate fields.

### Phase 6 - Deduplication and variant grouping

26. Group findings by root cause, not by crash signature alone.
27. Within a group, list every known instance location.
28. Check whether a proposed fix for one instance closes the group.
29. Search for undiscovered variants of the same class nearby.
30. Keep grouped findings individually traceable; grouping is an
    index, not a deletion.

### Phase 7 - Recording and handover

31. Write each classified finding in Evidence, Finding, Path form.
32. Include class, CWE mapping, fit, and reasoning in every record.
33. Hand over through the agreed disclosure path only.
34. Retain raw material and the working log for the agreed period.
35. Feed misclassifications discovered later back into the register:
    correct the record, note the correction, and keep the history.

## Techniques

### The taxonomy

The tables below are the working classification reference. Each row gives
the class, its root cause in one line, a typical CWE cross-reference, and
the recognition signal an analyst uses to place a finding.

#### Memory safety classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Out-of-bounds write | Copy or store uses a length or index beyond the destination | CWE-787 | Sanitizer report or crash on write past a buffer end |
| Out-of-bounds read | Read uses a length or index beyond the source | CWE-125 | Data returned or branched on beyond the intended object |
| Use after free | Object used after its lifetime ended | CWE-416 | Access through a pointer whose owner already released it |
| Double free | Same allocation released twice | CWE-415 | Allocator abort or corruption on the second release |
| Null pointer dereference | Optional result used without a check | CWE-476 | Crash at a small fixed offset from zero |
| Uninitialized use | Value read before any write on some path | CWE-457 | Behaviour varies with leftover stack or heap content |
| Type confusion | Data interpreted as a different type than it is | CWE-843 | Cast or union access inconsistent with the real object |
| Stack overflow (spatial) | Fixed stack buffer exceeded by input-driven copy | CWE-121 | Crash overwriting saved frame data |
| Heap overflow | Heap object exceeded by input-driven copy | CWE-122 | Allocator metadata or adjacent object corruption |
| Integer-driven memory error | Size arithmetic error causes undersized allocation | CWE-680 | Allocation smaller than the copy that follows it |

#### Numeric classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Integer overflow | Arithmetic wraps past the type maximum | CWE-190 | Size or count becomes unexpectedly small |
| Integer underflow | Subtraction wraps below the type minimum | CWE-191 | Length becomes enormous after a small decrement |
| Signedness error | Signed and unsigned values mixed in a comparison or copy | CWE-195 | Negative value treated as a very large positive one |
| Truncation | Value narrowed to a smaller type without a range check | CWE-197 | Large input passes a check, then acts as a small value |
| Division by zero | Denominator is attacker-influenced and unchecked | CWE-369 | Crash or exception on a crafted zero value |

#### Injection classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| SQL injection | Input concatenated into query structure | CWE-89 | Query behaviour changes with quote or operator input |
| OS command injection | Input concatenated into a shell or command line | CWE-78 | Extra commands execute, or metacharacters alter the command |
| Code injection | Input evaluated as code in the host language | CWE-94 | Crafted input changes program behaviour, not just data |
| Cross-site scripting | Input emitted into a page without context encoding | CWE-79 | Script executes in a victim browser under the site origin |
| Template injection | Input compiled as a template | CWE-1336 | Template expressions in input are evaluated server-side |
| LDAP injection | Input alters directory query structure | CWE-90 | Filter metacharacters change which entries match |
| XPath injection | Input alters XML path query structure | CWE-643 | Query returns nodes outside the intended selection |
| Header injection | Input injects line breaks into response headers | CWE-113 | Attacker controls an extra header or splits a response |
| Argument injection | Input adds options to a invoked program | CWE-88 | A value beginning with a dash is treated as a flag |

#### Access control classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Missing authentication | Sensitive function reachable without identity | CWE-306 | Endpoint works with no credentials at all |
| Missing authorization | Identity checked, permission for the object is not | CWE-862 | One user reaches another user's object by changing an ID |
| Improper authorization | Check exists but can be bypassed or is incomplete | CWE-863 | Alternate path, method, or encoding skips the check |
| Insecure direct object reference | Object access relies on an unguessable identifier alone | CWE-639 | Sequential or leaked IDs expose other users' data |
| Privilege escalation | Lower privilege can invoke or become higher privilege | CWE-269 | Role, owner, or capability changes without approval |
| CSRF | State change trusts a cross-site request with ambient credentials | CWE-352 | Forged page causes an action in the victim's session |
| Broken session management | Session tokens are predictable, unbound, or not rotated | CWE-384 | Fixated or reused token remains valid after login or logout |
| Trust of client-side enforcement | Security decision made only in the client | CWE-602 | Direct API call bypasses the interface restriction |

#### Input handling classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Path traversal | Input path segments escape the intended root | CWE-22 | Dot segments or separators reach files outside the root |
| Unrestricted file upload | Type, content, or location of upload is unchecked | CWE-434 | Executable or active content stored and later served |
| XML external entity | Parser resolves external entities in untrusted XML | CWE-611 | Local file content or internal requests appear in output |
| Unsafe deserialization | Untrusted data reconstructs objects or behaviour | CWE-502 | Payload specifies types, or triggers unexpected constructors |
| Server-side request forgery | Server fetches a caller-supplied URL without restrictions | CWE-918 | Server can be pointed at internal or metadata addresses |
| Open redirect | Return URL parameter is unvalidated | CWE-601 | Login flow redirects to an arbitrary external site |
| Format string | Input used as a format string | CWE-134 | Format specifiers in input read or write memory |
| Improper input validation (general) | Input accepted outside its intended domain | CWE-20 | Use only when no narrower class fits; record why |
| Encoding mismatch | Data validated in one encoding, used in another | CWE-176 | Encoded or double-encoded input bypasses a check |

#### State, logic, and race classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Time-of-check time-of-use | Object changes between validation and use | CWE-366 | Symlink swap or concurrent edit defeats a check |
| Concurrent execution race | Shared state updated without synchronization | CWE-362 | Balances, counters, or flags corrupt under parallel requests |
| Replay | A valid message or token is accepted more than once | CWE-294 | Captured request succeeds a second time unchanged |
| Workflow bypass | Steps of a required sequence can be skipped or reordered | CWE-841 | Final step succeeds without the earlier steps occurring |
| Insufficient expiry | Token or link stays valid beyond its intended life | CWE-613 | Old reset links or sessions still work long after issue |
| Business logic error | Rules of the application itself are exploitable as designed | CWE-840 | Negative quantities, price edits, or limit resets succeed |
| Invariant violation | Code assumes a relationship nothing enforces | CWE-754 | Counts disagree, or a state exists the design forbids |

#### Cryptography classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Weak or broken algorithm | Primitive no longer resists known attacks | CWE-327 | Obsolete cipher, hash, or protocol version in use |
| Insufficient randomness | Predictable source used for security values | CWE-338 | Tokens follow a pattern, seed, or timestamp |
| Improper certificate validation | TLS peer identity not actually verified | CWE-295 | Self-signed or wrong-name certificate is accepted |
| Missing encryption of sensitive data | Secrets stored or sent in clear | CWE-311 | Credentials readable in storage or transit |
| Weak password storage | Fast or unsalted hash protects passwords | CWE-916 | Offline cracking is practical from a leaked database |
| Improper verification of signature | Signature checked incorrectly or not at all | CWE-347 | Modified signed data is still accepted |
| Key management error | Keys hardcoded, shared, or never rotated | CWE-321 | Same key appears across installs or in the codebase |

#### Configuration, exposure, and resource classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Information exposure | Errors, metadata, or responses reveal internals | CWE-200 | Stack traces, paths, versions, or other users' data returned |
| Exposure through debug features | Debug or test functionality reachable in production | CWE-489 | Debug endpoint, console, or verbose mode responds |
| Security misconfiguration | Deployed settings weaker than the design intends | CWE-16 | Permissive policy, header, or permission in live config |
| Missing security control | Expected control absent entirely | CWE-693 | No rate limit, no lockout, no audit log where design requires one |
| Uncontrolled resource consumption | No limits on size, count, depth, or time | CWE-400 | Single request causes outsized CPU, memory, or storage use |
| Algorithmic complexity | Attacker input triggers worst-case behaviour | CWE-407 | Small crafted input causes disproportionate processing |
| Resource leak | Handles or memory not released on some path | CWE-404 | Long-running process degrades until restart |
| Allocation without limit | Expanded or decompressed size is uncapped | CWE-770 | Archive expands far beyond its delivered size |

#### Supply chain classes

| Class | Root cause | CWE | Recognition signal |
|---|---|---|---|
| Vulnerable dependency | Component with a known defect is included and reachable | CWE-1395 | Advisory matches version and the affected code path is used |
| Unverified update or download | Artefact accepted without integrity or origin checks | CWE-494 | Update installs over an unauthenticated channel |
| Inclusion of unverified content | Remote content executed or trusted as local | CWE-829 | Script or data loaded from a third party without pinning |
| Compromised build process | Build inputs or tooling differ from reviewed source | CWE-506 | Shipped artefact does not match a clean rebuild |

### Real-world examples by family

Public incidents anchor the taxonomy. Use them to test a classification
and to explain a class to a non-specialist, never to borrow severity.

| Example (public) | Class | Lesson the example teaches |
|---|---|---|
| Heartbleed (2014), TLS heartbeat | Out-of-bounds read | A missing length check on a claimed size leaks memory at scale |
| Stagefright (2015), media parsing | Integer and bounds errors in a parser | Parsers of untrusted media concentrate memory classes |
| Log4Shell (2021), logging library lookup | Code injection via lookup feature | A data channel that evaluates expressions is an injection sink |
| Equifax (2017), framework flaw unpatched | Vulnerable dependency | Classification is useless if version exposure is not tracked |
| MOVEit Transfer (2023), file transfer product | SQL injection | One injection class in a widely deployed product cascades widely |
| SolarWinds (2020), build compromise | Compromised build process | The shipped artefact, not the source, is the real target |
| XZ Utils (2024), compression library backdoor | Supply chain compromise | Maintainer trust is part of the attack surface |
| Shellshock (2014), shell environment parsing | Code injection | Data crossing into an interpreter inherits the interpreter's power |
| Dirty COW (2016), kernel memory handling | Race condition | A narrow race in a core invariant can grant privilege |
| Spectre (2018), speculative execution | Information exposure via side channel | Some classes live below the abstraction the code was reviewed at |
| EternalBlue era SMB flaws (2017) | Buffer overflow in a network service | Wormable impact comes from reachability plus class, not class alone |
| Capital One (2019), cloud metadata via SSRF | SSRF leading to credential exposure | Chained impact is recorded as attributes, not a new class |
| Adobe and LinkedIn password leaks (2012-2013) | Weak password storage | Storage class determines the cost of a database leak |
| Zip Slip (2018), archive extraction in many libraries | Path traversal | One class repeated across an ecosystem is a variant problem |

Reading an example well: name the root cause first (the famous name is
not the class), note the reachability that made it serious and any
precondition that limited it, note the fix that closed the class rather
than only the instance, and never cite an example you cannot summarize
accurately from public sources.

### Classification decision procedure

When a finding could fit several classes, decide in this order:

| Step | Question | Effect on the label |
|---|---|---|
| 1 | What is the earliest broken assumption in the path? | That class is primary |
| 2 | Is the defect in code, configuration, or a dependency? | Sets the family and the fix owner |
| 3 | Does a narrower CWE describe it than the one proposed? | Prefer the narrower accurate match |
| 4 | Is the impact a property of the class or of chaining? | Chained impact becomes attributes |
| 5 | Would the same fix close every instance grouped here? | If not, split the group |
| 6 | Can the reasoning be written in two sentences? | If not, the classification is not settled |

Worked distinctions that recur in practice:

| Pair that gets confused | Distinction |
|---|---|
| Out-of-bounds read vs information exposure | The read is the defect; exposure is its impact in that deployment |
| Missing authorization vs IDOR | IDOR is the object-reference pattern; missing authorization is the cause |
| SSRF vs open redirect | SSRF makes the server fetch; a redirect makes the client navigate |
| Integer overflow vs buffer overflow | Overflow is primary when bad arithmetic causes the bad copy |
| CSRF vs missing authentication | CSRF abuses a real authenticated session; it does not lack one |
| Vulnerable dependency vs the defect inside it | Record both: dependency exposure locally, defect class upstream |
| Business logic vs missing validation | Logic errors follow the rules as written; validation errors break them |
| Race condition vs TOCTOU | TOCTOU is the check-use subtype of race; use the narrower label |
| Weak crypto vs key management | Algorithm choice and key handling are different fixes and owners |

### Attributes recorded with every class

Record with every class: attack vector (network, adjacent, local,
physical, supplied file); privileges required (none, low, high, specific
role); user interaction (none, or victim action required); scope of
impact (same component, other components, other tenants); confidentiality,
integrity, and availability impact (none, partial, or full, with evidence
cited); exploit maturity (theoretical, trigger shown, reliable, observed
in incidents); preconditions; and mitigations present, noting whether
each mitigation was tested or merely assumed.

## Tooling

Tooling supports classification by supplying instances, evidence, and
cross-references. No tool assigns a defensible class on its own; tools
propose, the analyst disposes.

### Terminal workflow

Use a POSIX shell throughout: `grep -rn` or `ripgrep (rg)` to find every
instance of a pattern once its class is known, `git log` and `git diff` to
see when a class entered a codebase and whether a patch addressed the
class or one instance, `jq` to reshape scanner and advisory data, and
plain text registers (CSV or Markdown) to keep the record reviewable.

Useful terminal habits: search for the class pattern once a class is
confirmed, read the history of any file implicated in a finding, and
summarize a CSV register by class column to get instant class counts.

### Analysis and reference tooling

| Tool class | Use it for | Classification value |
|---|---|---|
| Semgrep | Encode a confirmed class as a searchable pattern | Turns one finding into a variant sweep |
| CodeQL | Prove source-to-sink paths for a class across a codebase | Separates reachable instances from lookalikes |
| Sanitizers (ASan, UBSan, MSan, TSan) | Produce precise defect evidence in local builds | Sanitizer type is strong root-cause evidence |
| Dependency scanners | Match versions against public advisories | Supplies exposure candidates, not final classes |
| Advisory databases (public) | Cross-reference instances and CWE mappings | Consistency check for labels and mappings |
| Crash triage tools | Group crashes by stack and fault type | Starting point for root-cause grouping |
| Debuggers | Inspect the failing state directly | Resolves contested classifications |
| Spreadsheet or register file | The classification record itself | Keeps class, fit, and reasoning auditable |

Semgrep and CodeQL guidance: write the query or rule from the confirmed
root cause, not the crash symptom; run it across the whole codebase to
find the class population; and save the query with the register so the
sweep can be repeated after fixes land. A class is closed by a clean
sweep plus a regression test, not by a patched line. For sanitizers,
record the sanitizer's own wording in the evidence: AddressSanitizer
distinguishes heap-buffer-overflow from use-after-free precisely, and
that precision makes the class label defensible; where a sanitizer and a
scanner disagree, sanitizer evidence from a reproduced trigger wins.
Never invent local paths, internal database names, or tool capabilities
in a record; name the real tool, its version, and its exact input, or
leave the tool out of the evidence.

The classification register: keep one per engagement with columns for ID,
title, product and version, component, primary class, CWE, fit, attack
vector, privileges required, impact summary, severity with reasoning,
status, evidence reference, and fix state. The register is the deliverable
that outlives individual reports.

## Evidence & reporting

Classified reports follow the chain: Evidence -> Finding -> Path.

- Evidence: observed behaviour, code location, sanitizer or tool output, and revision, stated without class jargon first.
- Finding: the defect claim, its primary class and CWE mapping, and the reasoning that places it in that class rather than a neighbouring one.
- Path: the route from attacker-controlled input, through the broken assumption, to the demonstrated impact, including preconditions.

### Evidence standards per class family

| Family | Minimum evidence for a confident label |
|---|---|
| Memory safety | Sanitizer report or debugger state showing the invalid access |
| Numeric | Values shown at the arithmetic site, with the wrap demonstrated |
| Injection | Input shown altering the structure of the interpreted output |
| Access control | Two identities or roles compared against the same object |
| Input handling | Crafted input shown reaching the unintended target or form |
| State and logic | The sequence of steps recorded, with the forbidden state reached |
| Cryptography | The primitive, mode, or verification step identified in code or traffic |
| Configuration | The live setting captured from the deployed system, not a sample file |
| Resource | Measured consumption against a stated baseline |
| Supply chain | Version and artefact provenance established, plus reachability |

### Reporting format for a classified finding

Each record states: ID; title naming component and defect in plain language; primary class and CWE with fit; affected product and versions; location; evidence items with revision and environment; the numbered path from source to impact; attributes (vector, privileges, interaction, preconditions); severity with its inputs shown; the closest public example if one genuinely matches, with the difference noted; fix direction at class level; variant sweep result; and status.

### Reporting rules

State class reasoning explicitly whenever the fit is approximate or
contested, separate class from this instance's severity in every summary,
never let a famous example lend its impact to a finding with different
reachability, keep old labels visible when reclassifying, and deliver
records only through the disclosure path agreed at intake.

## Defence notes

Classification exists to drive class-level defence. A defence that closes
one instance while its siblings survive is a delay, not a fix.

| Family | Class-level defence |
|---|---|
| Memory safety | Memory-safe languages or components, bounds-checked APIs, sanitizers in CI |
| Numeric | Checked arithmetic, canonical size types, range validation at boundaries |
| Injection | Parameterized interfaces, context-correct encoding, no string-built grammars |
| Access control | Centralized deny-by-default checks, per-object ownership tests |
| Input handling | Strict parsers, allowlist validation, canonicalize before validating |
| State and logic | Enforced state machines, idempotency, server-side sequence checks |
| Cryptography | Standard libraries and protocols, managed keys, verified defaults |
| Configuration | Hardened defaults, configuration review as code, drift detection |
| Resource | Quotas and limits on size, depth, count, time, and expansion |
| Supply chain | Pinned and verified dependencies, reproducible builds, update signing |

Defence reporting habits: report class counts next to instance counts
(the class count is the honest measure of remaining work), recommend the
defence at platform or shared-library level where one change closes many
instances, re-run the variant sweep after a fix and record the result,
track recurrence as a process signal, and prefer removing a dangerous
feature or sink over filtering its inputs when it is not essential.

## Common mistakes

| Mistake | Why it fails | Do this instead |
|---|---|---|
| Classifying by symptom | A crash label hides five different root causes | Determine root cause before assigning any class |
| Classifying by tool output | Scanner labels are proposals with known error rates | Confirm with evidence, then label |
| Using a category as a class | Broad buckets cannot guide a fix or a sweep | Use the narrowest accurate class and CWE |
| Recording several primary classes | Counts inflate and ownership blurs | One primary class; the rest are attributes |
| Borrowing severity from a famous example | Reachability and preconditions differ per instance | Assess this instance on its own evidence |
| Calling every IDOR missing authentication | The classes have different fixes and tests | Distinguish identity checks from object permission checks |
| Labelling chained impact as a new class | The chain is a path, not a second defect | Record chained effects as impact attributes |
| Forcing a label on weak evidence | Confident wrong labels corrupt the whole register | Mark unclassified, name the missing evidence |
| Ignoring fit quality | Approximate labels get quoted as exact | Record exact, approximate, or contested on every item |
| Grouping by crash signature only | One signature can cover several root causes | Group by root cause after triage |
| Splitting one root cause into many findings | Dashboards overstate risk and duplicate fixes | Group instances under one finding with all locations |
| Treating a dependency advisory as local proof | The vulnerable path may not be reachable locally | Verify version and reachability before classifying locally |
| Dropping the old label on reclassification | Trend history becomes incomparable | Keep label history with reasons in the record |
| Reporting class without a fix direction | The reader cannot act on the taxonomy | Pair every class with its class-level defence |

## Self-check

Before submitting any classification work, confirm each line:

- [ ] Authorization, target, scope, and handling rules are recorded.
- [ ] Every item is anchored to a product, version, and component.
- [ ] Root cause is stated in plain language before any class label.
- [ ] Each finding has exactly one primary class.
- [ ] CWE mappings are present where a clear match exists.
- [ ] Fit is recorded as exact, approximate, or contested.
- [ ] Secondary traits are attributes, not competing primary classes.
- [ ] Public examples are cited from public sources and summarized accurately.
- [ ] No example's severity has been borrowed for a different instance.
- [ ] Class, severity, and fix priority are separate fields.
- [ ] Duplicates are grouped by root cause, with all locations listed.
- [ ] A variant sweep was run or its absence is stated.
- [ ] Evidence meets the standard for the family being claimed.
- [ ] Unclassified items name the evidence still missing.
- [ ] Reclassifications keep their history and reasons.
- [ ] The register would let another analyst repeat the classification.
- [ ] Records were delivered only through the agreed disclosure path.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
