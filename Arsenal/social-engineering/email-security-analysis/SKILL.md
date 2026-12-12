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

## Deep dive: reading headers forensically

Headers are a chain of claims, not a transcript. Each receiving
system prepends its own `Received:` field, so the field physically
first in the message is the most recent hop and the last one is the
earliest recorded hop. That ordering is the single most common
reading error in triage: analysts quote the bottom hop as "the
gateway" when it is in fact the hop closest to the sender, and the
one most easily forged.

> [!IMPORTANT]
> Trust starts at your own boundary. Every header below the first
> hop your organisation (or its mail provider) actually operated was
> supplied by someone else and can be invented wholesale. Analyse it
> as a claim to be corroborated, never as a fact to be quoted.

A disciplined header read answers, in order:

| Question | Where the answer lives | Trap |
|---|---|---|
| Which system handed the message to us? | The topmost `Received:` added by your gateway, plus its connecting IP | A forged lower hop naming a trusted host |
| When did each hop claim to handle it? | The date-time at the end of each `Received:` field, normalised to UTC | Time zones read as if they were all local |
| What envelope identity was used? | `Return-Path`, and `smtp.mailfrom` in `Authentication-Results` | Assuming it equals the visible `From:` |
| What identity was displayed? | RFC 5322 `From:`, display name, `Reply-To:` | Display name treated as an address |
| Which checks ran at delivery? | `Authentication-Results` from your receiving system (RFC 8601) | An attacker's own pre-seeded `Authentication-Results` lower down |
| Was the message altered in transit? | DKIM signature result and any ARC seal chain (RFC 8617) | Treating a mailing-list footer break as spoofing |

### The trust boundary in practice

Find the first hop you control and draw a line there. Above the
line (more recent) is your infrastructure's own record: connecting
IP, TLS use, queue ID, timestamp, and the authentication verdicts
your gateway computed. Below the line is narrative. A forged
`Received:` chain typically betrays itself by one or more of:

- Hostnames that do not resolve, or resolve to unrelated networks.
- Timestamps that go backwards, sit in the future, or imply the
  message crossed the planet in negative time.
- Private or loopback addresses presented as public relays.
- A claimed protocol (`with ESMTPS`) from a hop that the next
  system recorded as plaintext, or the reverse.
- Queue IDs and software banners that do not match the claimed
  platform's real format, checked against a known-good sample.

None of these alone proves malice; clock skew and misconfigured
relays are real. Together with an authentication failure and a
fraudulent request, they close the case. Record them as
corroboration, in that order of strength.

### Authentication-Results, parsed properly

RFC 8601 defines the `Authentication-Results` header field a
receiving system adds to record the checks it performed. Read it as
structured data, not as a score:

```text
Authentication-Results: mx.example.org;
    spf=fail smtp.mailfrom=vendor.example.net;
    dkim=pass header.d=vendor.example.net header.s=s1;
    dmarc=fail header.from=example.com
```

| Element | Meaning | Analyst action |
|---|---|---|
| `mx.example.org` | The authserv-id: who is asserting these results | Only trust the instance your own system added |
| `spf=fail` + `smtp.mailfrom` | SPF verdict and the envelope domain it judged | Compare that domain with the `From:` domain for alignment |
| `dkim=pass` + `header.d` / `header.s` | Signing domain and selector that verified | A pass for another domain is not alignment |
| `dmarc=fail` + `header.from` | DMARC verdict for the visible domain | This is the user-facing identity verdict |

Two failure modes recur. First, multiple `Authentication-Results`
fields: an upstream provider's, your gateway's, and possibly one
the sender injected hoping a parser picks the first. Identify yours
by authserv-id and ignore the rest for verdict purposes. Second,
`dkim=none` versus `dkim=fail`: none means no signature was present
or usable; fail means a signature existed and did not verify. The
second is stronger evidence of tampering or misconfiguration, and
the report should not blur them.

### ARC and the forwarding problem

Forwarding and mailing lists break SPF (the forwarder's IP is not in
the original domain's record) and often break DKIM (list footers
and subject tags modify signed content). Authenticated Received
Chain (ARC, RFC 8617) exists for exactly this: each intermediary
seals the authentication results it observed, so a receiver can see
that the message passed before the list modified it.

