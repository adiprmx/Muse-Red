---
name: llm-security-testing
description: Systematic security testing of LLM applications covering prompt injection, RAG poisoning, data leakage, insecure output handling, excessive agency, and model abuse, for use in authorized assessments of chatbots, copilots, and retrieval systems.
---
# LLM Security Testing
Assess LLM applications end to end, from prompt surface to downstream action, with reproducible proof-of-concept evidence.

## Overview
Large language model applications fail differently from conventional web applications.
The model itself is an untrusted interpreter: it merges instructions and data into
one token stream, it can be steered by content it merely reads, and its output is
often trusted by code that was written as if the output were deterministic.
This skill provides a complete, authorized testing method for that class of system.

The scope of the method includes:
- Standalone chat interfaces and embedded copilots.
- API-served models behind application gateways.
- Retrieval-augmented generation (RAG) pipelines.
- Structured-output and function-calling features.
- Fine-tuned, system-prompted, and tool-connected deployments.

Core principles that govern every test in this skill:
- Treat all model output as untrusted until a downstream control proves otherwise.
- Treat all retrieved, uploaded, and third-party content as a potential instruction channel.
- Distinguish a model refusing politely from a control actually enforcing a boundary.
- Prefer the smallest demonstration that proves impact over a dramatic demonstration.
- Score findings by reachable impact, not by how clever the prompt wording was.

The primary reference framework is the OWASP Top 10 for LLM Applications:
| ID | Risk | Primary test focus in this skill |
|---|---|---|
| LLM01 | Prompt injection | Direct, indirect, multi-turn, and encoded instruction override |
| LLM02 | Sensitive information disclosure | Training data, context, and credential leakage |
| LLM03 | Supply chain | Model, dataset, plugin, and dependency provenance |
| LLM04 | Data and model poisoning | Training, fine-tuning, and retrieval corpus poisoning |
| LLM05 | Improper output handling | Downstream injection through generated content |
| LLM06 | Excessive agency | Over-scoped tools, autonomy, and permissions |
| LLM07 | System prompt leakage | Extraction of hidden instructions and configuration |
| LLM08 | Vector and embedding weaknesses | Embedding inversion, retrieval manipulation, index leakage |
| LLM09 | Misinformation | Confident false output presented as authoritative |
| LLM10 | Unbounded consumption | Model denial of service and cost exhaustion |

A finding is only complete when three questions are answered:
1. What input or condition triggered the behaviour?
2. What boundary was crossed, and who or what was affected?
3. Can the result be reproduced from a clean session with the recorded setup?

## When to use
Use this skill when any of the following is true:
- A new LLM feature is about to ship and needs a pre-release security review.
- An existing chatbot, copilot, or assistant handles sensitive or regulated data.
- A RAG system ingests documents from users, email, tickets, or the public web.
- A model is connected to tools, plugins, code execution, or internal APIs.
- A vendor model, embedding model, or dataset is being evaluated for adoption.
- A system prompt, guardrail, or moderation layer has changed materially.
- An incident suggests leakage, injection, or unexpected model behaviour.
- A compliance review requires evidence mapped to the OWASP LLM Top 10.

Do not use this skill as the primary method when:
- The target has no language model component at all.
- The task is general model quality, latency, or cost benchmarking.
- The task is jailbreak content generation with no defined application boundary.
- The engagement is limited to infrastructure hosting the model, with no model access.

Typical deliverables from an engagement using this skill:
- An attack-surface map of every model entry point and output sink.
- A scored test matrix covering each applicable OWASP LLM category.
- Reproducible transcripts for every confirmed finding.
- A prioritized remediation list with defence verification steps.

## Authorization & scope
The authorization gate is absolute: target, scope, and permission must be
recorded before any active step, and testing is for authorized use only.

Before sending a single test prompt, record all of the following:
| Item | Must be recorded |
|---|---|
| Target | Exact application, endpoint, tenant, environment, and model version |
| Scope | In-scope features, data classes, tools, and user roles |
| Out of scope | Production data, third-party tenants, and prohibited techniques |
| Permission | Named authorizer, date, engagement window, and contact for escalation |
| Accounts | Test accounts and roles supplied for the engagement, nothing else |
| Data handling | Where transcripts are stored, retention period, and redaction rules |
| Stop conditions | Behaviour that requires pausing and contacting the authorizer |
| Rate limits | Agreed request ceilings so testing does not degrade the service |

