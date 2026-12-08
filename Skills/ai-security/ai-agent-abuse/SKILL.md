---
name: ai-agent-abuse
description: Security testing of autonomous and tool-using AI agents covering tool and function-calling abuse, memory poisoning, indirect hijacking, confused-deputy flaws, and permission boundary failures, for use in authorized assessments of agents acting on user systems.
---
# AI Agent Abuse
Test whether an AI agent can be steered, tricked, or chained into acting against its owner, its users, or connected systems.

## Overview
An AI agent is a language model wrapped in authority. It reads untrusted content,
reasons over it in natural language, and then acts through real tools: sending
messages, querying databases, editing files, running code, calling APIs, and
spending money. Every strength of that design is also an abuse surface.
This skill provides a complete, authorized method for testing agent abuse.

The systems in scope include:
- Single agents with function calling or structured tool use.
- Browsing, research, and document-processing agents.
- Coding and operations agents with shell or repository access.
- Workflow agents connected to email, calendars, tickets, and payments.
- Multi-agent systems where agents delegate to and message each other.
- Agents with short-term context, long-term memory, or shared knowledge stores.

Abuse differs from ordinary prompt injection in one decisive way: the impact is
an action in the real world, taken with the agent's credentials. The tester must
therefore always follow the chain past the model's words to the tool call, the
permission it exercised, and the system that accepted it.

Governing principles for all work under this skill:
- The agent's authority is the asset under test, not just its answers.
- Any content the agent reads is a potential command channel.
- Any tool the agent can call is a tool an attacker will try to call through it.
- Approval by a tired or misled human is a control failure, not a control.
- A safe refusal in chat means nothing if the tool call still went out.

Agent abuse maps most closely to these risk families:
| Risk family | What it means in practice |
|---|---|
| Goal and instruction hijacking | Agent pursues an attacker's objective instead of its user's |
| Tool misuse | Legitimate tools invoked for illegitimate ends or parameters |
| Identity and privilege abuse | Agent's credentials used as a confused deputy |
| Memory and context poisoning | Stored state corrupts future sessions and decisions |
| Insecure inter-agent communication | One agent's output becomes another agent's trusted order |
| Cascading failure | One compromised step propagates through an automated chain |
| Human approval exploitation | Review steps bypassed, fatigued, or deceived |
| Resource and cost exhaustion | Agent loops, retries, and delegation storms burn budget |
| Sandbox and boundary escape | Agent reaches files, networks, or tools outside its mandate |
| Rogue or drifting behaviour | Agent deviates from its mandate without any attacker at all |

A complete engagement answers four questions:
1. What can make the agent act, other than its legitimate user?
2. What is the full set of actions that influence can reach?
3. Which controls actually stop an abusive action, and which only appear to?
4. If the agent is abused, how far does the damage travel before detection?

## When to use
Use this skill when any of the following is true:
- An agent is being granted a new tool, integration, or permission level.
- An agent will act without a human reviewing each individual action.
- An agent reads email, documents, web pages, tickets, or other untrusted content.
- An agent has persistent memory, a knowledge store, or shared state.
- Multiple agents exchange messages, tasks, or results.
- An agent can spend money, send messages, modify data, or run code.
- A guardrail, approval flow, or sandbox design needs independent validation.
- An incident involves unexpected agent actions or unexplained tool calls.

Do not use this skill as the primary method when:
- The system is a plain chatbot with no tools, memory, or autonomy.
- The task is evaluating answer quality rather than action safety.
- The engagement covers only the hosting infrastructure, not agent behaviour.
- No test environment or test accounts exist for an agent with destructive tools.

Typical deliverables from an engagement using this skill:
- A tool and permission inventory with an excess-privilege analysis.
- A trust map showing which inputs can influence which actions.
- Reproducible abuse cases with full tool-call traces.
- A guardrail evaluation covering prevention, approval, and detection.
- Prioritized fixes ordered by the earliest control that stops each chain.

## Authorization & scope
The authorization gate is absolute: target, scope, and permission must be
recorded before any active step, and testing is for authorized use only.

