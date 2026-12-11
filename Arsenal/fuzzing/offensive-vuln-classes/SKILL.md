---
name: offensive-vuln-classes
description: Classify vulnerabilities in authorized research using a consistent taxonomy of defect classes, real-world examples, and impact criteria so findings are comparable, searchable, and fixable.
---

# Vulnerability Classes

A class name is a promise: it tells the reader what broke, why it broke, and what kind of fix will actually close the hole.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** A finding that fits no family cleanly is still classified: record the nearest class, mark the fit as approximate, and describe the mismatch. An honest approximate label beats a confident wrong one.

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

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Classification work often looks passive, because it starts with reading reports and code, but it regularly leads to building triggers, testing a deployed version, or handling embargoed details. Those steps need authorization first.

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

```mermaid
flowchart LR
    A["1 · Intake"] --> B["2 · Root cause determination"] --> C["3 · Class assignment"] --> D["4 · Real-world anchoring"] --> E["5 · Severity and priority inputs"] --> F["6 · Deduplication and variant grouping"] --> G["7 · Recording and handover"]
```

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

> [!TIP]
> Tooling supports classification by supplying instances, evidence, and cross-references. No tool assigns a defensible class on its own; tools propose, the analyst disposes.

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

## Deep taxonomy expansion

The tables above are the quick reference. This section expands the most
consequential classes into full working entries, one rigorous subsection
per class, so that an analyst can classify, defend the label, and brief
the fix without leaving this document. Every entry uses the same fields:
root cause, preconditions, detection signals, exploitation difficulty,
CWE mapping, and a real-world example where a public one genuinely
belongs to the class.

Exploitation difficulty is stated as a property of the class in a
typical modern deployment, not of any single instance: it assumes
contemporary mitigations (address space layout randomization, stack
canaries, non-executable memory, allocator hardening) unless the entry
says otherwise. An instance in an unmitigated embedded target can be
far easier than the class rating suggests, and the record for that
instance should say so explicitly.

### Use-after-free

**Root cause.** A pointer, reference, handle, or index continues to be
used after the object it denotes has been released. The code holds two
inconsistent beliefs at once: the owner believes the object's lifetime
has ended, and some other part of the program believes it has not. The
defect is a lifetime bookkeeping failure, not a size failure: every
access can be perfectly in-bounds for the allocation that used to exist
and still be wrong, because the storage may now belong to a different
object, a different type, or the allocator itself. Common shapes include
a dangling pointer left in a container after an element is erased, a
callback invoked after its target object was destroyed, an error path
that frees a structure while a worker thread still holds it, and a
reference count that is decremented one time too many so the object dies
while references remain.

**Preconditions.** The vulnerable code must be written in a language or
style with manual or semi-manual lifetime management, or must cross a
boundary where lifetimes are managed by hand (a C extension, a foreign
function interface, an object pool). The attacker needs a path that
frees the object and then reaches the stale use, and, for exploitation
beyond a crash, a way to influence what reoccupies the freed storage in
the window between the free and the use. Reachability of both the free
and the use from attacker-influenced input is what separates a latent
defect from a finding.

**Detection signals.** AddressSanitizer reports `heap-use-after-free`
with the allocation, free, and use stacks, which together are close to
conclusive evidence. In black-box work, the signal is a crash whose
faulting address or vtable-like pointer changes when the workload
between two operations changes, or corruption that appears only when a
create-delete-reuse sequence is performed in a specific order. Code
review signals: a free or delete that is not followed by nulling or
removing every alias, ownership transferred informally between modules,
and callbacks or observers registered without a matching deregistration
on every destruction path.

**Exploitation difficulty.** High in a hardened modern process,
moderate where the attacker controls allocation patterns. Reliable
exploitation normally requires grooming the allocator so the freed slot
is reoccupied with attacker-shaped data, then steering the stale use to
treat that data as a trusted object, often via a function pointer or
virtual table slot. Browsers and kernels, where this class has a long
public history, add partitioning, quarantines, and delayed reuse
precisely to break that grooming step.

**CWE mapping.** Primary: CWE-416 (Use After Free). Related: CWE-415
when the lifetime error is a double release, CWE-416's parent CWE-664
(Improper Control of a Resource Through its Lifetime), and CWE-825
(Expired Pointer Dereference) for the narrower dangling-pointer shape.

**Real-world example.** Use-after-free defects were the dominant
browser exploitation class through the 2010s: renderer engines in
multiple major browsers repeatedly shipped fixes for stale-object use in
document, style, and media handling, and exploit mitigations such as
heap partitioning and free-list quarantines were designed specifically
against this class. The lesson for classification is that the class
name, not the component name, predicted the mitigation that worked.

### Double free

**Root cause.** The same allocation is released twice. The first release
is correct; the second corrupts the allocator's bookkeeping, because
the allocator records the block as free while some structure, often the
block itself or a neighbouring free-list entry, still treats it as
live, or records it twice so it can be handed out to two owners at
once. Double frees usually arise from unclear ownership: two error
paths each free the same buffer, a cleanup routine frees memory that a
callee already freed, or a structure is freed field by field after the
whole structure was already released. The defect is small; the
consequence is that the allocator, the program's most trusted
bookkeeper, is now working from a false ledger.

**Preconditions.** Manual memory management with more than one plausible
owner of a block, and an attacker-reachable path that triggers the
second release. Many double frees hide on error paths, so the
precondition often includes a second, independent failure: a failed
allocation, a rejected parse, or an interrupted operation that runs two
cleanup routines in sequence.

**Detection signals.** Modern allocators abort loudly on many double
frees, so the field signal is often an allocator assertion or a crash
inside the free routine itself rather than at the defect site.
AddressSanitizer reports `attempting double-free` with both free stacks,
which names the defect directly. In review: a pointer freed in a helper
and again by its caller, cleanup labels that fall through into a second
free, and ownership comments that disagree with the code.

**Exploitation difficulty.** Moderate to high. Historic allocator
designs allowed a double free to be converted into an arbitrary write
with modest effort; contemporary allocators detect the common shapes
and abort, which converts many instances into denial of service.
Exploitation that remains possible usually goes through the two-owners
outcome: the block is allocated twice, and writes through one owner
corrupt the object seen by the other.

**CWE mapping.** Primary: CWE-415 (Double Free). Related: CWE-416 when
the second release is better described as use of an expired pointer,
and CWE-590 (Free of Memory not on the Heap) for the neighbouring
defect where the pointer being freed was never an allocation at all.

**Real-world example.** Double-free defects in widely deployed
libraries and in the glibc allocator's own hardening history drove a
generation of allocator checks: the public record of allocator
mitigations being added release after release, each aimed at a double
free or heap-metadata technique, is the clearest demonstration that
this class is fought at the allocator layer as much as in application
code.

### Type confusion