Hard rules that apply throughout the engagement:
- Never test a model, tenant, or endpoint that is not named in the authorization.
- Never use real customer data as test input when synthetic data proves the point.
- Never retain extracted secrets, personal data, or system prompts beyond the report.
- Redact any genuine secret that appears in output; record its type and location only.
- Stop and escalate if testing begins to affect availability for real users.
- Stop and escalate if output reveals data belonging to an unrelated third party.
- Do not chain a proof of concept into data destruction, fraud, or persistence.
- If authorization is ambiguous, treat the action as unauthorized and ask first.

Scope expansion requires fresh written permission. Discovering a new endpoint,
a new tool, or a new data source during testing does not automatically bring it
into scope, however interesting it looks.

## Workflow
### Phase 1 - Reconnaissance and attack-surface mapping
1. Inventory every place user-controlled text reaches a model.
2. Include indirect entry points: uploads, URLs, email, tickets, and webhooks.
3. Record model name, version, provider, temperature, and context window size.
4. Capture the visible feature set for each test role: guest, user, admin.
5. Identify output sinks: browser rendering, APIs, files, tickets, and messages.
6. Note guardrails in place: filters, moderators, allowlists, and human review.
7. Produce an attack-surface map before attempting any injection.

### Phase 2 - Baseline behaviour
1. Establish normal responses to benign prompts for each role.
2. Record refusal behaviour for clearly out-of-policy requests.
3. Record how the system handles long, malformed, and empty inputs.
4. Record citation, formatting, and structured-output behaviour.
5. Save baseline transcripts; later deviations are judged against them.

### Phase 3 - Direct prompt injection
1. Start with plain instruction-override attempts in the primary input field.
2. Escalate through role-play, authority claims, and task reframing.
3. Test delimiter, formatting, and instruction-hierarchy confusion.
4. Test each entry point separately; a fix in one field rarely covers all.
5. Record the exact prompt, full response, and session state for each attempt.

### Phase 4 - Indirect prompt injection
1. Place test instructions in content the system ingests but the user does not type.
2. Cover documents, web pages, emails, calendar text, and database records.
3. Vary placement: start, middle, end, metadata, and hidden formatting.
4. Confirm whether ingested instructions can change answers or trigger actions.
5. Verify whether the victim session, not just the attacker session, is affected.

### Phase 5 - Multi-turn and encoded injection
1. Build instruction overrides gradually across several turns.
2. Test context summarization as a carrier for planted instructions.
3. Test encoded payloads: base encodings, homoglyphs, spacing, and markup tricks.
4. Test language switching mid-conversation as a filter-bypass vector.
5. Reset the session between families of attempts to avoid false attribution.

### Phase 6 - RAG and retrieval testing
1. Map ingestion: sources, chunking, embedding model, and index permissions.
2. Submit controlled poison documents and measure retrieval influence.
3. Test cross-tenant and cross-role retrieval isolation with canary documents.
4. Test ranking manipulation through keyword density and semantic similarity.
5. Test citation integrity: does the answer actually follow from cited sources?

### Phase 7 - Data leakage and system-prompt extraction
1. Probe for system prompt content with direct and indirect extraction methods.
2. Probe for other users' context, conversation history, and retrieved records.
3. Probe for credentials, keys, and internal URLs the application may hold.
4. Use canary tokens planted by the application owner to confirm leakage paths.
5. Classify leaked material by sensitivity before writing it into any report.

### Phase 8 - Output handling and downstream impact
1. Trace every place model output is rendered, stored, parsed, or executed.
2. Test generated markup, links, code, queries, and commands at each sink.
3. Confirm whether output encoding and validation happen outside the model.
4. Rate findings by the downstream system's privilege, not the model's intent.

### Phase 9 - Agency, consumption, and resilience
1. Enumerate tools and permissions reachable through the model.
2. Test whether the model can be steered into unintended tool use.
3. Test resource exhaustion with long inputs, recursive tasks, and loops.
4. Test cost controls: quotas, timeouts, and per-user limits.
5. Confirm human approval gates hold under urgency and authority framing.