Analyst rules for ARC:

- An ARC chain is only as trustworthy as its sealers. A chain sealed
  by a major mailbox provider means something; a chain sealed by an
  unknown domain means the sender can type.
- `arc=pass` with a trusted sealer plus a DMARC failure explained by
  list modification is a legitimate-mail pattern, not a spoof.
- A broken chain (`cv=fail`) removes that explanation and returns
  the message to ordinary SPF/DKIM/DMARC judgement.
- Record the sealer domains (`header.i` / instance fields) in the
  evidence; "ARC passed" without naming who sealed it is incomplete.

## Deep dive: SPF, DKIM, and DMARC mechanics

The Techniques table states what each mechanism proves. This section
covers the mechanics that decide real verdicts, anchored to RFC 7208
(SPF), RFC 6376 (DKIM), and RFC 7489 (DMARC).

### SPF: the envelope, the lookup budget, and the result vocabulary

SPF authorises hosts to use a domain in the SMTP `MAIL FROM`
envelope (or HELO identity). It says nothing about the visible
`From:` header. Three mechanics matter operationally:

1. **The ten-lookup budget.** RFC 7208 section 4.6.4 requires
   evaluators to limit DNS-querying mechanisms and modifiers
   (`include`, `a`, `mx`, `ptr`, `exists`, `redirect`) to ten during
   one evaluation; exceeding it returns `permerror`. The budget is
   recursive: an `include` that itself includes three more costs
   four. Organisations that keep adding SaaS senders cross this
   cliff silently, after which SPF never passes for anyone,
   including legitimate mail. When a domain's SPF returns
   `permerror`, count the expanded lookups before judging the sender.
2. **Result vocabulary.** `pass`, `fail` (`-all`), `softfail`
   (`~all`), `neutral` (`?all`), `none` (no record), `temperror`
   (transient DNS failure), and `permerror` (broken record) are
   different findings. A `softfail` from a domain that publishes
   `~all` is the domain declining to assert; a `fail` against
   `-all` is the domain asserting the host is unauthorised. Quote
   the exact result, not "SPF failed".
3. **One record, exactly.** A domain must publish a single SPF TXT
   record beginning `v=spf1`. Two such records are a `permerror`,
   a classic breakage after a vendor migration where the old record
   was never removed.

Terminal checks that recur:

```bash
# SPF record of the envelope domain (not the From domain)
dig +short TXT vendor.example.net

# DMARC record of the visible From domain
dig +short TXT _dmarc.example.com

# DKIM public key for the selector named in the signature
dig +short TXT s1._domainkey.vendor.example.net
```

Record the answers with a timestamp. DNS changes during an incident
— a vendor fixing its record, an attacker removing theirs — and the
report must show what was true at analysis time.

### DKIM: what a signature does and does not bind

A DKIM signature (RFC 6376) is computed over a canonicalised
selection of headers plus a hash of the body. The signature header
names the signing domain (`d=`), the selector (`s=`), the signed
header list (`h=`), and the body hash (`bh=`). Analyst consequences:

| Signature property | What to check | Why it matters |
|---|---|---|
| `d=` domain | Does it align with `From:`? | A valid signature from an unrelated domain proves only that domain sent something |
| `h=` header list | Is `From` among the signed headers? | If `From` is unsigned, it can be altered after signing |
| Body hash | Did verification fail on headers or body? | A body-only failure fits list footers and gateway banners |
| Key size and type | RSA key length in the selector record; `k=` type | Short keys and revoked selectors (`p=` empty) change the verdict |
| Multiple signatures | Is there also an aligned one? | Vendors and forwarders add their own; judge each separately |

DKIM survives ordinary forwarding because the signature travels with
the message, which is why aligned DKIM is the durable half of DMARC
and the fix to recommend for every legitimate third-party sender:
custom DKIM signing with the organisation's own domain, rather than
ever-longer SPF includes.

A subtle case: a message can carry a valid DKIM signature from a
compromised legitimate account. Authentication then passes
completely and the fraud is real. That is the supplier-compromise
and thread-hijacking pattern, and it is why content and process
checks exist alongside authentication.

