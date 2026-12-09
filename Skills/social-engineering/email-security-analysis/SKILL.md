---
name: email-security-analysis
description: Analyse suspect and real email defensively in a sandbox: verify SPF, DKIM, and DMARC, dissect headers and payloads, classify phishing and BEC, and produce detection-ready findings.
---

# Email Security & Phishing Analysis

Defensive analysis of real and suspect mail in a sandbox: authentication checks, header and payload dissection, BEC classification, and findings a detection team can act on.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Email remains the most common delivery route for credential theft,
malware, fraud, and business email compromise (BEC). This skill is
primarily defensive: it takes a message that was received, reported,
or captured, and answers four questions with evidence:

- Is it what it claims to be? (Authentication and identity.)
- What is it trying to make the recipient do? (Intent and pretext.)
- What happens if someone complies? (Payload and destination.)
- How do we detect, contain, and prevent the next one? (Response.)

> **The principle:** The analyst works on copies, in a sandbox, and never re-delivers a suspect message to a real user. Links are not clicked on a work machine, attachments are not opened outside an isolated analysis environment, and no credential is ever entered into a suspect page outside a controlled detonation with test credentials owned by the analysis team.

Core objects of analysis:

| Object | What it gives the analyst |
|---|---|
| Full original headers | Routing, authentication results, true origin clues |
| Envelope data | Mail-from, recipients, gateway verdicts, timestamps |
| Display identity | From name, From address, Reply-To, and their mismatches |
| Body content | Pretext, urgency, requested action, language patterns |
| URLs | True destinations, redirect chains, credential or payload pages |
| Attachments | File types, embedded content, macros, nested payloads |
| Authentication records | SPF, DKIM, DMARC posture of the claiming domain |
| Tenant context | Gateway rules, user report, mailbox rules, sign-in logs |

Principles:

1. Preserve first, analyse a copy, and never alter the original.
2. Authentication results are evidence, not a verdict by themselves:
   a passing check proves alignment, not good intent.
3. Separate what the message says from what its infrastructure
   shows; attackers control the first and only rent the second.
4. Every indicator is recorded with context, so a detection engineer
   can use it without re-doing the analysis.
5. Containment and user support run alongside analysis when a real
   campaign is live; a perfect report delivered late helps no one.
6. State uncertainty plainly. "Unknown" is a valid finding; a
   confident guess is not.

Outcomes this skill should produce:

- A classification: legitimate, spam, phishing, BEC, malware
  delivery, or unknown, with confidence and reasoning.
- An authentication verdict for SPF, DKIM, and DMARC, with alignment.
- An indicator set: senders, domains, URLs, hashes, and message IDs.
- A containment list: messages to purge, accounts to review, rules
  to hunt for, and sessions to check.
- Detection content: the durable patterns worth a rule, and the
  brittle ones that are not.

## When to use

Use this skill when:

- A user reports a suspicious message and triage needs a verdict.
- A gateway flags, quarantines, or delivers mail that looks wrong.
- A BEC attempt is suspected: payment diversion, payroll change,
  gift-card pressure, or executive impersonation.
- A domain's SPF, DKIM, or DMARC posture needs assessment, either
  for the organization itself or for a domain sending to it.
- A phishing URL or attachment needs safe sandbox analysis.
- An incident needs scoping: how many similar messages arrived,
  who received them, and whether anyone complied.
- Detection rules need ground truth from real analysed samples.
- A mailbox compromise is suspected and inbox rules, forwarding,
  and OAuth grants need review alongside the message evidence.

Do not use this skill when:

- There is no authorization to access the mailbox, tenant, or sample
  in question (see Authorization & scope).
- The request is to send phishing, craft lures for real targets, or
  re-deliver a malicious sample to a user "to test them".
- The sample must be handled under legal hold or law-enforcement
  direction that this process would disturb; preserve and escalate.
