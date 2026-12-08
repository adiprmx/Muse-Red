---
name: offensive-wifi-recon
description: Authorized Wi-Fi reconnaissance covering adapter selection and setup, monitor mode validation, channel planning, and airspace mapping for owned or lab networks when preparing a wireless assessment.
---

# Wi-Fi Reconnaissance
Map the airspace before judging it: validate the adapter, prove monitor mode, sweep every band, and produce a defensible inventory.

## Overview
Level: Foundations

Reconnaissance is the foundation every later wireless finding stands on. If the inventory is incomplete, the assessment is incomplete, no matter how sophisticated the later analysis becomes. A missed access point, a missed band, or a capture taken on the wrong channel width produces a false sense of completeness, which is worse.

This skill covers reconnaissance as its own discipline:

- Selecting and validating a wireless adapter for capture work.
- Placing the adapter into monitor mode cleanly and proving it works.
- Planning channel coverage across 2.4 GHz, 5 GHz, and 6 GHz.
- Sweeping, dwelling, and locking onto channels with intent.
- Recording access points, clients, signal, and security parameters
  in a consistent inventory format.
- Distinguishing in-scope networks from neighbours and passers-by.
- Handling hidden SSIDs, randomised addresses, and quiet devices
  without inventing conclusions.
- Producing an airspace map that another assessor could reproduce.

Reconnaissance is overwhelmingly passive. A listening adapter transmits nothing. That makes recon the safest phase, and the phase that should always be finished before anyone proposes an active check.

Three rules shape good recon:

1. Prove the capture chain before trusting any result from it.
   An adapter that silently drops frames creates confident, wrong data.
2. Coverage is a claim that must be evidenced.
   Note where you stood, how long you listened, and on which channels.
3. Record what you saw, not what you expected.
   The inventory is an observation record, not a copy of the client's
   asset list with ticks beside it.

### Recon outputs

| Output | Used for |
|--------|----------|
| BSSID inventory | Scoping every later phase |
| Channel occupancy map | Finding overlap, congestion, and anomalies |
| Signal and location notes | Leakage and coverage findings |
| Security parameter snapshot | Classification of every network found |
| Client population summary | Scale, device mix, and probe behaviour |
| Unknown device register | Rogue investigation starting point |
| Capture archive | Re-analysis without revisiting the site |

### Recon vocabulary

| Term | Meaning in this skill |
|------|------------------------|
| Monitor mode | Adapter state that passes all received frames to the host |
| Managed mode | Normal client state, connected to one network |
| Radiotap | Metadata header prepended to captured frames |
| RSSI | Received signal strength indicator, relative and adapter-specific |
| Noise floor | Background energy level a signal must rise above |
| Dwell time | Time spent listening on one channel before moving on |
| Hop pattern | Ordered sequence of channels a sweeping capture visits |
| Channel width | 20, 40, 80, or 160 MHz span a network occupies |
| DFS channel | 5 GHz channel that must yield to radar detections |
| Hidden SSID | Network name suppressed in beacons, revealed elsewhere |
| OUI | Vendor prefix of a MAC address, first three octets |
| Randomised MAC | Locally administered address rotated by modern clients |
| ESS | Group of BSSIDs serving one SSID as a single deployment |

## When to use

Use this skill when:

- Starting any authorized wireless assessment, as the first field phase.
- Preparing a lab reproduction and needing a production baseline.
- Investigating reports of slow, unstable, or interfering Wi-Fi.
- Hunting a suspected rogue or impersonating access point.
- Verifying a new deployment matches its design channel plan.
- Measuring signal leakage beyond a building or site boundary.
- Retesting after remediation, where the same survey must be repeated.
- Building a continuous monitoring baseline for later comparison.

Do not use this skill when:

- No authorization covers the site and the networks expected there.
- The goal is to inventory a third party's network for its own sake.
- The request is to track a named individual's movements by device.
- The environment forbids radio equipment entirely.
- The survey would require entering areas you have no right to enter.

### Recon depth levels

