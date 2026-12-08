---
name: c2-infrastructure
description: Design, build, test, and tear down command-and-control infrastructure for authorized red team operations, covering redirectors, channel concepts, OPSEC, and detection validation.
---

# C2 Infrastructure

Build disposable, well-documented command-and-control infrastructure for an authorized operation so its traffic can be controlled, observed, and detected.

## Overview
Level: Advanced

Command-and-control, or C2, is the channel through which an operator
tasking reaches an implant or agent running in a target environment
and through which results return.
In an authorized red team operation, C2 infrastructure is not a
single server.
It is a small system: endpoints, redirectors, transport profiles,
logging, access control, and a teardown plan, all built to be
disposable and all built to be observed by the defending team when
the exercise rules call for it.

The purpose of building C2 in an engagement is to test detection,
response, and control effectiveness under realistic conditions, not
to create a permanent or hidden capability.
Good C2 work is therefore judged on four qualities:

- Control: the operator can task, pause, and stop activity reliably.
- Observability: every action is logged well enough to reconstruct
  the operation afterwards for the defenders.
- Containment: the channel reaches only the in-scope systems named
  in the authorization and no others.
- Disposability: every component can be torn down, revoked, and
  accounted for at the end of the operation.

This skill covers infrastructure design at the concept and
operations level: redirector patterns, transport and domain concepts
including domain fronting as a concept defenders must understand,
operational security, and detection.
It does not provide turnkey configurations for covert real-world
deployment, and it must only be used inside a recorded scope with
named systems, named operators, and an agreed detection plan.

## When to use

Use this skill when:

- An authorized red team operation needs a tasking channel to test
  endpoint and network detection.
- A purple team exercise needs known C2 traffic patterns so sensors
  and analysts can be validated against ground truth.
- An existing operation's infrastructure needs a review for OPSEC,
  logging gaps, or accidental out-of-scope exposure.
- A detection engineer needs a documented description of redirector
  and channel patterns to write or tune detections.
- An operation is ending and infrastructure must be inventoried,
  revoked, and torn down with evidence.
- A tabletop or design review needs to compare channel options for
  resilience, observability, and defensive visibility before any
  build is approved.

Do not use this skill when:

- There is no written authorization naming the operation, its
  targets, its operators, and its time window.
- The intent is to control systems the requester does not own or
  has no permission to test.
- The channel would route through, impersonate, or abuse a third
  party that has not agreed to be part of the exercise.
- The goal is to persist after an engagement ends or to hide
  activity from the team that authorized it.
- The request is to support criminal, extortion, or data-theft
  activity of any kind.

If the authorization cannot name the systems on both ends of the
channel, there is no channel to build.

## Authorization & scope

Record target, scope, and permission BEFORE any active step.
No domain registration, no server provisioning, no redirector build,
and no agent configuration happens until the record is complete.

Record these fields in the engagement notes:

| Field | What to record |
|---|---|
| Operation | Engagement name and rules-of-engagement reference |
| Permission | Written authorization from the system and network owners |
| In-scope targets | Named hosts, ranges, accounts, and environments the agent may run on |
| Out-of-scope | Systems, networks, tenants, and third parties explicitly excluded |
| Operators | Named people allowed to task through the channel |
| Infrastructure owner | Who owns and pays for each server, domain, and certificate |
| Allowed transports | Named protocols and egress paths approved for the exercise |
| Data limits | What result data may return, its size, and its handling |
| Logging agreement | Who receives logs, how fast, and what defenders may see during the exercise |
| Time window | Start, end, and any quiet hours or freeze periods |
| Stop conditions | Detection escalation, instability, out-of-scope contact, or owner request |
| Teardown owner | Who revokes, deletes, and confirms each component at the end |
| Emergency contact | Person who can order an immediate halt at any hour |

Authorization rules:

- Infrastructure serves only the named operation; never share it
  with another engagement or a personal project.
- Never place an agent on a system that is not named in scope.
- Never borrow a real brand, domain, or service identity in a way
  that would deceive unrelated third parties outside the exercise.
- Keep operator access named and individual; no shared operator
  accounts.
- If an out-of-scope system contacts the infrastructure, log it,
  do not task it, and notify the engagement contact.
- Any change of transport, domain strategy, or target set is a
  scope change and needs a new approval entry.

## Workflow

### Phase 1 - Define the exercise requirement