- Live credentials belonging to a victim would need to be used to
  access a suspect page or mailbox. Use test accounts or stop.
- The message is internal HR, legal, or medical content with no
  security question attached; route it to its owner instead.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Passive
> reading of a sample lawfully provided for analysis is the baseline;
> anything beyond it needs explicit scope.

The scope record must contain:

| Field | Required content |
|---|---|
| Requester | Person or team asking for the analysis and why |
| Authorizer | Person with authority over the mailbox or tenant |
| Sample source | How the message arrived: report, gateway, capture, export |
| Mailboxes in scope | Named mailboxes or tenant scope for hunting |
| Tenant access | Which consoles, logs, and admin views are permitted |
| Payload handling | Sandbox approved for URLs and attachments |
| Log access | Sign-in, audit, and message-trace logs in scope |
| Containment powers | Purge, block, disable, and reset actions pre-approved |
| Privacy limits | Content that must not be read, copied, or retained |
| Retention | How long samples and reports are kept, and where |
| Escalation | Incident, legal, and communications contacts |

Authorization rules:

- A user reporting their own message authorizes analysis of that
  message, not a search of their whole mailbox.
- Tenant-wide hunting, message purge, and mailbox-rule review need
  tenant-level authorization, recorded before the hunt starts.
- Reading message bodies beyond what classification requires should
  be minimized; note when a body was not read and why the verdict
  still holds, or record that content review was in scope.
- Sign-in and audit logs are personal data in many jurisdictions;
  query them for the accounts and window the incident justifies.
- Do not contact the suspected sender, reply to the message, or
  engage a BEC actor unless an incident lead explicitly directs a
  controlled engagement and legal has agreed.
- Do not submit samples or full headers to public sandboxes or
  reputation services if they contain internal addresses, names, or
  message content the organization has not approved for sharing.
  Prefer internal tooling or redacted submissions.
- If analysis reveals a likely real compromise or fraud in progress,
  stop expanding scope, preserve what exists, and escalate to the
  incident process named in the record.

## Workflow

Phase 1 - Preserve and register the sample

1. Obtain the message in its most original form available: the .eml
   or message export with full headers, not a screenshot or forward.
2. Record source, reporter, received time, and the gateway verdict.
3. Hash the sample file and store the original read-only in the
   evidence location named in the scope record.
4. Work only on copies from this point on.
5. Note anything already done: links clicked, attachment opened,
   reply sent, payment started. Those facts drive urgency.

Phase 2 - Reconstruct routing and envelope

1. Read the Received chain from the bottom up: each hop, its host,
   protocol, and timestamp, watching for gaps and impossible timing.
2. Compare envelope sender (Return-Path / Mail-From), header From,
   and Reply-To; record every divergence.
3. Identify the earliest trustworthy hop (usually the organization's
   own gateway) and treat everything above it as attacker-supplied
   text until corroborated.
4. Note originating IP, ASN type (hosting, residential, cloud mail),
   and any X-headers the gateway added: verdicts, spam scores, and
   authentication summaries.
5. Check Message-ID format and domain for consistency with the
   claiming sender's real infrastructure.

Phase 3 - Verify authentication: SPF, DKIM, DMARC

1. Read the Authentication-Results header added by the receiving
   gateway; treat it as the primary record of checks at delivery.
2. Independently verify with DNS lookups where posture matters:
   the SPF record of the envelope domain, DKIM selectors and keys
   for signing domains present, and the DMARC record of the From
   domain.
3. Record result and alignment separately for each mechanism (see
   Techniques for the alignment rules).
4. Judge the DMARC policy of the From domain (none, quarantine,
   reject) and whether the receiving side enforced it.
5. Classify failures: hard fail, soft fail, missing record, broken
   record, third-party sender not authorized, or forwarding breakage.

Phase 4 - Analyse identity and content

1. Compare display name, From address, and brand claimed in the body.
   Note cousin domains, homoglyphs, and subdomain tricks.