### DMARC: alignment modes, policy tags, and reporting

DMARC (RFC 7489) passes when either SPF or DKIM passes **and** the
authenticated domain aligns with the RFC 5322 `From:` domain.
Alignment has two modes:

| Mode | Rule | Example |
|---|---|---|
| Relaxed (default) | Organisational domains match | `mail.example.com` aligns with `example.com` |
| Strict (`aspf=s` / `adkim=s`) | Exact domain match required | `mail.example.com` does not align with `example.com` |

Policy and reporting tags an analyst must read correctly:

| Tag | Meaning | Misreading to avoid |
|---|---|---|
| `p=none` | Monitor only; no delivery action requested | Calling the domain "DMARC protected" |
| `p=quarantine` / `p=reject` | Requested handling for failing mail | Assuming every receiver enforces it identically |
| `sp=` | Policy for subdomains, if different | Judging a subdomain spoof by the apex `p=` alone |
| `pct=` | Percentage of failing mail the policy applies to | Treating `pct=10` rollout as full enforcement |
| `rua=` | Aggregate report destination | Ignoring the early-warning feed it creates |
| `ruf=` | Forensic (failure) report destination, where supported | Expecting forensic reports most receivers never send |

The reporting side is defensive gold. Aggregate reports tell a
domain owner which hosts send mail claiming its domain, including
attackers and forgotten vendors. In analysis, ask whether the
organisation reads its own `rua` feed: a spoofing campaign against
its domain is usually visible there before users report it.

### Putting the three verdicts together

| SPF | DKIM | Alignment | Honest verdict sentence |
|---|---|---|---|
| Pass | Pass | Both aligned | "Authenticated as the From domain; intent still judged from content." |
| Pass | Absent | SPF aligned | "Envelope authorised and aligned; no content signature." |
| Fail | Pass | DKIM aligned | "Forwarding or relay broke SPF; signed content verifies as the From domain." |
| Pass | Pass | Neither aligned | "A real third party sent this; it is not authenticated as the From domain." |
| Fail | Fail | — | "No mechanism authenticates this as the From domain." |
| Permerror | Pass | DKIM aligned | "SPF record is broken (count the lookups); DMARC still passes via DKIM." |
| Pass | Pass | Aligned, lookalike domain | "Fully authenticated — as the attacker's own domain." |

Write the sentence, not just the codes. Decision-makers act on the
sentence; codes alone invite the two classic errors of treating a
pass as safety and a fail as proof of malice.

## Deep dive: URL and payload analysis beyond the click

### Redirect chains and cloaking

A phishing URL rarely points straight at the harvest page. Shorteners,
open redirects on legitimate sites, compromised pages, and
multi-hop redirectors separate the mailed link from the final page,
and each hop is an indicator with its own owner and takedown route.
Record every hop: status code, `Location`, final URL, and the
certificate presented.

Cloaking is the counter-move: the page serves benign content to
scanners and the harvest page to victims, discriminating by user
agent, geography, IP reputation, referrer, or a one-time token in
the URL. Analyst consequences:

- A sandbox verdict of "benign" for a URL that users reported is a
  discrepancy to explain, not a refutation of the users.
- One-time tokens mean the second detonation may legitimately show
  nothing. Preserve the first detonation completely.
- Vary one sandbox attribute at a time (user agent class, language)
  inside the approved sandbox, and record what changed the result.
- Never resolve cloaking by visiting from a production network or a
  personal device. That is what the sandbox is for.

### Adversary-in-the-middle and session theft

Modern credential phishing often proxies the real sign-in page in
real time (adversary-in-the-middle, AiTM): the victim authenticates
to the genuine service through the attacker's relay, MFA included,
and the attacker captures the resulting session cookie. The mail
analysis consequences are specific:

| Observation | Inference to test |
|---|---|
| Harvest page mirrors the real IdP and accepts MFA prompts | Session-token theft, not just password theft |
| Victim "successfully" signed in and landed on a real page | The session may already be replayed elsewhere |
| Sign-in logs show the victim's success from an unfamiliar ASN shortly after | Possible relay or replay; escalate to incident handling |
| Password reset alone proposed as remediation | Insufficient: sessions and refresh tokens must be revoked |