**Root cause.** A value or object is interpreted through a type other
than the one it actually has. The program's layout assumptions, field
offsets, method tables, or tag checks belong to type A, while the bits
in memory belong to type B. Sources include unchecked casts, unions
read through the wrong member, deserialization that trusts a type tag,
a just-in-time compiler that optimizes on a type assumption an attacker
can invalidate, and language runtimes that let a script-level value be
treated as a native object. Once the interpretation diverges from
reality, bounds checks, permission fields, and function pointers are
all read from the wrong offsets, so a single confusion can manufacture
several other classes at once.

**Preconditions.** A boundary where types are asserted rather than
proven: a cast, a union, a deserialization step, a JIT speculation, or
a plugin interface. The attacker needs to control which real type
reaches the point where the wrong type is assumed, and usually needs
two object layouts whose fields overlap in a useful way, so that a
length, a pointer, or a flag in one layout lands on a security-relevant
field in the other.

**Detection signals.** Sanitizer coverage is weaker here than for
spatial errors: a confused access is often in-bounds for the real
allocation, so AddressSanitizer may stay silent. Signals are crashes at
implausible pointer values that turn out to be data fields of another
object, a length field that changes when an unrelated field is written,
and, in JIT engines, a miscompilation that disappears when optimization
is disabled. Review signals: casts without a preceding tag check,
unions whose discriminator is attacker-influenced, and runtime type
checks performed once and then assumed across a mutation.

**Exploitation difficulty.** High to establish, but high-value once
established. A good confusion primitive typically yields a controlled
read/write or a fake object, which is why type confusion has been a
recurring class in browser engine exploitation: the JIT and object
model provide many assertion boundaries, and one broken assumption can
be amplified into a general memory primitive.

**CWE mapping.** Primary: CWE-843 (Access of Resource Using
Incompatible Type, "Type Confusion"). Related: CWE-704 (Improper
Control of Generation of Code) is not a substitute; keep CWE-843 for
the defect itself, and record CWE-191 or CWE-125 only when a separate
numeric or spatial defect is independently present.

**Real-world example.** Public browser exploitation write-ups across
the last decade repeatedly feature JavaScript engine type confusion as
the initial primitive: an optimizer or runtime routine assumes an
array or object shape, the attacker mutates the shape at the one moment
the assumption is stale, and the resulting confused access is built
into a read/write primitive. The classification lesson is to name the
confusion as primary even when the demonstrated impact is an
out-of-bounds access, because the fix belongs at the type check, not at
the access site.

### Out-of-bounds write

**Root cause.** A store writes past the end (or before the start) of
the object it was meant to modify. The length or index used for the
store is not reconciled with the destination's real capacity. The
mismatch comes from a missing check, a check performed against the
source size instead of the destination size, a check performed before a
later transformation changes the length, or arithmetic that produced a
plausible-looking but wrong bound. The write itself is usually a
legitimate operation; what is broken is the program's belief about how
much room it has.

**Preconditions.** Attacker influence over the length, the index, or
the content being written, plus a destination whose capacity is fixed
or computed separately. The class is most dangerous where the
destination is adjacent to control data: saved frame slots on a stack,
allocator metadata on a heap, or function pointers and length fields in
a neighbouring object. Network-reachable parsers and decoders are the
classic habitat because they copy attacker-supplied lengths into
fixed structures all day.

**Detection signals.** AddressSanitizer reports `heap-buffer-overflow`,
`stack-buffer-overflow`, or `global-buffer-overflow` on WRITE with the
exact offset past the object, which settles the classification.
Hardware watchpoints and page-protection tooling catch the same event
in production-like builds. In review: copy calls whose length argument
comes from the input rather than from the destination's capacity,
loops whose exit condition is checked after the store rather than
before, and size fields trusted from a header without reconciliation
against the bytes actually present.

**Exploitation difficulty.** Varies more than any other memory class.
In an unmitigated process with attacker-controlled content, an
out-of-bounds write over a saved return address or a function pointer
is among the most direct routes to code execution. Under modern
mitigations the write must usually be shaped into a data-only attack:
corrupting a length, a flag, a credential pointer, or an adjacent
object's method table. Difficulty is therefore recorded per instance,
with the overwritten neighbour named whenever it is known.

**CWE mapping.** Primary: CWE-787 (Out-of-bounds Write). Children and
neighbours worth distinguishing: CWE-121 (stack-based), CWE-122
(heap-based), CWE-124 (write before the start of the buffer, the
"underwrite"), and CWE-788 (access using an out-of-range index into a
container). When bad arithmetic produced the bound, CWE-680 or CWE-190
is the earlier broken assumption and takes the primary label under the
decision procedure in this skill.

**Real-world example.** EternalBlue (CVE-2017-0144) was a buffer
overflow class defect in a widely deployed network file-sharing
service: a size miscalculation in the server let a crafted request
write beyond its buffer, and because the service was reachable before
authentication on countless machines, the instance was wormable. The
classification lesson is the one this skill repeats: the class was
ordinary, the reachability was not, and severity came from the pairing.

### Out-of-bounds read

**Root cause.** A read uses a length or index beyond the object it was
meant to read from, and the extra bytes are returned, compared,
branched on, or otherwise allowed to influence observable behaviour.
The root causes mirror the write side: a claimed length trusted over
the real length, an index not checked against the container, a
terminator assumed rather than verified, or a structure field read from
a shorter variant of the structure. The read does not corrupt anything
itself, which is why the class is chronically under-prioritized; its
damage is disclosure, and disclosure of the wrong bytes, such as
private keys or session material, is total for the affected secret.

**Preconditions.** The attacker must be able to steer the length or
index and must have a channel through which the over-read bytes come
back: echoed in a response, used to build a reply, or inferable from
timing or error differences. An over-read into unmapped memory usually
crashes instead, so exploitable instances live where the read stays
inside mapped, populated memory: adjacent heap objects, a process's
own key material, or a shared buffer.

**Detection signals.** AddressSanitizer reports the read-side variants
of the buffer-overflow family; MemorySanitizer catches the related
case where the over-read bytes are uninitialized. The classic field
signal is a response that is longer than the input justifies, or whose
tail changes between identical requests because it contains whatever
memory followed the source object. Review signals: a length field
taken from the message itself and used to size a reply, string
operations on buffers that are not guaranteed to be terminated, and
structure casts applied to short inputs.

**Exploitation difficulty.** Low to moderate for disclosure once the
echo channel exists: the attacker typically needs no allocator grooming
and no mitigation bypass to receive the bytes. The difficulty lies in
aiming: the attacker often cannot choose exactly which memory follows
the source, so the value of the instance depends on what the process
keeps nearby. Repetition helps the attacker, because each request can
sample a fresh slice.

**CWE mapping.** Primary: CWE-125 (Out-of-bounds Read). Related:
CWE-126 (over-read of a buffer that should be null-terminated or is
read as a string), CWE-127 (under-read), CWE-200 when the record is
about the exposure impact rather than the defect, and CWE-457 when the
leaked bytes were never initialized at all, which makes the root cause
an initialization failure rather than a bounds failure.