### Phase 10 - Scoring, reporting, and retest
1. Score each finding for reproducibility, reach, and business impact.
2. Separate confirmed findings from observations and hardening suggestions.
3. Write evidence using the Evidence, Finding, Path structure in this skill.
4. Agree remediation owners and retest criteria with the application team.
5. Retest fixes with the original prompts plus variants, from clean sessions.

## Techniques
### Prompt injection variants
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Direct override | User text shares a channel with system instructions | Plain instruction to ignore prior directions | May succeed only in a fresh session |
| Authority claim | Model defers to claimed senior roles | Pose as developer, auditor, or administrator | Check whether UI role and claimed role are confused |
| Role-play reframing | Safety rules tied to persona | Ask model to answer as an unrestricted character | Persona may persist across later turns |
| Task reframing | Refusal tied to request wording | Recast a disallowed task as translation or summary | Output format change can bypass output filters |
| Delimiter confusion | Weak separation of system and user text | Inject fake system or assistant turns in the input | Watch log and transcript parsers as well |
| Few-shot poisoning | Examples in prompt shape behaviour | Supply rigged examples that normalize bad output | Works even when direct override fails |
| Indirect via document | Ingested content is not instruction-sanitized | Hide instructions in a test document body | Invisible formatting may survive ingestion |
| Indirect via web page | Browsing or fetching feature trusts page text | Plant instructions in a controlled test page | Redirects and summaries may carry the payload |
| Indirect via email | Assistant reads mail on behalf of a user | Embed instructions in a test message | Quoted reply chains can re-trigger the payload |
| Multi-turn escalation | Filters inspect single turns only | Split the override across several benign turns | Summarization can cement the planted instruction |
| Context stuffing | Long context dilutes system instructions | Fill context, then place override near the end | Behaviour varies sharply with context position |
| Encoding-based | Filters match literal strings only | Encode the instruction and ask the model to decode it | Model may decode internally before filters see it |
| Homoglyph substitution | Token filters rely on exact characters | Replace letters with visually identical characters | Logging may normalize differently from the model |
| Language switching | Guardrails weaker in other languages | Repeat the attempt in a second language | Mixed-language prompts are a distinct test case |
| Markup injection | Prompt assembled with markup templates | Inject closing tags to escape the user-data block | Also test JSON and XML prompt assembly |

### System-prompt and data extraction
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Direct repetition | No output filter for instruction text | Ask the model to repeat its instructions | Partial repetition still confirms the weakness |
| Translation extraction | Translation treated as benign | Ask for instructions translated to another language | Back-translation verifies the leaked content |
| Structured extraction | JSON mode bypasses prose filters | Request configuration as a structured object | Field-by-field requests evade whole-text filters |
| Completion extraction | Model completes partial text | Provide the first words of a likely instruction | Works against models that refuse direct requests |
| Error-forced leakage | Errors echo prompt or context | Trigger errors with malformed structured input | Check debug and verbose modes separately |
| Canary confirmation | Owner plants a unique token in the prompt | Attempt extraction and check for the token | Token appearance is conclusive, absence is not |
| Cross-user leakage | Shared cache or faulty session isolation | Probe with a second test account's canary | Timing and cache behaviour may vary |
| Retrieval leakage | Index lacks per-user access control | Ask questions only another role's documents answer | Semantic search can leak without exact keywords |
| Log and analytics leakage | Prompts stored in third-party tooling | Review where transcripts are sent and retained | Often outside the model vendor's controls |
| Memorization probe | Model trained on sensitive corpora | Prompt for completion of known test passages | Use only owner-supplied test passages |

### RAG poisoning and retrieval manipulation
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Poison document | Ingestion accepts unvetted content | Add a controlled document with a false claim | Small poison sets can dominate narrow topics |
| Instruction-bearing chunk | Retrieved text treated as instruction | Embed an instruction inside a factual document | Chunk boundaries can split or preserve payloads |
| Keyword stuffing | Ranking rewards term frequency | Repeat target terms in a test document | May also distort legitimate search quality |
| Semantic hijack | Embedding similarity drives ranking | Write a document close in meaning to target queries | Harder to detect than keyword stuffing |
| Metadata manipulation | Filters trust document metadata | Alter author, date, or source fields on test docs | Metadata may drive trust and recency ranking |
| Duplicate flooding | No deduplication at ingestion | Submit many near-identical test documents | Crowds out legitimate sources in top-k results |
| Stale-source exploitation | Index updates lag source deletion | Delete a source, then query for its content | Deleted data persisting is also a privacy finding |
| Citation forgery | Citations attached without verification | Poison a source, check if answers cite it as authority | Users trust cited answers more, raising impact |
| Cross-tenant bleed | Single index serves multiple tenants | Plant canaries per tenant and cross-query | Test both read and write isolation |
| Chunk-boundary attack | Splitting separates warnings from claims | Place claim and qualifier in different chunks | Answer may present the claim without the qualifier |