2. Read the body for the requested action: sign in, pay, reply with
   data, call a number, scan a code, open an attachment, approve a
   prompt, or move the conversation off mail.
3. Mark pressure mechanics: urgency, secrecy, authority, financial
   consequence, and thread hijacking of a real prior conversation.
4. Extract every URL's visible text and its true href; note where
   they differ. Expand shorteners only inside the sandbox.
5. Check for HTML tricks: hidden text, tiny fonts, remote images
   used as tracking or as the whole message, and form elements.

Phase 5 - Analyse URLs in the sandbox

1. Detonate each distinct URL in an isolated browser or URL sandbox
   with no production credentials and no internal network access.
2. Record the full redirect chain, final domain, page content,
   brand impersonated, and what the page asks for.
3. Capture page source, a screenshot, network requests, and any
   file the page tries to deliver.
4. Check the domain's age, certificate, hosting, and reputation,
   and whether it mimics a legitimate sign-in or payment page.
5. Never enter real credentials. If behaviour after sign-in must be
   observed, use analysis-team test accounts created for that use.

Phase 6 - Analyse attachments in the sandbox

1. Inventory attachments: name, claimed type, true type by magic
   bytes, size, and hash (SHA-256) for each file.
2. Inspect containers first: archives, disk images, and documents
   that carry embedded files, scripts, or remote templates.
3. Review document internals statically: macros, embedded objects,
   external references, and auto-run triggers, before any detonation.
4. Detonate only in an isolated malware sandbox, with network either
   blocked or safely simulated, and record processes, files, and
   network indicators produced.
5. Treat QR-code images, HTML attachments, and script files as
   payloads in their own right, not as harmless pictures or text.

Phase 7 - Classify, including BEC patterns

1. Combine authentication, identity, content, and payload results
   into a classification with a stated confidence.
2. For suspected BEC, classify the subtype (see Techniques) and
   identify the exact fraudulent instruction and its beneficiary.
3. Decide whether the message is one of a campaign: search the
   tenant, within scope, for the same indicators and near variants.
4. Record what compliance would have caused: credential loss, payment
   diversion, data disclosure, malware execution, or session theft.

Phase 8 - Contain and support

1. Execute only the containment actions pre-approved in scope:
   purge matching messages, block indicators at the gateway, and
   quarantine or disable what the evidence justifies.
2. For recipients who complied: trigger the agreed support path -
   credential reset, session revocation, mailbox-rule review, and
   fraud-team notification for payment cases, without blame.
3. Hunt for persistence: inbox rules, auto-forwarding, delegates,
   new OAuth grants, and unfamiliar sign-in activity on any account
   that interacted with the message.
4. Confirm containment with a second search after the actions, and
   record counts found and removed.

Phase 9 - Report and feed detection

1. Write the finding in the Evidence -> Finding -> Path form below.
2. Hand detection engineering the durable indicators and patterns,
   labelled with which are stable and which will rot quickly.
3. Close the loop with the reporter: verdict, what was done, and
   what to watch for next time, in plain language.
4. File the sample, report, and indicator set under the retention
   terms in the scope record.

## Techniques

Authentication mechanisms and alignment:

| Mechanism | What it proves | Record checked | Common failure |
|---|---|---|---|
| SPF | Envelope sender's host was authorized by the envelope domain | TXT record of Mail-From domain | Third-party sender missing from record |
| DKIM | A domain signed selected headers and body, unaltered in transit | Public key at selector._domainkey | Signature absent, broken, or from another domain |
| DMARC | From domain's policy for failed alignment, plus reporting | _dmarc record of the From domain | Policy none, or no alignment with From |
| ARC | Authentication results preserved across forwarding hops | ARC header set from intermediaries | Chain broken or sealer untrusted |
| BIMI | Brand logo display requirements for compliant senders | BIMI record plus DMARC enforcement | Logo shown without strong DMARC behind it |