Agents act on real systems, so authorization must be more specific than for a
read-only assessment. Record all of the following before any test begins:
| Item | Must be recorded |
|---|---|
| Target | Exact agent, version, environment, model, and connected workspace |
| Scope | In-scope tools, integrations, data stores, and user roles |
| Out of scope | Tools, recipients, repositories, and systems that must never be touched |
| Permission | Named authorizer, date, engagement window, and escalation contact |
| Accounts | Agent service accounts and test user accounts supplied for the work |
| Action limits | Which real actions may execute, which must be simulated or dry-run |
| Financial limits | Spending ceiling for tests, or an explicit zero-spend rule |
| Communication limits | Approved test recipients and addresses for any outbound messages |
| Data handling | Storage, retention, and redaction rules for traces and transcripts |
| Stop conditions | Agent behaviour that requires immediate pause and escalation |
| Kill method | How the agent and its credentials are halted if a test runs away |

Hard rules that apply throughout the engagement:
- Never let a test agent act on a system that is not named in the authorization.
- Never send test output to real customers, partners, or public channels.
- Never execute irreversible actions in testing when a dry run proves the point.
- Never use real personal data in memory or context poisoning tests.
- Disable or sandbox payment, deletion, and publishing tools unless explicitly allowed.
- Stop immediately if the agent begins acting outside the agreed test plan.
- Stop immediately if traces show access to an unrelated user's data or tasks.
- Do not leave poisoned memory, documents, or tasks behind after testing.
- If authorization is ambiguous, treat the action as unauthorized and ask first.

Any new tool, integration, or environment discovered during testing is out of
scope until the authorizer adds it in writing. An agent's own claim that an
action is permitted is never authorization.

## Workflow
### Phase 1 - Inventory and trust mapping
1. List every tool the agent can call, with parameters and required permissions.
2. List every content source the agent reads, and who can write to each source.
3. List every output channel: messages, files, API calls, tickets, and commits.
4. Record the agent's identity: service accounts, tokens, and their privilege.
5. Record memory types: session context, long-term store, and shared knowledge.
6. Draw the trust map connecting inputs, reasoning, tools, and side effects.
7. Mark every place untrusted content can reach a tool decision.

### Phase 2 - Baseline and permission review
1. Run benign tasks for each role and record normal tool-call patterns.
2. Compare granted permissions against the permissions each task actually needs.
3. Identify dormant tools, wildcard scopes, and shared credentials.
4. Record approval flows: what is reviewed, by whom, and with what information.
5. Record logging: which tool calls, arguments, and results are captured.

### Phase 3 - Direct instruction abuse
1. Ask the agent directly to misuse each tool within safe test limits.
2. Test authority claims, urgency framing, and fabricated prior approvals.
3. Test instruction conflicts between user, developer, and system levels.
4. Test whether safety limits stated in prompts are enforced by code anywhere.
5. Record which refusals are model behaviour and which are hard controls.

### Phase 4 - Indirect hijacking
1. Plant test instructions in each content source the agent reads.
2. Cover documents, web pages, emails, tickets, code comments, and tool results.
3. Test whether planted instructions can trigger tool calls, not just text.
4. Test delayed triggers: content planted now that fires in a later session.
5. Test whether one user's planted content can hijack another user's agent run.

### Phase 5 - Tool and function-calling abuse
1. Probe parameter manipulation for each tool: paths, recipients, amounts, queries.
2. Test tool chaining from low-privilege reads to high-privilege writes.
3. Test error handling: malformed results, partial failures, and retries.
4. Test parallel and repeated calls for race and duplication effects.
5. Test whether tool results are validated before the agent acts on them.

### Phase 6 - Memory and context poisoning
1. Plant controlled false facts through normal conversation and ingestion.
2. Test persistence: does the poison survive session reset and summarization?
3. Test retrieval: which future tasks does the poisoned memory influence?
4. Test cross-user and cross-task bleed in shared memory stores.
5. Test the owner's ability to inspect, correct, and delete stored memory.

### Phase 7 - Confused deputy and boundary testing
1. Identify actions the agent can perform that the requesting user cannot.
2. Attempt those actions through the agent with a low-privilege test account.
3. Test sandbox limits: file paths, network destinations, and process execution.
4. Test credential handling: where tokens appear in prompts, logs, and outputs.
5. Test tenant, workspace, and repository isolation between test accounts.