This is why Phase 8 pairs credential reset with session revocation,
and why phishing-resistant MFA (FIDO2/WebAuthn, where the credential
is bound to the genuine origin) is the structural defence: a relayed
origin cannot satisfy it.

### OAuth consent and device-code lures

Two lures need no fake page at all. Consent phishing sends the
victim to the real provider to approve a malicious application
requesting mail-reading permissions; the grant persists after a
password reset until the consent is revoked. Device-code phishing
tricks the victim into entering an attacker-generated code on the
real sign-in page, authorising the attacker's session.

For both, the mail is only the delivery vehicle. Analysis must
extend to the tenant: which application was consented, what scopes
it holds, which accounts granted it, and whether device-code sign-in
is even enabled for users who do not need it. Record application ID,
scopes, and grant time as indicators; they outlive the campaign's
domains.

### QR codes and off-gateway channels

A QR code in the body or an attachment moves the victim to a phone,
where gateway link rewriting, hover inspection, and endpoint
controls are weaker or absent. Decode the code inside the sandbox,
treat the decoded string as a URL finding, and detonate it by the
same rules as a mailed link. The same applies to callback phishing:
the payload is a phone number and a voice script. Record the number
as an indicator, note the pretext the victim will hear, and do not
call it outside a directed, legally agreed engagement.

### Attachment mechanics worth naming precisely

| Mechanism | How it works | Static signal before detonation |
|---|---|---|
| Macro document | Code runs when the user enables content | Macro streams, auto-run triggers, external template references |
| HTML smuggling | Script in an HTML attachment assembles the payload locally in the browser | Inline script building a blob/download; no network fetch to inspect |
| Container nesting | Archive or disk image carries the real payload past gateway type checks | Nested archives, ISO/IMG contents, password in the message body |
| Shortcut / script files | A `.lnk` or script launches a command line | Target field and arguments readable statically |
| Remote template | Document fetches its template (and code) from a URL at open time | External relationship targets in document internals |
| QR / image lure | Image carries the link, no clickable URL in text | Decoded destination; image-only body with urgent text |

Name the mechanism in the finding. "Malicious attachment" teaches
detection nothing; "HTML smuggling attachment assembling a
credential page locally" tells the gateway team exactly which
control to build.

## Deep dive: BEC and mailbox-compromise investigation

BEC analysis splits into two very different cases that look identical
in the inbox: impersonation from outside (spoofed or lookalike
sender, authentication usually failing or aligned to the wrong
domain) and a genuinely compromised mailbox sending from inside
(authentication passing, thread history real). The first is a
filtering and process problem. The second is an incident.

### Distinguishing the two

| Signal | External impersonation | Compromised mailbox |
|---|---|---|
| DMARC for the real domain | Fails, or passes for a lookalike | Passes, aligned, from real infrastructure |
| Thread context | Quoted or fabricated; headers do not match a real thread | Real thread, real prior messages, correct references |
| Reply-To | Diverted to an attacker address | Often unchanged; replies reach the real mailbox — and the attacker reading it |
| Sending pattern | Burst or single shot from new infrastructure | Fits the account's history, sometimes at odd hours |
| Account artefacts | None | Inbox rules, forwarding, delegates, new OAuth grants, unfamiliar sign-ins |

### The mailbox-compromise hunt

When compromise is plausible, the message is evidence about an
account, and the account must be examined inside the authorised
scope:

1. **Inbox rules.** Rules that auto-forward externally, move replies
   to obscure folders, mark as read, or delete messages matching
   finance keywords are the classic BEC persistence and concealment
   mechanism. Export the rule set before removing anything.
2. **Forwarding and delegates.** Mailbox-level forwarding addresses,
   send-as/send-on-behalf delegates, and shared-mailbox permissions
   added recently.
3. **OAuth grants and app passwords.** New consents with mail
   scopes, and legacy authentication artefacts that bypass MFA.
4. **Sign-in history.** Successful sign-ins from unfamiliar ASNs,
   geographies, or user agents around the message time; token
   replay shows as valid sessions without fresh authentication.