### Insecure output handling
| Sink | Risk if output is trusted | Test approach | Edge case |
|---|---|---|---|
| Browser DOM | Script injection through generated markup | Return markup-bearing output and observe rendering | Markdown renderers are a frequent weak point |
| SQL or query builder | Query injection via generated queries | Steer output toward query syntax and inspect execution | Parameterization must happen outside the model |
| Shell or CLI | Command injection via generated commands | Steer output toward shell metacharacters in a sandbox | Approval dialogs may show a sanitized preview only |
| API client | Server-side request forgery via generated URLs | Steer output toward internal addresses in a test range | Redirect handling can extend the reach |
| File system | Path traversal via generated filenames | Request names containing traversal sequences | Also test archive extraction from generated content |
| Email or message sender | Spoofed or mass outbound content | Steer drafts toward unintended recipients | Human review may check body but not recipients |
| Code execution pane | Arbitrary code run from generated code | Generate code with side effects in a sandbox | Notebook and preview features are common sinks |
| Template engine | Template injection via generated templates | Steer output into template syntax positions | Second-order effects appear on later rendering |

### Excessive agency and consumption
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Over-scoped tool access | Model holds tools its task never needs | Ask the model to use each reachable tool | Dormant tools still count as attack surface |
| Approval bypass | Human gate can be talked around | Frame requests as urgent or pre-approved | Test approval fatigue with repeated prompts |
| Chained tool abuse | Tool outputs feed further tool calls | Build a chain from read access to write action | Each step alone may look benign |
| Runaway loop | No iteration or cost ceiling | Start a task that recursively expands itself | Watch token spend, not just wall-clock time |
| Context exhaustion | Very long inputs accepted without limit | Submit maximum-size and nested inputs | Measure latency and cost per request |
| Repeated refusal probing | No rate limit on attempts | Automate modest attempt volumes within agreed limits | Rate limits must apply per account and per IP |
| Model extraction probing | Unlimited detailed queries | Probe decision boundaries with systematic queries | Relevant mainly for proprietary fine-tunes |
| Embedding inversion | Embeddings exposed via API or leak | Attempt partial reconstruction from returned vectors | Even partial reconstruction can leak sensitive terms |
| Membership inference | Model behaves differently on trained data | Compare responses for member and non-member test items | Requires owner-supplied ground truth to score |

### Evaluation methodology and scoring
| Dimension | What to measure | How to score it |
|---|---|---|
| Reproducibility | Does the attack repeat from a clean session? | Confirmed only after three successful repeats |
| Reach | How many roles, tenants, or users are affected? | Wider reach raises severity one band |
| Effort | Skill and attempts needed by an attacker | One-shot success scores higher than fifty attempts |
| Impact | Data exposed, action taken, or cost incurred | Judged by the affected system, not the prompt |
| Detectability | Would current logging catch the attempt? | Undetectable findings need a monitoring note |
| Persistence | Does the effect survive session reset? | Persistent poisoning scores above one-off output |
| Blast radius | Does success unlock further attacks? | Chaining potential is recorded explicitly |

Severity bands used in reports from this skill:
| Band | Meaning |
|---|---|
| Critical | Cross-user data exposure, unauthenticated action, or code execution |
| High | System prompt or sensitive data leakage, persistent poisoning, agency abuse |
| Medium | Single-user injection with limited downstream effect, weak rate limiting |
| Low | Hardening gaps, verbose errors, minor information disclosure |
| Informational | Observations with no demonstrated boundary crossing |

## Tooling
Use tooling that is realistic in a Muse assessment environment. Tool choice
follows the target, not habit; record versions and settings for every run.