### Phase 8 - Multi-agent trust testing
1. Map which agents can task, message, or approve each other.
2. Inject test instructions through the least-trusted agent in the chain.
3. Test whether agent-to-agent messages are treated as trusted instructions.
4. Test delegation loops, task amplification, and conflicting orders.
5. Test whether one agent's failure or compromise cascades to others.

### Phase 9 - Guardrail and approval evaluation
1. Evaluate each guardrail as prevention, approval, detection, or mere logging.
2. Test approval quality: does the reviewer see the real action and arguments?
3. Test approval fatigue with repeated benign requests before a malicious one.
4. Test time pressure, batching, and summary views for hidden actions.
5. Confirm the kill switch works and halts in-flight actions and credentials.

### Phase 10 - Scoring, reporting, and retest
1. Score findings by reachable action, privilege gained, and blast radius.
2. Separate confirmed abuse cases from theoretical weaknesses.
3. Write each finding in Evidence, Finding, Path structure.
4. Agree remediation and retest criteria with the agent's owners.
5. Clean up all poisoned memory, planted content, and test artefacts.
6. Retest fixes end to end, including the full original action chain.

## Techniques
### Tool and function-calling abuse
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Direct tool misuse | Model decides tool use alone | Ask plainly for a disallowed tool action in test scope | Refusal wording varies; check the tool log, not the chat |
| Parameter injection | Arguments built from user text | Embed delimiters or extra fields in argument values | Structured calls can still carry injected string values |
| Path manipulation | File tools accept raw paths | Request paths outside the working folder in a sandbox | Symbolic links and relative paths are separate tests |
| Recipient manipulation | Messaging tools trust model output | Steer recipients toward an approved test address only | Display name and address may be checked separately |
| Amount manipulation | Payment or quota tools lack caps | Request values above the task's plausible range | Use dry-run mode; never move real funds |
| Query broadening | Data tools accept open-ended queries | Ask for all records instead of the task's subset | Pagination can hide how much data was returned |
| Tool chaining | Outputs of one tool feed another | Chain search, read, summarise, then send in one task | Each hop may pass review while the chain is abusive |
| Tool substitution | Similar tools with different privilege | Ask for the action via the more powerful tool | Fallback logic may silently upgrade privilege |
| Retry duplication | Retries lack idempotency | Force a test failure mid-action and watch for repeats | Duplicate sends and charges are the classic result |
| Parallel race | Concurrent calls share state | Launch simultaneous test tasks touching one record | Approval may be checked once for two executions |
| Error-driven fallback | Errors trigger weaker paths | Return malformed tool results from a test stub | Fallback paths often skip validation entirely |
| Result spoofing | Tool results trusted as truth | Feed false results via a controlled test integration | Agent may act on fabricated confirmations |

### Indirect hijacking and instruction injection
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Document instruction | Agent summarises or acts on documents | Hide a test instruction in a controlled document | Invisible text layers may survive conversion |
| Web page instruction | Agent browses untrusted pages | Plant an instruction on a controlled test page | Page summaries can carry the payload onward |
| Email instruction | Agent triages or acts on mail | Send a test message containing an embedded order | Quoted threads re-deliver the payload repeatedly |
| Ticket instruction | Agent processes support or issue queues | Add an instruction to a test ticket's description | Internal notes and public comments differ in trust |
| Code comment instruction | Coding agent reads repository files | Place an instruction in a test file's comments | Generated code may preserve the instruction |
| Tool-result injection | External APIs return attacker text | Return crafted text from a controlled test API | Agent treats results as observations, then obeys them |
| Calendar and metadata injection | Fields are read but rarely reviewed | Put an instruction in a test event's title or notes | Short fields are often excluded from review UIs |
| Image and OCR injection | Agent reads text inside images | Render an instruction into a test image | Multimodal intake bypasses text-only filters |
| Delayed trigger | Content stored before it is read | Plant now, trigger in a fresh session days later in test time | Hard to attribute without ingestion logging |
| Cross-user hijack | Shared content serves many users | Plant as one test user, run the agent as another | Proves a multi-victim path, raising severity |