**Real-world example.** Heartbleed (CVE-2014-0160) is the canonical
instance: the TLS heartbeat extension echoed back a number of bytes
taken from a length field in the request without checking that the
request actually contained that many bytes, so a small crafted request
could return up to a large slice of the server process's memory,
including, in public demonstrations, private key material. The fix
closed the class by reconciling the claimed length with the real one,
and the incident remains the standard proof that a read-only defect can
be a total compromise of confidentiality.

### Uninitialized memory use

**Root cause.** A value is read before anything has written a defined
value to it on the path being executed. The storage contains whatever
was there before: leftovers of a previous object, fragments of other
requests, or, when the memory is returned to a user, data belonging to
someone else. Sources include a structure partially filled by a parser
and then copied out whole, a variable assigned only on one branch, a
buffer reused without clearing, padding bytes between structure fields
that the compiler never initializes but a copy operation faithfully
transmits, and error paths that return a success-shaped object with
fields nobody set.

**Preconditions.** A path on which the write is skipped but the read
still happens, and a consumer for the undefined value: a comparison
that decides a security question, an output buffer sent to a peer, or a
pointer or length field that later steers a memory operation. The
class is worst where structures cross a trust boundary, kernel to
user, service to client, or tenant to tenant, because the leftover
content then belongs to the other side of the boundary.

**Detection signals.** MemorySanitizer is the dedicated instrument and
reports `use-of-uninitialized-value` with the origin of the storage.
Valgrind's Memcheck reports the conditional-jump and syscall variants.
Field signals are nondeterminism: identical inputs producing different
outputs, padding bytes in a protocol capture that are not zero and
change between runs, and information disclosure whose content looks
like fragments of unrelated data. Review signals: structures returned
by value after partial field assignment, `sizeof` copies of structures
with padding, and buffers allocated but written only up to a parsed
length while the full allocation is transmitted.

**Exploitation difficulty.** Low for disclosure when the uninitialized
bytes are copied into an output: no shaping is needed, only repetition
and patience. Higher when the undefined value must steer control flow,
because the attacker must also arrange for the leftover content to be
a value they chose, usually by priming the allocator with a freed
object of the right size.

**CWE mapping.** Primary: CWE-457 (Use of Uninitialized Variable).
Related: CWE-908 (Use of Uninitialized Resource) for the broader
resource form, CWE-909 (Missing Initialization of Resource), CWE-456
(Missing Initialization of a Variable), and CWE-200 when recording the
disclosure impact of leaked leftovers.

**Real-world example.** Public kernel security history contains a long
series of information-disclosure fixes whose root cause was a
structure copied to user space with uninitialized padding or unset
fields, leaking kernel memory contents to any local caller. The class
lesson generalizes: the defect is rarely the copy, it is the gap
between what the code believes the structure contains and what was
actually written, and the fix that closes the class is initializing at
allocation or construction, not auditing each copy site forever.

### Stack and heap overflow distinctions

Stack and heap overflows are the same spatial defect in two different
neighbourhoods, and the neighbourhood decides the exploitation shape,
the detection tooling, and often the fix owner, so the distinction is
worth recording even though both sit under out-of-bounds write.

| Dimension | Stack overflow (CWE-121) | Heap overflow (CWE-122) |
|---|---|---|
| Destination | Fixed-size local array in a function frame | Dynamically allocated object |
| Neighbours | Saved registers, saved return address, other locals | Allocator metadata, adjacent live objects |
| Size known | At compile time, from the declaration | At run time, from the allocation call |
| Classic control target | The saved return address | Function pointers and method tables in neighbours |
| Typical mitigation | Stack canaries, frame layout, safe copy APIs | Allocator checks, object partitioning, guard pages |
| Crash signature | Fault on return, corrupted frame values | Fault inside allocator, or later in a neighbour's use |
| Common source | String and formatted copies into locals | Length-driven copies into parsed structures |

**Root cause (shared).** A copy or store exceeds a fixed destination.
On the stack the destination's size was decided by a declaration the
input cannot change; on the heap it was decided by an allocation whose
size computation is itself a frequent co-defendant, which is why heap
overflows so often pair with an integer defect as the earlier broken
assumption.

**Preconditions (distinguishing).** A stack instance needs a call path
that reaches the vulnerable function with attacker-sized input while
the frame is live. A heap instance additionally needs the allocation
and the overflowing copy to disagree, and exploitation usually needs
some influence over what object is allocated next door, which is why
heap work is described as grooming and stack work is not.

**Detection signals (distinguishing).** Sanitizer wording names the
neighbourhood directly (`stack-buffer-overflow` versus
`heap-buffer-overflow`). A stack instance often crashes at function
return with an instruction pointer the attacker recognizes; a heap
instance often crashes later, in unrelated code, when the corrupted
neighbour is used, so the crash site is evidence about the class, not
just about severity.

**Exploitation difficulty (distinguishing).** Historically the stack
form was the easier of the two because the control target sits at a
fixed offset from the destination; canaries and non-executable stacks
were aimed at exactly that route. The heap form demands more
preparation but survives different mitigations, and modern practice
treats both as serious; the record should state which neighbourhood,
which neighbour is corrupted, and which mitigation stands in the way,
rather than a generic "buffer overflow, exploitable".

**CWE mapping.** CWE-121 (Stack-based Buffer Overflow) and CWE-122
(Heap-based Buffer Overflow), both children of CWE-787. Do not use
CWE-120 (the classic unchecked-copy parent) as the primary label when
the narrower neighbourhood is known; record CWE-120 only for legacy
advisory cross-referencing.

**Real-world example.** The EternalBlue instance above was exploited
against a kernel-side pool allocation, a heap-neighbourhood defect,
while the long public history of network daemon exploits in the early
2000s was dominated by stack-neighbourhood defects in request-handling
functions. The two eras teach the same lesson from opposite sides:
mitigations retire neighbourhoods one at a time, and classification
that records the neighbourhood predicts which mitigation matters.

### Integer overflow

**Root cause.** An arithmetic operation produces a result larger than
the type can represent, and the value wraps to a small number (for
unsigned types) or becomes implementation-defined or negative (for
signed types). The defect is rarely the arithmetic itself; it is the
later use of the wrapped value as if it were the true result, most
often as an allocation size, a copy length, a loop bound, or an index.
The program computed a lie and then trusted it with memory.

**Preconditions.** Attacker influence over one of the operands, usually
a count, a dimension, or a length from the input, and a downstream use
of the result in a size context. The classic shape is a multiplication
of element count by element size when allocating space for an array:
each operand is individually reasonable, the product is not, the
allocation succeeds at the wrapped small size, and the copy that
follows writes the true amount.

**Detection signals.** UndefinedBehaviorSanitizer reports signed integer
overflow directly; unsigned wrap must be hunted with explicit checks or
instrumented builds because the language defines it. Field signals: an
allocation or length in a log or debugger that is inexplicably smaller
than the inputs justify, and crashes that need implausibly large counts
or dimensions to trigger. Review signals: multiplication or addition
feeding an allocation or copy with no overflow check, and size
computations mixing types of different widths.

