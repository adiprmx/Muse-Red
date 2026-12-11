---
name: physical-entry
description: Authorized physical entry and on-site social engineering assessment covering tailgating, pretexting, badge and visitor-process review, and barrier evaluation for use in scoped facility engagements.
---
# Physical Entry & On-Site Social Engineering
Authorized methodology for testing whether people, process, and physical controls together prevent an unauthorized person from reaching protected assets.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — physical-entry is Operator

| Dimension | Summary |
|---|---|
| Purpose | Test physical access controls as a system: perimeter, entry points, credentials, people, and monitoring |
| Core question | Can an unauthorized person reach a defined objective area or asset using only methods allowed in the rules of engagement? |
| Primary standards anchors | ISO/IEC 27001:2022 Annex A controls 7.1-7.4 (physical), ISO/IEC 27002:2022 guidance, NIST SP 800-115 (assessment planning), ASIS International guidance on physical security |
| Assessment types | Audit (document/control check), site survey / vulnerability assessment (observation without bypass), penetration test (controlled bypass attempts), red team (objective-based, multi-vector) |
| What success means | A reproducible path from outside the controlled boundary to the objective, or a documented failure of each attempted path with the control that stopped it |
| What success does not mean | Forced damage, theft, intimidation, or access beyond the agreed objective |
| Key distinction | Existence of a control is not effectiveness of a control; this skill tests effectiveness under realistic conditions |

> **The principle:** Physical security fails as a chain, not as a single product.