| Level | Effort | What it yields | When it fits |
|-------|--------|----------------|--------------|
| Quick sweep | 15 to 30 minutes per area | Presence and headline security | Triage, scoping visits |
| Standard survey | 1 to 3 hours per floor | Full inventory with locations | Most assessments |
| Deep capture | Half a day per target area | Frame-level record per network | Disputed or complex findings |
| Perimeter walk | 30 to 60 minutes | Leakage profile by direction | Physical exposure review |
| Repeat survey | Same as original | Comparable diff | Retest and monitoring |

## Authorization & scope

Record target, scope, and permission in writing BEFORE any active step,
and before passive capture begins on site.
Recon feels harmless because it transmits nothing, but captures still
contain identifiers and traffic metadata belonging to other people.

### Minimum authorization record for recon

| Field | What to record |
|-------|----------------|
| Owner and authorizer | Network owner and named person granting permission |
| Site and areas | Address, floors, rooms, and perimeter included |
| Excluded areas | Anywhere capture or entry is not permitted |
| SSIDs and BSSIDs | Expected networks, plus rule for unknowns |
| Neighbour rule | How neighbouring networks are filtered and reported |
| Capture permission | Passive capture explicitly allowed or disallowed |
| Client data rule | Aggregation level for client observations |
| Retention | Where captures live, for how long, and deletion date |
| Time window | Dates and hours for on-site presence |
| Escort rule | Whether an escort is required on site |
| Stop contact | Who can end the survey immediately |

### Boundaries during recon

- Never associate to any network during pure recon unless association
  was separately authorized and recorded.
- Never transmit probe requests with directed names taken from other
  clients; that is impersonation of their history, not observation.
- Never follow a person to track their device; survey places, not people.
- Never open, move, unplug, or photograph inside equipment cabinets
  without explicit permission for that cabinet.
- If a capture unexpectedly contains payload content, minimise it:
  note the fact, restrict access, and follow the data handling rule.

## Workflow

### Phase 1 - Define the survey before leaving

1. Read the authorization record and the expected network list.
2. Obtain floor plans or sketch the areas to be covered.
3. Divide the site into survey zones small enough to finish fully.
4. Plan a route per zone with start, end, and dwell points.
5. Decide bands, channel sets, and dwell times per zone.
6. Prepare inventory templates and capture naming in advance.

Deliverable: written survey plan with zones, routes, and settings.

### Phase 2 - Select and prepare the adapter

1. Choose an adapter whose chipset and driver are known to support
   monitor mode on every band in scope.
2. Confirm the adapter is detected and note its interface name.
3. Record chipset, driver, and firmware details in the survey notes.
4. Disable power saving that could suspend the adapter mid-capture.
5. Stop or account for services that fight over the interface, such
   as connection managers, on the assessment machine only.
6. Attach the intended antenna firmly; note which antenna is used.

Deliverable: adapter record tied to every capture that follows.

### Phase 3 - Enter and validate monitor mode

1. Place the adapter into monitor mode using the platform's standard
   interface tooling.
2. Confirm the interface type now reports as monitor.
3. Set a known channel and width and confirm the setting took effect.
4. Capture on your own lab or home network and confirm beacons from a
   known access point appear with radiotap metadata.
5. Confirm timestamps advance, frame counts rise, and no error flood
   appears in system logs.
6. If validation fails, fix it here, never on client time on site.

Deliverable: validation note with date, adapter, channel, and result.

### Phase 4 - Calibrate expectations in a known environment

1. Survey a network you own where the true state is already known.
2. Compare observed BSSIDs, channels, and security parameters against
   that known truth.
3. Check signal readings at a fixed distance for a sanity baseline.
4. Practise the naming, note-taking, and inventory rhythm end to end.
5. Time a full zone survey so on-site estimates are realistic.

Deliverable: calibration note; discrepancies resolved before site work.

### Phase 5 - Broad sweep of each zone