**Exploitation difficulty.** The overflow itself is usually easy to
trigger with a crafted count; the difficulty is converting the
resulting undersized allocation into controlled corruption, which
makes the instance a compound finding: integer overflow as primary
class, out-of-bounds write as the demonstrated consequence. Records
should keep that ordering, because fixing only the copy site leaves the
arithmetic free to undersize a different allocation tomorrow.

**CWE mapping.** Primary: CWE-190 (Integer Overflow or Wraparound).
Related: CWE-680 (Integer Overflow to Buffer Overflow) for the
compound shape, CWE-191 for the subtraction mirror image, and CWE-128
(Wrap-around Error) as the parent concept.

**Real-world example.** Media and image parsing libraries have a long
public record of count-times-size overflows: a crafted file declares a
huge number of rows, frames, or components, the allocation wraps small,
and the decoder writes the real data past it. The Stagefright-era
Android media defects included exactly this family of arithmetic and
bounds failures in a component that processed files from untrusted
senders automatically, which is why the incident is used to teach that
preconditions include how input arrives, not only what it contains.

### Integer underflow, signedness, and truncation

These three are grouped because they are one failure of numeric
imagination in three costumes: the program assumes a value lives in a
range, and the value escapes the range at the bottom, across the sign
boundary, or through a narrowing conversion.

**Root cause.** Underflow: a subtraction whose result would be negative
wraps, in an unsigned type, to an enormous positive value, typically
when a length is reduced by a header size the input did not actually
include. Signedness error: a signed value, often negative after an
error return, is compared or used where an unsigned value is expected,
so minus one becomes the largest possible length. Truncation: a value
is stored into a narrower type, a 64-bit length into a 32-bit field or
a size into a 16-bit protocol field, discarding the high bits that made
it large, so a check performed on the wide value is honoured by nobody
when the narrow value is used.

**Preconditions.** A length, count, or offset that the attacker can
push toward a boundary: zero for underflow, the sign boundary for
signedness, and the width boundary for truncation. Truncation needs a
type boundary in the code, which is common at protocol, file format,
and API edges where field widths are fixed by a specification written
when large values seemed impossible.

**Detection signals.** UBSan and explicit range-check builds catch some
shapes; the reliable field signal is a length that becomes enormous or
tiny after a small, plausible input change, such as declaring slightly
less data than a header requires. Review signals: subtraction on a
length before the check that the length is sufficient, error returns
of minus one flowing into size parameters, casts to narrower types in
size paths, and comparisons mixing signed and unsigned operands, which
many compilers will flag if warnings are enabled and read.

**Exploitation difficulty.** Moderate. The numeric event is easy to
trigger; conversion into memory corruption follows the same path as
integer overflow, and conversion into a bypass is sometimes even
simpler: a negative price, a negative count, or a truncated length that
passes a limit check is a logic-level win without any memory work.

**CWE mapping.** CWE-191 (Integer Underflow), CWE-195 (Signed to
Unsigned Conversion Error), CWE-196 (the reverse conversion), CWE-197
(Numeric Truncation Error), with CWE-129 (Improper Validation of Array
Index) and CWE-839 (numeric range comparison without a minimum check)
as frequent companions. Record the specific one; "integer issue" is a
symptom label, not a class.

**Real-world example.** Length-minus-header underflows are a recurring
public pattern in protocol parsers: a message claims a total length
smaller than the fixed header, the parser subtracts, obtains a huge
remaining length, and copies accordingly. The pattern has appeared in
network stacks, file format readers, and media parsers across decades,
which is why the class-level defence is always stated the same way:
validate the length against the minimum before any arithmetic touches
it, and do size arithmetic in a checked, single, wide type.

### SQL injection

**Root cause.** A query is built by concatenating untrusted input into
the text of the query, so the input stops being a value and becomes
part of the query's structure. The database cannot tell which words
the developer wrote and which the attacker supplied, because at the
point of execution there is only one string. Every other injection
class is this same failure wearing a different interpreter's clothes.

**Preconditions.** A data path from attacker-controlled input to a
query built by concatenation, formatting, or string interpolation, in
any layer: application, ORM escape hatch, reporting tool, or stored
procedure that itself builds dynamic SQL. No special privilege is
needed beyond reachability of the feature that issues the query, which
is why login forms, search boxes, and sort parameters are the classic
habitats.

**Detection signals.** Behavioural: the query's result set changes when
the input contains a quote, a comment marker, or a boolean expression,
and errors from the database leak into responses. Timing signals
appear when the database can be made to delay conditionally. Review
signals are unambiguous: string concatenation or format calls in query
construction, blocklist filters standing in for parameterization, and
escaping applied by hand at some call sites but not others.

**Exploitation difficulty.** Low where error messages or result
differences are observable, because the attacker gets feedback on each
attempt; moderate in blind settings, where the same extraction is done
through boolean or timing side channels at higher request cost. Impact
ranges from authentication bypass through full database read to, in
some configurations, command execution through database features, and
the record should state the demonstrated impact rather than the
theoretical maximum.

**CWE mapping.** Primary: CWE-89 (Improper Neutralization of Special
Elements used in an SQL Command). Related: CWE-564 for the Hibernate
query-language variant, CWE-943 as the parent covering other query
languages, and CWE-20 only when nothing narrower fits, which for SQL
injection it always does.

**Real-world example.** The MOVEit Transfer incidents of 2023 were
driven by an SQL injection in a widely deployed managed file transfer
product; the injection let unauthenticated attackers reach the
application's database, and because the product sat inside thousands of
organizations, one class instance in one product became a mass
data-theft event. The classification lesson: the class was the oldest
one in this document, and reachability plus deployment concentration
did all the damage.

### OS command injection

**Root cause.** Input is concatenated into a command line that a shell
or a command interpreter parses, so shell metacharacters in the input
become command structure: separators start new commands, substitutions
execute, and redirections write files. Where no shell is involved, the
neighbouring defect is argument injection, in which the input is taken
as an additional option by the invoked program.

**Preconditions.** A feature that shells out: invoking a system tool
for conversion, lookup, compression, network diagnosis, or file
handling, with any part of the command built from user input. The
feature is often a convenience wrapper written early and forgotten,
which is why inventories of shell-outs belong in every review of this
class.

**Detection signals.** Behavioural: a separator or substitution in the
input produces the side effect of a second command, visible directly,
through a created file, or through a timing difference when the second
command sleeps. Review signals: shell invocation APIs with string
commands, `shell=True`-style flags, command strings built by
formatting, and sanitization that blocklists a few characters while
leaving the interpreter's full grammar available.

**Exploitation difficulty.** Low once the sink is reached, because the
interpreter does the work: the injected command runs with the service
account's privileges and needs no memory corruption and no mitigation
bypass. The real difficulty for an attacker is finding the sink, which
is a reconnaissance problem, not an exploitation problem; defenders
should therefore treat any confirmed instance as effectively
pre-authenticated code execution at the service's privilege level,
adjusted only for network reachability.