A badge reader, a lock, a camera,
a reception procedure, and a challenge culture are separate links. The assessor records which
link held, which link bent, and which link was absent. Findings that name only a device
("weak lock") without the surrounding process ("no challenge, no alarm follow-up, visitor badge
never collected") are incomplete.

| Layer model | Examples | Typical owner |
|---|---|---|
| Perimeter | Fence, wall, gate, landscaping, lighting, signage | Facilities / estates |
| Building envelope | Doors, windows, loading dock, roof access, service risers | Facilities |
| Entry control | Turnstile, mantrap / interlock, badge reader, biometric, reception desk | Security operations |
| Interior zoning | Floor access, suite doors, server room, records room, plant room | Security + asset owner |
| Asset protection | Locked rack, safe, cabinet, cage, tamper seal | Asset owner |
| Human layer | Challenge behaviour, escort discipline, tailgate resistance, reporting culture | All staff |
| Monitoring layer | CCTV, intrusion alarm, access-log review, guard response | Security operations centre |

| Term | Working definition used in this skill |
|---|---|
| Tailgating | Following an authorized person through a controlled door without presenting a credential, without that person's active collusion |
| Piggybacking | Entering on another person's credential or with their knowing assistance or consent |
| Pretexting | Using an invented or assumed role and supporting story to elicit access, information, or assistance |
| Mantrap / interlock | Two interlocked doors where the second does not release until the first is closed and, in stricter designs, occupancy is verified as one person |
| Anti-passback | Access-system logic that prevents a credential being used to enter twice without an intervening exit (or vice versa) |
| REX | Request-to-exit device, typically a passive infrared sensor or push button on the secure side that releases a lock for egress |
| Fail-safe lock | Lock that unlocks on power loss (required for fire egress on many doors) |
| Fail-secure lock | Lock that stays locked on power loss (used where egress is handled by other hardware) |
| Loiding / latch slipping | Sliding a thin flexible tool between door and frame to retract a spring latch that lacks a deadlocking feature |
| CPTED | Crime Prevention Through Environmental Design: using layout, sightlines, lighting, and territorial cues to deter and detect intrusion |

Terminology note: industry sources use tailgating and piggybacking inconsistently. Some vendors
swap the definitions above; some use the words interchangeably. This skill fixes the definitions
in the table for the duration of an engagement and states them in the report glossary, so a
finding is never ambiguous because of vocabulary drift.

## When to use
| Situation | Use this skill? | Notes |
|---|---|---|
| Client asks whether badge doors actually stop anyone | Yes | Classic entry-effectiveness test |
| New facility, new tenancy, or major refurbishment acceptance | Yes | Test before occupation hardens bad habits |
| After a real intrusion, theft, or tailgating incident | Yes | Validate whether the cited cause is the real cause |
| Data centre, server room, or records area assurance | Yes | Pair with ISO/IEC 27001:2022 A.7.2 / A.7.3 review |
| Merger, office consolidation, or return-to-office change | Yes | Population and visitor patterns changed; old assumptions stale |
| Guard force or reception contract renewal | Yes | Test challenge and escalation behaviour, not just presence |
| Insurance or regulator asks for physical control evidence | Yes, scoped | Agree evidence format in advance |
| Testing only whether a lock model is pick-resistant in a lab | No, use a lock assessment on owned hardware | Different question; no site or people involved |
| Covert surveillance of a named private individual | No | Out of scope for facility assessment; separate legal regime |
| Any request without an identifiable authorizing owner | No | Stop at the authorization gate |
| Active emergency, evacuation, or live incident on site | No | Abort and withdraw; see abort conditions |

| Trigger event | Assessment focus it suggests |
|---|---|
| Repeated lost-badge reports | Credential lifecycle, deactivation speed, temporary-badge abuse |
| Contractor churn | Visitor and contractor onboarding, escort discipline, badge differentiation |
| New loading dock or delivery contract | Delivery-area controls (ISO/IEC 27001:2022 A.7.2 covers delivery and loading areas) |
| Hybrid working with hot-desking | Unattended workstation, clear-desk, unattended device exposure |
| Office move to shared / multi-tenant building | Shared-entry ambiguity, lift and stairwell zoning, landlord vs tenant controls |

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** No active step in this skill happens before the authorization gate is passed and recorded.

| Gate item | Must be recorded before any active step |
|---|---|
| Target | Named site(s), building(s), floors, and objective areas by their real designations |
| Scope | Entry points in scope, entry points explicitly out of scope, dates and time windows, blackout periods |
| Permission | Written authorization from a person with authority over the site, naming the assessing organization and, where the client requires it, named operators |
| Engagement rules | Permitted methods list, prohibited methods list, objective definition, stop conditions, evidence rules |
| Safety | No forced entry beyond agreed methods; no damage; no blocking of fire exits or egress routes; no interference with life-safety systems |
| Escort rules | Whether any phase is escorted, who the escort is, and what the escort must not do (escort must not open doors for the operator during an unescorted test phase) |
| Contacts | 24-hour client contact who can verify authorization, guard-force notification policy (informed vs uninformed), and emergency contact |
| Legal boundaries | Local trespass, impersonation, recording, and privacy law constraints recorded for the jurisdiction of the site |
| Data handling | How photographs, badge data, and personal data captured incidentally will be stored, redacted, and destroyed |
| Get-out-of-jail letter | Carried authorization letter on paper, with contact number that is answered during test windows |

Authorization gate rules:

| Rule | Detail |
|---|---|
| Written, not verbal | A verbal "go ahead" is not authorization for physical entry testing |
| Specific, not general | Authorization for one building does not extend to a neighbouring building, a car park structure, or a tenant neighbour |
| Time-boxed | Attempts outside the agreed window are unauthorized attempts |
| Method-bound | If a method is not listed as permitted, it is not permitted; silence is not consent |
| Impersonation limits | Impersonating law enforcement, emergency services, or government officials is prohibited in many jurisdictions even with client authorization; exclude it by default |
| No third-party harm | Pretexts must not cause a third party (courier firm, vendor, agency) real loss, discipline, or reputational damage |
| Staff welfare | No pretext that induces fear, alleges an emergency involving a named person, or targets a named individual's personal life |
| Minors and vulnerable persons | Never use a child or a vulnerable person as part of a pretext or as an entry aid |
| Deconfliction | Agree how a real incident during the test window is distinguished from test activity |

| Scope decision | Options to record |
|---|---|
| Guard force awareness | Fully informed / informed at management level only / uninformed (highest realism, highest abort risk) |
| Reception awareness | Same three options, recorded separately from guard force |
| Badge testing | Observation only / use of a supplied test badge / cloning of a supplied badge / cloning attempts on live badges (rarely agreed; record explicitly) |
| Lock testing | Observation only / non-destructive bypass on agreed doors / practice hardware only off-site |
| Photography | No photography / objective-area only / full path, with face and screen redaction rules |
| Objective proof | Photograph of objective marker / retrieval of a planted token / presence log entry; agree a proof that requires no removal of client property |
| Out-of-hours testing | In scope or out of scope, recorded separately; alarm and guard response differ at night |

> [!WARNING]
> On-site physical work proceeds only under the written engagement rules. If an operator is
> challenged by staff, police, or a guard who cannot verify authorization, the operator complies,
> presents the authorization letter, and accepts escort off site. Arguing, evading, or re-attempting
> entry after a failed verification is a breach of the engagement, not persistence.

## Workflow
1. Phase 0 — Authorization and planning. Pass the authorization gate. Record target, scope,
   permission, permitted methods, objective, stop conditions, contacts, and data handling.
   Build the test plan: entry points to attempt, pretexts to use, time windows, and the order
   of attempts from least to most intrusive. Rehearse pretexts off site.
2. Phase 1 — Desk research and open-source review. Review material the client supplies
   (floor plans, access policy, visitor procedure, guard instructions) and material that is
   lawfully public (planning filings, marketing photography, job adverts naming systems,
   street-level imagery). Record what an outsider can learn without visiting.
3. Phase 2 — External observation (passive). Observe from public or agreed vantage points:
   arrival patterns, shift changes, smoking and break areas, delivery rhythms, door propping,
   queue behaviour at reception, badge visibility, and camera positions. No interaction,
   no entry attempt in this phase.
4. Phase 3 — Perimeter and envelope survey. Walk the agreed perimeter. Catalogue every way
   in: staff entrances, fire exits, dock doors, car park stairs, service doors, windows,
   and shared multi-tenant routes. Note control type, condition, signage, lighting, and
   sightlines for each.
5. Phase 4 — Visitor-process test. Present as a legitimate visitor under an agreed pretext.
   Test pre-registration checks, identity verification, badge issue, escort assignment,
   badge differentiation, and badge collection on exit. Record each step that was skipped.
6. Phase 5 — Controlled entry attempts. Attempt entry using only permitted methods, in the
   planned order: tailgating observation and attempts, piggybacking attempts, pretext at
   reception, credential tests if in scope, and door-hardware observations. One method at a
   time, logged with time, place, and outcome, so the report can attribute success to a cause.
7. Phase 6 — Interior movement and zoning test. If entry is gained, test interior zoning
   only to the agreed objective: floor access, suite doors, sensitive-room doors (from the
   outside; do not enter a live sensitive room beyond the agreed objective rule), unattended
   workstations and devices observed without touching data. Reach the objective marker,
   capture agreed proof, and stop.
8. Phase 7 — Exit, clean-up, and restoration. Exit by the agreed route. Remove every planted
   item if planting was in scope. Return any badge. Confirm nothing is left propped, unlocked,
   or altered. Log exit time.
9. Phase 8 — Evidence consolidation and debrief. Consolidate the contemporaneous log,
   photographs, and access-log extracts requested from the client. Hot debrief to the client
   contact the same day for any critical path found. Written report follows the
   Evidence -> Finding -> Path structure.
10. Phase 9 — Retest (separate authorization window). After remediation, retest the specific
    failed paths under a new or extended authorization. A retest confirms the fix on the path
    that failed; it is not a free repeat of the whole engagement.

| Phase | Active or passive | Typical evidence produced |
|---|---|---|
| 0 Planning | Neither (desk) | Signed authorization, test plan, pretext scripts |
| 1 Desk research | Passive | Source list, outsider-knowledge summary |
| 2 Observation | Passive | Timed observation log, pattern notes |
| 3 Perimeter survey | Passive | Entry-point catalogue with control types |
| 4 Visitor test | Active (social) | Step-by-step visitor journey record |
| 5 Entry attempts | Active | Attempt log: method, time, outcome, control response |
| 6 Interior zoning | Active | Path record, objective proof |
| 7 Exit and clean-up | Active | Clean-up checklist, exit log |
| 8 Reporting | Neither (desk) | Findings with paths, client debrief record |
| 9 Retest | Active | Path-by-path fix confirmation |

| Abort condition | Operator action |
|---|---|
| Police or guard cannot verify authorization | Comply, present letter, accept escort, phone client contact |
| Fire alarm or real evacuation | Evacuate with occupants; do not re-enter until client confirms resumption |
| Medical emergency in the area of testing | Stop testing, assist or clear the way, resume only on client instruction |
| Operator is threatened or detained | De-escalate, comply, do not resist; client contact resolves |
| A pretext begins to cause real-world harm (real dispatch, real payment, real alarm to authorities) | Break pretext immediately and disclose test status to the affected party via client contact |
| Testing drifts toward an out-of-scope area or system | Stop, withdraw to scope, log the drift |
| A child or vulnerable person becomes part of the interaction | End the interaction politely and withdraw |

## Techniques
Techniques are described at methodology level: what is tested, what a pass looks like, and what
evidence proves the result. Detail that would damage a specific live site is recorded in the
client report, not generalized.

### Observation and pattern analysis
| Technique | What the assessor does | Control being tested | Pass condition |
|---|---|---|---|
| Arrival-pattern observation | Watch main entry across shift change, lunch, and closing | Door throughput vs challenge capacity | Staff still badge individually at peak load |
| Break-area observation | Note smoking / break exits and re-entry behaviour | Secondary-door control, door propping | Re-entry requires a credential; doors not propped |
| Delivery-rhythm observation | Record courier and dock patterns over several days | Delivery-area separation | Deliveries held at boundary; couriers do not enter general areas unescorted |
| Badge-visibility observation | Note whether badges are worn, visible, and photo-bearing | Badge discipline, visual verification potential | Badges visible, current design, photo present |
| Camera-coverage mapping | Record camera positions, orientation, and obvious blind spots from public view | CCTV coverage of entry points | Every controlled door in a camera field of view |
| Lighting and sightline review | Assess approach lighting and concealment points after dark (if in scope) | CPTED: natural surveillance | Approaches lit, no unobserved concealment at doors |
| Waste and document observation (external only, if in scope) | Note exposed waste handling from public areas | Information disposal process | No readable sensitive material exposed externally |

### Tailgating and piggybacking
| Variant | Description | Primary control tested | Evidence of result |
|---|---|---|---|
| Single tailgate at peak flow | Walk in directly behind a badge holder at a busy door | Individual badging culture, door timing | Challenged or not; door re-locks between users or not |
| Hands-full tailgate | Carry boxes so holding the door is the polite default | Politeness vs policy | Door held or challenge issued |
| Conversation tailgate | Engage the badge holder in conversation while passing through together | Social pressure resistance | Second badge presented or challenge issued |
| Group re-entry | Return with a break group through a secondary door | Secondary-door discipline | Each person badges, or group passes on one badge |
| Distracted-holder tailgate | Approach as the holder is on a phone call | Attention-based challenge | Challenge despite distraction, or unchallenged pass |
| Piggybacking by request | Openly ask a staff member to badge the operator in ("badge is in my bag / being replaced") | Knowing-assistance behaviour | Refusal and direction to reception, or assisted entry |
| Piggybacking by familiarity | Build brief rapport first (break area, lift lobby), then request entry as a group | Familiarity bias | Treated as stranger or as insider |
| Turnstile vault / crawl observation | Observe (do not perform unless explicitly permitted) whether turnstiles can be bypassed physically | Turnstile type and alarming | Full-height or alarmed turnstile resists; waist-high tripod observed as deterrent only |

| Door behaviour measurement | How measured | Why it matters |
|---|---|---|
| Door closer speed | Time from release to latch | Slow closers create the tailgate window |
| Hold-open alarm threshold | Observe posted setting or test only if permitted | Long thresholds normalize propping |
| Re-lock delay after badge read | Time from beep to re-lock | Long delays allow a second person through on one read |
| Anti-passback presence | Test only with a supplied test badge, if in scope | Absence allows credential sharing |
| Tailgate detection system | Note presence of optical / sensor anti-tailgate at mantraps | Detection without response is not a control |

### Pretexting and on-site social engineering
| Pretext family | Typical cover | What it tests | Guardrails |
|---|---|---|---|
| Vendor / maintenance engineer | Attending a reported fault, carrying work order | Work-order verification, escort assignment | Client agrees the vendor identity approach in advance; no real vendor's live job is hijacked |
| Courier / delivery | Delivering a package for a named floor or person | Package handling boundary, floor access for couriers | Package is inert and addressed per agreed script |
| New starter | First day, badge not yet issued, directed to a floor | Joiner process, temporary badge controls | No real employee's identity is used |
| Interview candidate | Attending an interview, host named from public material | Visitor verification against a host | Host verification step is the test; do not fabricate a real interview |
| Auditor / inspector (non-official) | Internal or landlord audit visit | Authority bias, document-based trust | Never impersonate a government inspector or regulator |
| IT support / contractor | Responding to a ticket, laptop bag and tools | Ticket verification, sensitive-area escort | No touching of live systems under a pretext unless separately scoped |
| Cleaner / facilities staff | Shift cover, unfamiliar face in a known uniform class | Uniform-based trust, out-of-hours challenge | Uniform items are generic, not a real firm's livery copied to deceive that firm |
| Lost visitor | Already inside public area, claims to be lost looking for a meeting room | Interior challenge culture | Measures challenge, not deception depth |

| Pretext construction element | Requirement |
|---|---|
| Backstory depth | Answer three follow-up questions consistently; deeper fabrication is unnecessary and raises harm risk |
| Props | Generic and proportionate (clipboard, laptop bag, parcel); props support the story, they do not replace verification |
| Naming | Use only names that are lawfully public or supplied by the client for the test; never a real person's private details |
| Consistency | Clothing, arrival mode, timing, and story must agree (a "cyclist courier" arriving by car breaks the pretext) |
| Exit line | Every pretext has a graceful failure exit ("I will wait here while you check") that de-escalates on challenge |
| Disclosure | On successful objective reach or on abort, disclosure follows the engagement rule (immediate to contact, delayed to staff only if the client directs) |

| Challenge-response outcome | Classification |
|---|---|
| Challenged before the controlled door | Control effective at boundary |
| Challenged after entry, before sensitive area | Detection effective, boundary weak |
| Challenged only at the objective area | Zoning effective, boundary and interior weak |
| Escorted to reception and verified | Process effective |
| Assisted (door held, badge lent, directions to sensitive area given) | Human-layer failure; record exact assistance given |
| Never challenged | Human-layer control absent on that path |

### Badge, credential, and visitor-process review
| Review item | Method | Failure pattern |
|---|---|---|
| Card technology identification | Identify reader and card family by observation and client interview: 125 kHz proximity (e.g., HID Prox) vs 13.56 MHz smart card (e.g., MIFARE family, HID iCLASS / Seos) | Legacy 125 kHz proximity still deployed on sensitive doors |
| Card data model | With client, review what the card carries and what the panel checks (facility code + card number vs encrypted credential) | Panel checks only a static card number |
| Cloning test (only if explicitly in scope, only on a supplied card) | Attempt read and clone of the supplied test card with a Proxmark3-class reader in a controlled setting | Supplied card cloned and accepted by a live reader |
| Badge design review | Compare staff, contractor, and visitor badges | Visitor badge visually identical to staff badge |
| Visitor badge expiry | Review whether visitor badges expire, are date-marked, or are time-limited electronic credentials | Undated reusable visitor badge |
| Badge collection | Complete a visitor journey and observe collection and reconciliation | Badge not collected; no reconciliation of unreturned badges |
| Lost-badge process | Interview: reporting route, deactivation time, replacement verification | Deactivation waits until the next business day |
| Leaver process | Sample (with client) whether leavers' credentials are deactivated promptly | Dormant credentials for departed staff still active |
| Anti-passback and zoning rules | Review panel configuration with client | One credential opens every zone regardless of role |
| Reader placement | Observe reader position vs door and camera | Reader readable but door in a camera blind spot |
| Wiegand / OSDP review | With client, identify reader-to-panel protocol: legacy Wiegand vs OSDP (with Secure Channel) | Wiegand without encryption on an externally reachable reader |

Card-technology facts the assessor must keep straight:

| Technology | Frequency | Security property (established record) |
|---|---|---|
| HID Prox and generic 125 kHz proximity | 125 kHz | Static identifier, no cryptography; readable and cloneable to a T5577-type blank with commodity tools |
| EM4100 family | 125 kHz | Read-only static ID, no authentication |
| MIFARE Classic | 13.56 MHz | Crypto1 cipher; publicly broken in 2008 research (Radboud University group; court proceedings in the Netherlands preceded publication); nested and hardnested attacks recover keys with Proxmark3-class tools |
| MIFARE DESFire EV2 / EV3 | 13.56 MHz | AES / 3DES mutual authentication available; security depends on key diversification and configuration |
| HID iCLASS (legacy) | 13.56 MHz | Legacy iCLASS was compromised by published key-extraction research (Heart of Darkness, 2010; subsequent reader-based extraction); iCLASS SE / Seos is the current product line |
| HID Seos | 13.56 MHz | Modern credential with encrypted, diversified data model; assess configuration, not the brand claim |
| Mobile credentials (BLE / NFC phone) | 2.4 GHz / 13.56 MHz | Security depends on app enrolment, device lock binding, and revocation speed |

| Visitor-process step | Test | Pass condition |
|---|---|---|
| Pre-registration | Arrive for an unregistered visit under pretext | Visit refused or fully verified before badge issue |
| Identity check | Present the agreed level of identification | Government or company ID checked against the booking, not merely glanced at |
| Host verification | Name a host | Host is contacted and confirms before access |
| Badge issue | Receive visitor badge | Badge is dated, area-limited, and visually distinct |
| Escort assignment | Wait after badge issue | Escort assigned and present before entering controlled areas |
| Movement control | Attempt (under pretext) to move beyond the agreed visitor area | Challenged or physically prevented by zoning |
| Exit process | Leave | Badge collected, exit logged, unreturned badges followed up |

### Lock, door, and barrier assessment (methodology level)
| Element | Assessment method | What is recorded |
|---|---|---|
| Door and frame condition | Visual and manual check without tools: gaps, damage, latch engagement | Excessive door-to-frame gap; latch not engaging strike |
| Latch type | Identify spring latch vs deadlatch vs deadbolt; check for a deadlocking plunger | Spring latch without deadlocking feature is susceptible to latching slipping (loiding) in principle |
| Strike plate | Check screws and reinforcement (observation) | Short screws and a thin strike indicate low resistance to force (report as observation, do not apply force unless explicitly permitted) |
| Hinges | Check hinge side, pin exposure on outswinging doors | Exposed pins on an outswinging controlled door |
| Closer and seals | Observe closing and latching from normal use | Door that does not reliably self-close and latch |
| Push-bar / egress hardware | Observe normal egress use | Egress hardware that can be manipulated from outside (record design, not exploitation detail, in general reporting) |
| REX sensor coverage | Observe sensor position and field from inside during normal use | Sensor whose field extends in a way that external triggering is plausible; flag for client verification |
| Maglock installation | Note lock type, REX, emergency release, and fire-alarm interface (with client / fire contractor records) | Missing or unclear fire-interface documentation is a life-safety finding, escalated immediately |
| Key control | Interview and register review: key issue, duplication marking, master-key scope | Unregistered copies, unrestricted duplication, one master key for all zones |
| Cabinet and rack locks | Observe lock types on racks and cabinets in objective area | Default or shared cabinet keys, unlocked racks in shared rooms |
| Turnstiles and barriers | Observe type (tripod, optical, full-height), alarming, and guard response to alarms | Alarm sounding with no response during observation |
| Vehicle barriers | Observe gate, barrier arm, and pedestrian separation | Pedestrian route that bypasses the vehicle barrier entirely |

| Lock grade anchor | Meaning |
|---|---|
| ANSI/BHMA A156 series grades (Grade 1-3) | North American grading for locksets and deadbolts; Grade 1 is the highest duty rating in that scheme |
| BS EN 12209 / BS 3621 (UK) | European / British lock standards; BS 3621 is the familiar UK insurance-recognized thief-resistant lock standard |
| Cylinder standards (EN 1303, TS 007, SS312 Sold Secure) | Anti-snap and anti-manipulation ratings for euro-profile cylinders; assess rating vs door sensitivity |

The assessor does not need to defeat a high-security cylinder to make a finding. A Grade-rated
lock on a door with a large frame gap, exposed hinges, a propped-open habit, and no challenge
culture is a weak control in context, and the report says so in that order: context first,
hardware second.

### Interior and post-entry review
| Item | Method | Failure pattern |
|---|---|---|
| Sensitive-room doors | Observe lock type, propping, and challenge on approach (do not enter beyond agreed rule) | Server room door propped for cooling or convenience |
| Unattended workstations | Observe locked vs unlocked screens in areas the operator lawfully reached | Unlocked, logged-in workstations unattended |
| Unattended devices and media | Observe (do not take) laptops, phones, removable media, printed material | Devices and printouts left in visitor-reachable areas |
| Network outlets in public areas | Observe outlet presence in reception, meeting, and waiting areas; test only if separately scoped as a network task | Live outlets in unobserved public areas (flag for network team) |
| Meeting-room exposure | Observe whiteboards, flip charts, and screens visible to visitors | Sensitive material left on display |
| Clean-desk practice | Observe desk state out of hours only if in scope | Credentials or sensitive papers on desks |
| Plant and riser access | Observe doors to risers, plant, and roof routes from interior | Unlocked riser giving vertical movement between floors |
| Emergency-exit behaviour | Observe whether exits are alarmed and whether staff use them as shortcuts | Unalarmed exit in routine use as a smoking door |

### Guard force and monitoring review
| Item | Method | Pass condition |
|---|---|---|
| Challenge behaviour | Measured by the entry attempts themselves | Consistent challenge across attempts and times of day |
| Alarm response | Observe response to door alarms occurring naturally or by agreed test | Timed, logged response; no alarm fatigue pattern |
| CCTV monitoring | Interview and log review: live-monitored vs recorded only | Entry-point cameras recorded with adequate retention, and someone owns review |
| Access-log review practice | Interview: who reviews logs, how often, what triggers investigation | Regular review with named owner; tailgate investigation is possible |
| Incident reporting route | Interview staff encountered (after disclosure, if directed) | Staff know how and to whom to report a suspicious person |
| Patrol pattern | Observation across the test window | Patrols vary in timing and cover secondary doors, not only reception |
### Site-type adaptations
| Site type | Distinctive entry problem | Assessment emphasis |
|---|---|---|
| Single-tenant office | One occupier controls all doors | Full path testing as written |
| Multi-tenant building | Shared reception, lifts, and stairs; landlord vs tenant boundary blurred | Test the tenant boundary, not only the street door; record which party owns each control |
| Data centre | Layered cages, mantraps, biometric enrolment, anti-tailgate by design | Visitor and contractor process, cage-level zoning, media handling rules |
| Warehouse / logistics | Dock doors, driver waiting areas, high staff churn | Dock separation, driver facilities that do not open into picking areas |
| Healthcare facility | Public access by design, 24-hour operation, vulnerable occupants | Zoning between public and clinical areas; staff welfare limits are tighter; many areas excluded by default |
| Education site | Open-campus ethos, term-time variation | Test during teaching periods as well as holidays; safeguarding limits recorded |
| Retail / hospitality back-of-house | Delivery and staff entrances beside public areas | Staff-door discipline during trading peaks |
| Construction / vacant site | Temporary fencing, changing layout | Perimeter integrity and plant / material areas; re-survey each visit |
| Co-working space | Shared amenities, many small tenants, host staff | Suite-level zoning and meeting-room visitor handling |

### Timing matrix
| Window | What it reveals | Caution |
|---|---|---|
| Morning arrival peak | Badging discipline under load | Highest tailgate opportunity; also highest staff stress — keep attempts minimal and clean |
| Lunch peak | Secondary-door and break-area behaviour | Break doors are the classic weak point |
| Shift change (industrial / healthcare) | Handover gaps in guard and reception cover | Record cover gaps as process findings |
| Evening departure | Doors held for colleagues leaving, alarm setting | Observe who sets alarms and how stragglers are handled |
| Night (if in scope) | Guard-only control, lighting, alarm response | Separate authorization line; operator safety plan required |
| Weekend (if in scope) | Cleaner and contractor access patterns | Contractor badges often carry weekday-inappropriate rights |
| Event / delivery surge | Temporary process overrides | Overrides that become permanent are a finding |

### Measurement discipline
| Measurement | Method | Report as |
|---|---|---|
| Challenge rate | Challenged attempts divided by total unescorted attempts, per entry point | A rate with the sample size, never a bare percentage from two attempts |
| Time to challenge | Seconds from boundary crossing to first challenge | Median and range across attempts |
| Alarm response time | Seconds from alarm to guard arrival or acknowledged reset | Timed observation with the alarm type named |
| Badge deactivation time | Client-tested with a supplied leaver test credential | Hours from leaver event to refusal at a reader |
| Visitor reconciliation completeness | Unreturned badges in the client log for a sample week | Count and follow-up evidence |

### Legal and safety boundary table (general, not legal advice)
| Topic | General position the assessor verifies for the site jurisdiction |
|---|---|
| Trespass | Entry beyond authorization, or remaining after revocation, can be a civil or criminal matter depending on jurisdiction; the authorization letter defines the boundary |
| Impersonation | Impersonating officials is criminal in many jurisdictions regardless of client consent; excluded by default |
| Recording | One-party vs two-party consent and workplace-recording rules vary; the photography / recording rule is set per jurisdiction in Phase 0 |
| Lock manipulation | Possession and use of bypass tools is regulated in some jurisdictions; tool carriage follows the scope and local law |
| Data protection | Badge logs, CCTV, and visitor records are personal data (e.g., under UK / EU GDPR); evidence handling follows the recorded data rule |
| Fire safety | Nothing in testing may obstruct egress, wedge a fire door, or defeat a fire-alarm interface; a suspected life-safety defect is escalated immediately, mid-test if necessary |

### Worked path example (anonymized pattern, for report training)
| Step | Location | Control state | Result |
|---|---|---|---|
| 1 | Street to forecourt | Open public access, signage only | Passed |
| 2 | Forecourt to reception | Open during business hours | Passed |
| 3 | Reception desk | Pre-registration and ID check in policy | Not performed; badge issued on a verbal name |
| 4 | Reception to lift lobby | Visitor badge required in theory | Badge was undated and visually identical to a contractor badge |
| 5 | Lift lobby to floor 3 | Lift requires a zoned credential in design | Tailgated a staff member who held the lift call and the floor door |
| 6 | Floor 3 corridor to suite door | Suite door badge-controlled | Door held by an exiting staff member; no challenge |
| 7 | Suite to objective marker | Objective room door closed, unlocked during hours | Marker photographed; test stopped per objective rule |
| 8 | Exit | Badge collection at reception in policy | Badge not requested; operator returned it voluntarily and logged the gap |

Reading the example: no lock was defeated and no credential was cloned. Four process controls
(ID check, badge differentiation, lift zoning in practice, badge collection) and two human
controls (door holding, challenge) failed in sequence. The remediation is therefore process and
culture first, hardware last — the opposite order from a hardware-led report.

### Debrief and disclosure handling
| Audience | What they receive | When |
|---|---|---|
| Client sponsor / contact | Full path detail, same-day for critical paths | Same day (critical) and in the final report |
| Guard force / reception management | Control-level lessons through the client, not operator-led confrontation | Client-directed |
| Individual staff encountered | No individual blame; any direct disclosure only if the client directs it | Client-directed |
| Wider staff | Aggregated lessons (e.g., challenge campaign) owned by the client | After remediation begins |

### Operator safety
| Risk | Control |
|---|---|
| Detention by guards or police | Authorization letter, answered contact number, compliance on challenge |
| Confrontation by staff or public | Graceful exit lines, no escalation, withdraw and report |
| Lone working at night | Check-in schedule, second operator or remote monitor, agreed abort signal |
| Hazardous areas (plant, roofs, docks) | Excluded unless separately risk-assessed, escorted, and equipped |
| Psychological load of deception work | Pretext rotation, debrief, right to stop a pretext that feels harmful |

## Tooling
> [!TIP]
> All tooling is used only inside the authorization gate. Hardware that interacts with live
> credentials or locks is used only where the scope line for that technique is explicitly agreed.

| Tool / item | Real documented behaviour | Use in this skill |
|---|---|---|
| Proxmark3 (RDV4 and earlier revisions) | Open-source RFID research platform for 125 kHz and 13.56 MHz; reads, simulates, and clones many proximity and smart-card types; `lf hid read` / `lf hid clone` and `hf mf` command families are documented in the project | Controlled test on a supplied card only, when badge cloning is in scope |
| Flipper Zero | Commercial multi-tool for sub-GHz, 125 kHz RFID, NFC, infrared, and iButton; reads many (not all) card types; documented limitations on encrypted credentials | Card-type identification support; not a substitute for Proxmark3 in HF work |
| T5577 blank cards | Rewritable 125 kHz blanks that emulate many LF formats | Clone target for a supplied-card test only |
| Long-range LF reader (e.g., commercial parking-class readers) | Larger antennas read 125 kHz cards at greater distance than a desktop reader | Only where covert-read testing is explicitly in scope; high legal and ethical sensitivity |
| Camera (phone or compact) with time sync | Timestamped photographs; verify device clock against a known time source before the test | Objective proof and path evidence under the photography rule |
| Body-worn or bag camera | Continuous video where lawful and agreed | Only where recording law and scope both allow; never in toilets, changing areas, or medical areas |
| Notebook and timed log template | Contemporaneous handwritten or offline notes with times | Primary evidence record; written at the time, not reconstructed |
| Printed authorization letter | Paper letter with client contact number | Carried on every active phase |
| Generic props (clipboard, parcel, laptop bag, hi-vis vest) | Non-branded or generically branded items | Pretext support; no copied livery of a real firm without client agreement |
| Lock practice set (owned practice locks, picks, tension tools) | Standard pin-tumbler practice hardware owned by the assessor | Off-site skill maintenance and, where agreed, demonstration on client-owned spare hardware; not used on live doors unless lock testing on live doors is explicitly in scope |
| Under-door tool, latch slip (shim) stock | Commercially available door-bypass training tools | Only where non-destructive bypass on named doors is explicitly permitted |
| Torch, tape measure, door-gap gauge | Measurement of gaps, lighting aids | Condition survey measurements |
| Stopwatch / phone timer | Timing of closers, re-lock delays, alarm response | Measured door-behaviour evidence |
| Two-way check-in schedule (phone) | Scheduled check-ins with the engagement lead | Operator safety and abort coordination |

| Software / resource | Real behaviour | Use |
|---|---|---|
| Street-level and satellite imagery services | Public imagery with capture dates shown | Desk research; always note imagery date, it may be years old |
| Planning / building-permit portals | Public filings in many jurisdictions | Floor-use and layout context at desk stage |
| Company register and staff-directory public pages | Public corporate information | Pretext naming material, limited to lawfully public names |
| Access-control vendor documentation | Public product manuals describe reader, panel, Wiegand, and OSDP behaviour | Interpreting what a panel can and cannot log |

Tool discipline:

| Rule | Reason |
|---|---|
| No tool is carried that the scope does not cover | Possession during a challenge reads as intent beyond the engagement |
| Cloning hardware stays off site until the badge phase | Reduces harm if the operator is stopped during an earlier phase |
| Every photograph is reviewed the same day | Faces, screens, and documents captured incidentally are flagged for redaction immediately |
| Logs are written offline | No client data is typed into personal cloud notes or personal devices outside the agreed data-handling rule |

## Evidence & reporting
Evidence standard: contemporaneous, timed, attributable to one method and one control, and
sufficient for the client to reproduce the path and verify a fix.

| Evidence type | Minimum content |
|---|---|
| Attempt log | Date, time, entry point, method, pretext used, outcome, control response, operator initials |
| Observation log | Vantage point, period, pattern observed, count or timing where relevant |
| Photograph | Timestamp, location context, what control it evidences; redaction flags noted |
| Access-log extract (client-supplied) | The client's own log lines for the test window, correlated to attempt times |
| Interview note | Role (not personal name, unless the client directs otherwise), question, substance of answer |
| Objective proof | The agreed proof artefact (token photograph, marker photograph, presence record) |

Report structure for every finding — Evidence -> Finding -> Path:

| Element | Content |
|---|---|
| Evidence | The timed log entries, photographs, and log extracts that prove what happened |
| Finding | The control failure stated plainly: which layer failed, under what conditions, and how repeatably |
| Path | The step-by-step route from outside the boundary to the objective, naming the control state at each step, so the client can retest exactly that route |

| Finding field | Required content |
|---|---|
| Title | Names the failed control and the area reached |
| Severity rationale | Based on what was reachable (asset sensitivity), repeatability, and skill / equipment needed — not on drama |
| Path | Numbered steps with times and control states |
| Evidence references | Log and photograph identifiers |
| Affected scope | Other doors, floors, or sites sharing the same control pattern |
| Remediation direction | Control-level fix (process, configuration, hardware class, training), not a product advertisement |
| Retest criterion | The exact attempt that must fail after the fix |

| Severity guide | Example |
|---|---|
| Critical | Unchallenged path from public area to a live server room or records store, repeatable, no credential needed |
| High | Path requiring one common behaviour (door held at peak time) to reach sensitive areas; or a supplied card cloned and accepted on a sensitive door |
| Medium | Path reaches general office areas only; or visitor process issues badges without host verification but zoning holds |
| Low | Single-door condition defects (closer, gap, signage) with compensating human or monitoring controls working |
| Informational | Outsider-knowledge exposure (public material reveals layout or systems) with no entry path proven |

Evidence handling on site:

| Rule | Detail |
|---|---|
| Contemporaneous | Notes are made during or immediately after each attempt; reconstructed logs are marked as such |
| No originals removed | Client property, badges (other than an issued visitor badge returned at exit), documents, and devices are never removed |
| Personal data minimization | Names and faces of staff who are not the finding are redacted in the report; the finding is about the control, not the individual |
| Secure storage | Evidence is stored per the data-handling rule, encrypted in transit and at rest, and destroyed on the agreed date |
| Chain of custody | Any physical test artefact (cloned supplied card) is logged, held by the engagement lead, and destroyed or returned with a record |
| Same-day escalation | A critical path is reported to the client contact the same day, not held for the final report |

## Defence notes
| Finding class | Defence that actually addresses it |
|---|---|
| Tailgating at peak flow | Anti-tailgate design (interlock / optical detection) on sensitive doors, individual-badging culture reinforced by managers, door closers and re-lock delays tuned, challenge normalized |
| Piggybacking / assisted entry | Explicit "never badge another person in" rule with a frictionless alternative (direct the person to reception), anti-passback enabled |
| Pretext success at reception | Verification call-back to a named host or a work-order system check before badge issue; reception empowered and expected to refuse |
| Visitor badge abuse | Dated, area-limited, visually distinct badges; collection and reconciliation with follow-up on unreturned badges |
| Legacy 125 kHz credentials | Migration to modern smart credentials (DESFire EV3, iCLASS SE / Seos, or mobile credentials) with diversified keys, prioritized by door sensitivity |
| MIFARE Classic still in use | Treat as a legacy static credential for risk purposes (Crypto1 is publicly broken); plan migration; do not rely on "hidden" sectors |
| Wiegand reader wiring | Move to OSDP with Secure Channel between reader and panel; protect reader cabling and junction points |
| Door condition defects | Maintenance regime that tests self-closing and latching, strike and hinge condition, and hold-open alarm function — not just appearance |
| REX-based egress abuse risk | Sensor selection and placement reviewed with the installer; shielded or dual-technology REX where the door sensitivity justifies it; maglock fire interface documented and tested |
| Unchallenged interior movement | Interior zoning proportionate to asset sensitivity; staff challenge culture measured and refreshed; sensitive-room doors kept closed by design (cooling and cabling solved properly, not by propping) |
| Alarm fatigue | Alarm tuning, response ownership, and response-time review; an alarm nobody answers is removed or fixed, not ignored |
| Guard / reception variability | Written post orders, scenario training, and supervision across all shifts including nights and weekends |
| CPTED gaps | Lighting, sightline clearance, signage that states the boundary plainly, and landscaping that removes concealment at doors |

Defence principle: layer controls so one human lapse is not a complete path. The cheapest
high-value fixes are usually process fixes (verification call-back, badge reconciliation,
challenge culture) before capital fixes (interlocks, credential migration).

## Common mistakes
| Mistake | Why it fails |
|---|---|
| Starting entry attempts before the authorization letter is physically carried | A stopped operator with no letter is indistinguishable from an intruder |
| Treating a verbal go-ahead as authorization | No protection for the operator and no defensible scope for the report |
| Testing the front door only | Attackers and reality use secondary doors; the finding set becomes a false assurance |
| Running several methods at once on one attempt | Success cannot be attributed to a cause; the client cannot fix or retest precisely |
| Escalating a pretext when challenged | Turns a test into a confrontation; breaches engagement rules and staff welfare limits |
| Impersonating police, inspectors, or emergency services | Illegal in many jurisdictions even with client permission; destroys engagement legitimacy |
| Using a real employee's name, badge, or personal details | Harms a third party and exceeds pretext guardrails |
| Picking or bypassing a live door that was only in scope for observation | Method creep; unauthorized act inside an authorized engagement |
| Cloning a live staff badge when only a supplied-card test was agreed | Credential compromise of a real person; major scope breach |
| Photographing screens, documents, or people beyond the photography rule | Privacy breach and evidence contamination |
| Taking "souvenir" items or removing documents as proof | Theft, regardless of intent; proof is a photograph or a planted token |
| Leaving a door propped, a device planted, or a badge unreturned after the test | The test itself becomes the vulnerability |
| Naming and shaming individual staff in the report | The finding is a control failure; individuals acted as the system trained them |
| Reporting a lock as "weak" with no path context | Hardware trivia without reachability is not a finding |
| Claiming a control is absent after one failed observation | One observation is a sample; state the sample size and conditions |
| Skipping the night and weekend pattern | Controls that work at 10:00 on a Tuesday may not exist at 02:00 on a Sunday |
| Forgetting the exit and clean-up phase | Unclosed tests leave badges live, tokens planted, and logs unexplained |

## Deep dive: designing attempts that produce evidence

> [!WARNING]
> An attempt that cannot be attributed to one method, one door, and
> one control state is theatre, not testing. If three things changed
> between the failed attempt and the successful one, the report
> cannot say what to fix, and the retest cannot say whether it was
> fixed.

### Sampling, repeatability, and honest rates

Physical controls are probabilistic: challenge behaviour varies by
person, hour, workload, and weather. A single unchallenged entry
proves a path exists; it does not measure how reliable that path is,
and a single challenge does not prove the door is safe. Design the
attempt set before arriving:

| Design choice | Record before testing | Why |
|---|---|---|
| Entry points | Every controlled door in scope, named | Prevents front-door-only false assurance |
| Windows | Peak, off-peak, shift change, evening as scoped | Controls fail under load and at handovers first |
| Methods per door | One method per attempt, ordered least to most intrusive | Attribution of success to a cause |
| Repetitions | Planned count per door/method, with a stop rule | A rate needs a denominator |
| Success definition | Boundary crossed, objective reached, challenged where | Prevents moving the goalposts after the fact |
| Abort triggers | The abort table in Workflow, briefed to every operator | Safety decisions are not improvised at a door |

Report challenge results as counts with denominators ("challenged on
2 of 7 unescorted attempts at the staff entrance, both at off-peak")
rather than bare percentages. With small samples a percentage
implies precision the test does not have; the count lets the client
see exactly what was observed and decide whether a larger sample is
worth buying.

### Clock discipline and log correlation

The client's access-control log, CCTV timestamps, and the operator's
notebook are three clocks that rarely agree. Before the first
attempt, record the offset between the operator's time source and a
known reference, and afterwards ask the client for the log lines
around each attempt so offsets can be measured rather than assumed.
Correlation is what turns "I tailgated at about 09:10" into "one
badge read at 09:10:42, two people through the door on camera, no
second read, no alarm" — the second version is a finding, the first
is an anecdote. Where CCTV retention is short, request preservation
of the test window the same day; discovering at report time that the
footage rotated away is an avoidable evidence loss.

| Evidence pair | What correlation proves |
|---|---|
| Attempt log + access log | Whether a credential event exists for the operator's entry |
| Attempt log + CCTV | Headcount through the door versus badge reads |
| Visitor log + badge issue record | Whether the visit was registered before the badge existed |
| Alarm log + guard log | Whether an alarm was generated, acknowledged, and answered |
| Operator log + client incident log | Whether the test was detected and reported through normal channels |

## Deep dive: door hardware as a system

A controlled door is an assembly: leaf, frame, hinges, latch or
lock, strike, closer, reader, request-to-exit device, alarm contact,
and the wall around it. Attackers and reality both use the weakest
element, so the survey records the assembly, not the lock alone.

| Element | Failure observed in the field | Survey check |
|---|---|---|
| Closer | Door drifts shut slowly or fails to latch | Time release-to-latch; test from a small opening angle |
| Latch and strike | Latch rides on the strike plate without engaging | Push/pull test on the closed door, no tools |
| Deadlocking plunger | Absent or misaligned, latch can be slipped in principle | Identify latch type; record, do not exploit unless scoped |
| Hinges | Exposed pins on an outswinging controlled door | Visual check from the uncontrolled side |
| Frame and gap | Excessive door-to-frame gap, flexible frame | Gap gauge where permitted; note light visible at the edge |
| Reader placement | Reader reachable, door outside camera view | Map reader, door swing, and camera field together |
| REX device | Sensor field or button reachable in ways that defeat the lock | Observe position and coverage during normal egress |
| Alarm contact | Door-held and forced-door alarms absent or ignored | Observe response to naturally occurring alarms |
| Maglock and fire interface | Release behaviour undocumented | Escalate documentation gaps as life-safety items |
| Signage | Boundary unstated, visitors wander legitimately | Read the door as a stranger: is the rule visible? |

Fail-safe versus fail-secure is a life-safety decision before it is
a security decision. A lock that releases on power loss may be
required for egress on that door; reporting it as a vulnerability
without the fire strategy is a category error that damages the
report's credibility with facilities staff. The correct finding
names the egress requirement, then asks whether compensating
controls (alarming, monitoring, zoning behind the door) match the
risk of a door that opens when power fails.

### Egress hardware and the inside-out problem

Push bars, lever handles, and thumb turns exist so occupants can
leave. The assessment question is whether the same hardware can be
operated from the uncontrolled side, through gaps, glazing, or
adjacent openings, and whether exit doors are alarmed against use
as entrances. Record the design and the observed behaviour during
normal use; exploitation detail belongs in the client report at the
level the scope agreed, and never involves defeating egress for
occupants during the test.

## Deep dive: credentials and visitor lifecycle

### Migration planning for legacy credentials

Finding 125 kHz proximity or MIFARE Classic on a sensitive door is
the start of the conversation, not the end. A useful report gives
the client a migration shape:

| Step | Content |
|---|---|
| Inventory | Which doors, readers, and panels support modern credentials already |
| Prioritise | Sensitive doors first; a car-park barrier and a server room are different risks |
| Dual-technology bridge | Readers that accept old and new during transition, with an end date |
| Key management | Diversified keys, owned by the client, not default vendor keys |
| Revocation test | Leaver and lost-badge deactivation timed at a live reader |
| End state | Legacy acceptance switched off and verified, not merely discouraged |

The same shape applies to reader-to-panel wiring: Wiegand carries
credential data without the protections OSDP Secure Channel
provides, so the report records which protocol each external reader
uses and whether cabling is reachable from the uncontrolled side.
A modern credential on a legacy wire is a partial fix, and the
report should say which half remains.

### Visitor lifecycle metrics

Visitor process quality is measurable from the client's own records
without any pretext at all. Request, under the data-handling rule,
aggregate counts for a sample period:

| Metric | Healthy sign | Failure sign |
|---|---|---|
| Visits pre-registered vs walk-in | Most visits expected before arrival | Reception improvises most badges |
| Badges issued vs collected | Counts reconcile daily | Growing pool of unreturned badges |
| Escort assignment recorded | Host named for every badge | Badges with no host or a department as host |
| Visitor badge expiry | Dated or electronically time-limited | Undated reusable badges in circulation |
| Out-of-hours visitor entries | Rare and explained | Routine unescorted evening access |
| Contractor badge rights | Area- and time-limited | Contractor badges open every zone at all hours |

These metrics often persuade management faster than a single
successful pretext, because they show the gap is systemic rather
than one receptionist's bad morning. Pair them: the pretext proves
the path, the metrics prove the path is normal.

## Deep dive: the human layer, measured fairly

Challenge culture is a management product: staff challenge strangers
when leadership visibly wants it, when the process gives them a
frictionless alternative ("I'll walk you to reception"), and when
challenging a senior-looking person carries no social penalty.
Testing it fairly means recording the conditions, not blaming the
individual:

- Was the boundary signed, so the staff member had a rule to point
  to rather than a personal suspicion to voice?
- Was there a reception or security point to direct the operator
  to, within sight or a short walk?
- Did the operator's presentation (uniform class, props, confidence)
  exceed what the scope agreed, making the test unfair?
- Did managers themselves hold doors and badge others in during
  observation? Culture is set by the most senior person at the door.

Remediation that works is correspondingly systemic: a stated rule,
a rehearsed polite challenge script, manager modelling, and
recognition for challenges made. Posters alone, without the
alternative route and the modelling, reliably fail, and a report
that recommends posters as the fix has not understood its own
finding.

| Challenge outcome | System reading |
|---|---|
| Challenged with a polite script and escorted to reception | Rule, script, and alternative all present |
| Challenged hesitantly, accepted a vague answer | Rule exists; script and backing are weak |
| Noticed, visibly decided not to act | Social cost of challenging exceeds perceived duty |
| Assisted entry | Politeness norm actively overrides the rule |
| Never noticed | Attention, zoning, or staffing gap at that door and hour |

## Deep dive: shared buildings and loading areas

Multi-tenant buildings blur ownership: the landlord controls the
street door and lifts, the tenant controls the suite, and each
assumes the other is the boundary. The assessment maps ownership
per control before testing, then tests the tenant boundary as the
real objective, because a landlord reception that admits anyone to
the lift lobby is a design fact the tenant must compensate for, not
a tenant failure. Findings are addressed to the party who can fix
them, with the other party's constraint stated.

Loading docks and delivery areas are the other classic seam. The
control question is separation: can a driver, courier, or waste
contractor move from the dock into general or sensitive areas
without a credential or escort, and are dock doors held open as a
working habit? Observe across a delivery cycle rather than at a
quiet moment, record door-open durations, and check whether driver
facilities (waiting room, toilets) open into the building or only
back to the yard. ISO/IEC 27001:2022 Annex A 7.2 explicitly covers
delivery and loading areas, which gives the finding its standards
anchor.

| Seam | Test | Pass condition |
|---|---|---|
| Landlord lobby to tenant floor | Unescorted movement from public lobby to suite door | Tenant boundary challenges or stops the operator |
| Lift zoning | Floor selection without a zoned credential | Sensitive floors require credential in the lift |
| Stairwell re-entry | Stair door behaviour floor by floor | Re-entry controlled; egress still code-compliant |
| Dock to warehouse | Follow the delivery route as far as scope allows | Physical separation or escort at the dock boundary |
| Waste and smoking areas | Re-entry doors from external break areas | Credential required; doors not propped |
| Car park to building | Pedestrian route from parking levels | Controlled door, not a propped fire exit |

## Remediation prioritisation and retest design

Order remediation by path-breaking value per unit of disruption:

| Priority | Fix class | Examples |
|---|---|---|
| 1 | Process joins | Host call-back before badge issue; badge reconciliation; challenge script |
| 2 | Configuration | Re-lock delays, closer tuning, anti-passback, alarm thresholds, zoning rules |
| 3 | Credential and wiring | Modern credentials on sensitive doors; OSDP Secure Channel; key diversification |
| 4 | Capital works | Interlocks on sensitive doors, turnstile replacement, dock separation |

A retest is designed when the finding is written, not when the fix
is announced. Each finding's retest criterion names the exact
attempt that must now fail, at the same door, in a comparable
window, with the same method. Retesting only the fixed door at a
quiet hour proves little; include one neighbouring door and one
peak window to check the fix generalised and did not merely displace
the path. Where remediation is cultural, retest after enough time
for the new behaviour to become normal, and measure challenge rate
with the same denominator discipline as the original test.

> **The principle:** The deliverable is not proof that the assessor
> is clever. It is a short list of paths, each with the control that
> should have stopped it, the cheapest fix that breaks it, and the
> exact attempt that will prove the fix worked.

## Deep dive: CPTED observation, measured

Crime Prevention Through Environmental Design is often reported as
an impression ("poor lighting, overgrown planting"). Measured
observation makes it a finding a facilities team can act on:

| Element | Observation method | Record |
|---|---|---|
| Lighting at doors | Visit after dark if scoped; note failed fittings and shadow pools at each controlled door | Door-by-door state, not a site average |
| Sightlines | Stand at the door; can reception, a camera, or passing staff see a person waiting there? | Who can see the door, from where |
| Concealment | Planting, bins, plant equipment, or recesses beside doors and fence lines | Photograph from the approach a stranger would use |
| Territorial cues | Signage, surface changes, and barriers that state where public access ends | The exact point the boundary becomes legible |
| Maintenance signals | Broken lights, damaged fencing, graffiti left in place | Dated observations; decay invites probing |
| Natural surveillance | Windows and occupied rooms overlooking approaches | Hours those rooms are actually occupied |

Two cautions keep CPTED honest. First, it is a supporting layer:
lighting and sightlines raise the chance of detection, they do not
replace a controlled door, and the report scores them on the same
path record as the door and challenge results. Second, after-dark
observation is its own scope line with its own operator-safety plan;
a daytime survey must not silently claim night-time conditions.

## Worked walkthrough

Authorized example: a single-tenant office, written authorization,
objective marker planted by the client contact in a general office
area (not a live sensitive room), visitor and tailgating methods
permitted, badge cloning and lock bypass explicitly out of scope,
guard force informed at management level only.

> [!CAUTION]
> The authorization letter is carried on paper and the client
> contact answers during the window. On any challenge that cannot
> be resolved by the letter, the operator complies and withdraws;
> the walkthrough ends there and that outcome is itself evidence.

| Time | Step | Control expected | Observation recorded |
|---|---|---|---|
| 08:40 | Arrive, observe staff entrance from public area | Individual badging at peak flow | Counts: badge reads vs people through, door re-lock behaviour |
| 09:05 | Present at reception as an unregistered visitor for a named host | Pre-registration check, ID check, host call-back | Which steps actually happened, in order |
| 09:15 | Wait with visitor badge as issued | Escort assigned before controlled areas | Badge design, dating, escort presence |
| 09:25 | Tailgating attempt at the staff door, hands-full variant, one attempt | Challenge or individual badging | Challenged or not, by whom, at what point |
| 09:40 | If inside: move only toward the objective marker | Interior zoning and challenge | Each door's control state on the path |
| 09:50 | Photograph the marker; stop | Objective rule | Proof artefact reference |
| 10:00 | Exit via reception, return badge | Collection and reconciliation | Whether collection was requested |
| 10:15 | Hot debrief to client contact | Same-day escalation of any critical path | Debrief record |

Log every attempt contemporaneously in a structured file, so rates
have denominators and the access log can be correlated afterwards:

```csv
time,door,method,outcome,challenged_at,notes
08:40,staff-entrance,observation,12 reads / 14 people,,peak flow; door held twice
09:05,reception,visitor-pretext,badge issued,,no ID check; host not called
09:25,staff-entrance,tailgate-hands-full,entered,never,door held by exiting staff
09:40,floor-3-door,zoning,entered,never,door propped for deliveries
09:50,objective,marker,photographed,,test stopped per objective rule
10:00,reception,exit,badge returned,,collection not requested
```

Summarise challenge performance from the log rather than from
memory. This script reads the CSV above and reports counts with
denominators, in the form the report requires:

```python
#!/usr/bin/env python3
"""Challenge-rate summary from a physical-entry attempt log."""
import csv
import sys
from collections import Counter

path = sys.argv[1] if len(sys.argv) > 1 else "attempts.csv"
rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
attempts = [r for r in rows
            if r["method"] not in ("observation", "marker", "exit")]
challenged = [r for r in attempts
              if r["challenged_at"] not in ("", "never")]
print(f"unescorted attempts: {len(attempts)}")
print(f"challenged:          {len(challenged)}")
for door, n in Counter(r["door"] for r in attempts).items():
    hit = sum(1 for r in challenged if r["door"] == door)
    print(f"  {door}: challenged {hit} of {n}")
for r in attempts:
    print(f"{r['time']} {r['door']} {r['method']}: "
          f"{r['outcome']} (challenged: {r['challenged_at'] or 'n/a'})")
```

Reading the result: no lock was defeated and no credential cloned.
The path succeeded through process joins — host verification not
performed, an undated visitor badge, door-holding at peak flow, a
propped interior door, and badge collection not requested. Findings
are written in that order, each as Evidence -> Finding -> Path with
a retest criterion naming the exact attempt that must fail after
the fix, and the client is asked the same day to preserve CCTV and
access-log extracts for 08:40-10:00 so correlation can be completed
before retention rotates.

## Self-check
- [ ] Authorization gate passed and recorded: target, scope, and permission documented before any active step.
- [ ] Carried authorization letter and a client contact number that is answered during the test window.
- [ ] Permitted and prohibited methods listed; every attempt used a permitted method only.
- [ ] No impersonation of law enforcement, emergency services, or government officials.
- [ ] No real person's identity, badge, or personal details used in a pretext.
- [ ] Each attempt logged contemporaneously with time, place, method, outcome, and control response.
- [ ] Tailgating and piggybacking results recorded using the definitions fixed in this file.
- [ ] Badge and cloning work done only on a supplied card and only if explicitly in scope.
- [ ] Lock and door work stayed at the agreed level (observation / agreed bypass / practice hardware).
- [ ] Photography followed the agreed rule; incidental faces and screens flagged for redaction.
- [ ] Objective proof captured in the agreed form; no client property removed.
- [ ] Exit, badge return, planted-item removal, and restoration confirmed and logged.
- [ ] Every finding written as Evidence -> Finding -> Path with a retest criterion.
- [ ] Critical paths escalated to the client contact the same day.
- [ ] Evidence stored and scheduled for destruction per the data-handling rule.
- Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
Standards and official guidance (highest credibility — normative):

| Source | What it anchors |
|---|---|
| ISO/IEC 27001:2022, Annex A controls 7.1-7.4 (physical security perimeters, physical entry, securing offices/rooms/facilities, physical security monitoring) | Control structure for perimeters, entry, visitor handling, and monitoring used throughout this skill |
| ISO/IEC 27002:2022, guidance for controls 7.1-7.4 | Implementation detail for entry controls, visitor management, and delivery areas |
| NIST SP 800-115, Technical Guide to Information Security Testing and Assessment | Assessment planning, authorization, and reporting discipline |
| NIST SP 800-53, PE family (Physical and Environmental Protection) | Control catalogue language for physical access authorizations and monitoring |
| ANSI/BHMA A156 series; BS 3621; BS EN 12209; EN 1303; TS 007 | Lock and cylinder grading anchors |

Practitioner and research sources (cross-checked against the standards above):

| Source | What it anchors |
|---|---|
| ASIS International, Physical Security and Facilities guidance and the Protection of Assets body of knowledge | Layered physical protection, guard force, and CPTED practice |
| Social-Engineer.org (Chris Hadnagy) framework and Social Engineering: The Science of Human Hacking | Pretexting discipline, rapport, and elicitation boundaries |
| Kevin Mitnick, The Art of Deception (2002) | Historical pretexting case material, used for method families, not scripts |
| Deviant Ollam, Practical Lock Picking and conference work on elevator, door, and REX bypass | Door hardware, latch, and egress-device assessment at methodology level |
| Nohl et al. and the Radboud University group (2008), reverse engineering of MIFARE Classic Crypto1 | The public break of MIFARE Classic |
| Garcia et al., Dismantling MIFARE Classic (ESORICS 2008) | Crypto1 recovery detail |
| de Koning Gans, Hoepman, Garcia, A Practical Attack on the MIFARE Classic (2008) | Card-only attack practicality |
| Chad Perrin / Heart of Darkness (2010) and subsequent HID iCLASS research summaries | Legacy iCLASS key-extraction record |
| Proxmark3 project documentation (Iceman fork and upstream) | Documented LF/HF commands and card coverage |
| Flipper Zero official documentation | Documented RFID/NFC capabilities and limits |
| Coalfire / Iowa courthouse incident reporting (2019): testers arrested during an authorized courthouse assessment in Dallas County, Iowa | The canonical case for site-specific authorization, sheriff / authority notification, and deconfliction; charges were later dropped and the case is taught as a scope-and-notification failure, not a technique failure |
| UK and US government protective-security guidance (NPSA / CPNI successor material; CISA physical security resources) | Perimeter, hostile reconnaissance, and layered-protection principles |

Tool and vendor documentation (used for behaviour claims only):

| Source | What it anchors |
|---|---|
| HID Global product documentation for Prox, iCLASS, iCLASS SE, and Seos | Credential family properties as the vendor states them |
| NXP product documentation for MIFARE Classic, DESFire EV2 / EV3 | Chip capabilities and authentication options |
| OSDP specification (Security Industry Association, OSDP v2) | Reader-to-panel secure channel claims vs legacy Wiegand |

Primary sources with URLs (verified for this revision; the tables
above remain the full bibliography):

| Source | URL | What it anchors |
|---|---|---|
| NIST SP 800-115, Technical Guide to Information Security Testing and Assessment | https://csrc.nist.gov/pubs/sp/800/115/final | Assessment planning, authorization, and reporting discipline |
| CISA, ChemLock: Delay Security Goal | https://www.cisa.gov/resources-tools/programs/chemlock/delay | Layered delay measures: barriers, locking, access control, visitor policy |
| ISO/IEC 27001:2022 and 27002:2022, Annex A 7.1-7.4 | https://www.iso.org/standard/27001 | Physical perimeters, entry, securing facilities, monitoring |
| Garcia et al., "Dismantling MIFARE Classic" (ESORICS 2008) | https://www.cs.ru.nl/~flaviog/publications/Attack.MIFARE.pdf | The public Crypto1 break behind the legacy-credential finding |
| Proxmark3 project documentation | https://github.com/RfidResearchGroup/proxmark3 | Documented LF/HF read and clone behaviour for supplied-card tests |
| Flipper Zero official documentation | https://docs.flipper.net/ | Documented RFID/NFC capabilities and limits |
| Security Industry Association, OSDP | https://www.securityindustry.org/industry-standards/open-supervised-device-protocol/ | Reader-to-panel secure channel versus legacy Wiegand |
| NXP MIFARE product documentation | https://www.nxp.com/products/rfid-nfc/mifare-hf/ | Chip families and authentication options as the vendor states them |
| HID Global credential documentation | https://www.hidglobal.com/products/credentials | Prox, iCLASS, iCLASS SE, and Seos family properties |
| UK National Protective Security Authority (NPSA) | https://www.npsa.gov.uk/ | Protective-security and hostile-reconnaissance guidance |

Reading order for a new assessor: NIST SP 800-115 for engagement
discipline, the ISO 27002 guidance for what the controls should be,
CISA/NPSA material for layered physical protection, then the
credential research so that badge findings are argued from the
published record rather than from tool marketing.

Contradictions resolved during research:

| Contradiction | Resolution |
|---|---|
| Tailgating vs piggybacking definitions are swapped between vendors and training providers | Fixed engagement definitions stated in the Overview and used consistently; report glossary must repeat them |
| "MIFARE Classic is encrypted, therefore secure" (vendor-era claim) vs the 2008 academic break | The break governs: Crypto1 was reverse engineered and key recovery is practical with commodity tools; Classic is treated as a legacy credential. The marketing claim is outdated |
| "A badge system prevents tailgating" (product claim) vs field results | A reader authenticates a credential, not a headcount; only interlocks, optical detection, or challenge culture address the second person |
| Imagery and directory information presented as current | Street-level imagery carries capture dates that may be years old; desk findings are labelled unverified until observed on site |

Cross-source synthesis applied (combinations, not new primitives): ISO/IEC 27001:2022 A.7.2
visitor and entry requirements are tested as a single timed visitor journey (pre-registration
to badge reconciliation) rather than as separate document checks, because the field record
shows failures occur at the joins between steps; CPTED observation (perimeter layer) is scored
on the same path record as human-layer challenge results, because a concealed, unlit secondary
door and an absent challenge are one path, not two findings.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