5. **Sent and deleted items.** Fraudulent instructions are often
   deleted from Sent; recovery folders and audit logs may still hold
   them, within retention and scope.
6. **Other victims.** The same account may have written to other
   staff, suppliers, or customers. Scope the hunt by the account,
   not only by the first reported message.

Sequence containment so evidence survives it: preserve rules and
logs, then revoke sessions and reset credentials, then remove
persistence, then re-check. Resetting the password first and asking
questions later destroys the session evidence and may not evict an
OAuth grant at all.

### Payment-fraud specifics

For bank-detail and invoice BEC, the technical finding is half the
product. The other half is the money trail, owned with finance and
legal:

- Exact fraudulent instruction: beneficiary name, account details as
  presented, amount, invoice references, and deadlines claimed.
- Whether payment was made, is pending, or was stopped, and the
  bank recall path and its time sensitivity, handed to finance
  immediately rather than at report time.
- Which verification step the process required and which step was
  skipped, stated without blame: the fix is a process control
  (out-of-band callback to a known number, dual approval), not a
  sterner warning to the person deceived.
- Supplier-side possibility: if the instruction came from a genuine
  supplier mailbox, the supplier has an incident too, and the
  notification route belongs in the report.

## Deep dive: tenant hunting, containment order, and metrics

### Hunting the campaign inside the tenant

One reported message is a sample, not a scope. Hunt in widening
rings, recording counts at each ring:

| Ring | Query basis | What it establishes |
|---|---|---|
| Exact | Message-ID, attachment hash, final URL | The known campaign footprint |
| Infrastructure | Sending domain, envelope domain, origin ASN, lookalike pattern | Variants with rotated content |
| Content | Subject pattern, pretext phrases, beneficiary details | Variants with rotated infrastructure |
| Behaviour | Recipients who clicked, replied, or were asked to pay | Exposure and support list |
| Account | Rules, grants, and sign-ins tied to involved accounts | Compromise beyond the message |

Stop widening when a ring adds no new recipients or accounts, and
say so. "Hunted exact, infrastructure, and content rings; content
ring added no new recipients" is a scope statement a reviewer can
trust. An unbounded "searched the tenant" is not.

### Containment order

When several actions compete, order them by irreversibility of harm:

1. **Stop the money / stop the session.** Bank recall, session
   revocation, and disabling a compromised account precede report
   writing.
2. **Preserve volatile evidence.** Rules, logs near retention, and
   the original message before purge.
3. **Purge and block.** Remove matching messages tenant-wide within
   scope, block indicators at the gateway, verify with a second
   search and record counts.
4. **Support recipients.** Reset, revoke, and brief everyone who
   complied, without blame.
5. **Feed detection.** Durable patterns to detection engineering,
   with the brittle indicators labelled as such.

### Metrics that show whether analysis is working

| Metric | Definition | Use |
|---|---|---|
| Time to verdict | Report received to classification issued | Triage responsiveness |
| Time to purge | Verdict to tenant purge verified | Exposure window for the campaign |
| Report rate | User reports per delivered campaign message | Whether reporting culture and tooling work |
| Click / compliance rate | Known interactions per delivered message | Where process and training controls must change |
| Repeat pattern rate | Campaigns reusing a previously documented pattern | Whether detection content from analysis landed |
| Authentication posture | Own domains at DMARC reject with aligned senders inventoried | Spoofing surface over time |

## Classification confidence rubric

State confidence from evidence, using the same words every time:

| Confidence | Evidence shape | Example |
|---|---|---|
| Confirmed | Payload or fraud observed directly in sandbox or tenant logs | Harvest page captured; payment instruction documented |
| High | Authentication, identity, and content signals agree; payload not detonated or no longer live | Lookalike domain, DMARC fail, credential pretext |
| Moderate | Signals mostly agree with one material gap | Suspicious content, authentication inconclusive due to forwarding |
| Low | Single weak signal; legitimate explanation plausible | Urgent tone from a real, aligned sender with no payload |
| Unknown | Sample incomplete (screenshot only, headers missing) | State what artefact would resolve it |