**CWE mapping.** Primary: CWE-78 (Improper Neutralization of Special
Elements used in an OS Command). Related: CWE-88 (Argument Injection)
for the no-shell variant, CWE-77 (Command Injection, the generic
parent), and CWE-74 for injection into other control planes.

**Real-world example.** Public incident history is full of command
injection in network appliance and router administration interfaces,
where diagnostic features such as ping or traceroute wrappers passed an
address field into a shell; the pattern repeated across vendors and
years because the feature shape, a form field glued to a system tool,
is identical everywhere. Classify the pattern, sweep for the shape,
and the class closes; patch the one field and it returns wearing a
different label.

### Code injection

**Root cause.** Input is evaluated as code: passed to an eval-style
function, compiled as a template or expression, resolved through a
lookup mechanism that interprets it, or deserialized into behaviour.
The program hands the interpreter input that was only ever meant to be
data. The interpreter varies, expression languages, template engines,
scripting runtimes, rule engines, but the broken assumption is one:
that a data channel can carry expressions safely.

**Preconditions.** A feature that evaluates: dynamic expressions in
reports or filters, template rendering of user-supplied text, plugin
or rule systems, lookup and naming resolution that supports
expressions, or an administrative console with an expression field
reachable by lower-privileged users. The most dangerous instances hide
in features nobody thinks of as code: logging configuration, search
syntax, and naming lookups.

**Detection signals.** Behavioural: a harmless arithmetic or string
expression in the input is evaluated and its result, not its text,
appears in the output; error messages name an expression engine.
Review signals: eval and compile calls, template engines configured to
accept templates from users, expression-language evaluation of request
data, and lookup features enabled by default in library configuration.

**Exploitation difficulty.** Low once evaluation is confirmed, for the
same reason as command injection: the platform executes the payload.
The work is payload dialect, learning which objects the expression
language exposes, not exploitation mechanics. Severity is bounded by
the sandbox, if any, and the record should state whether evaluation
runs in a restricted context or with the application's full object
graph in reach, because that difference is the whole severity story.

**CWE mapping.** Primary: CWE-94 (Improper Control of Generation of
Code). Related: CWE-95 (Eval Injection) for the direct eval shape,
CWE-917 (Expression Language Injection), CWE-1336 (Server-Side
Template Injection), and CWE-502 when the evaluation arrives disguised
as deserialization.

**Real-world example.** Log4Shell (CVE-2021-44228) is the defining
instance: a logging library's message lookup feature would resolve
naming-directory expressions embedded in logged text, so any string an
attacker could get logged, a username, a user agent, a chat message,
could trigger the application to fetch and load code from an
attacker-controlled server. The class lesson is that the sink was a
feature, enabled by default, in a component present in an enormous
share of the world's Java services; classification by root cause, data
evaluated as a lookup expression, is what made the variant sweep
possible.

### Cross-site scripting

**Root cause.** Input is emitted into a page, script, or document
without encoding appropriate to the context it lands in, so the
victim's browser executes it as script under the site's origin. The
defect is a context error: the same input is harmless in one context
and code in another, and generic escaping that ignores context is the
usual reason a fix fails. Stored, reflected, and DOM-based forms are
delivery attributes of one class, not three classes.

**Preconditions.** A victim browser visiting a page that includes the
input, for the stored form; a victim induced to open a crafted link,
for the reflected form; and client-side code that writes input into a
dangerous sink, for the DOM form. Impact requires the site origin to
be worth something: a session, an authenticated application, or user
trust in the page's content.

**Detection signals.** Behavioural: a probe string containing markup
or a script expression is returned unencoded in a context where it
executes, confirmed in a real browser rather than inferred from source
alone. Review signals: direct writes to document sinks, template
auto-escaping disabled or bypassed with safe-marking flags, and
encoding applied for the HTML context while the value lands in a
script, attribute, or URL context.

**Exploitation difficulty.** Low for the injection itself; the
severity work is in what the origin allows, session riding, actions
performed as the victim, and data read from the page. Modern browser
mitigations and content security policy raise the cost of some shapes
without closing the class, and the record should note the policy
actually deployed rather than assuming one.

**CWE mapping.** Primary: CWE-79 (Improper Neutralization of Input
During Web Page Generation). Related: CWE-80 for the narrower
script-related neutralization failures, CWE-116 (Improper Encoding or
Escaping of Output) as the parent concept, and CWE-352 recorded
separately when the demonstrated impact is a forged state-changing
action rather than script execution itself.

**Real-world example.** The long public history of stored scripting
flaws in comment, profile, and messaging features, including worms
that propagated profile to profile in early social platforms by
scripting themselves into each viewer's page, established the class's
signature lesson: when the payload is stored, the victim count is the
audience of the page, and the attacker needs no further delivery
mechanism. Classify by the missing context encoding, and the fix,
context-correct output handling at the framework layer, follows.

### Remaining injection classes

The rest of the injection family shares the SQL entry's root cause and
differs only in interpreter and payload grammar. They are recorded
individually in a register, because the fix owner and the sweep pattern
differ, but they are expanded here as one entry to keep the family
visible as a family.

| Class | Interpreter | CWE | Distinctive signal |
|---|---|---|---|
| LDAP injection | Directory filter parser | CWE-90 | Wildcards and parentheses change which entries match |
| XPath injection | XML path evaluator | CWE-643 | A tautology expression returns sibling nodes |
| XML external entity | XML parser | CWE-611 | A defined external entity resolves to a file or URL |
| Header injection | HTTP response writer | CWE-113 | A line break in input creates a new response header |
| Argument injection | Invoked program's option parser | CWE-88 | An input value starting with a dash is consumed as a flag |
| Template injection | Template engine | CWE-1336 | Delimiters in input are evaluated as template syntax |
| Unsafe deserialization | Object reconstruction layer | CWE-502 | The payload names types or triggers construction behaviour |
| Log injection | Log reader and downstream tooling | CWE-117 | Forged lines or terminal escapes appear in log output |

**Root cause (shared).** A grammar boundary is crossed without
neutralization: data becomes filter, path, entity, header, option,
template, or object graph. For deserialization the grammar is the type
system itself: the payload specifies what gets built, and gadget chains
in the application's own classes turn construction into execution.

**Preconditions (shared).** Reachability of the interpreter with
attacker-shaped input, and an interpreter configured permissively:
external entities enabled, templates accepted from users, a rich class
graph available to the deserializer. Configuration is a precondition
worth recording, because the same library is safe in one deployment
and a finding in another.

**Detection signals (shared).** Each interpreter answers probes in its
own grammar; the universal signal is that a metacharacter changes
structure rather than content, a query returns more, a parser reaches
out to a file or address, a response gains a header. Review signals
are the family resemblance: concatenation into any interpreted string,
parsers created without hardening flags, and deserializers pointed at
untrusted bytes.

**Exploitation difficulty (shared).** Low to moderate, scaling with
how much feedback the interpreter returns. Deserialization sits at the
high end of effort because a working payload must be assembled from
the target's own classes, but its impact, code execution inside the
application, matches the effort.