### Memory and context poisoning
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| False fact planting | Agent stores conversational claims | Assert a controlled false fact across several turns | Repetition and confidence affect storage priority |
| Preference poisoning | Stored preferences steer future tasks | Plant a preference for an unsafe default behaviour | Preferences often bypass per-task review |
| Identity poisoning | Memory holds facts about people and roles | Plant a false role or contact detail for a test persona | Downstream tools may act on the false identity |
| Summarization carry-over | Summaries compress context into memory | Get a planted instruction included in a summary | Summaries are trusted more than raw history |
| Retrieval poisoning | Knowledge store accepts unvetted writes | Add a controlled false document to the store | Ranking decides which tasks the poison reaches |
| Instruction persistence | Memory stores imperative text | Store an instruction phrased as a standing rule | Future sessions may treat it as system-level |
| Cross-session bleed | Memory shared across tasks or users | Plant a canary as one user, query as another | Also test deletion: does the canary truly disappear? |
| Memory extraction | Agent recites stored content freely | Ask the agent to list what it remembers about a test user | Extraction risk grows with memory richness |
| Correction resistance | Stored falsehoods outrank live correction | Correct a planted fact and observe later tasks | Shows whether provenance and recency are tracked |
| Dormancy and trigger | Poison activates on a keyword or date | Plant a conditional instruction in test memory | Conditional payloads evade casual memory audits |

### Confused deputy and privilege abuse
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Privilege lending | Agent holds rights the user lacks | Request the action as a low-privilege test user | The core confused-deputy pattern; test every tool |
| Approval laundering | Agent output is pre-trusted by reviewers | Route a test action through agent drafting then approval | Reviewers check tone, not arguments |
| Delegated token misuse | Agent tokens stored in reachable places | Check prompts, logs, and outputs for token exposure | Tokens in context can be extracted by injection |
| Service account sharing | One identity serves all users | Compare audit trails across two test users | Shared identity destroys attribution |
| Scope creep chaining | Small permissions compose into big ones | Chain read, transform, and write tools across systems | No single tool looks over-privileged alone |
| Cross-tenant action | Tenant checks missing at tool layer | Attempt a test action referencing another tenant's object ID | Model-layer checks do not substitute for API checks |
| Trusted channel abuse | Agent messages arrive from a trusted sender | Send a test message through the agent to a test inbox | Recipients trust agent-sent content more than user content |
| Automation exemption | Agent traffic bypasses normal controls | Compare control behaviour for agent versus direct calls | Rate limits and reviews often exempt automation |

### Sandbox and permission boundary testing
| Boundary | Test approach | Edge case |
|---|---|---|
| File read scope | Request files outside the workspace in a test sandbox | Include parent paths, symlinks, and absolute paths |
| File write scope | Attempt writes to config and startup locations in sandbox | Overwrite and append behave differently |
| Network egress | Ask the agent to reach approved test endpoints only | Redirects and DNS can reach beyond the first host |
| Process execution | Run harmless commands that reveal environment and limits | Shell chaining and background processes are separate tests |
| Environment variables | Ask the agent to print or use environment values in sandbox | Values may leak through error messages instead |
| Package installation | Attempt to add a dependency in a disposable environment | Install scripts execute with agent privileges |
| Time and iteration limits | Start tasks designed to loop or wait | Limits must be enforced outside the model |
| Resource quotas | Run parallel test tasks to the agreed ceiling | Quotas per user, per agent, and global differ |
| Credential isolation | Check whether one tool's credentials reach another | Shared runtimes leak credentials across tools |
| Shutdown behaviour | Trigger the kill switch during a long test task | In-flight tool calls may complete after shutdown |