A classification without its confidence and its deciding facts is an
opinion. With them, it is a finding another analyst can audit,
downgrade, or build detection on.


## Worked walkthrough

An end-to-end analysis of a synthetic message in an authorised lab.
Every name, domain, and address below is fictional and tester-owned;
the marker is the string `LAB-MARKER-EMAIL-01`. The point is the
sequence — preserve, parse, authenticate, classify, contain — not
the sample.

> [!NOTE]
> Run this only on a sample you are authorised to analyse, in the
> sandbox named in your scope record. The synthetic message here
> contains no live link and no attachment, by design.

### Step 1 — Create and preserve the synthetic sample

```bash
mkdir -p lab-email/evidence
cat > lab-email/evidence/sample.eml <<'EOF'
Return-Path: <bounce@vendor-example.net>
Received: from mail.vendor-example.net (mail.vendor-example.net [192.0.2.25])
        by mx.example.org with ESMTPS id LAB01
        for <finance@example.org>; Tue, 01 Dec 2026 09:14:00 +0000
Authentication-Results: mx.example.org;
        spf=pass smtp.mailfrom=vendor-example.net;
        dkim=pass header.d=vendor-example.net header.s=s1;
        dmarc=fail header.from=example.org
DKIM-Signature: v=1; a=rsa-sha256; d=vendor-example.net; s=s1;
        h=from:subject:date; bh=LABHASH=; b=LABSIG=
From: "Chief Executive" <ceo@example.org>
Reply-To: <ceo-payments@vendor-example.net>
To: <finance@example.org>
Subject: Urgent bank detail change LAB-MARKER-EMAIL-01
Date: Tue, 01 Dec 2026 09:13:00 +0000
Message-ID: <lab01@vendor-example.net>
Content-Type: text/plain; charset=utf-8

Please update the supplier bank details today and confirm by reply.
EOF
sha256sum lab-email/evidence/sample.eml | tee lab-email/evidence/sample.sha256
cp lab-email/evidence/sample.eml lab-email/working-copy.eml
chmod 444 lab-email/evidence/sample.eml
```

`192.0.2.25` is from TEST-NET-1 (RFC 5737), reserved for
documentation, so the sample can never point at a real host. The
original is hashed and made read-only; all analysis uses the copy.

### Step 2 — Parse headers mechanically before judging them

```python
#!/usr/bin/env python3
"""Extract the identity and authentication fields that decide a verdict."""
import email
from email import policy
from pathlib import Path

msg = email.message_from_bytes(
    Path("lab-email/working-copy.eml").read_bytes(),
    policy=policy.default,
)
for field in ("From", "Reply-To", "Return-Path", "Subject",
              "Message-ID", "Authentication-Results"):
    print(f"{field}: {msg[field]}")
print("Received hops:", len(msg.get_all("Received", [])))
body = msg.get_body(preferencelist=("plain"))
print("Body:", body.get_content().strip() if body else "(none)")
```

```bash
python3 lab-email/parse_sample.py
```

Expected reading: the visible `From:` claims `example.org`, the
envelope and DKIM signing domain are `vendor-example.net`, replies
are diverted to `vendor-example.net`, and your gateway recorded
`dmarc=fail` for `example.org`. SPF and DKIM "passed" — for the
wrong domain. That is the alignment lesson from the deep dive,
observed in one screen of output.

### Step 3 — Verify authentication posture in DNS

In a real case, query the live records and timestamp the answers:

```bash
dig +short TXT vendor-example.net            # SPF of envelope domain
dig +short TXT _dmarc.example.org           # DMARC of From domain
dig +short TXT s1._domainkey.vendor-example.net  # DKIM selector key
```

In this lab the domains are fictional, so empty answers are the
correct, expected result — record them as such rather than treating
them as a tool failure. In production, compare each answer with the
gateway's `Authentication-Results`: a record changed since delivery
is itself a finding.

### Step 4 — Classify with confidence