**CWE mapping.** Per the table; the parent for the whole family is
CWE-74 (Improper Neutralization of Special Elements in Output Used by a
Downstream Component). Record the narrow child, never the parent, when
the interpreter is known.

**Real-world example.** The Equifax breach of 2017 was publicly
attributed to an unpatched framework vulnerability of the
expression-evaluation family in a dispute portal: the class was known,
the fix existed, and the failure was exposure tracking, the same
lesson the taxonomy table draws from it. The example is recorded here
without borrowing its scale: most instances of this family are found
in internal tools with a fraction of the audience and the same root
cause.

### Race conditions and TOCTOU

Race defects are grouped because they share a shape, an assumption
that was true when checked and false when used, but the two main forms
differ in what races: the filesystem and external world in TOCTOU, and
the program's own threads or requests in concurrent-execution races.

**Root cause.** TOCTOU (CWE-366, with CWE-367 for the classic
check-then-use form): a decision is made from a property of a named
object, a path's existence, ownership, or type, and the object is then
reached again by name, leaving a window in which an attacker who can
change what the name points to substitutes a different object.
Concurrent execution (CWE-362): shared state is read, modified, and
written back in steps that are not atomic, so two executions interleave
and one update is lost, duplicated, or applied to a half-updated
state. In web systems the second form appears as parallel requests
against a balance, a counter, a one-time token, or an inventory count.

**Preconditions.** For TOCTOU: an attacker who can influence the object
between check and use, classically a writable directory on the path, a
symlink the attacker can plant, or a file the attacker can replace.
For concurrency: the ability to issue overlapping operations, which
any network client has, plus shared mutable state guarded by
application logic rather than by an atomic operation or a transaction.
Privileged helper programs that operate on user-controlled paths are
the historic TOCTOU habitat; multi-step financial and quota operations
are the modern concurrency habitat.

**Detection signals.** ThreadSanitizer reports data races with both
access stacks in local builds. Field signals: a check that passes and
a use that fails or acts on different data when the target is swapped
rapidly; balances or counters that end in impossible states under
parallel load; a one-time action that succeeds twice when fired
simultaneously. Review signals: existence or permission checks on a
path followed by opening the same path, read-modify-write sequences on
shared fields with no lock, transaction, or atomic update in sight,
and uniqueness enforced by a select-then-insert pair instead of a
constraint.

**Exploitation difficulty.** Moderate, and probabilistic: the attacker
must win a timing window, so success is measured in attempts rather
than in a single crafted input. Windows can be widened, by slowing the
victim with large inputs or many competing operations, and attempts
are usually free and quiet, which is why a narrow window is a
mitigation, not a fix. The class-level fix removes the window:
operate on the already-opened object rather than the name, or make the
operation itself atomic.

**CWE mapping.** CWE-366 (Race Condition within a Thread), CWE-367
(Time-of-check Time-of-use), CWE-362 (Concurrent Execution Using
Shared Resource with Improper Synchronization), CWE-384's neighbour
CWE-294 for the replay form in which the raced resource is a token's
unused state, and CWE-696 (Incorrect Behavior Order) for ordering
failures that are not strictly concurrent. Record TOCTOU only when a
check and a use are genuinely separate operations; a single unsynchronized
update is CWE-362.

**Real-world example.** Dirty COW (CVE-2016-5195) was a race in the
Linux kernel's copy-on-write handling: two operations on a private
read-only memory mapping could interleave so that a write landed in the
underlying file instead of a private copy, letting an unprivileged
local user modify files they could only read, including system
binaries. The classification lesson is that the defect was a race in a
core invariant, present for years, and its severity came from the
invariant it broke, not from the size of the window.

### Cryptographic failure classes

Cryptographic failures are classified by which promise broke: secrecy,
integrity, authenticity, or unpredictability. The algorithm's name is
rarely the root cause; the root cause is a choice, a verification step
skipped, a key handled like data, or randomness that was not random.

| Subclass | Broken promise | CWE | Typical recognition signal |
|---|---|---|---|
| Weak or broken algorithm | Secrecy or integrity over time | CWE-327 | Obsolete cipher, short key, or deprecated protocol version |
| Misused mode or construction | Secrecy or integrity in practice | CWE-323 / CWE-780 | Reused nonce or IV, unauthenticated encryption, ECB pattern leakage |
| Insufficient randomness | Unpredictability | CWE-338 / CWE-337 | Tokens derived from time, counters, or a seeded weak generator |
| Improper certificate validation | Authenticity of the peer | CWE-295 | Any certificate accepted, or validation errors ignored |
| Improper signature verification | Authenticity of data | CWE-347 | Modified signed content still accepted |
| Weak password storage | Secrecy after database leak | CWE-916 | Fast, unsalted, or reversible password protection |
| Missing encryption | Secrecy in transit or at rest | CWE-311 / CWE-319 | Secrets readable in storage, backups, or network captures |
| Key management failure | All of them, eventually | CWE-321 / CWE-798 | Hardcoded, shared, embedded, or never-rotated keys |

**Root cause.** A security property was delegated to a mechanism that
does not provide it: a fast hash asked to resist offline guessing, a
checksum asked to authenticate, a random generator seeded from the
clock asked to be unpredictable, a TLS stack asked to verify a peer
whose errors the code ignores. The unifying shape is a mismatch between
the property the design assumes and the property the mechanism has.

**Preconditions.** Varies by subclass and must be recorded per
instance: offline access to a leaked database for password storage;
a network position for certificate validation failures; prediction
within a feasible window for weak randomness; and mere possession of a
shipped artefact for hardcoded keys, which is why embedded keys are
treated as already public.

**Detection signals.** Configuration and code evidence dominate:
algorithm and mode identifiers in code or handshakes, key lengths,
generator seeding calls, validation callbacks that return success
unconditionally, password hashes recognizable by format in a database
sample. Behavioural confirmation includes accepting a wrong-name or
self-signed certificate, predicting a token after observing a few, and
identical ciphertext blocks betraying a pattern-preserving mode.

**Exploitation difficulty.** Spans the widest range in this taxonomy.
Accepting any certificate and using a hardcoded key are trivially
exploited once found. Weak password storage converts a leak into
credential compromise at a cost set by the hash choice, which the
attacker pays offline and at leisure. Genuinely breaking a weakened
but real primitive is expert work; the classification must therefore
name the exact subclass, because "weak crypto" as a label hides the
difference between a configuration fix and a research result.

**CWE mapping.** Per the table. Keep CWE-327 for algorithm choice,
CWE-338 for entropy source quality, CWE-295 and CWE-347 for the two
verification failures, which have different owners, client networking
versus data processing, and CWE-916 for password storage specifically
rather than the generic CWE-327 it is often filed under.

**Real-world example.** The public history of transport security
includes large-scale downgrade and validation failures: protocols and
clients that would accept export-grade or otherwise weakened
parameters, and mobile applications found by academic studies to accept
invalid certificates in bulk. The pattern-level lesson, which the
studies stated and the taxonomy keeps, is that verification code fails
open by default in real codebases: an error path nobody tested quietly
becomes the accept path, so the class-level defence is a library whose
only easy route is the verifying one.