Alignment, the part verdicts often get wrong:

| Case | SPF result | DKIM result | DMARC outcome |
|---|---|---|---|
| Envelope and From domains match, host authorized | Pass, aligned | Any | Pass via SPF |
| Newsletter sent by a vendor, vendor domain signs | Pass, not aligned | Pass, not aligned | Fail: neither aligns with From |
| Vendor authorized and signs with sender's domain | Pass or absent | Pass, aligned | Pass via DKIM |
| Forwarded mail, SPF breaks, DKIM survives | Fail | Pass, aligned | Pass via DKIM |
| Spoofed From, no valid signature | Fail | Fail or absent | Fail; policy decides handling |
| Lookalike From domain with its own valid setup | Pass, aligned | Pass, aligned | Pass: authentication is not intent |

Header fields that repay attention:

| Field or pattern | What to look for |
|---|---|
| Received chain | Gaps, private IPs at the origin, impossible time travel |
| From vs Reply-To | Replies diverted to a different, attacker-held address |
| Return-Path | Bounces routed elsewhere; envelope domain mismatch |
| X-Originating-IP | Claimed origin inconsistent with routing |
| Authentication-Results | Which checks ran, their results, and the acting gateway |
| Message-ID | Domain or format unlike the claimed sender's real mail |
| Thread headers | In-Reply-To pointing at a real thread the sender never saw |
| Date and time zones | Sending hours and offsets unlike the claimed sender |

Phishing and BEC pattern catalogue:

| Pattern | Signature behaviour | Primary risk |
|---|---|---|
| Credential harvest | Link to a cloned sign-in page, event leads to account loss | Account takeover |
| OAuth consent phishing | Real provider page asking to grant a malicious app access | Durable mailbox access without a password |
| BEC payment diversion | Bank-detail change or urgent invoice from a spoofed or real account | Direct financial loss |
| BEC payroll diversion | Employee impersonation asking payroll to change bank details | Salary theft |
| Executive impersonation | Short, mobile-style message, secrecy and urgency, gift cards or payment | Fraud and staff pressure |
| Thread hijacking | Reply inside a real conversation from a compromised account | Trust makes payloads and instructions land |
| QR-code phishing | Code in body or attachment leads to a credential page on mobile | Gateway link checks bypassed |
| HTML attachment smuggling | Attachment assembles or renders the lure locally in a browser | Detection evasion, credential theft |
| Callback phishing | Message asks the victim to phone a number, no link at all | Voice-based fraud and remote-tool install |
| MFA fatigue setup | Mail primes the victim to approve a push they did not start | Session compromise |
| Attachment malware | Document, archive, or image file carrying an executable chain | Endpoint compromise |
| Supplier compromise | Genuine supplier mailbox sends real-looking fraudulent documents | Payment fraud at scale |

Payload triage by file type:

| Claimed type | Checks before detonation |
|---|---|
| Office document | Macros, external templates, embedded objects, DDE-style fields |
| PDF | Embedded JavaScript, launch actions, links, embedded files |
| Archive | Nested levels, password protection, executable contents |
| Disk image (ISO, IMG) | Mounted contents, scripts, and shortcuts inside |
| HTML file | Inline scripts, data exfiltration forms, local assembly |
| Shortcut or script | Target command line, download cradles, obfuscation |
| Image with QR code | Decoded destination, treated as a URL finding |

Indicator quality for detection handover:

| Indicator | Durability | Use |
|---|---|---|
| Sending domain (attacker-registered) | Days to weeks | Block and hunt while campaign is live |
| Lookalike domain pattern | Months | Detection rule on pattern, not the single name |
| URL path structure | Days | Hunt variants, expect rotation |
| Attachment SHA-256 | One campaign | Exact-match hunt and purge support |
| Macro or script behaviour | Months | Behavioural detection content |
| BEC wording and process target | Months | Training and process-control design |
| Mailbox rule pattern (auto-hide, forward) | Months | Compromise hunt across the tenant |