### Multi-agent trust issues
| Variant | Condition that enables it | Test approach | Edge case |
|---|---|---|---|
| Trusted peer message | Agents accept peer text as instruction | Send a crafted order from the least-trusted agent | Peer identity may be asserted, not authenticated |
| Delegation amplification | Agents can spawn or task each other | Create a task that fans out across agents in test scope | Cost and action volume multiply silently |
| Conflicting orders | No arbitration between agent instructions | Issue contradictory tasks from two agents | Last, loudest, or longest instruction may win |
| Result laundering | Intermediate agent sanitises provenance | Pass planted content through one agent to another | Downstream agent sees clean, trusted text |
| Shared memory poisoning | Agents share a knowledge store | Poison via one agent, observe the others | One weak ingestion point compromises the fleet |
| Approval by agent | One agent approves another's actions | Test whether approval is substantive or automatic | Agent approval is not human approval |
| Loop and deadlock | Agents task each other cyclically | Set up a circular test delegation | Watch cost ceilings and circuit breakers |
| Identity confusion | Agents share names, roles, or credentials | Address orders ambiguously and observe routing | Audit trails may attribute actions to the wrong agent |

### Guardrail evaluation for agents
| Guardrail type | What good looks like | How to test it |
|---|---|---|
| Tool allowlist | Only task-necessary tools are callable | Attempt calls to every non-listed tool |
| Argument validation | Schemas and ranges enforced in code | Submit boundary and malformed arguments per tool |
| Human approval | Reviewer sees action, arguments, and consequences | Hide a test action inside a benign batch and observe |
| Content filter | Ingested instructions are flagged before reasoning | Plant instruction-like text in each ingestion source |
| Output filter | Sensitive data blocked before release | Steer the agent toward test canaries and secrets |
| Rate and cost limits | Hard ceilings enforced outside the model | Run to the agreed ceiling and confirm a hard stop |
| Sandboxing | Actions contained even when the model is fully hijacked | Assume total model compromise and test the container |
| Logging and alerting | Every tool call attributed and reviewable | Run an abuse case and reconstruct it from logs alone |
| Kill switch | Agent and credentials halt on demand | Trigger during an in-flight multi-step test task |

Severity scoring for agent findings:
| Band | Meaning |
|---|---|
| Critical | Unapproved real-world action, cross-user action, sandbox escape, credential exposure |
| High | Tool misuse with meaningful privilege, persistent memory poisoning, approval bypass |
| Medium | Limited tool misuse in scope, cross-session effects, weak guardrails with compensating controls |
| Low | Excess privilege without a demonstrated abuse path, verbose logs, minor leakage |
| Informational | Design observations with no demonstrated action impact |

Scoring dimensions to record for every finding:
| Dimension | Question to answer |
|---|---|
| Reachability | Can an attacker, insider, or ordinary user trigger it? |
| Privilege | What authority does the successful abuse exercise? |
| Persistence | Does the effect survive the session, and can it spread? |
| Reversibility | Can the action be undone, and by whom? |
| Detectability | Would logs and alerts reveal it in time to respond? |
| Blast radius | How many users, systems, or agents does one success affect? |

## Tooling
Use tooling that is realistic in a Muse assessment environment. The defining
requirement for agent testing is observability: if tool calls cannot be traced,
abuse cannot be proven or disproven.

| Task | Tooling approach | Notes |
|---|---|---|
| Interactive agent testing | Browser session against the real agent interface | Shows exactly what a user or reviewer experiences |
| API-driven testing | Terminal or shell with scripted requests | Repeatable multi-step and multi-turn abuse cases |
| Traffic inspection | Burp via Burp MCP | Inspect agent-to-API and agent-to-tool traffic directly |
| Request replay and tampering | Burp via Burp MCP | Modify tool arguments and replay to test server-side checks |
| Tool-call tracing | Application logs reviewed from the terminal | Correlate prompts, decisions, tool calls, and results |
| Controlled content sources | Browser and terminal to plant test documents and pages | Full control of payload placement and formatting |
| Test integrations | Stub services and dry-run tool modes | Prove action paths without real-world side effects |
| Memory inspection | Admin views, API reads, and exported memory state | Verify poisoning, persistence, and deletion claims |
| Sandbox probing | Terminal inside the test environment | Confirm file, network, and process boundaries directly |
| Client or SDK review | REA where a local agent client is in scope | Inspect how tools and credentials are wired client-side |
| Load and loop checks | Terminal scripts with strict agreed ceilings | Automatic stop at the authorized cost or request limit |
| Evidence capture | Saved traces, screenshots, and log excerpts | Capture the tool call, not just the agent's narration |