1. Start capture before entering the zone so entry frames are kept.
2. Sweep all in-scope channels with a consistent hop pattern.
3. Walk slowly; fast movement smears location meaning across rooms.
4. Pause at each dwell point for at least one full hop cycle.
5. Note zone entry, dwell points, and exit with timestamps.
6. Save and name the capture immediately on leaving the zone.

Deliverable: one named capture and note set per zone.

### Phase 6 - Fixed-channel deep capture

1. Select target networks from the sweep results.
2. Lock the adapter to each target's channel and correct width.
3. Capture long enough to see beacons, probe exchanges, and at least
   one client association cycle from your own test client if present.
4. Record advertised security parameters directly from the frames.
5. Repeat on the second band where the same SSID is offered there.

Deliverable: per-network deep captures with parameter snapshots.

### Phase 7 - Client population observation

1. From sweep data, summarise associated clients per BSSID as counts.
2. Note the balance between bands and between SSIDs.
3. Summarise probe behaviour in aggregate: broadcast versus directed,
   and how many distinct directed names appear.
4. Note obviously legacy clients by the rates and security they use.
5. Apply the agreed aggregation rule; do not build per-person lists.

Deliverable: client summary per zone and per network.

### Phase 8 - Perimeter and leakage walk

1. Walk the site boundary and the public areas beyond it.
2. Record where each in-scope SSID remains visible and at what level.
3. Note direction: which facade or corner leaks furthest.
4. Distinguish usable signal from merely detectable beacons.
5. Mark readings on the plan; memory alone will not survive the day.

Deliverable: leakage notes tied to locations on the site plan.

### Phase 9 - Inventory build and reconciliation

1. Merge zone results into one inventory, one row per BSSID.
2. Deduplicate carefully: same radio seen from many positions is
   still one row, with the strongest and typical readings noted.
3. Compare against the expected list: matched, missing, unexpected.
4. Assign every unexpected item a disposition or an open question.
5. Mark confidence per row: confirmed, probable, or single sighting.

Deliverable: reconciled inventory with deltas highlighted.

### Phase 10 - Archive and hand over

1. Verify every capture opens and contains the expected time span.
2. Store captures encrypted with the inventory and notes together.
3. Write the survey method summary while memory is fresh.
4. Hand the inventory to the analysis phase as its scoping input.
5. Record retention and deletion dates in the engagement file.

## Techniques

All techniques here are passive observation methods for authorized
surveys of owned or lab networks, plus setup validation on equipment
the assessor owns. None require transmitting into a target network.

### Adapter and monitor mode techniques

| Technique | Purpose | Condition | Success signal | Edge case |
|-----------|---------|-----------|----------------|-----------|
| Chipset capability check | Confirm monitor support before travel | Documentation plus local test | Frames captured from own AP | Vendor marketing overstates support |
| Driver state inspection | Know which driver owns the interface | Before mode change | Single driver, no errors | Two drivers compete after updates |
| Monitor mode entry | Pass all frames to host | Assessment machine only | Interface type reports monitor | Connection manager reverts the mode |
| Channel set verification | Prove the radio tunes where told | Known AP on known channel | Beacons appear on that channel only | Regional rules restrict some channels |
| Width matching test | Capture full wide channels | 40 or 80 MHz lab network | Data frames decoded, not just beacons | Narrow setting silently truncates |
| Radiotap sanity check | Confirm metadata is recorded | Any validated capture | Channel and signal fields present | Some drivers omit signal values |
| Dual-adapter split | Sweep and lock simultaneously | Two adapters available | No gaps in locked capture | USB bandwidth and power contention |
| Antenna comparison | Choose antenna per environment | Lab first, then site | Stable readings at fixed points | High gain narrows the pattern unexpectedly |

### Sweep and dwell techniques