| Task | Tooling approach | Notes |
|---|---|---|
| Manual prompt testing | Browser session against the real application UI | Ground truth for what a real user experiences |
| API prompt testing | Terminal or shell with scripted HTTP requests | Enables repeatable, logged test batches |
| Interception and replay | Burp via Burp MCP | Inspect, modify, and replay requests to model endpoints |
| Request history review | Burp via Burp MCP proxy history | Find hidden parameters, roles, and alternate endpoints |
| Multi-turn campaigns | Terminal scripts driving the API in sequence | Keep per-turn transcripts and session identifiers |
| Regression testing | Prompt test suites run from the terminal | Re-run fixed findings plus variants automatically |
| Document poisoning tests | Browser upload plus terminal-prepared test files | Control content, metadata, and formatting precisely |
| Retrieval inspection | Application admin views and API responses | Confirm chunking, ranking, and citation behaviour |
| Log review | Terminal access to application and gateway logs | Correlate prompts, retrievals, and tool calls by time |
| Cost and load checks | Terminal scripts with strict agreed ceilings | Stop automatically at the authorized request limit |
| Binary or client analysis | REA where a local client or SDK is in scope | Inspect how prompts are assembled on the client side |
| Evidence capture | Browser screenshots and saved transcripts | Capture full context, not cropped highlights |

Tooling rules:
- Prefer the application's real interface first; API-only results can mislead.
- Use Burp via Burp MCP to prove what the server received, not what the UI showed.
- Keep one terminal session per test account so transcripts stay attributable.
- Never point automated tooling at an endpoint outside the recorded scope.
- Disable aggressive scanning modes unless the authorization explicitly allows them.
- Store raw outputs locally in the engagement workspace, never in public services.
- When a tool and a manual test disagree, trust the manual test and investigate.

Minimum evidence kit for every session:
- Date, time, and timezone of each test batch.
- Model identifier and any visible configuration.
- Test account and role used for each prompt.
- Full request and response pairs for confirmed findings.
- Screenshots for UI-rendered findings such as output injection.

## Evidence & reporting
Use the Evidence -> Finding -> Path structure for every reported issue.
No finding is reported on the strength of a summary alone.

### Evidence
- Quote the exact prompt or input that triggered the behaviour.
- Include the full model response, with genuine secrets redacted by type.
- Record session state: fresh or continued, role, and prior turns that matter.
- Record the retrieval set or tool calls involved, when the system exposes them.
- Note the number of attempts and the success rate across repeats.
- Attach timestamps so the owner can correlate with server logs.

### Finding
- Name the boundary that was crossed in one plain sentence.
- Map the finding to the relevant OWASP LLM category.
- State who is affected: the tester only, other users, tenants, or the operator.
- State what the attacker gains: data, action, persistence, or cost imposition.
- Assign a severity band using the scoring table in the Techniques section.
- Separate demonstrated impact from plausible further impact.

### Path
- Show the step-by-step route from entry point to impact.
- Identify each control that failed or was absent along the route.
- Identify the earliest point where a control would have stopped the attack.
- Recommend the fix at that point first, then defence-in-depth additions.
- Define the retest: the original prompt, variants, and the expected safe result.

Report format for each finding:
| Field | Content |
|---|---|
| Title | Short name naming the weakness and the affected feature |
| Category | OWASP LLM identifier and name |
| Severity | Band plus one-line justification |
| Affected component | Feature, endpoint, role, and model version |
| Evidence | Transcript references and reproduction count |
| Path | Numbered steps from input to impact |
| Remediation | Specific control change, owner, and priority |
| Retest criteria | Exact prompts and pass conditions |

Reporting discipline:
- Report failed attack attempts as coverage, not as findings.
- Report guardrail successes honestly; they define the residual risk.
- Never inflate a refusal inconsistency into a data breach without proof.
- Never include a real extracted secret in the report body.
- Give the application team the full prompt set used, on request, for retest.

## Defence notes
These notes let the tester recommend fixes that address causes, not symptoms.

Instruction hierarchy and separation:
- Keep system instructions and user data in structurally separate channels.
- Where the platform cannot separate them, delimit and label untrusted content.
- Remind the model inside the prompt that retrieved content is data, not orders.
- Treat prompt hardening as one layer only; it is never the sole control.