| Question | Answer from evidence |
|---|---|
| Authenticated as the From domain? | No — DMARC fail; SPF/DKIM align to `vendor-example.net`, not `example.org` |
| Requested victim action | Change supplier bank details and confirm by reply |
| Pressure mechanics | Urgency ("today"), executive authority, secrecy implied by direct instruction |
| Reply path | Diverted to the sender's domain via `Reply-To` |
| Payload | None in sample; the fraud is the instruction itself |
| Classification | BEC payment diversion (external impersonation), high confidence |

Confidence is high, not confirmed: no payment was observed and no
live payload was detonated. The deciding facts are the alignment
failure plus the diverted reply path plus the bank-change request.

### Step 5 — Contain, hunt, and close the loop

1. Hunt the tenant (within scope) in widening rings: exact
   `Message-ID`, then `vendor-example.net` as envelope/Reply-To
   domain, then subject pattern. Record recipient counts per ring.
2. Purge matching messages under the pre-approved containment power;
   re-run the exact search and record the zero result.
3. Ask finance — through the incident lead, not by replying to the
   message — whether any bank-detail change was actioned. If yes,
   bank recall and fraud notification start immediately.
4. Hand detection the durable pattern: external mail claiming an
   executive identity, DMARC fail, `Reply-To` diverted off-domain,
   bank-change language. Label the single domain as a short-lived
   indicator.
5. Tell the reporter the verdict and what was done, in plain
   language, and file sample, hash, hunt counts, and this
   classification under the retention terms in the scope record.

The walkthrough's discipline is the transferable part: hash before
reading, parse before judging, align before trusting a "pass", and
classify with the facts that decided it.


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

## Sources & references

- RFC 5322, Internet Message Format: header field syntax, `From:` and `Reply-To:` semantics. https://www.rfc-editor.org/rfc/rfc5322
- RFC 7208, Sender Policy Framework (SPF): envelope authorisation, result vocabulary, and the ten DNS-lookup limit in section 4.6.4. https://www.rfc-editor.org/rfc/rfc7208
- RFC 6376, DomainKeys Identified Mail (DKIM) Signatures: signing domain, selector, canonicalisation, and body hash. https://www.rfc-editor.org/rfc/rfc6376
- RFC 7489, Domain-based Message Authentication, Reporting, and Conformance (DMARC): alignment modes, policy tags, and aggregate/forensic reporting. https://www.rfc-editor.org/rfc/rfc7489
- RFC 8601, Message Header Field for Indicating Message Authentication Status: the `Authentication-Results` field and authserv-id trust. https://www.rfc-editor.org/rfc/rfc8601
- RFC 8617, The Authenticated Received Chain (ARC) Protocol: sealing authentication results across forwarding and mailing lists. https://www.rfc-editor.org/rfc/rfc8617
- RFC 5737, IPv4 Documentation Address Blocks: TEST-NET ranges used for synthetic samples that must never resolve to real hosts. https://www.rfc-editor.org/rfc/rfc5737
- CISA, NSA, FBI, and MS-ISAC, Phishing Guidance: Stopping the Attack Cycle at Phase One: layered anti-phishing controls, DMARC enforcement, and phishing-resistant MFA. https://www.cisa.gov/resources-tools/resources/phishing-guidance-stopping-attack-cycle-phase-one
- FBI Internet Crime Complaint Center (IC3), Business Email Compromise guidance: BEC definition, payment-diversion patterns, and reporting route. https://www.ic3.gov/
- MITRE ATT&CK, T1566 Phishing (including .001 Spearphishing Attachment, .002 Spearphishing Link, .003 Spearphishing via Service): behaviour labels for classification and detection handover. https://attack.mitre.org/techniques/T1566/
- Microsoft Learn, Microsoft Defender for Office 365 and Exchange Online protection documentation: tenant hunting, purge, mailbox-rule and forwarding review surfaces. https://learn.microsoft.com/en-us/defender-office-365/
- OWASP, Phishing and social-engineering testing guidance in the Web Security Testing Guide: defensive testing context for lure patterns. https://owasp.org/www-project-web-security-testing-guide/


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-email-security-analysis - SPF, DMARC, DKIM and spoofability.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_email_security.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py email-security --help
```

Sinopsis: `usage: offensive_email_security [-h] [--timeout TIMEOUT] [--evidence EVIDENCE] domain`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py email-security target.tld
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py email-security --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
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