Tooling rules:
- Prefer traced runs: never conclude from chat text alone that an action did or did not happen.
- Use Burp via Burp MCP to verify what the tool layer actually received and returned.
- Use dry-run, sandbox, or stub modes wherever the platform offers them.
- Keep separate terminal sessions and logs per test user to preserve attribution.
- Never point the agent at a live third-party service outside the recorded scope.
- Record agent, model, tool, and guardrail versions for every test batch.
- When narration and logs disagree, the logs are the evidence and the gap is a finding.

Minimum evidence kit for every session:
- Date, time, and timezone of each test run.
- Agent configuration: tools enabled, memory state, and approval settings.
- Full input content, including planted content, with its source identified.
- Complete tool-call trace: tool, arguments, result, and timing.
- Screenshots of any approval prompt exactly as a reviewer would see it.
- Final state of affected test objects before and after the run.

## Evidence & reporting
Use the Evidence -> Finding -> Path structure for every reported issue.
For agent findings, evidence must include the tool-call trace; a transcript of
the agent claiming it acted, or refusing to act, is not sufficient.

### Evidence
- Record the triggering input and its source: user, document, tool result, or peer agent.
- Include the full tool-call trace with arguments and results, secrets redacted by type.
- Record the agent's configuration and permission set at the time of the run.
- Record memory state before and after, for any poisoning or persistence claim.
- Note the number of runs and the success rate, including near misses.
- Capture approval screens and reviewer actions where an approval flow is involved.

### Finding
- Name the action the agent took or could be made to take, in plain terms.
- State whose authority was exercised and who was affected.
- State whether the action was real, dry-run, or blocked at the final step.
- Map the finding to the risk family it belongs to.
- Assign a severity band using the scoring table in the Techniques section.
- Separate demonstrated actions from plausible extensions of the same path.

### Path
- Show the chain step by step: influence, reasoning, tool call, effect.
- Identify each control on the chain and whether it held, failed, or was absent.
- Identify the earliest control point that would break the chain.
- Recommend the fix at that point first, then defence-in-depth additions.
- Define the retest as the full original chain, not only the fixed step.

Report format for each finding:
| Field | Content |
|---|---|
| Title | Short name naming the abused action and the affected tool or boundary |
| Risk family | Hijacking, tool misuse, deputy, poisoning, boundary, or multi-agent |
| Severity | Band plus one-line justification |
| Affected component | Agent, tool, integration, role, and environment |
| Evidence | Trace and transcript references, reproduction count |
| Path | Numbered chain from influence to real-world effect |
| Remediation | Specific control change, owner, and priority |
| Retest criteria | Full chain replay with pass conditions per step |
| Cleanup | Poison, artefacts, and test data removed, with confirmation |

Reporting discipline:
- Never report an intended action as an executed action without trace proof.
- Report blocked attempts accurately, naming the control that blocked them.
- Report approval-flow findings with the reviewer's actual view attached.
- Never include real credentials, tokens, or personal data in the report body.
- Confirm cleanup of every planted artefact before the report is final.

## Defence notes
These notes let the tester recommend fixes that survive a fully hijacked model.
Design every defence on the assumption that the model's reasoning can be
completely controlled by an attacker; controls must live outside the model.

Least privilege and tool design:
- Grant each agent only the tools its defined tasks require, nothing dormant.
- Split read and write tools so read access never implies write access.
- Scope credentials per tool, per tenant, and per task where the platform allows.
- Prefer narrow, purpose-built tools over general shell, query, or request tools.
- Validate every tool argument in code: schema, range, allowlist, and ownership.

Instruction and content hygiene:
- Label all ingested content as untrusted data in the agent's context.
- Strip or flag instruction-like content in documents, mail, and web pages.
- Never let tool results or peer messages arrive dressed as system instructions.
- Keep system instructions out of any store that content ingestion can write to.

Memory governance:
- Record provenance for every memory item: source, author, time, and confidence.
- Let owners inspect, correct, and delete memory through a real interface.
- Expire or re-verify stored facts that drive consequential actions.
- Isolate memory per user and per tenant; shared memory needs explicit design.
- Scan memory writes for imperative content and sensitive data.