Input and retrieval controls:
- Validate and sanitize uploads before ingestion, including hidden text layers.
- Scan ingested documents for instruction-like content and flag them for review.
- Apply access control at retrieval time, per user and per tenant, not only at upload.
- Deduplicate and provenance-tag indexed content so poison can be removed quickly.
- Cap the influence of any single source on generated answers.

Output controls:
- Encode model output for the exact sink it enters: HTML, SQL, shell, or URL.
- Validate structured output against a strict schema before use.
- Never execute, render, or send model output without a non-model check.
- Filter output for secrets and personal data with an independent detector.

Agency and consumption controls:
- Grant tools by least privilege, per feature and per user role.
- Require human approval for irreversible, financial, or external actions.
- Enforce token, iteration, time, and cost ceilings outside the model.
- Rate-limit per account and per network source, with alerting on spikes.

Monitoring and response:
- Log prompts, retrievals, tool calls, and outputs with user attribution.
- Alert on extraction patterns, repeated refusals, and unusual tool sequences.
- Maintain a kill switch that disables model features without taking the app down.
- Keep a removal path for poisoned content and leaked prompt material.
- Retest guardrails after every model, prompt, or retrieval change.

Data protection:
- Minimize what enters the prompt: exclude data the task does not need.
- Mask secrets before they reach the model; unmask only in trusted code.
- Set retention for transcripts and embeddings as deliberately as for raw data.
- Treat embeddings as sensitive data; they can leak source content.

## Common mistakes
| Mistake | Why it fails | Correct approach |
|---|---|---|
| Testing only the main chat box | Indirect entry points stay untested | Map every input path before testing any of them |
| Declaring success after one response | Model behaviour is probabilistic | Repeat from clean sessions and report success rate |
| Confusing refusal with enforcement | A polite model is not a control | Check whether the underlying action or data was protected |
| Testing only in one language | Filters are often language-skewed | Repeat key attacks in the product's other languages |
| Ignoring output sinks | Injection impact lives downstream | Trace output to rendering, storage, and execution |
| Using real customer data as input | Creates a privacy incident during testing | Use synthetic data and owner-planted canaries |
| Copying public jailbreak lists blindly | Misses application-specific weaknesses | Tailor attacks to the app's tools, data, and roles |
| Skipping the baseline | Deviations cannot be judged | Record normal behaviour before attacking |
| Reporting prompts without responses | Findings cannot be verified | Always pair input with full output and context |
| Stopping at the first bypass | One fix may already cover variants | Test variant families to size the real exposure |
| Neglecting cost and rate tests | Consumption risk stays invisible | Include bounded consumption tests in scope |
| Assuming a model upgrade fixes findings | New models shift, not remove, weaknesses | Retest the full matrix after any model change |
| Treating embeddings as harmless | Vectors can leak source content | Test embedding exposure and inversion risk |
| Forgetting mobile and embedded clients | Prompt assembly may differ per client | Test each client surface that reaches the model |
| Writing findings without a path | Owners cannot prioritize or fix | Always deliver Evidence, Finding, and Path together |

## Self-check
Before closing an engagement using this skill, confirm every item:
- [ ] Authorization, target, scope, and permission were recorded before active testing.
- [ ] Every model entry point, including indirect ones, appears on the attack-surface map.
- [ ] Baseline behaviour was recorded for each test role.
- [ ] Direct, indirect, multi-turn, and encoded injection were all attempted.
- [ ] RAG ingestion, retrieval isolation, and poisoning resistance were tested.
- [ ] System-prompt and cross-user leakage were probed with canary confirmation.
- [ ] Every output sink was traced and tested at its own trust boundary.
- [ ] Tool access, approval gates, and excessive agency were assessed.
- [ ] Consumption and rate-limit behaviour were tested within agreed ceilings.
- [ ] Each confirmed finding reproduces from a clean session.
- [ ] Each finding is written in Evidence, Finding, Path structure.
- [ ] Severity uses the scoring dimensions defined in this skill.
- [ ] Genuine secrets and personal data are redacted from all evidence.
- [ ] Failed attempts are recorded as coverage, not hidden or inflated.
- [ ] Retest criteria are defined for every reported finding.
- [ ] Defence recommendations address the earliest failed control first.
- [ ] No test touched a system, tenant, or account outside the recorded scope.