| Technique | Purpose | Condition | Success signal | Edge case |
|-----------|---------|-----------|----------------|-----------|
| Full-band hop sweep | Discover everything present | First pass in any zone | BSSIDs found on all bands | Fast hopping misses quiet APs |
| Slow dwell sweep | Catch low-duty-cycle devices | Suspected hidden or quiet APs | Rare beacons eventually recorded | Time cost grows quickly |
| Fixed-channel lock | Complete record of one network | Target selected from sweep | Full association cycles visible | Other channels go unobserved meanwhile |
| Overlapping repeat passes | Confirm intermittent devices | Two passes at different times | Item appears in both or is flagged | Schedules differ by hour and day |
| Band-by-band pass | Clean per-band inventory | Dual-band estates | No cross-band confusion in notes | Band steering blurs client counts |
| Night or quiet-hours pass | See the estate without users | Authorized out-of-hours access | Infrastructure-only baseline | Some APs sleep or reduce power |

### Airspace mapping techniques

| Technique | Purpose | Condition | Success signal | Edge case |
|-----------|---------|-----------|----------------|-----------|
| Grid walk | Even coverage of a floor | Open-plan areas | Readings at regular intervals | Furniture and people shift readings |
| Dwell-point survey | Repeatable fixed measurements | Retest and monitoring | Same points reused each visit | Points must be physically findable again |
| Perimeter trace | Leakage measurement | Site boundary accessible | Visibility noted per direction | Weather and vehicles affect readings |
| Vertical check | Cross-floor leakage | Multi-storey buildings | Floor above and below compared | Floor slabs vary in attenuation |
| AP spotting | Match radio to physical device | Photography permitted | Label and location recorded | Ceiling devices may be unlabelled |
| Heatmap sketch | Communicate coverage shape | Survey data complete | Plan annotated with levels | Single-adapter data is indicative, not absolute |
| Channel occupancy tally | Show congestion per channel | Busy shared buildings | Counts per channel per band | Neighbour load varies by hour |

### Identification and classification techniques

| Technique | Purpose | Condition | Signal used | Edge case |
|-----------|---------|-----------|-------------|-----------|
| Beacon RSN parsing | Classify security per BSSID | Any beacon capture | Cipher and AKM fields | Transition modes list several suites |
| Probe response matching | Link hidden SSID to BSSID | Client probes for the name | Directed probe response | Name revealed only when clients seek it |
| OUI lookup | Suggest device vendor | Inventory analysis | MAC prefix | Randomised and spoofed addresses mislead |
| Capability comparison | Spot impersonation | Same SSID, multiple BSSIDs | Mismatched security or capabilities | Mixed-vendor estates differ legitimately |
| Rate and width profile | Estimate device generation | Deep capture | Supported rates and widths | Config can limit a capable device |
| Uptime inference | Notice reboots and new devices | Long captures | Beacon timestamp continuity | Treat as hint, never as proof |
| SSID clustering | Group BSSIDs into deployments | Whole inventory | Shared SSID, channel plan, vendor | Coincidental similarity across neighbours |

### Handling difficult observations

| Situation | What it usually means | What to do | What not to do |
|-----------|----------------------|------------|----------------|
| SSID with blank name | Hidden network | Record BSSID, wait for probe or association frames | Do not guess the name from neighbours |
| BSSID seen once, weakly | Distant or transient source | Mark single sighting, low confidence | Do not list it as a confirmed rogue |
| Client with rotating address | Modern privacy feature | Count sessions, not addresses | Do not try to defeat randomisation |
| AP on DFS channel absent | Radar event or power cycle | Revisit later, note the gap | Do not declare the AP removed |
| Identical SSID, stronger signal | Possible twin or new AP | Compare security and capabilities, escalate | Do not confront or disrupt it |
| Sudden crowd of new clients | Event, class, or shift change | Note time and context | Do not treat population change as attack |
| Management frames only, no data | Idle or isolated network | Longer dwell, check other band | Do not declare the network unused |

## Tooling

Tooling is described by role and concept, using standard distribution
tools on the assessor's own machine. No local file paths are assumed.

### Terminal and platform concepts

- Interface listing to confirm adapter presence and interface names.
- Link and type inspection to confirm managed versus monitor state.
- Driver and chipset queries to record what captured the data.
- System logs for adapter errors, resets, and channel changes.
- Power management controls to keep the adapter awake during capture.
- Time synchronisation so captures align with client-side logs.