1. State what detection or response capability the C2 must test.
2. Name the target environment and its egress rules.
3. Decide the exercise model: announced, unannounced to analysts
   but known to owners, or purple team with live sharing.
4. Define success in detection terms, not only tasking terms.
5. Define the maximum traffic volume and tasking rate allowed.
6. Write the stop conditions before any design work.

Exit criteria: the requirement, exercise model, and stop conditions
are recorded and approved.

### Phase 2 - Design the channel on paper

1. Draw the path from operator to agent and back.
2. Mark every hop: operator station, team server, redirector,
   transport, egress point, and target.
3. Mark what each hop can see: full content, metadata only, or
   only a connection.
4. Mark where logs are produced and where they are sent.
5. Mark trust boundaries and third-party dependencies.
6. Review the drawing for out-of-scope or unapproved hops.

Exit criteria: a diagram exists that a defender could use to find
every component later.

### Phase 3 - Provision disposable infrastructure

1. Create accounts, servers, and domains under the infrastructure
   owner named in the scope record.
2. Use fresh components for the operation; do not reuse components
   from an unrelated engagement.
3. Record every asset in an inventory as it is created.
4. Apply baseline hardening and patching before any C2 software.
5. Restrict administrative access by named operator and key.
6. Enable system and authentication logging from the first boot.

Exit criteria: the inventory matches what was provisioned, with
nothing created off the record.

### Phase 4 - Stand up the team server

1. Install the chosen C2 framework in its server role.
2. Bind management access to the operator network only.
3. Create individual operator accounts with strong authentication.
4. Configure logging of tasking, results, and operator actions.
5. Set data retention to the agreed exercise limits.
6. Test start, stop, and backup of the server before any agent.

Exit criteria: the server can be operated, audited, and stopped
by a named operator without improvisation.

### Phase 5 - Build redirectors

1. Place a redirector between the transport endpoint and the team
   server so the server is not directly exposed to the target side.
2. Configure it to forward only the expected paths, methods, and
   host values for the exercise profile.
3. Send everything else to a harmless, recorded response.
4. Enable access logging on the redirector itself.
5. Test that the team server address does not appear in responses,
   errors, or certificates visible from the target side.
6. Record the forwarding rules in the inventory.

Exit criteria: only the designed profile reaches the team server,
and the redirector logs prove it.

### Phase 6 - Configure the transport profile

1. Choose the transport named in the authorization.
2. Define request timing, size, and content shape for the profile.
3. Keep timing and volume inside the agreed exercise limits.
4. Document the profile fully for the post-exercise detection pack.
5. Avoid profiles that imitate a specific real service in a way
   that would mislead third parties outside the exercise.
6. Test the profile in a lab segment before any in-scope target.

Exit criteria: the profile is documented, lab-tested, and matches
the approved transport list.

### Phase 7 - Deploy the agent to in-scope test systems

1. Confirm each target is named in scope, again, at deploy time.
2. Deploy first to a lab replica, then to the named target.
3. Verify the agent checks in, identifies itself uniquely, and can
   be tasked to perform a harmless marker action.
4. Verify the kill or stop instruction works before any real task.
5. Record agent identifiers against target identifiers.
6. Confirm no agent copy exists outside the named targets.

Exit criteria: every agent is accounted for and can be stopped.

### Phase 8 - Operate with discipline

1. Task only actions approved in the rules of engagement.
2. Keep an operator log that matches server logs.
3. Respect quiet hours, rate limits, and freeze periods.
4. Watch for out-of-scope check-ins or unexpected data volumes.
5. Pause on any stop condition and notify the contact.
6. Hold a daily reconciliation of inventory, agents, and logs.

Exit criteria: operations can be reconstructed from logs alone.

### Phase 9 - Share ground truth for detection

1. Deliver the agreed indicators and timeline to defenders at the
   agreed point in the exercise model.
2. Include domains, addresses, profile shape, and timing windows.
3. Note what defenders detected unaided and what they missed.
4. Separate detection gaps from logging gaps.
5. Agree the fixes to validate in a retest.

Exit criteria: defenders hold enough ground truth to write and
tune detections without guessing.

### Phase 10 - Teardown and account

1. Issue the stop instruction to every agent and confirm silence.
2. Remove agents from targets and verify removal with the owner.
3. Revoke operator accounts, keys, tokens, and certificates.
4. Shut down redirectors and the team server.
5. Release domains and addresses or retain them only as recorded.
6. Archive logs to the agreed location and delete working copies.
7. Close the inventory: every line marked destroyed or retained
   with a reason and an owner.