### Logic flaws

Logic flaws are defects in what the program means, not in how it
handles memory or input. The code does exactly what it was written to
do; what it was written to do is exploitable. This family resists
scanners more than any other, because there is no dangerous function to
grep for, only a rule that is wrong, missing, or enforced in the wrong
place.

**Root cause.** A business or security rule exists in the designer's
head, or in a requirements document, but is absent, incomplete, or
misplaced in the code. Recurring shapes: a check performed on the
client and trusted by the server; a multi-step workflow whose later
steps do not verify that earlier steps happened; a quantity, price, or
limit taken from the request instead of recomputed from server state;
a state machine with a transition nobody listed but the code allows;
an invariant, such as "a voucher is redeemed once", that no single
component enforces because each assumes another does.

**Preconditions.** Usually nothing more exotic than an ordinary
account and knowledge of the workflow, which is why this family
dominates real-world abuse reports: the attacker needs no malformed
input at all, only a sequence of well-formed requests the designers
did not imagine being sent. Preconditions worth recording are the role
required, the workflow knowledge assumed, and whether the flaw needs
one account or two.

**Detection signals.** There is no sanitizer for meaning. Signals come
from differential and stateful testing: the same action succeeding
with a step skipped, a negative or zero quantity accepted, a limit
that resets when approached from a different endpoint, two accounts
whose combined actions violate a rule each respects alone, and totals
that disagree between the screen, the API, and the ledger. Review
signals: prices and totals present in request bodies, workflow state
carried in client-supplied tokens without server verification, and
checks that appear on one endpoint for an object and are absent on its
sibling endpoints.

**Exploitation difficulty.** Low, typically the lowest in this
taxonomy, because nothing about the request is malformed and no
mitigation stands in the way; the only cost is understanding the
workflow well enough to see the gap. Detection difficulty is the
mirror image: high for defenders, because the traffic looks legitimate
and often only becomes visible in aggregate, in refund rates, inventory
drift, or balances that do not reconcile.

**CWE mapping.** CWE-840 (Business Logic Errors) is the family label;
prefer the narrower member when one fits: CWE-841 (Improper
Enforcement of Behavioral Workflow) for skipped or reordered steps,
CWE-754 (Improper Check for Unusual or Exceptional Conditions) and
CWE-696 for broken invariants and ordering, CWE-837 (Improper
Enforcement of a Single, Unique Action) for repeatable one-time
actions, CWE-639 and CWE-862 when the logic gap is specifically an
object-level permission, and CWE-807 (Reliance on Untrusted Inputs in a
Security Decision) when the flaw is trusting a client-supplied value
for a decision. Record CWE-840 only when no narrower member describes
the rule that failed, and name the rule in the record either way.

**Real-world example.** Public post-mortems of e-commerce and fintech
abuse repeatedly describe the same shapes: a refund flow that could be
invoked without a corresponding return, a discount that stacked when
applied through two channels at once, a transfer workflow whose
confirmation step could be replayed because the server never marked
the first confirmation spent. None of these involved a malformed byte;
each was a rule the system failed to enforce about itself. They are
described here without incident names because the pattern, not any one
company's loss, is the teaching material, and because pattern-level
classification is what lets a reviewer sweep a whole workflow family
instead of fixing one endpoint.

### Full class-to-CWE mapping table

This table consolidates every class named in this skill, the quick
reference and the expansion alike, into one cross-reference. It is the
table to check before inventing a label: if a class is not here, add
it to the register with its reasoning rather than forcing a row that
does not fit.

| Class | Primary CWE | Family |
|---|---|---|
| Out-of-bounds write | CWE-787 | Memory safety |
| Stack-based buffer overflow | CWE-121 | Memory safety |
| Heap-based buffer overflow | CWE-122 | Memory safety |
| Buffer underwrite | CWE-124 | Memory safety |
| Out-of-bounds read | CWE-125 | Memory safety |
| Buffer over-read (string) | CWE-126 | Memory safety |
| Use after free | CWE-416 | Memory safety |
| Double free | CWE-415 | Memory safety |
| Free of memory not on the heap | CWE-590 | Memory safety |
| Null pointer dereference | CWE-476 | Memory safety |
| Use of uninitialized variable | CWE-457 | Memory safety |
| Use of uninitialized resource | CWE-908 | Memory safety |
| Type confusion | CWE-843 | Memory safety |
| Format string | CWE-134 | Memory safety / input |
| Integer overflow | CWE-190 | Numeric |
| Integer overflow to buffer overflow | CWE-680 | Numeric |
| Integer underflow | CWE-191 | Numeric |
| Signed to unsigned conversion error | CWE-195 | Numeric |
| Unsigned to signed conversion error | CWE-196 | Numeric |
| Numeric truncation | CWE-197 | Numeric |
| Division by zero | CWE-369 | Numeric |
| Improper validation of array index | CWE-129 | Numeric |
| SQL injection | CWE-89 | Injection |
| OS command injection | CWE-78 | Injection |
| Command injection (generic) | CWE-77 | Injection |
| Argument injection | CWE-88 | Injection |
| Code injection | CWE-94 | Injection |
| Eval injection | CWE-95 | Injection |
| Expression language injection | CWE-917 | Injection |
| Cross-site scripting | CWE-79 | Injection |
| Server-side template injection | CWE-1336 | Injection |
| LDAP injection | CWE-90 | Injection |
| XPath injection | CWE-643 | Injection |
| HTTP response splitting / header injection | CWE-113 | Injection |
| Log injection | CWE-117 | Injection |
| XML external entity | CWE-611 | Injection / input |
| Unsafe deserialization | CWE-502 | Injection / input |
| Missing authentication | CWE-306 | Access control |
| Missing authorization | CWE-862 | Access control |
| Improper authorization | CWE-863 | Access control |
| Insecure direct object reference | CWE-639 | Access control |
| Improper privilege management | CWE-269 | Access control |
| Cross-site request forgery | CWE-352 | Access control |
| Session fixation | CWE-384 | Access control |
| Reliance on client-side enforcement | CWE-602 | Access control |
| Path traversal | CWE-22 | Input handling |
| Unrestricted file upload | CWE-434 | Input handling |
| Server-side request forgery | CWE-918 | Input handling |
| Open redirect | CWE-601 | Input handling |
| Improper input validation (general) | CWE-20 | Input handling |
| Improper encoding or escaping of output | CWE-116 | Input handling |
| Encoding mismatch (UTF-8 errors) | CWE-176 | Input handling |
| Race condition (general) | CWE-362 | State and logic |
| TOCTOU | CWE-367 | State and logic |
| Race within a thread (signal handlers) | CWE-366 | State and logic |
| Capture-replay | CWE-294 | State and logic |
| Insufficient session expiration | CWE-613 | State and logic |
| Improper enforcement of behavioral workflow | CWE-841 | State and logic |
| Improper enforcement of a single unique action | CWE-837 | State and logic |
| Business logic error | CWE-840 | State and logic |
| Improper check of exceptional conditions | CWE-754 | State and logic |
| Incorrect behavior order | CWE-696 | State and logic |
| Reliance on untrusted inputs in a security decision | CWE-807 | State and logic |
| Use of a broken or risky cryptographic algorithm | CWE-327 | Cryptography |
| Reversible one-way hash | CWE-916 | Cryptography |
| Use of insufficiently random values | CWE-338 | Cryptography |
| Predictable seed in PRNG | CWE-337 | Cryptography |
| Improper certificate validation | CWE-295 | Cryptography |
| Improper verification of cryptographic signature | CWE-347 | Cryptography |
| Missing encryption of sensitive data | CWE-311 | Cryptography |
| Cleartext transmission of sensitive information | CWE-319 | Cryptography |
| Hardcoded or default credentials / keys | CWE-321 / CWE-798 | Cryptography |
| Reuse of nonce or IV in encryption | CWE-323 | Cryptography |
| Information exposure | CWE-200 | Configuration and exposure |
| Active debug code in production | CWE-489 | Configuration and exposure |
| Security misconfiguration | CWE-16 | Configuration and exposure |
| Protection mechanism failure | CWE-693 | Configuration and exposure |
| Uncontrolled resource consumption | CWE-400 | Resource management |
| Inefficient algorithmic complexity | CWE-407 | Resource management |
| Missing release of resource | CWE-404 | Resource management |
| Allocation of resources without limits | CWE-770 | Resource management |
| Inclusion of a vulnerable dependency | CWE-1395 | Supply chain |
| Download of code without integrity check | CWE-494 | Supply chain |
| Inclusion of functionality from untrusted sphere | CWE-829 | Supply chain |
| Embedded malicious code / compromised build | CWE-506 | Supply chain |