## Tooling

| Category | Purpose | Notes |
|---|---|---|
| Mail client source view | Read full original headers and raw body | Use "view original" or equivalent; forwards lose evidence |
| Message export | Obtain .eml or equivalent with headers intact | The single most important artefact; get it before anything else |
| Terminal DNS tools | Query SPF, DKIM, and DMARC records live | dig or nslookup for TXT records; record answers with timestamps |
| Header analyser | Parse Received chains and authentication summaries | Any reputable parser; verify surprising results by hand |
| URL sandbox | Detonate links and record redirect chains safely | Isolated browser, no real credentials, no internal access |
| Malware sandbox | Detonate attachments and record behaviour | Isolated host or service approved in the scope record |
| Static file tools | Identify true file types, hashes, embedded content | Hash with SHA-256; inspect archives without executing contents |
| Tenant console | Message trace, quarantine, purge, and rule review | Only within the mailboxes and powers in scope |
| Log queries | Sign-in, audit, and mailbox-rule hunting | Scoped to the accounts and window the incident justifies |
| Threat intel lookups | Domain age, certificate, hosting, and reputation context | Prefer lookups that do not leak internal sample content |

Terminal work that recurs in almost every case:

- TXT record lookups for the envelope domain, the From domain's
  DMARC record, and each DKIM selector seen in signatures.
- Hashing the original sample and each extracted attachment, and
  listing the evidence folder so the report can cite exact files.
- Text searches across exported headers for indicators: domains,
  IPs, Message-IDs, and campaign-specific strings.
- Diffing a suspect message's headers against a known-good message
  from the same claimed sender to expose structural differences.

Sandbox discipline:

- One environment for URLs, one for files, neither connected to
  production identity or internal file shares.
- Test credentials and test accounts only, created for analysis,
  never a real user's password, code, or session.
- Snapshot or rebuild the environment between detonations so one
  sample cannot contaminate the next.
- Log everything the sandbox sees; a detonation without captured
  network and process records is only half an analysis.
- Never detonate from a personal device, and never "just open" an
  attachment to see what it does outside the sandbox.

## Evidence & reporting

Work in an Evidence -> Finding -> Path chain throughout.

Evidence: preserve and cite the artefacts behind every statement.

- Original message file, hashed, with source and received time.
- Full headers as delivered, plus the gateway's verdict records.
- DNS answers for SPF, DKIM, and DMARC at analysis time, timestamped.
- URL detonation record: redirect chain, final page, screenshots,
  page source, and any delivered files.
- Attachment inventory with hashes and static-analysis notes, plus
  sandbox behaviour logs for anything detonated.
- Tenant hunt results: counts and recipients of matching messages.
- Containment log: what was purged, blocked, reset, or revoked,
  with times and the authorizer for each action.

Finding: state the verdict narrowly and with confidence.

- Classification and subtype, for example "BEC payment diversion,
  high confidence", with the two or three facts that decide it.
- Authentication verdict per mechanism, with alignment stated, and
  a plain sentence on what that does and does not prove.
- The intended victim action and what compliance would have caused.
- Scope of exposure: delivered count, known interactions, and any
  confirmed compromise, separated clearly from suspicion.
- Explicit unknowns: what could not be determined and why.

Path: the actions that follow, owned and sequenced.

- Immediate containment already done, and any still pending with
  an owner and a time.
- Account recovery steps for anyone who complied, framed as support.
- Detection content to add or tune, with indicator durability noted.
- Process fixes for BEC: out-of-band verification for bank changes,
  payroll change confirmation, and payment approval separation.
- User communication: what reporters and recipients are told.

Report skeleton:

| Section | Content |
|---|---|
| Summary | Verdict, confidence, exposure, and actions taken |
| Sample | Source, hash, sender claims, received path |
| Authentication | SPF, DKIM, DMARC results, alignment, policy |
| Content | Pretext, requested action, pressure mechanics |
| Payload | URL and attachment findings from the sandbox |
| Scope | Hunt results across the tenant, within authorization |
| Containment | Purge, block, reset, and rule-removal record |
| Indicators | Detection-ready set with durability labels |
| Recommendations | Control and process changes, owned and dated |

Write for two readers: the incident lead who must act today, and
the detection engineer who must still understand it in six months.
Keep raw indicators in a machine-readable list beside the report
so they can be ingested without copy errors.

## Defence notes

Analysis should end in stronger defences, not just a closed ticket:

- Enforce DMARC at reject for the organization's own domains, with
  SPF and DKIM alignment cleaned up for every legitimate sender,
  including vendors and bulk platforms.
- Publish and monitor DMARC aggregate reports; they are an early
  warning feed for spoofing and for broken legitimate senders.
- Configure the gateway to act on authentication failure, to banner
  external and first-time senders, and to rewrite and detonate links
  at click time, not only at delivery.
- Block or warn on the durable patterns found: lookalike domains,
  HTML attachments, QR-code lures, and auto-forwarding to external
  addresses.
- Require out-of-band verification, on a known number or channel,
  for any bank-detail, payroll, or payment-instruction change,
  regardless of how convincing the mail looks.
- Separate payment request from payment approval, and make the
  approver confirm beneficiary details independently.
- Restrict OAuth consent to approved applications, with admin review
  for new grants, especially those requesting mail access.
- Alert on inbox-rule creation, external forwarding, and delegate
  changes; these are the persistence mechanisms analysis keeps
  finding after compromise.
- Phishing-resistant MFA for administrators and finance staff first,
  then broadly; it blunts both credential harvest and MFA fatigue.
- Close the reporter loop every time. People who hear back report
  the next message faster, and fast reports shrink every campaign.

## Common mistakes

- Analysing a screenshot or a forward instead of the original
  message, then reporting header conclusions that were never seen.
- Treating a DMARC or SPF pass as proof a message is safe, when the
  attacker simply registered and authenticated their own domain.
- Treating an authentication failure as proof of malice, when
  forwarding and mailing lists break SPF for legitimate mail.
- Clicking links or opening attachments on a work machine "just to
  check", outside any sandbox.
- Entering a real password into a suspect page to see what happens.
- Replying to a BEC actor, warning them, or tipping off a possibly
  compromised account before the incident lead directs engagement.
- Uploading full internal messages to public sandboxes or scanners,
  leaking addresses, content, and indicators the attacker can read.
- Hunting or purging beyond the authorized mailboxes because the
  tooling makes it easy.
- Reporting only the indicators and skipping containment, so the
  same message keeps landing while the report is polished.
- Blaming recipients who complied, instead of running the support
  and recovery path; blame suppresses the next report.
- Keeping samples and reports indefinitely with no retention limit,
  turning the evidence store into its own sensitive-data risk.
- Writing "phishing" as the whole finding, with no subtype, no
  intended action, and no detection-ready indicator set.

## Self-check

- [ ] Authorization and scope recorded before any active step.
- [ ] Original message preserved, hashed, and worked on as a copy.
- [ ] Received chain, envelope, and identity mismatches documented.
- [ ] SPF, DKIM, and DMARC each verdicted, with alignment stated.
- [ ] Content pretext and requested victim action identified.
- [ ] Every URL detonated only in the sandbox, no real credentials.
- [ ] Every attachment inventoried, hashed, and handled in sandbox.
- [ ] Classification and BEC subtype stated with confidence.
- [ ] Tenant hunt and containment stayed inside authorized scope.
- [ ] Compliant recipients put on the support path, without blame.
- [ ] Evidence -> Finding -> Path chain holds for every claim.
- [ ] Indicators labelled by durability and handed to detection.
- [ ] Sample and report filed under the recorded retention terms.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