Exit criteria: an independent reviewer can confirm nothing from
the operation is still running, reachable, or credentialed.

## Techniques

### Infrastructure layering

| Layer | Role | What it should never do |
|---|---|---|
| Operator station | Where named operators work | Hold the only copy of logs or keys |
| Team server | Tasking, results, operator accounts, central logs | Expose its management interface to the target side |
| Redirector | Forward only the designed profile, hide the server | Forward arbitrary traffic or open relay behaviour |
| Transport endpoint | Domain, address, or service entry the agent contacts | Belong to an unrelated third party |
| Agent | Execute approved tasks on a named target and return results | Spread, persist beyond scope, or contact other systems |
| Log sink | Collect server, redirector, and system logs | Be writable or deletable by the channel it records |

### Redirector patterns

| Pattern | How it works at concept level | Strength | Detection surface |
|---|---|---|---|
| Simple forwarding proxy | One host forwards the profile to the team server | Simple, easy to log | Single point whose loss ends the channel |
| Web server reverse proxy | A normal web server proxies only matching paths | Blends with ordinary web logs, fine-grained rules | Rules mistakes can leak the backend or over-forward |
| Multiple redirectors, one per profile | Each transport or target group gets its own hop | Limits blast radius, clean per-group logs | More assets to inventory and tear down |
| Redirector chain | Traffic passes two hops before the server | Server location better separated | Latency, complexity, more logs to reconcile |
| Decoy content on non-profile paths | Non-matching requests receive ordinary recorded content | Reduces casual probing value | Content must be lawful, owned, and not impersonate others |

Redirector rules:

- Forward the minimum: named paths, methods, and host values only.
- Log on the redirector; a silent redirector is an audit failure.
- Test error paths; stack traces and default pages leak backends.
- Keep redirector and team server patching on the same schedule.
- A redirector is disposable; design it to be deleted, not defended.

### Transport and channel concepts

| Channel concept | Shape | Operational note | Defensive visibility |
|---|---|---|---|
| HTTPS polling | Agent periodically requests tasking over TLS | Simple, fits normal egress rules | Timing regularity and TLS metadata are visible |
| Long-lived web request patterns | Fewer, longer connections | Fewer timing events | Unusual connection lifetimes stand out |
| DNS-based channel | Data encoded in queries and responses | Very low bandwidth, high noise | DNS logging detects it readily; use only if explicitly approved |
| Approved cloud service channel | Uses a service the owner has approved for the exercise | Fits the environment's normal tooling | Service audit logs are strong ground truth |
| Email or file-based dead drop concept | Tasking left where the agent later reads it | Slow, asynchronous | Store and access logs expose the pattern |

Channel selection is a scope decision, not a preference.
The owner approves the transport because the owner carries the risk
of that traffic on their network.

### Domain concepts

| Concept | Meaning | Caution |
|---|---|---|
| Dedicated exercise domain | A domain registered for the operation and owned by it | Register under the infrastructure owner; record expiry and release |
| Aged or categorized domain discussion | Defenders consider age and category when trusting traffic | Do not misrepresent a domain's purpose to a third-party categorization service |
| Subdomain per profile | Different profiles use different subdomains | Each name is an indicator to hand to defenders |
| Domain fronting (concept) | A request's outer TLS name and inner host differ, so the visible destination appears to be a large front service while content routes elsewhere | Historically abused real platforms; many providers now block it. Discuss and detect it; do not build it on a third party that has not agreed, and treat it as out of scope unless explicitly authorized in writing |
| Fast-changing addresses (concept) | Endpoints change addresses frequently | A detection topic and an operations burden; complicates owner approval and logging |

Domain fronting deserves a plain statement for both sides:
operators must not route exercise traffic through a major platform
in a way that makes the traffic appear to belong to that platform
without that platform and the engagement owner both agreeing.
Defenders should know the concept because real adversaries have
used it, and because provider-side controls and TLS visibility
changes have reduced how well it works.

### OPSEC practices