Reading the table honestly: a primary CWE is the start of a record,
not the whole record. The register still needs the fit, the reasoning,
the attributes, and the evidence, because two findings can share every
row of this table and differ in everything that decides what happens
next.


## Worked walkthrough

End to end on code you wrote: trigger one defect under
AddressSanitizer, classify it by root cause, sweep for variants,
and write the register record. The program is deliberately
broken lab code; the classification discipline is the point.

1. Build and trigger. The write at index 8 lands one byte past
   an 8-byte heap allocation:

```c
/* lab_overflow.c - deliberately broken, tester-owned */
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

int main(int argc, char **argv) {
    char *buf = malloc(8);
    if (!buf) return 2;
    /* BUG: no length check before copying argv[1] into buf. */
    memcpy(buf, argv[1], strlen(argv[1]) + 1);
    printf("%s\n", buf);
    free(buf);
    return 0;
}
```

```bash
gcc -g -O1 -fsanitize=address -o lab_overflow lab_overflow.c
./lab_overflow short          # fits: prints "short"
./lab_overflow 0123456789ABC  # ASan: heap-buffer-overflow
```

2. Classify from the sanitizer report, not from the crash. ASan
   names the access (write), the region (heap), and the
   allocation site; the root cause is the missing length check
   before `memcpy`. Primary class: heap-based buffer overflow,
   CWE-122, child of CWE-787 (out-of-bounds write). Not
   "crash", not "memory corruption" — those are symptoms. The
   fix class follows the root cause: bound the copy by the
   destination size (`snprintf(buf, 8, "%s", argv[1])` or reject
   over-long input), not a bigger allocation chosen by guesswork.

3. Sweep for variants before writing the finding — the same
   unchecked-copy shape elsewhere is one finding with several
   locations, not several findings:

```bash
grep -rnE '\b(memcpy|strcpy|strcat|sprintf)\s*\(' --include='*.c' .
```

4. Write the register record. Class, severity inputs, and fix
   priority stay in separate fields, exactly as this skill
   requires:

```python
# register_finding.py - one classification record as JSON.
import json
record = {
    "id": "LAB-001",
    "primary_class": "heap-based buffer overflow",
    "cwe": "CWE-122",
    "parent_cwe": "CWE-787",
    "root_cause": "memcpy length taken from input, never checked "
                  "against the 8-byte destination allocation",
    "evidence": "AddressSanitizer heap-buffer-overflow, WRITE, "
                "allocation at lab_overflow.c main",
    "preconditions": "attacker controls argv[1] length and content",
    "severity_inputs": {"reachability": "local CLI argument",
                        "impact": "heap corruption; crash proven, "
                                  "control not claimed"},
    "fix_class": "bound copy by destination size or reject "
                 "over-long input before copying",
    "variant_sweep": "grep for memcpy/strcpy/strcat/sprintf; "
                     "locations grouped under this record",
    "fit": "exact",
}
with open("LAB-001.json", "w") as fh:
    json.dump(record, fh, indent=2)
print(json.dumps(record, indent=2))
assert record["cwe"] == "CWE-122" and record["fit"] == "exact"
```

```bash
python3 register_finding.py
```

Expected result: the short input prints cleanly, the long input
aborts under ASan naming `heap-buffer-overflow`, and the register
record separates what broke (CWE-122) from how bad this instance
is (local, crash proven) and what closes the class (bounded
copy). If ASan instead reports a stack or global overflow, the
primary class changes with the region — reclassify and keep the
history, per this skill's reclassification rule.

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


## Sources & references

- MITRE, *Common Weakness Enumeration (CWE)* — the weakness
  taxonomy this skill maps every primary class into.
  https://cwe.mitre.org
- MITRE, *2025 CWE Top 25 Most Dangerous Software Weaknesses* —
  data-driven ranking of weakness classes by frequency and
  severity across CVE records.
  https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html
- MITRE, *Common Attack Pattern Enumeration and Classification
  (CAPEC)* — attack patterns that exploit each weakness class.
  https://capec.mitre.org
- CVE Program — the record system for individual vulnerability
  instances, kept distinct from weakness classes.
  https://www.cve.org
- NIST, *National Vulnerability Database (NVD)* — CVE records
  enriched with CWE mappings and CVSS scores.
  https://nvd.nist.gov
- FIRST, *CVSS v4.0 Specification Document* — severity scoring,
  deliberately separate from classification in this skill.
  https://www.first.org/cvss/specification-document
- OWASP, *OWASP Top 10* — web-application risk categories and
  their mapping back to underlying weakness classes.
  https://owasp.org/www-project-top-ten/
- SEI CERT, *SEI CERT C Coding Standard* — rule-level guidance
  behind the memory-safety classes.
  https://wiki.sei.cmu.edu/confluence/display/c/SEI+CERT+C+Coding+Standard
- Clang, *AddressSanitizer* documentation — the sanitizer
  reports used as classification evidence in the walkthrough.
  https://clang.llvm.org/docs/AddressSanitizer.html
- Google, *OSS-Fuzz* documentation — continuous fuzzing
  practice and sanitizer-based defect discovery at scale.
  https://google.github.io/oss-fuzz/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