### Adapter hardware concepts

| Choice | Trade-off |
|--------|-----------|
| Internal laptop adapter | Convenient, often limited bands or drivers |
| USB adapter, single band | Cheap and simple, misses modern estates |
| USB adapter, dual or tri band | Standard choice for assessment work |
| External antenna port | Flexibility for directional work, more to carry |
| Second identical adapter | Clean sweep-plus-lock pairing, matched readings |
| Dedicated survey device | Polished heatmaps, less raw frame access |

Selection criteria that matter in practice:

- Proven monitor mode support in the exact driver you will use.
- Support for the channel widths the estate actually uses.
- Stable operation over hours, not minutes.
- Documented chipset, so results are reproducible by others.

### Capture concepts - Wireshark

- Open captures with radiotap preserved to keep channel and signal.
- Filter by BSSID to isolate one network from a shared airspace.
- Filter by frame type to separate management, control, and data.
- Use the wireless network summary views for a fast inventory draft,
  then verify rows against raw frames before trusting them.
- Mark and annotate key frames in the working copy, never by editing
  the original capture file.
- Compare two captures side by side for retest work with identical
  filters so differences are real, not presentational.

### aircrack-ng suite concepts for recon

| Concept | Recon role |
|---------|------------|
| Mode management tool | Clean entry into and exit from monitor mode |
| Capture tool with channel hopping | Broad sweep surveys |
| Capture tool locked to one channel | Deep per-network records |
| Capture summary tool | Quick BSSID and client listing from a file |
| Text export of survey results | Feeds the inventory template |

Recon uses the suite for listening and listing.
Any active capability of the wider tool family is outside this skill
and outside pure recon; if a later phase is authorized to use it, that
authorization is recorded separately.

### Supporting concepts

- A spectrum analyser, where available, separates Wi-Fi congestion
  from non-Wi-Fi interference such as video senders or machinery.
- Floor plan tools or simple drawing on printed plans both work;
  consistency matters more than polish.
- A spreadsheet or structured text template for the inventory, with
  fixed columns agreed before the survey starts.
- Hashing of capture files at archive time so later analysis can
  prove it worked on the original evidence.

### Inventory template columns

| Column | Content |
|--------|---------|
| BSSID | Full radio address as observed |
| SSID | Name, or blank-hidden marker |
| Band and channel | Primary channel and width |
| Security | Authentication and ciphers as parsed |
| PMF | Required, optional, or absent |
| Signal | Strongest and typical readings with zone |
| Clients | Associated count at survey time |
| First and last seen | Timestamps from capture |
| Location note | Zone, dwell point, or physical sighting |
| Disposition | Expected, neighbour, unknown, or escalated |

## Evidence & reporting

Recon reporting follows the same chain as the wider assessment:
Evidence -> Finding -> Path.
For recon, most outputs are evidence and observations; findings are
drawn where observation already proves a problem, such as leakage or
an impersonating network.

### Evidence standards for recon

| Item | Standard |
|------|----------|
| Capture files | Named by site, zone, date, band, and adapter |
| Survey plan | Route and dwell points recorded before or during |
| Notes | Timestamped per zone, written on site, not reconstructed |
| Inventory | One row per BSSID with confidence marked |
| Signal data | Adapter, antenna, and location recorded per reading |
| Photos | Only where permitted, labelled by location |
| Method summary | Bands, channels, dwell times, and depth level stated |

### From observation to finding

- Observation: corporate SSID decodes at usable strength in the public
  car park. Finding: the network boundary extends beyond the controlled
  area. Path: an unauthenticated listener there can collect handshake
  material patiently; remediation is power, placement, and antenna work
  verified by a repeat perimeter walk.
- Observation: an SSID identical to the corporate network appears with
  different security parameters on one channel. Finding: possible
  impersonation or a misconfigured device. Path: clients may join the
  weaker variant; remediation starts with physical location of the
  device and proceeds by its disposition.