| Practice | Why it matters |
|---|---|
| Separate operator, server, and target-side identities | One leak does not expose the whole operation |
| Individual operator accounts and keys | Actions can be attributed and revoked per person |
| No engagement data on personal devices or accounts | Keeps evidence and credentials inside the operation |
| Inventory every asset at creation | What is not inventoried is not torn down |
| Consistent naming and time zone in all logs | Reconciliation and detection timelines depend on it |
| Limit who knows unannounced timing to the approved list | Protects the exercise model the owners agreed |
| Review public exposure of each asset before use | Search engines, scanners, and certificate logs are public |
| Plan teardown at build time | Disposable design is an OPSEC and a safety property |

OPSEC in an authorized operation protects the exercise and the
client's data.
It is never a reason to hide activity from the owners who
authorized it, from the agreed logging, or from post-exercise
review.

### Resilience and failure handling

| Failure | Planned response |
|---|---|
| Redirector lost | Fail over only if designed and inventoried; otherwise pause |
| Team server failure | Stop tasking, preserve logs, restore from the recorded backup |
| Agent stops checking in | Record it, do not deploy extra agents to chase it without approval |
| Out-of-scope check-in | Do not task it, log it, notify the contact the same day |
| Suspected compromise of infrastructure by a real third party | Halt the operation, preserve evidence, hand over to the owner's incident process |
| Defender blocks the channel mid-exercise | Record as a detection result; do not silently switch transports |

## Tooling

Use well-known tool categories and concept-level framework knowledge.
Do not assume a specific local installation path; verify what the
operation's own systems provide.

| Category | Examples of the kind of tool | Used for |
|---|---|---|
| Terminal and shell | A POSIX shell or PowerShell, core utilities | Provisioning steps, log review, inventory checks |
| Infrastructure automation | A configuration management or infrastructure-as-code tool | Repeatable, reviewable server and redirector builds |
| Web server / proxy | A mainstream web server in reverse-proxy role | Redirector forwarding rules and access logs |
| TLS tooling | A certificate client for a public CA, key and certificate utilities | Certificates for owned exercise domains |
| DNS tooling | Registrar console, zone editor, lookup utilities | Creating and later removing exercise records |
| C2 framework (server concept) | A maintained red team framework with operator accounts, tasking, and audit logs | Team server role in Phases 4 and 8 |
| C2 framework (agent concept) | The framework's agent for the target platform | Named-target check-in and approved tasking only |
| Alternative framework concepts | Open frameworks with modular listeners and transports | Comparing logging quality and transport fit in design reviews |
| Logging and SIEM | A log collector and the client's SIEM | Ground truth, detection tuning, timeline building |
| Network analysis | A packet capture and protocol analyzer | Verifying profile shape against its documentation |
| Asset inventory | A tracked list or ticket system owned by the operation | Creation-to-teardown accounting for every component |
| Secure communications | The client's approved channel for operator coordination | Keeping exercise discussion inside the operation |

Framework selection criteria:

| Criterion | Ask |
|---|---|
| Audit logging | Does it log operator, task, target, and time without extra work? |
| Access control | Does it support individual accounts and strong authentication? |
| Stop capability | Can an agent be paused or killed reliably and verifiably? |
| Transport fit | Does it support only transports the owner approved, cleanly? |
| Maintenance | Is it maintained, documented, and understood by the team? |
| Teardown | Can server, agents, and credentials be fully revoked? |

Tooling rules:

- Prefer a framework the team can explain to defenders afterwards.
- Never run a framework whose logging you have not tested.
- Patch infrastructure like production, because during the
  exercise it is reachable like production.
- Keep build scripts and configurations in the operation record so
  teardown and review do not depend on one operator's memory.

## Evidence & reporting

Report in the chain: Evidence -> Finding -> Path.

Evidence is the raw, checkable material:

- The signed scope record and any scope-change approvals.
- The asset inventory with creation and teardown timestamps.
- The channel diagram as built, not only as designed.
- Team server logs: operator, task, target, and result.
- Redirector access logs showing only the designed profile was
  forwarded.
- Agent inventory mapping agent identifiers to named targets.
- Defender detections with timestamps, as reported by the client.
- Teardown confirmations: revocations, deletions, and releases.

Finding states what the evidence proves, in bounded language:

- Which detection layers saw the channel, and how fast.
- Which layers missed it, and whether the cause was visibility,
  logic, or alert handling.
- Whether any out-of-scope contact occurred.
- Whether the channel stayed inside approved transports, rates,
  and time windows.
- What residual risk remains after teardown.

Path explains how the operation ran and how the gaps close:

- The route traffic took, hop by hop, matched to the diagram.
- The decisions that shaped it: transport choice, redirector
  pattern, profile design, and why each was approved.