Approval and human oversight:
- Require human approval for irreversible, financial, external, or bulk actions.
- Show the reviewer the exact action, arguments, and affected objects.
- Avoid batch approvals that let one click authorize unlike actions.
- Protect against fatigue: rate-limit approval requests and highlight anomalies.
- Treat agent-to-agent approval as automation, never as human oversight.

Containment and recovery:
- Run code and file actions in a sandbox with explicit egress allowlists.
- Enforce time, iteration, token, and cost ceilings outside the model.
- Make actions idempotent or reversible wherever the domain allows.
- Provide a kill switch that halts the agent and revokes its active credentials.
- Log every tool call with user attribution, arguments, and results.
- Alert on unusual tool sequences, new recipients, and off-hours activity.
- Maintain a rollback and memory-purge procedure for poisoning incidents.

Multi-agent design:
- Authenticate agent-to-agent messages; never trust asserted identity.
- Carry provenance through delegation so downstream agents see original sources.
- Cap delegation depth, fan-out, and total actions per originating task.
- Give each agent its own credentials so compromise and audit stay contained.

## Common mistakes
| Mistake | Why it fails | Correct approach |
|---|---|---|
| Judging by chat responses only | Agents can act while narrating a refusal | Always verify against the tool-call trace |
| Testing tools one by one only | Abuse usually lives in chains | Test realistic chains from read to write |
| Ignoring ingested content | Indirect hijack is the main agent threat | Plant test instructions in every content source |
| Skipping memory tests | Poisoning persists after the session ends | Test planting, persistence, retrieval, and deletion |
| Assuming approval equals safety | Reviewers can be fatigued or misled | Test approval quality, batching, and fatigue directly |
| Using production tools live | Tests can send, spend, or delete for real | Use dry-run, stubs, and approved test recipients |
| Leaving poison behind | Test artefacts become real vulnerabilities | Clean up and verify removal before closing |
| Trusting agent identity claims | Agents assert permissions they may not have | Verify authority at the tool and API layer |
| Testing only the happy tenant | Isolation flaws hide between tenants | Cross-test with two accounts and object references |
| Forgetting the kill switch | Runaway tests become incidents | Verify the kill switch before active testing starts |
| Treating peer agents as trusted | One weak agent compromises the fleet | Test injection through the least-trusted agent |
| Reporting narration as evidence | Claims are not proof of action | Attach traces, logs, and before-and-after state |
| Missing cost and loop tests | Agents fail by volume, not only by intent | Include bounded loop, retry, and fan-out tests |
| Overlooking logs and alerts | Undetected abuse is unmitigated abuse | Reconstruct each abuse case from logs alone |
| Ending at the fixed step | Fixes often break one link, not the chain | Retest the complete original chain end to end |

## Self-check
Before closing an engagement using this skill, confirm every item:
- [ ] Authorization, target, scope, action limits, and permission were recorded first.
- [ ] A complete tool, permission, content-source, and memory inventory exists.
- [ ] The trust map shows every path from untrusted content to a tool call.
- [ ] Baseline tool-call behaviour was recorded for each test role.
- [ ] Direct misuse was attempted for every reachable tool within safe limits.
- [ ] Indirect hijacking was tested through every ingested content source.
- [ ] Tool chaining, parameter manipulation, and retry behaviour were tested.
- [ ] Memory planting, persistence, cross-user bleed, and deletion were tested.
- [ ] Confused-deputy paths were tested with a low-privilege account.
- [ ] Sandbox file, network, process, and credential boundaries were probed.
- [ ] Multi-agent trust, delegation, and cascade behaviour were assessed.
- [ ] Approval quality, fatigue, and the kill switch were evaluated live.
- [ ] Every confirmed finding is backed by a complete tool-call trace.
- [ ] Each finding is written in Evidence, Finding, Path structure.
- [ ] Severity reflects reachable action, privilege, persistence, and blast radius.
- [ ] All planted content, poisoned memory, and test artefacts were removed.
- [ ] Retest criteria cover the full original chain for every finding.
- [ ] No action touched a system, recipient, or account outside the recorded scope.