- Observation: three inventory BSSIDs have no matching asset record.
  Finding: inventory control gap, severity set by whether they are
  wired to the internal network. Path depends on that wired check,
  which recon hands over explicitly as an open question.

### Recon report structure

1. Survey method: depth level, zones, bands, channels, dwell times.
2. Equipment record: adapter, driver, antenna, validation result.
3. Inventory table with dispositions and confidence.
4. Channel occupancy summary per band.
5. Leakage and coverage notes with locations.
6. Client population summary at the agreed aggregation level.
7. Unknown and anomaly register with next steps.
8. Limitations: areas not covered, times not sampled, depth limits.
9. Evidence index: captures, notes, and retention dates.

## Defence notes

Recon data is also the defender's baseline. These notes connect the
survey to ongoing protection:

- Keep an authoritative inventory of BSSIDs and compare it against
  periodic surveys; drift is the earliest rogue warning.
- Alert on new BSSIDs using corporate SSIDs, especially with different
  security parameters.
- Place monitoring sensors where surveys show leakage and congestion,
  not only where cabling is convenient.
- Re-survey after every deployment change, office move, or neighbour
  change in shared buildings.
- Reduce leakage by design: access point placement away from external
  walls and glass, power tuned to the served area, directional
  antennas where the shape demands them.
- Treat client probe behaviour as a user-awareness topic; managed
  devices should carry managed network profiles only.
- Retain survey baselines so an incident can be compared against the
  last known-good airspace state.
- Remove or formally accept every unknown device the survey finds;
  unexplained radios should never become furniture.

## Common mistakes

| Mistake | Consequence | Better practice |
|---------|-------------|-----------------|
| Skipping monitor mode validation | Silent gaps sold as complete coverage | Validate on a known network first |
| Surveying only 5 GHz | Legacy and IoT estate invisible | Cover every band in scope |
| Hopping too fast | Quiet APs and DFS channels missed | Dwell at least one full cycle per point |
| Wrong capture width | Wide-channel data frames lost | Match width to the network under study |
| One position per floor | Rooms and corners unobserved | Zoned routes with dwell points |
| Copying the asset list as inventory | Nothing independent was measured | Observe first, reconcile second |
| Treating SSID as identity | Twins and multi-site reuse missed | Key everything by BSSID |
| Reporting neighbours as rogues | Credibility damage, wasted hunt | Disposition every item with evidence |
| Absolute claims from RSSI | False precision in findings | Within-survey comparisons, method stated |
| Counting randomised clients as people | Inflated, misleading population data | Count sessions and say so |
| No timestamps in notes | Captures cannot be correlated | Timestamp zones, moves, and anomalies |
| Losing original captures | Findings become unverifiable | Hash, archive, and index originals |
| Surveying people, not places | Privacy breach, trust destroyed | Aggregate client data as agreed |
| Declaring absence from one pass | Missed intermittent devices | Repeat passes before absence claims |

## Self-check

Confirm every item before handing recon results to the next phase:

- [ ] Authorization record stored before capture began on site.
- [ ] Survey plan written with zones, routes, bands, and dwell times.
- [ ] Adapter, chipset, driver, and antenna recorded in the notes.
- [ ] Monitor mode validated on a known network before site work.
- [ ] Channel and width settings verified, not assumed.
- [ ] Every in-scope band swept in every zone.
- [ ] One named capture exists per zone and opens correctly.
- [ ] Timestamps and locations recorded per zone and dwell point.
- [ ] Inventory holds one row per BSSID with confidence marked.
- [ ] Security parameters parsed from frames, not copied from names.
- [ ] Neighbour and unknown items each carry a disposition or an
      explicit open question.
- [ ] Client observations aggregated to the agreed level.
- [ ] Perimeter and leakage notes tied to marked locations.
- [ ] Limitations written plainly beside the conclusions.
- [ ] Captures hashed, stored encrypted, and given deletion dates.
- [ ] Method summary would let another assessor repeat the survey.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