- The defensive change for each gap: a log source to add, a rule
  to tune, an egress control to tighten, a proxy policy to change.
- The retest that would prove each fix.

Example finding shape:

```text
Evidence: Team server and redirector logs for the exercise window,
asset inventory [recorded], and defender alert timeline supplied
by the client.
Finding: The channel operated only against the named targets and
approved transport. Network detection alerted at [recorded time];
endpoint detection did not alert during the window. No
out-of-scope system was tasked.
Path: Traffic followed operator -> redirector -> team server as
diagrammed. The endpoint gap traces to a missing log source named
in the ground-truth pack; forwarding that source and enabling the
tuned rule closes the path, to be confirmed by retest.
```

Never report:

- A detection success without the timestamp and the alert source.
- A clean teardown without the closed inventory.
- An OPSEC claim that the logs cannot support.

## Defence notes

C2 detection is a layered problem; no single indicator holds.

| Layer | Signals worth collecting |
|---|---|
| DNS | Newly seen domains, rare domains for the environment, unusual query volume or length from one host |
| Proxy and egress | First-seen destinations, regular-interval polling, long sessions, mismatched host and content behaviour |
| TLS metadata | Unusual client fingerprints, rare certificate issuers for the destination type, name and host inconsistencies |
| Endpoint | Processes making network connections outside their normal set, unsigned or first-seen binaries with egress, persistence tied to a network process |
| Identity | Operator-like tasking patterns are not visible here, but unusual service accounts fetching tools or files are |
| Cloud audit | New storage, messaging, or function resources used as dead drops or relays |
| Timing analysis | Beacon-like regularity, even with jitter, over long windows |

Response and hardening ideas:

- Default-deny egress for servers that do not need the internet.
- Route workstation egress through a proxy that logs and can block
  first-seen destinations quickly.
- Alert on beacon regularity with long-window analytics, not only
  on known-bad indicators.
- Keep an allowlist process for approved remote-administration
  tooling so unauthorized channels stand out.
- Exercise the block path: a detection that cannot trigger a fast
  egress block is only a recording.
- Use red team ground truth to measure time-to-detect and
  time-to-contain, then retest after tuning.
- Hunt for the teardown artefacts too: orphaned domains, stale
  records, and forgotten redirectors are real-world residue.

Domain fronting, specifically, is best countered by provider-side
controls, consistent TLS and host inspection at approved egress
points, and an egress policy that does not treat a famous name as
automatic trust.

## Common mistakes

- Provisioning infrastructure before the scope record is signed.
- Forgetting to inventory an asset, then forgetting to tear it down.
- Exposing the team server directly instead of through a redirector.
- Forwarding all traffic at a redirector instead of only the profile.
- Shared operator accounts that make logs unattributable.
- Choosing a transport the network owner never approved.
- Imitating a real third-party service in a way that deceives people
  outside the exercise.
- Building on a third-party platform for fronting or relay without
  that platform's and the owner's written agreement.
- No tested stop instruction for the agent before real tasking.
- Treating OPSEC as a reason to keep secrets from the authorizing
  owners or the agreed logging.
- Letting result data exceed the agreed limits or handling rules.
- Declaring success when the agent checked in, while the actual
  exercise goal was detection that never happened.
- Switching transports mid-exercise after a block, without approval,
  instead of recording the block as a result.
- Leaving domains, records, certificates, or cloud resources alive
  after the report is filed.

## Self-check

Before closing the work, confirm each item:

- [ ] Authorization named the operation, targets, operators,
      transports, and time window before any build.
- [ ] Every asset was inventoried at creation.
- [ ] A channel diagram exists and matches the build.
- [ ] The team server was never exposed directly to the target side.
- [ ] Redirectors forward only the designed profile and log locally.
- [ ] Operator access is individual, authenticated, and logged.
- [ ] The agent stop instruction was tested before real tasking.
- [ ] Every agent maps to a named in-scope target.
- [ ] Operations stayed inside approved rates and windows.
- [ ] Any out-of-scope contact was logged, not tasked, and reported.
- [ ] Ground truth was delivered to defenders as agreed.
- [ ] The report follows Evidence -> Finding -> Path.
- [ ] Teardown closed the inventory: agents removed, credentials
      revoked, servers stopped, domains and records accounted for.
- [ ] Defence notes name concrete detection and egress fixes.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
