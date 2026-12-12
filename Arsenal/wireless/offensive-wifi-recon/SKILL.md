---
name: offensive-wifi-recon
description: Authorized Wi-Fi reconnaissance covering adapter selection and setup, monitor mode validation, channel planning, and airspace mapping for owned or lab networks when preparing a wireless assessment.
---

# Wi-Fi Reconnaissance
Map the airspace before judging it: validate the adapter, prove monitor mode, sweep every band, and produce a defensible inventory.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Reconnaissance is the foundation every later wireless finding stands on.

> **The principle:** If the inventory is incomplete, the assessment is incomplete, no matter how sophisticated the later analysis becomes.

A missed access point, a missed band, or a capture taken on the wrong channel width produces a false sense of completeness, which is worse.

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

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission in writing BEFORE any active step, and before passive capture begins on site. Recon feels harmless because it transmits nothing, but captures still contain identifiers and traffic metadata belonging to other people.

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

```mermaid
flowchart TD
    A["1 · Define the survey before leaving"] --> B["2 · Select and prepare the adapter"] --> C["3 · Enter and validate monitor mode"] --> D["4 · Calibrate expectations in a known environment"] --> E["5 · Broad sweep of each zone"] --> F["6 · Fixed-channel deep capture"] --> G["7 · Client population observation"] --> H["8 · Perimeter and leakage walk"] --> I["9 · Inventory build and reconciliation"] --> J["10 · Archive and hand over"]
```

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

## Monitor mode and radiotap fundamentals

Monitor mode is not "promiscuous mode for Wi-Fi". The distinction
matters for interpreting every capture that follows.

In managed mode the adapter associates to one BSSID on one channel,
filters frames in firmware to that BSS and that channel, decrypts
with keys it holds, and hands 802.3 Ethernet frames to the host.
Almost everything an assessor needs — other networks, other clients,
management frames, frames the adapter would normally discard — never
reaches the operating system.

In monitor mode (IEEE 802.11 calls the underlying concept the
monitor service; Linux exposes it as an interface type) the adapter:

- Stays unassociated and transmits nothing by itself.
- Tunes to exactly one channel and one width at a time. It cannot
  listen on two channels simultaneously; "seeing everything" always
  means hopping or multiple radios.
- Passes received 802.11 frames up with their native 802.11 headers
  intact, including frames addressed to other stations, frames with
  FCS errors on some drivers, and management and control frames that
  managed mode hides entirely.
- Prepends a radiotap header (on Linux/macOS captures) carrying
  per-frame radio metadata that was never part of the over-the-air
  frame itself.

A wired promiscuous capture sees every frame on the segment. A
monitor-mode capture sees every frame the radio happened to be tuned
to, at a decodable rate, above the noise floor, during the dwell.
Every inventory claim is therefore a claim about tuning, timing, and
position — not just about what exists.

### What radiotap actually records

Radiotap is a de facto standard header, not part of IEEE 802.11.
Fields are present only if the driver supplies them; absence of a
field means "driver did not report it", never "value was zero".

| Radiotap field | What it tells the analyst | Recon use |
|----------------|---------------------------|-----------|
| TSFT | MAC timestamp in microseconds from the adapter clock | Inter-frame timing, beacon interval checks, uptime inference |
| Flags | Short preamble, WEP, fragmentation, FCS-at-end, bad FCS | Spotting corrupt or truncated captures |
| Rate | Transmit rate of this frame in 500 kbit/s units | Legacy-client detection, rate profile per BSSID |
| Channel | Centre frequency, channel number, and flags (CCK/OFDM, 2/5 GHz, DFS, passive scan) | Proving which channel a frame was really heard on |
| FHSS | Hopping pattern for legacy FHSS PHYs | Rarely seen on modern estates; ignore unless present |
| Antenna signal (dBm) | RSSI for this frame on the reporting antenna | Signal comparison within one adapter and antenna only |
| Antenna noise (dBm) | Noise floor at reception, when reported | SNR estimation: signal minus noise |
| Antenna index | Which antenna chain received the frame | Diversity behaviour on multi-chain adapters |
| MCS / VHT / HE | Modulation and coding parameters for HT, VHT, HE frames | Capability and generation profiling from data frames |
| A-MPDU status | Aggregate frame reference and flags | Throughput behaviour on deep captures |

Practical checks on any new capture chain:

```bash
# Confirm radiotap is present and which fields the driver fills
tshark -r survey-zone1-01.cap -Y "radiotap" -c 5 \
  -T fields -e frame.number -e radiotap.dbm_antsignal \
  -e radiotap.channel.freq -e wlan.fc.type_subtype

# Frame counts by type: a healthy beacon-rich capture is mostly
# management frames on a survey hop, not an empty file
tshark -r survey-zone1-01.cap -q -z io,phs
```

If `radiotap.dbm_antsignal` is empty for every frame, the driver is
not reporting signal: record that limitation in the survey method
instead of inventing signal values from another tool's scale.

### Frame types the recon analyst actually reads

IEEE 802.11 divides frames into three types. Recon lives almost
entirely in the first.

| Type | Value | Subtypes that matter in recon |
|------|-------|-------------------------------|
| Management | 0 | Association request (0), association response (1), reassociation request (2), reassociation response (3), probe request (4), probe response (5), beacon (8), ATIM (9), disassociation (10), authentication (11), deauthentication (12), action (13) |
| Control | 1 | RTS (11), CTS (12), ACK (14), Block Ack (9) — useful for density and hidden-node hints, rarely inventoried |
| Data | 2 | Data (0), Null function (4), QoS Data (8), QoS Null (12) — presence and volume only in passive recon; payload is out of scope unless separately authorized |

Two header fields repay attention on every deep capture:

- Retry flag (`wlan.fc.retry`): a retransmitted frame. A high retry
  proportion on one BSSID suggests contention, interference, or a
  station at the edge of coverage — an observation, not a verdict.
- Sequence number (`wlan.seq`): increments per transmitter. Gaps in
  one transmitter's sequence while hopping usually mean the radio
  was tuned elsewhere when the missing frames were sent. Sequence
  analysis is how an assessor proves a capture has holes instead of
  claiming completeness.

## Channel hopping, dwell time, and band coverage strategy

A single radio hears one channel at a time, so survey design is the
art of spending dwell time where it buys evidence.

### The beacon arithmetic that sets minimum dwell

Access points beacon by default every 100 time units; one TU is
1024 microseconds, so the nominal beacon interval is 102.4 ms.
A dwell shorter than one beacon interval can pass an active AP
entirely. Working rules derived from that arithmetic:

- Dwell of 250–400 ms per channel catches two to three beacons from
  a normally beaconing AP and is a reasonable survey default.
- Dwell of 110 ms is a gamble: it catches a beacon only if the hop
  lands inside the interval, and it systematically misses APs whose
  beacon interval was raised to save power.
- Probe responses and association exchanges are bursty, not periodic.
  No hop dwell guarantees seeing them; only a fixed-channel lock
  during client activity does.
- DFS channels add a second problem: an AP performing a channel
  availability check or reacting to radar may be silent or absent
  for a minute or more. One empty pass over a DFS channel proves
  nothing about that channel.

| Survey goal | Hop behaviour | Typical dwell | Cost |
|-------------|---------------|---------------|------|
| First-pass discovery, 2.4 GHz | Hop 1–11 (or 1–13 by regdomain) | 250 ms | About 3 s per full cycle |
| First-pass discovery, 5 GHz | Hop all non-DFS, then DFS separately | 300 ms | 25+ channels means 8–10 s per cycle |
| Quiet-device hunt | Slow hop or staged locks | 1–5 s | Minutes per cycle; schedule it deliberately |
| Client behaviour observation | Fixed lock on the target channel | Continuous | Every other channel is dark meanwhile |
| 6 GHz discovery | Rely on FILS / reduced-neighbour-report hints plus PSC channels | 300 ms on PSCs first | Full 6 GHz sweep is 59 20-MHz channels in UNII-5–8; nobody hops all of them casually |

Preferred scanning channels (PSCs) in 6 GHz exist precisely because
the band is too wide to hop blindly: APs concentrate discovery on
PSCs every fourth 20 MHz channel, and clients probe there first.
A 6 GHz survey that ignores PSCs and hops sequentially from channel
1 wastes most of its dwell on channels where discovery traffic is
least likely.

### Band coverage realities

| Band | Channels to plan for | Width reality | Recon notes |
|------|----------------------|---------------|-------------|
| 2.4 GHz | 1–11 (FCC), 1–13 (ETSI), 14 (Japan, DSSS only) | 20 MHz nominal; 40 MHz exists but overlaps heavily | Only 1, 6, 11 are non-overlapping in the FCC plan; energy from adjacent channels bleeds in, so a frame "on channel 3" may be a channel 1 network heard off-tune |
| 5 GHz | UNII-1 (36–48), UNII-2A (52–64, DFS), UNII-2C (100–144, DFS/TPC), UNII-3 (149–165), UNII-4 (169–177, region-dependent) | 20/40/80/160 MHz; the primary channel is what beacons name | Set capture width to the BSS width or wider on a lock, or high-rate data frames decode as noise while beacons still appear — a classic false "idle network" |
| 6 GHz | UNII-5–8, channels 1–233 (20 MHz numbering) | 20/40/80/160, 320 MHz with Wi-Fi 7 | Low-power indoor rules in most domains; discovery leans on PSCs, FILS discovery frames, and reduced neighbour reports carried in 2.4/5 GHz beacons |

Hop-pattern discipline that keeps surveys comparable:

1. Record the exact channel list, dwell, and tool settings in the
   method summary. "Used airodump-ng defaults" is not a method.
2. Use the same hop pattern on retest. A changed pattern produces a
   changed inventory for reasons that have nothing to do with the
   estate.
3. Separate DFS channels into their own pass with longer dwell and
   a note that radar-driven absence is expected behaviour.
4. On dual-adapter rigs, assign roles: one adapter hops for
   discovery, one stays locked. Swapping roles mid-zone breaks the
   comparability of both captures.

## Adapter and driver realities for lab work

Chipset marketing ("supports monitor mode and packet injection") is
not evidence. What matters is the specific chipset revision, the
in-kernel or out-of-tree driver, and the bands and widths that
combination actually delivers. Notes below reflect long-standing
community and vendor documentation for common lab adapters; verify
the exact revision in hand before travel, because vendors change
chipsets under an unchanged product name.

| Chipset / example adapter | Linux driver | Bands | Monitor-mode reality |
|----------------------------|--------------|-------|----------------------|
| Atheros AR9271 (TP-Link TL-WN722N v1 only) | ath9k_htc, in-kernel | 2.4 GHz only | Rock-solid monitor mode, radiotap signal reported; USB firmware load required; later TL-WN722N revisions (v2/v3) use Realtek silicon and are a different device entirely |
| Atheros AR9380 / QCA9880 family (many internal cards and AP-class radios) | ath9k / ath10k | 2.4 + 5 GHz | ath9k is the reference monitor-mode driver; ath10k monitor support varies by firmware and some builds strip radiotap fields |
| MediaTek MT7612U (Alfa AWUS036ACM) | mt76x2u, in-kernel mt76 family | 2.4 + 5 GHz, 802.11ac | Reliable monitor mode with good radiotap; a frequent recommendation precisely because the driver is mainline and maintained |
| MediaTek MT7610U (many AC600 dongles) | mt76x0u, in-kernel | 2.4 + 5 GHz | Monitor works; single-stream, so signal and rate ceilings are lower — fine for inventory, weaker for busy deep captures |
| Realtek RTL8812AU (Alfa AWUS036ACH) | rtl88xxau, out-of-tree (aircrack-ng maintained fork) | 2.4 + 5 GHz, 802.11ac | Capable hardware gated by an out-of-tree driver: kernel upgrades can break the build, and monitor behaviour follows the fork, not mainline. Pin the kernel or rebuild deliberately |
| Realtek RTL8811AU / RTL8812BU dongles | rtl88xxau / vendor drivers, out-of-tree | 2.4 + 5 GHz | Same caveat as RTL8812AU, plus wide variation between vendor driver drops; test the exact dongle, not the chipset name |
| Ralink RT3070 / RT5370 (older Alfa-class adapters) | rt2800usb, in-kernel | 2.4 GHz only | Dependable legacy monitor mode; blind to the entire modern 5 GHz estate |
| Intel AX200 / AX210 (internal) | iwlwifi, in-kernel | 2.4 + 5 (+ 6 GHz on AX210) | Monitor mode exists but is constrained: limited channel-width handling in monitor, no frame injection, and firmware may refuse some channels. Usable for a supplementary survey, a poor choice as the primary assessment radio |
| Broadcom full-MAC internal cards (many laptops) | brcmfmac / proprietary wl | Varies | Monitor mode is frequently unavailable or partial on full-MAC firmware. Discovering this on site wastes the visit; discover it in calibration |

Driver and platform checks to run and record before any survey:

```bash
# Which PHYs exist, and what each supports (bands, widths, modes)
iw list

# Regulatory domain currently applied to this machine
iw reg get

# Driver and firmware behind one interface
ethtool -i wlan0

# Kernel log for firmware loads, resets, and channel refusals
dmesg | grep -iE 'firmware|wlan|ath9k|mt76|iwlwifi' | tail -n 40
```

Failure signatures worth recognising early:

- Interface enters monitor type but no frames arrive: another
  service still owns the PHY, or the driver silently requires the
  interface to be down before the type change.
- Frames arrive but every signal value is identical: the driver is
  filling a constant, not measuring. Compare against a second tool
  or a known-distance AP before using any signal figure.
- Capture works on 20 MHz channels and goes deaf on an 80 MHz BSS:
  width was never set on the lock. Set width explicitly (see the
  `iw` examples in the airodump-ng section).
- Adapter vanishes under sustained capture: USB power or thermal
  limits, most often with high-gain dual-band adapters on unpowered
  hubs. Use a short cable, a powered hub, and note the failure in
  the adapter record if it recurs.

## airodump-ng in depth

airodump-ng is the aircrack-ng suite's survey capture tool: it hops
or locks channels, renders a live BSSID/client table, and writes
capture plus tabular output in one run. Used well, one invocation
produces both the pcap for frame analysis and the CSV that seeds
the inventory.

### Entering monitor mode the controlled way

```bash
# Identify interfaces and PHYs
iw dev
airmon-ng

# Stop services that reclaim the interface (assessment machine only)
airmon-ng check kill

# Start monitor mode on a named interface
airmon-ng start wlan0
iw dev            # note the monitor interface name, often wlan0mon

# Or the manual route, which makes every step auditable
ip link set wlan0 down
iw dev wlan0 set type monitor
ip link set wlan0 up
iw dev wlan0 info # type must read: monitor
```

### Survey invocation, annotated

```bash
airodump-ng \
  --band abg \
  --manufacturer \
  --uptime \
  --wps \
  --output-format pcap,csv,kismet,netxml \
  --write survey-floor2-2026-12-09 \
  --write-interval 5 \
  wlan0mon
```

What each element does and why it is there:

| Flag | Effect | Recon reason |
|------|--------|--------------|
| `--band abg` | Hop 5 GHz (a), 2.4 GHz (b/g), and combined sets as the driver exposes them; `--band a`, `--band bg`, `--band abg` select subsets | One run covers both classic bands; a band-restricted run is a scoped claim and must be labelled as such |
| `-c 6` / `--channel 6` | Lock to one channel instead of hopping; accepts a list such as `-c 1,6,11` to hop a subset | Fixed lock for deep capture; subset hop for a focused re-sweep |
| `-c 36` plus width via `iw` | airodump-ng locks the primary channel; width is a PHY property set with `iw` before or alongside | Prevents the narrow-capture-on-wide-BSS failure |
| `-w` / `--write <prefix>` | Write output files with this prefix: `.cap`, `.csv`, `.kismet.csv`, `.kismet.netxml` per format selection | One prefix per zone keeps the evidence set together |
| `--output-format pcap,csv,kismet,netxml` | Choose which formats are written (also `ivs`, `gps`, `logcsv`) | `pcap` for frame truth, `csv` for inventory, `netxml` for Kismet-ecosystem tooling; `ivs` keeps only IV-bearing data frames and is wrong for recon |
| `--write-interval 5` | Flush tabular output every 5 seconds | A crashed or interrupted run still leaves usable partial CSV |
| `--manufacturer` | Resolve and display vendor from OUI in the live table and CSV | Speeds triage; still a hint, not identity proof |
| `--uptime` | Display AP uptime derived from beacon timestamps | Reboot and new-device hints across repeat passes |
| `--wps` | Flag WPS state per BSSID in the display | WPS posture is part of the security snapshot handed onward |
| `--showack` | Show ACK statistics in the client section | Rough link-quality hint on a locked channel |
| `--beacon` | Record all beacons in the pcap, not only one per network per period | Beacon-level analysis (interval changes, IE changes) needs the full stream |
| `--bssid <BSSID>` | Filter display and capture to one AP | Clean single-target deep capture on a busy channel |
| `--essid <name>` / `--essid-regex <regex>` | Filter to matching SSIDs | Useful for one deployment across many BSSIDs |
| `-a` | Limit the client table to clients associated with known APs | Cuts unassociated probe noise when the question is associations |
| `--ignore-negative-one` | Ignore the fixed-channel `-1` ioctl error class on drivers that emit it | Only when that specific error appears; not a default incantation |
| `--gpsd` | Pull coordinates from a running gpsd and embed them in output | Wardrive and perimeter work where location is evidence |
| `--berlin 60` | Keep a BSSID in the display for 60 s after its last frame before expiring it | Stops the live table flickering on quiet APs; display only, capture is unaffected |

Setting channel and width explicitly with `iw` when airodump-ng's
own lock is not enough for a wide BSS:

```bash
# Lock to channel 6, 20 MHz
iw dev wlan0mon set channel 6

# Lock to 5 GHz channel 44 with 80 MHz width centred appropriately
iw dev wlan0mon set freq 5220 80 5210

# Equivalent control-channel form for 2.4 GHz HT40 above channel 6
iw dev wlan0mon set channel 6 HT40+
```

### Reading the airodump-ng display like an analyst

The AP table columns carry more than identity:

- `PWR`: signal in dBm as the driver reports it. Compare within the
  run and adapter; never across different adapters as absolutes.
- `Beacons`: cumulative beacon count. A BSSID whose count stalls
  while neighbours climb has gone quiet, moved channel, or died.
- `#/s`: data frames in the last 10 seconds — the difference between
  an idle SSID and a working network.
- `CH`, `MB`, `ENC`, `CIPHER`, `AUTH`: channel, maximum rate class,
  and the parsed security summary. Treat this summary as a draft:
  confirm cipher and AKM suites from the RSN information element in
  the pcap before the inventory is final.
- `ESSID` and `Lost`: a blank ESSID is a length-zero (hidden) SSID;
  the `Lost` counter on clients tracks frames missed while hopping,
  a direct measure of hop-induced blindness for that client.

The station table pairs each client MAC with its BSSID (or
`(not associated)`), power, rate, lost frames, frame count, and the
`Probes` column — the directed SSIDs that client has been heard
asking for. That column is the fastest PNL leak detector in the
suite and feeds the probe analysis section directly.

### Output-file discipline

- One `--write` prefix per zone and per lock, named before the run,
  never renamed afterwards except by documented copy.
- Keep the `.cap` and `.csv` from the same run together; the CSV is
  an index into the capture, not a replacement for it.
- Hash both at archive time:

```bash
sha256sum survey-floor2-2026-12-09-01.cap \
          survey-floor2-2026-12-09-01.csv | tee survey-floor2.sha256
```

- Never run two airodump-ng instances against one interface and
  expect either capture to be complete; the hop patterns fight.

## Kismet as a recon platform

Kismet (Kismet Wireless) is a passive wireless network detector,
sniffer, and intrusion-detection platform that predates and
complements the aircrack-ng approach: where airodump-ng is a
focused capture run, Kismet is a standing observation system with
multiple concurrent datasources, a web UI, a REST API, structured
logging, and alerting. For long surveys, multi-radio rigs, and
wardriving, it is usually the better platform.

### Datasource concepts

Kismet captures through named datasources, one per radio (or per
remote capture source). A datasource definition names the interface,
its type, and per-source options. In current Kismet, definitions
live in `kismet_site.conf` (site overrides) or are passed at launch:

```ini
# Example datasource lines in kismet_site.conf
source=wlan0:name=survey-rig-24,type=linuxwifi,channel_hop=true
source=wlan1:name=survey-rig-5g,type=linuxwifi,channel_hop=false,channel=44
```

Datasource behaviour the survey plan must state explicitly:

- `channel_hop=true` with the datasource's channel list and hop
  rate, or a fixed `channel=` for a locked source. Kismet's default
  hop is fast (multiple channels per second on some configurations),
  which suits discovery and starves per-channel evidence; slow the
  hop for survey work and record the value.
- Channel lists per datasource let a two-radio rig split bands
  permanently — radio A owns 2.4 GHz, radio B owns 5 GHz — removing
  cross-band hop blindness entirely.
- Remote datasources (`kismet_cap_linux_wifi` and siblings) let a
  small capture node at a location stream frames to a central
  Kismet server, which is how multi-room standing baselines are
  built without a laptop in every room.

Launch and first checks:

```bash
# Start Kismet with the site config in the working directory
kismet

# Confirm datasources came up and are hopping (REST, local server)
curl -s http://localhost:2501/datasources/all_datasources.json | head -c 2000

# List devices Kismet has built so far, as JSON
curl -s http://localhost:2501/devices/all_devices.json | head -c 2000
```

Kismet requires an initial admin user to be created through its web
UI on first run and serves on port 2501 by default; on an assessment
machine, bind and credential choices for that UI are part of the
machine's own hardening, recorded like any other service.

### Logging and outputs that matter for evidence

Kismet's unified log (configured with `log_types` and `log_title`
in the config) can emit several products from one run:

| Output | Content | Evidence use |
|--------|---------|--------------|
| `.kismet` (SQLite-backed session log) | Devices, frames metadata, GPS, alerts, datasource history | Master record; queryable after the fact, convertible with `kismet_log_to_*` tools |
| `pcapng` | Full frames with per-packet metadata | Frame-level proof, opens in Wireshark with richer interface metadata than plain pcap |
| `wiglecsv` | Wigle-compatible CSV of networks with GPS | Direct feed to wardrive processing and Wigle upload where authorized |
| REST API JSON | Live devices, datasources, alerts, system status | Scripted inventory pulls during a standing survey |
| Alerts | Configurable detections (for example unexpected new AP behaviour classes) | Defender-facing notes; an assessor records which alerts their own passive presence did or did not trigger — normally none |

Convert and extract without reopening the whole UI:

```bash
# Export the .kismet session log to CSV and to KML for mapping
kismet_log_to_csv --in survey.kismet --out survey-devices.csv
kismet_log_to_kml --in survey.kismet --out survey.kml

# Pull a point-in-time device snapshot from a running server
curl -s http://localhost:2501/devices/all_devices.json -o devices-snapshot.json
```

### Kismet versus airodump-ng: an explicit verdict

- For a single-operator, single-zone survey with a pcap deliverable,
  airodump-ng is lighter and its output set is simpler to archive.
- For multi-radio, multi-hour, or multi-room observation, Kismet
  wins outright: datasource management, unified logging, GPS
  integration, and the REST API remove hand-rolled bookkeeping.
- For wardriving, Kismet's native `wiglecsv` logging and GPS
  discipline make it the default choice.
- Running both against the same radio is always wrong. Running them
  on separate radios in the same zone is legitimate when the plan
  says which tool owns which band.

### Wardriving discipline with Kismet

- GPS must show a real fix before the run starts; a log full of
  0,0 coordinates is worse than no GPS column at all.
- One log title per outing, started before movement and stopped
  after, so a log maps to one route on one date.
- Public-road collection only, within the authorization's neighbour
  rule; networks observed are metadata, and payload is never the
  object of a wardrive.
- Decide the Wigle question before the run (see the wardrive data
  section): upload, private archive, or client-only retention are
  three different evidence postures, not an afterthought.

## Probe requests, PNL leakage, and device fingerprinting

Probe requests are the loudest thing most client devices do, and
the most revealing part of a passive capture. A station probes for
two reasons: to find any network (broadcast probe, SSID field empty
or wildcard) and to find a specific remembered network (directed
probe, SSID field carrying a name from its preferred network list,
or PNL). Every directed probe is a device announcing, in cleartext,
somewhere it has been or something its user once joined.

### What a passive analyst may legitimately extract

Under the engagement's client-data rule, probe analysis is done in
aggregate. The recon-grade outputs are:

- Count of stations emitting directed probes versus broadcast-only.
- Inventory of distinct directed SSIDs heard in the zone, with
  counts — this list routinely reveals other sites' SSIDs, home
  network names, hotel and conference networks, and phone-hotspot
  naming patterns.
- Directed SSIDs that match the in-scope estate: clients arriving
  already hunting for the corporate SSID are expected; clients
  hunting for a look-alike SSID are an anomaly worth one line in the
  register.
- Directed SSIDs that name sensitive places the estate should not
  be associated with, reported only at the aggregation level the
  authorization sets.

What probe data must never become in recon: a per-person movement
history, an attempt to enumerate one named individual's past
networks for its own sake, or raw material for impersonation.
Broadcasting a directed SSID copied from a captured client in order
to lure that client is an active impersonation step (the classic
Karma pattern, in which a rogue answers every directed probe as if
it were that network). Observing that the precondition for such an
attack exists is a recon finding; performing it belongs to a
separately authorized evil-twin phase, not to this skill.

### Why modern clients leak less — and what still leaks

- MAC randomisation: modern iOS, Android, and Windows rotate the
  source address used for probing, often per network or per scan
  burst, which breaks naive per-MAC tracking. Sequence numbers,
  however, were historically continuous across randomised addresses
  on some implementations, and the information elements in the probe
  (supported rates, HT/VHT/HE capabilities, vendor-specific elements,
  WPS UUID-E where present) form a fingerprint that can re-link
  bursts. Recon reports the behaviour; defeating randomisation to
  track individuals is outside scope.
- PNL suppression: current operating systems probe mostly with
  broadcast probes and reserve directed probes for hidden networks
  in the PNL or for moments after a broadcast response suggests the
  network may be near. A quiet probe environment usually means a
  modern, well-managed fleet — itself a reportable observation.
- Hidden-network entries force directed probing forever: every
  hidden SSID a user ever joins must be probed for by name wherever
  that device goes. This is the strongest user-awareness argument
  against deploying hidden SSIDs at all, and recon data proves it
  with counts, not rhetoric.

### Fingerprinting from probe behaviour

Device class can often be inferred without any association:

| Signal in the probe | What it suggests |
|---------------------|------------------|
| Information element order and set | OS and driver family have characteristic IE ordering; the same station keeps it across bursts |
| Supported rates and HT/VHT/HE capability fields | Chipset generation and whether the device is IoT-class (narrow capabilities, 2.4 GHz only) or a full client |
| WPS element with UUID-E | A stable per-device identifier on devices that include it — flag its presence in aggregate; it undermines randomisation |
| Inter-probe timing and burst size | Scan implementation rhythm differs between OS families and between phones and embedded devices |
| Directed SSID language and naming | Hotspot names often embed device model or owner-chosen names — aggregate and minimise, never publish raw |

## Beacon and probe-response information extraction

Beacons and probe responses carry the AP's self-description. Parsing
them field by field turns "WPA2 network, channel 6" into a real
security and capability snapshot.

### Elements to parse on every inventoried BSSID

| Element (802.11 IE) | ID | What to record | What it reveals |
|---------------------|----|----------------|-----------------|
| SSID | 0 | Name, or zero-length for hidden | Identity claim; zero-length triggers the hidden-SSID workflow |
| Supported Rates / Extended Supported Rates | 1 / 50 | Mandatory and supported rates; lowest basic rate | Legacy drag: a 1 Mbit/s basic rate means the cell is configured for ancient clients; management frames sent at that rate eat airtime |
| DS Parameter Set / HT Operation | 3 / 61 | Primary channel, channel width, secondary channel offset | The real channel plan, including 40 MHz intent in 2.4 GHz |
| TIM | 5 | DTIM period in beacon header fields | Power-save behaviour; context for IoT-heavy cells |
| Country | 7 | Country code and per-channel max power triplets | Regdomain the AP believes it is in; mismatches with the site country are a finding |
| RSN | 48 | Group cipher, pairwise cipher list, AKM list, PMF bits in RSN capabilities | The authoritative security snapshot: see the RSN reading guide below |
| QBSS Load | 11 | Station count, channel utilisation, available admission capacity, when advertised | The AP's own congestion testimony at capture time |
| HT Capabilities / HT Operation | 45 / 61 | LDPC, channel width support, short GI, MCS sets | 802.11n capability ceiling of the radio |
| VHT Capabilities / VHT Operation | 191 / 192 | MCS/NSS sets, channel width, channel centre frequencies | 802.11ac capability and the actual wide-channel geometry |
| HE Capabilities / HE Operation | 255 ext. 35 / ext. 36 | HE PHY/MAC capabilities, BSS colour, basic HE-MCS/NSS set | 802.11ax presence, BSS colour reuse behaviour, generation proof for Wi-Fi 6 claims |
| EHT Capabilities / Operation (Wi-Fi 7) | 255 ext. 108 / ext. 106 | Multi-link and 320 MHz indicators where present | Wi-Fi 7 deployment claims verified or contradicted from frames |
| WPS element (vendor-specific, Microsoft OUI 00:50:F2, type 4) | 221 | WPS state, version, config methods, device name, model, manufacturer | Setup exposure and free device identification: APs routinely broadcast model and firmware-adjacent identity here |
| Vendor-specific elements generally | 221 | OUI and payload structure per element | Vendor ecosystem features (mesh, roaming assistance, proprietary fast-transition helpers) and fingerprint material |
| Mobility Domain / RIC / RRM elements | 54 / 57 / 70 | MDID, fast-transition capability, neighbour-report support | Whether 802.11r/k/v roaming assistance is really deployed or merely claimed |

### Reading the RSN element properly

The RSN information element in a beacon or probe response is the
single most mis-summarised object in wireless reports. Record:

1. Group cipher suite: typically CCMP (AES) on modern estates;
   TKIP as group cipher betrays a transition configuration.
2. Pairwise cipher list: CCMP only is the clean modern case;
   CCMP+TKIP means WPA/WPA2 transition is still alive.
3. AKM list: PSK (suite type 2), 802.1X (type 1), SAE (type 8),
   FT variants (types 3, 4, 9), OWE (type 18). The AKM list is how
   WPA2, WPA3, WPA2/WPA3 transition, enterprise, and open-enhanced
   networks are distinguished — from frames, not from SSID names.
4. RSN capabilities: the PMF bits — management frame protection
   capable (MFPC) and required (MFPR). "PMF required" versus
   "capable but optional" versus "absent" are three different
   postures and must not be collapsed into "PMF: yes".
5. In WPA3 transition mode, expect both PSK and SAE AKMs in one
   RSN element; in pure WPA3, SAE only with MFPR set. GCMP ciphers
   appear on some 6 GHz deployments and are mandatory-context
   there: 6 GHz permits no WPA2-only, no TKIP, and no WEP at all —
   an RSN anomaly on 6 GHz is therefore a stronger finding than the
   same anomaly at 2.4 GHz.

Extract it mechanically instead of eyeballing hex:

```bash
# RSN and capability fields for one BSSID from a deep capture
tshark -r deep-ch44-01.pcapng -Y "wlan.bssid == 9c:3d:cf:00:11:22 && wlan.fc.type_subtype == 0x08" \
  -T fields -e wlan.rsn.gcs.type -e wlan.rsn.pcs.type \
  -e wlan.rsn.akms.type -e wlan.rsn.capabilities \
  -e wlan.ssid -e wlan_radio.channel | sort -u

# Every distinct security posture in a whole survey capture
tshark -r survey-floor2-01.cap -Y "wlan.fc.type_subtype == 0x08" \
  -T fields -e wlan.bssid -e wlan.ssid -e wlan.rsn.akms.type \
  -e wlan.rsn.pcs.type | sort -u
```

### Capability mismatches as an impersonation tripwire

Two BSSIDs advertising one SSID should advertise near-identical
RSN suites, capability sets, and vendor elements if they are one
managed deployment. A BSSID whose RSN is weaker, whose supported
rates differ sharply, or whose vendor elements name a different
manufacturer is escalated as a possible impersonator or an
unmanaged device — with the standing caveat that mixed-vendor and
phased-upgrade estates differ legitimately, so the disposition
requires the wired-side check, not a verdict from the air alone.

## Client-to-AP mapping and roaming behaviour

An inventory of APs without their client population misjudges load,
coverage quality, and which networks actually matter.

### Building the association map passively

Association state is reconstructed from several frame classes:

- Association and reassociation requests/responses name the client,
  the target BSSID, and the capabilities the client offered.
- Authentication frames precede association in open and WPA2 flows;
  in SAE (WPA3) the authentication exchange carries the commit and
  confirm elements and is visibly longer.
- Data frames with correct To DS / From DS semantics confirm an
  active association even when the original exchange was missed
  while hopping: the four address fields resolve to AP and client
  roles once the DS bits are read properly.
- Disassociation and deauthentication frames close the story; a
  client that vanishes without either usually walked out of range
  or slept, and a client that cycles rapidly is telling a coverage
  or band-steering story.

From a locked-channel capture, extract the working map:

```bash
# Association and reassociation exchanges, client -> AP
tshark -r deep-ch6-01.cap -Y "wlan.fc.type_subtype == 0x00 || wlan.fc.type_subtype == 0x02" \
  -T fields -e frame.time_epoch -e wlan.sa -e wlan.bssid -e wlan.ssid

# Distinct client/AP pairs proven by data frames
tshark -r deep-ch6-01.cap -Y "wlan.fc.type == 2" \
  -T fields -e wlan.bssid -e wlan.sa -e wlan.da | sort -u | head -n 100
```

Reporting rule stands: pairs become counts per BSSID at the agreed
aggregation level. The frame-level map stays in the evidence, the
per-person list does not enter the report.

### Roaming behaviour worth recording

- Reassociation requests carry the current-AP field: a reassociation
  naming a different previous BSSID is direct evidence of a roam
  between two inventoried radios, and the pair frequency builds the
  estate's real roam graph.
- Roam latency context: a client that reassociates within the same
  ESS on the same channel plan is healthy; a client that drops to
  probing, scans for seconds, and re-joins a distant BSSID is
  experiencing the coverage or steering problem users describe as
  "Wi-Fi drops in the corridor".
- Band steering evidence: the same client MAC (or randomised
  successor) appearing on 2.4 GHz, probing, then associating on
  5 GHz under one SSID shows steering working; a population pinned
  to 2.4 GHz beside idle 5 GHz radios shows it failing.
- Sticky clients: legacy and IoT devices that cling to a far AP at
  minimal rates while a near AP idles are a design finding (power
  balance, minimum-RSSI features absent), recorded per device class,
  not per owner.
- 802.11k/v/r reality check: neighbour reports and BSS transition
  management frames in the capture prove the assistance suite is
  live; their total absence on an estate documented as r/v/k
  enabled is a documentation-versus-reality finding.

## Hidden SSID discovery mechanics

A hidden SSID is suppressed only in beacons, where the SSID element
is zero-length. The name still exists in cleartext in at least four
other frame classes, which is why "hidden" is a cosmetic property,
not a security control:

1. Probe responses: when any station probes for the name (or the AP
   answers a broadcast probe per its configuration), the AP's probe
   response carries the full SSID.
2. Directed probe requests: every client configured for the network
   must ask for it by name wherever it goes — the clients decloak
   the network even if the AP never does.
3. Association and reassociation requests: the joining client names
   the SSID in the request, in cleartext, before any encryption.
4. Reassociation and some action frames in roaming flows repeat the
   name in context.

Passive decloaking workflow for the survey:

```bash
# All non-beacon frames that carry the hidden network's name,
# keyed by the BSSID whose beacons are blank
tshark -r survey-floor2-01.cap \
  -Y "wlan.bssid == 9c:3d:cf:00:11:33 && wlan.fc.type_subtype != 0x08 && wlan.ssid" \
  -T fields -e wlan.fc.type_subtype -e wlan.ssid | sort -u
```

Outcomes and honest reporting:

- Name recovered passively: record it, note the frame class that
  revealed it, and cite the mechanism in the finding — the estate
  is paying the client-leak cost of hiding with none of the
  imagined benefit.
- Name not recovered during the survey window: report "SSID not
  observed in probe or association traffic during N hours on
  channels X" — never "SSID unknown and therefore secure", and
  never escalate to active probing under a recon-only authorization.
- The active shortcut (directed probes, or forcing a client to
  re-join) is transmission into the target environment and belongs
  to separately authorized phases. Recon waits, or reports the gap.

## Quiet recon and what defenders see

Passive recon transmits nothing, which makes it undetectable at the
RF layer in the strict sense: a receiver emits no frames to log.
Detection-awareness still matters, because competent defenders
detect recon by its edges, and an assessor who understands those
edges runs a cleaner, more honest survey.

What a mature WLAN monitoring deployment can observe:

| Observable | Source | What it suggests to a defender |
|------------|--------|-------------------------------|
| Nothing at all from a purely passive listener | — | Correctly indistinguishable from absence; this is why survey authorization and on-site conduct records matter more than RF stealth |
| A new station associating, probing with directed names, or requesting unusual services | WIDS association and probe logs | The moment recon stops being passive, it becomes visible; any active step must be the authorized one, at the authorized time |
| Deauthentication or disassociation bursts | WIDS frame counters | Never a recon product; their presence during a survey window means someone else is active, or a follow-on phase began — either way it is logged and correlated with the survey record |
| A BSSID answering directed probes for many SSIDs | Karma-pattern detection in WIPS products | Impersonation infrastructure, not recon |
| Channel-dwell artefacts in client experience (missed frames, roam storms) | Controller telemetry | Aggressive active scanning by any party perturbs clients; passive hopping by a listener does not |
| Physical presence with antennas in odd places | Cameras, staff, facilities | The realistic detection channel for survey work; escort rules and authorization letters exist for this reason |

Quiet-recon discipline that follows from the table:

- Default to receive-only for the entire recon phase; log the exact
  moment and reason if any authorized active check is added later.
- Keep the survey machine's other radios honest: a laptop whose
  managed interface keeps auto-joining known SSIDs, or whose
  hotspot is enabled, is transmitting during your "passive" survey.
  Disable auto-join and tethering on the assessment machine.
- Do not "test" whether a WIDS notices you. Provoking the defence
  is an active exercise with its own authorization.
- If the client's WIDS raises alerts that correlate with the survey
  window despite passive-only work, record them: false-positive
  behaviour of the monitoring stack is itself a useful finding, and
  the correlation is only possible because dwell times and zones
  were timestamped.

## pcap analysis workflows with tshark and Wireshark

The live tools discover; the capture proves. These workflows turn a
survey pcap or pcapng into inventory rows and defensible claims.
All filters below are Wireshark display filters; all commands run
against files the survey already produced.

### First pass over any capture

```bash
# Protocol hierarchy: is this capture management-heavy survey
# traffic, or did a lock capture real data volume?
tshark -r survey-floor2-01.cap -q -z io,phs

# Capture span and frame count sanity
capinfos survey-floor2-01.cap

# Every BSSID seen beaconing, with SSID, one line each
tshark -r survey-floor2-01.cap -Y "wlan.fc.type_subtype == 0x08" \
  -T fields -e wlan.bssid -e wlan.ssid | sort -u
```

### Display filters the recon analyst reuses daily

| Purpose | Display filter |
|---------|----------------|
| All management frames | `wlan.fc.type == 0` |
| Beacons only | `wlan.fc.type_subtype == 0x08` |
| Probe requests | `wlan.fc.type_subtype == 0x04` |
| Directed probe requests only | `wlan.fc.type_subtype == 0x04 && wlan.ssid != ""` |
| Probe responses | `wlan.fc.type_subtype == 0x05` |
| Association requests | `wlan.fc.type_subtype == 0x00` |
| Authentication frames | `wlan.fc.type_subtype == 0x0b` |
| Deauthentication frames | `wlan.fc.type_subtype == 0x0c` |
| Disassociation frames | `wlan.fc.type_subtype == 0x0a` |
| One network, everything | `wlan.bssid == 9c:3d:cf:00:11:22` |
| One SSID across all BSSIDs | `wlan.ssid == "ExampleCorp"` |
| Retransmissions | `wlan.fc.retry == 1` |
| Frames with bad FCS (driver permitting) | `wlan.fcs.status == 0` |
| Weak-signal frames on the survey adapter | `radiotap.dbm_antsignal < -75` |
| WPA2-PSK networks (RSN AKM = PSK) | `wlan.rsn.akms.type == 2` |
| WPA3-SAE present | `wlan.rsn.akms.type == 8` |
| Enterprise AKM present | `wlan.rsn.akms.type == 1` |
| WPS advertised | `wps.state` or filter on the WPS vendor element via `wlan.tag.oui == 00:50:f2 && wps` dissector fields where available |
| EAPOL handshake frames (presence only in recon) | `eapol` |
| Data frames for one client | `wlan.fc.type == 2 && (wlan.sa == 48:5f:99:aa:bb:cc \|\| wlan.da == 48:5f:99:aa:bb:cc)` |

Syntax notes that save real time: subtype values are compared as
integers or hex (`0x08` and `8` both work); `wlan.ssid` on a hidden
network's beacon is a zero-length field, so presence tests use the
frame classes from the hidden-SSID section rather than an empty
string comparison; and radiotap fields exist only on captures that
carried radiotap — an Ethernet-converted capture has none of them.

### Targeted extraction workflows

```bash
# Directed SSIDs heard in probes, with counts (PNL survey output)
tshark -r survey-floor2-01.cap -Y "wlan.fc.type_subtype == 0x04 && wlan.ssid" \
  -T fields -e wlan.ssid | sort | uniq -c | sort -rn

# Per-BSSID beacon interval reality check (TSFT deltas are a
# Wireshark-side task; start from the beacon list per BSSID)
tshark -r deep-ch44-01.pcapng -Y "wlan.fc.type_subtype == 0x08" \
  -T fields -e wlan.bssid -e wlan.fixed.beacon | sort | uniq -c

# Sequence-gap check for one busy transmitter on a locked channel
tshark -r deep-ch6-01.cap -Y "wlan.ta == 9c:3d:cf:00:11:22" \
  -T fields -e wlan.seq | sort -n | uniq -d | head

# Retry proportion per BSSID as an interference hint
tshark -r deep-ch6-01.cap -Y "wlan.fc.retry == 1" \
  -T fields -e wlan.bssid | sort | uniq -c | sort -rn

# Export one network's frames to a small evidence pcap
tshark -r survey-floor2-01.cap -Y "wlan.bssid == 9c:3d:cf:00:11:22" \
  -w evidence-bssid-1122.pcapng
```

### Wireshark GUI habits that match the CLI work

- Wireless → WLAN Traffic opens the network summary (SSIDs, BSSIDs,
  channels, security) — a fast draft of the inventory that must
  still be verified against raw frames before it is reported.
- Colouring rules keyed to deauthentication and disassociation
  subtypes make foreign active activity inside a survey window
  visible at a glance.
- The radiotap header in the packet details pane is the authority
  for channel and signal claims; the Info column is a summary, not
  evidence.
- Save display-filter bookmarks per engagement so retest captures
  are interrogated with byte-identical filters.

## Wardriving, Wigle, and evidence discipline

Wardriving is survey recon in motion: continuous hopping capture
with GPS, usually from a vehicle on public roads, producing a
geolocated network census. Wigle (Wireless Geographic Logging
Engine, wigle.net) is the long-running public database and Android
client ecosystem that normalised the file formats Kismet and other
tools emit.

Handling rules that keep wardrive data defensible:

- Formats: keep the native log (Kismet `.kismet`, airodump-ng
  `.csv` plus `.cap`) as evidence; treat `wiglecsv` as an export,
  never as the only copy.
- GPS truth: log fix quality alongside position. A network plotted
  at the point of strongest signal (Wigle's convention) can sit a
  street away from the AP; reports say "observed from", not "located
  at", unless a fixed survey confirmed the position.
- Upload is publication: pushing a wardrive to Wigle publishes the
  observed networks, including any in-scope client's, with location.
  That requires the authorization to name Wigle upload explicitly;
  absent that line, data stays in the engagement archive.
- Neighbour rule at scale: a wardrive collects thousands of
  third-party networks by design. The aggregation and retention
  rules from the authorization apply to the whole log, not only to
  rows matching the client's SSIDs.
- Deduplication across outings uses BSSID plus strongest-signal
  position; the same BSSID re-observed months apart is a longevity
  data point, and a BSSID that moved streets is either relocated
  equipment or a reused address — flag, do not silently merge.

## Regulatory domains and channel availability

What a radio may legally use depends on where it is, and both APs
and survey adapters carry a regulatory domain setting. Recon that
ignores domains misreads absence and presence alike.

- The adapter's domain (`iw reg get`) governs which channels it
  will tune and whether it treats a channel as passive-scan only.
  A survey laptop still set to a foreign domain can be blind to
  local channels (for example 2.4 GHz channels 12–13 outside the
  FCC plan, or parts of UNII-3) and will report an incomplete
  inventory with total confidence.
- Setting a domain is a deliberate, recorded act on the assessment
  machine (`iw reg set ID` for Indonesia, `US`, `DE`, `GB`, `JP`
  as the site requires) — set it to the site's country at survey
  start and record the value in the method summary.
- DFS channels (5 GHz UNII-2A 52–64 and UNII-2C 100–144 in most
  domains) require the AP to vacate on radar detection and to stay
  silent during a channel availability check (typically 60 s, up to
  600 s on some weather-radar channels). APs legitimately vanish
  from DFS channels; survey timing must tolerate it.
- 6 GHz operation is low-power-indoor only in many domains, with
  standard-power operation gated by automated frequency
  coordination (AFC) where it exists. Weak 6 GHz signal outdoors is
  the rules working, not necessarily a coverage defect.
- Transmit power and channel availability printed in an AP's
  Country element (IE 7) that contradict the site's actual domain
  indicate misconfigured or imported equipment — a concrete,
  frame-evidenced finding class.
- Passive listening is lawful in far more situations than
  transmitting, but capture content rules (retention, payload
  minimisation, third-party data) come from the authorization and
  local law, not from the radio regulations. Keep the two questions
  separate in the engagement file.

## Building the target picture and handoff to follow-on skills

Recon ends by handing later phases a target picture precise enough
that no follow-on skill has to re-survey. The handoff package is
the reconciled inventory plus, per network of interest, the deep
capture reference and the parameter snapshot below.

Per-target handoff record:

| Field | Source in recon evidence |
|-------|--------------------------|
| BSSID, SSID, ESS grouping | Inventory row, beacon and probe-response frames |
| Band, primary channel, width, centre frequencies | HT/VHT/HE Operation elements |
| RSN snapshot: ciphers, AKMs, PMF posture | RSN element extraction |
| WPS state | WPS element / airodump-ng `--wps` flag |
| Client count and legacy-client presence | Association map, rate profiles |
| Handshake-relevant observation | Whether EAPOL frames occur naturally on this BSSID (presence noted; capture for its own sake belongs to the follow-on phase) |
| Signal and leakage summary | Perimeter notes tied to locations |
| Confidence and gaps | What was not observed, and why |

Routing to follow-on skills — one line each, no duplication:

- WPA2-PSK posture, handshake and passphrase-strength work: hand to
  the WPA2 assessment skill with the RSN snapshot showing AKM type
  2 (PSK) and the deep capture for the target BSSID.
- WPA3 and transition-mode questions (SAE presence, PMF required,
  downgrade surface): hand to the WPA3 assessment skill with AKM
  type 8 evidence and the transition-mode RSN element preserved.
- Enterprise (802.1X/EAP) networks: hand to the enterprise wireless
  skill with AKM type 1 evidence, any EAP method hints observed in
  EAPOL exchanges, and the RADIUS-adjacent observations recon made.
- Suspected impersonation or a client population demonstrably
  hunting for networks it cannot find: hand to the evil-twin
  assessment skill with the capability-mismatch notes and the
  directed-probe aggregate — under its own separate authorization.
- WPS flagged enabled with external-registrar or PIN methods: hand
  to the WPS assessment skill with the WPS element contents.
- Unknown BSSIDs unresolved by airside evidence: hand to the rogue
  investigation track with the unknown-device register; the decisive
  check there is wired-side, not more airtime.

Handoff is complete only when the receiving phase can state its
target as BSSIDs and channels without asking recon to run again —
and when recon's limitations (bands not covered, hours not sampled,
DFS gaps) travel with the package instead of being discovered later.

## Detection and defence notes for the recon phase

Defenders reading this skill should be able to build monitoring
from the same facts the survey used:

- Baseline the airspace: a scheduled passive survey from fixed
  points, stored like the assessor's inventory, is the ground truth
  every WIDS alert is judged against. Controller-reported neighbour
  lists are a convenience sample, not a baseline.
- Alert on RSN drift: a known SSID whose advertised AKM or cipher
  set changes between baselines is a higher-fidelity rogue signal
  than a new BSSID alone, because legitimate changes are planned
  and rare.
- Alert on capability drift for the same reason: vendor elements,
  supported rates, and channel width for a managed BSSID are stable
  fingerprints; a twin rarely matches all of them.
- Watch directed-probe aggregates for the estate's own SSIDs coming
  from unexpected places, and for look-alike SSIDs (one character
  different) appearing in probe responses.
- Treat deauthentication volume as a tripwire metric with a known
  quiet baseline from survey hours; recon itself adds zero, so any
  spike during business hours is someone's active behaviour.
- Monitor DFS behaviour: APs that never return after a radar event,
  or that sit on channels the site's domain forbids, are
  configuration findings a baseline survey surfaces cheaply.
- Feed survey leakage maps into sensor placement and into physical
  decisions (AP relocation, power reduction, directional antennas),
  and re-survey after each change to prove the leakage actually
  shrank.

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

## Worked walkthrough

Goal: take a passive capture from a tester-owned lab access point
through inventory, security classification, and a defensible findings
table — without associating, probing, or transmitting anything. The
walkthrough uses an `airodump-ng` CSV export as the interchange
format because it is what field captures actually produce, and a
small parser so the classification logic is inspectable and repeatable.

### Step 1: capture passively, on your own lab AP

With a monitor-mode-capable adapter you own, pointed at a lab AP you
own (check `airodump-ng --help` for your build's exact flags):

```bash
# Identify the adapter and enable monitor mode (Linux, own hardware).
iw dev
sudo airmon-ng start wlan0
# Passive capture only: no association, no directed probes, no deauth.
sudo airodump-ng --band abg --write lab-recon --output-format csv wlan0mon
# Let it dwell across channels, then Ctrl-C. Restore managed mode:
sudo airmon-ng stop wlan0mon
ls -la lab-recon-01.csv
```

The capture discipline matters as much as the tooling: dwell time per
channel decides whether 5 GHz networks with long beacon intervals are
seen at all, and the CSV's first-seen/last-seen columns are the
evidence for coverage claims. Record adapter, driver, channel list,
and dwell in the field notes beside the capture file.

### Step 2: parse and classify the inventory

```python
#!/usr/bin/env python3
"""Classify APs from an airodump-ng CSV export (passive recon only).

Reads the AP section of the CSV, classifies each network's security
posture from the Privacy/Cipher/Authentication columns, and prints a
findings table. Tester-owned captures only; no transmission involved.
"""
import csv
import io
import sys


def parse_aps(text: str) -> list:
    # The CSV has two sections; the AP section ends at a blank line
    # followed by the station header. Keep only the first section.
    ap_section = text.split("\r\n\r\n")[0].split("\n\n")[0]
    rows = list(csv.DictReader(io.StringIO(ap_section)))
    # airodump-ng pads header names with a leading space; normalise.
    clean = [{k.strip(): (v or "") for k, v in r.items() if k} for r in rows]
    return [r for r in clean if r.get("BSSID", "").strip()]


def classify(row: dict) -> str:
    privacy = row.get("Privacy", "").strip().upper()
    cipher = row.get("Cipher", "").strip().upper()
    auth = row.get("Authentication", "").strip().upper()
    if "WEP" in privacy:
        return "CRITICAL: WEP"
    if privacy in ("", "OPN"):
        return "HIGH: open network"
    if "WPA3" in privacy and "SAE" in auth:
        return "OK: WPA3-SAE"
    if "WPA2" in privacy and "CCMP" in cipher:
        return "OK: WPA2-CCMP" + (" (transition mode)" if "WPA3" in privacy else "")
    if "TKIP" in cipher:
        return "MEDIUM: TKIP cipher present"
    if "WPA" in privacy and "WPA2" not in privacy:
        return "MEDIUM: WPA1 only"
    return f"REVIEW: {privacy}/{cipher}/{auth}"


def main() -> None:
    with open(sys.argv[1], newline="", errors="replace") as fh:
        aps = parse_aps(fh.read())
    print(f"{'BSSID':<19} {'CH':>3} {'PWR':>4}  {'ESSID':<24} VERDICT")
    for row in sorted(aps, key=lambda r: int(r.get("Power", 0) or 0),
                      reverse=True):
        essid = row.get("ESSID", "").strip() or "<hidden>"
        print(f"{row['BSSID'].strip():<19} {row.get('channel','').strip():>3} "
              f"{row.get('Power','').strip():>4}  {essid[:24]:<24} "
              f"{classify(row)}")
    print(f"\n{len(aps)} access points inventoried")


if __name__ == "__main__":
    main()
```

Exercise it on a synthetic lab export before trusting it on a real
capture:

```bash
cat > lab-recon-01.csv <<'CSV'
BSSID, First time seen, Last time seen, channel, Speed, Privacy, Cipher, Authentication, Power, # beacons, # IV, LAN IP, ID-length, ESSID, Key
AA:BB:CC:DD:EE:01, 2026-12-11 10:00:00, 2026-12-11 10:05:00, 6, 130, WPA2, CCMP, PSK, -42, 300, 0, 0.0.0.0, 8, LabNet-A,
AA:BB:CC:DD:EE:02, 2026-12-11 10:00:00, 2026-12-11 10:05:00, 36, 866, WPA3, CCMP, SAE, -55, 300, 0, 0.0.0.0, 8, LabNet-B,
AA:BB:CC:DD:EE:03, 2026-12-11 10:00:00, 2026-12-11 10:05:00, 1, 54, WEP, WEP, , -70, 300, 120, 0.0.0.0, 9, LegacyLab,
AA:BB:CC:DD:EE:04, 2026-12-11 10:00:00, 2026-12-11 10:05:00, 11, 130, OPN, , , -61, 300, 0, 0.0.0.0, 8, GuestLab,
CSV
python3 wifi_inventory.py lab-recon-01.csv
```

Expected verdicts: `LabNet-A` OK WPA2-CCMP, `LabNet-B` OK WPA3-SAE,
`LegacyLab` CRITICAL WEP, `GuestLab` HIGH open. If a row lands in
REVIEW, read its raw Privacy/Cipher/Authentication triple before
classifying by hand — transition modes and enterprise (802.1X) rows
are the usual causes, and the parser deliberately refuses to guess.

### Step 3: from inventory to findings

| Observation | What to verify next | Finding shape |
|---|---|---|
| WEP or WPA1/TKIP | Confirm it is the client's AP, not a neighbour's | Legacy encryption with BSSID, channel, signal evidence |
| Open ESSID matching client naming | Check whether it is a guest network by design | Unauthenticated network exposure, scoped by design intent |
| Client ESSID on an unknown BSSID | Compare against the authorized BSSID list; check channel/signal consistency | Possible rogue/evil-twin — escalate, do not associate to test |
| Hidden ESSID | Note it; do not transmit directed probes under recon-only scope | Inventory note, not a vulnerability by itself |
| Strong signal outside the premises | Re-survey from the boundary with recorded positions | Coverage/leakage statement with measured power values |

> [!IMPORTANT]
> Recon-only authorization ends at observation. Association attempts,
> directed probing to unmask hidden ESSIDs, and deauthentication are
> different authorizations; the inventory table above is complete
> without any of them.

## Sources & references

This skill was synthesised from the public documentation and
standards below. Frame formats, element IDs, and management
subtypes follow the standard; tool flags and filter names follow
each project's own documentation for the versions current at the
time of writing. Verify flags against the installed tool's help
output before relying on them in an engagement record.

- IEEE Std 802.11-2020, *IEEE Standard for Information Technology —
  Telecommunications and Information Exchange between Systems —
  Local and Metropolitan Area Networks — Specific Requirements —
  Part 11: Wireless LAN Medium Access Control (MAC) and Physical
  Layer (PHY) Specifications*. Source for frame types and subtypes,
  management frame formats, information elements (including RSN,
  HT/VHT operation), beacon interval timing (1 TU = 1024 µs), and
  the 802.11k/r/v amendment lineage carried into the rollup.
- IEEE 802.11ax-2021 and IEEE 802.11be (Wi-Fi 7) amendment material
  as reflected in the 802.11 rollup drafts and Wi-Fi Alliance
  certification summaries — source for HE/EHT capability and
  operation element structure and 6 GHz discovery concepts
  (preferred scanning channels, FILS, reduced neighbour report).
- Aircrack-ng project documentation and man pages: `airodump-ng(8)`,
  `airmon-ng(8)`, and the aircrack-ng.org documentation wiki —
  source for airodump-ng flags (`--band`, `--channel`, `--write`,
  `--output-format`, `--write-interval`, `--manufacturer`,
  `--uptime`, `--wps`, `--beacon`, `--gpsd`, `--berlin`), display
  column semantics, and output file formats.
- Kismet Wireless documentation (kismetwireless.net/docs): the
  Kismet server and datasource guides, configuration references for
  `kismet_site.conf` and `source=` datasource definitions, logging
  documentation for the `.kismet` session log and `log_types`, the
  REST API endpoint documentation, and the `kismet_log_to_csv` /
  `kismet_log_to_kml` tool references.
- Wireshark documentation (wireshark.org/docs): the WLAN dissector
  reference (`wlan`, `wlan_radio`, and `radiotap` field lists in the
  Display Filter Reference), the `tshark(1)` man page, and the
  Wireshark User's Guide sections on wireless capture and the WLAN
  Traffic statistics view — source for every display filter and
  `tshark -T fields` / `-z io,phs` workflow in this skill.
- Radiotap header specification (radiotap.org): field definitions
  for TSFT, Flags, Rate, Channel, antenna signal/noise, and the
  HT/VHT/HE namespace extensions.
- Linux wireless stack documentation (wireless.wiki.kernel.org):
  `iw` user documentation, cfg80211/nl80211 regulatory-domain
  handling (`iw reg get` / `iw reg set`), and per-driver pages for
  ath9k, ath10k, mt76, iwlwifi, and rt2800usb monitor-mode support.
- Wi-Fi Alliance public material (wi-fi.org): WPA3 specification
  summaries (SAE, PMF requirements, transition mode), Wi-Fi 6/6E/7
  certification overviews, and the Wi-Fi Easy Connect / WPS public
  documentation — source for AKM interpretation, 6 GHz operating
  rules summaries, and WPS state terminology.
- Wigle (wigle.net) public documentation and file-format notes:
  the Wigle CSV format emitted by Kismet's `wiglecsv` logging and
  the strongest-signal positioning convention used in wardrive
  processing.
- Linux man pages and distribution documentation for `gpsd`,
  `capinfos(1)`, `sha256sum(1)`, and `ethtool(8)` as used in the
  evidence-handling commands.
- Verified entry point: Kismet datasources documentation
  https://kismetwireless.net/docs/readme/datasources/datasources/

- Verified entry points: Kismet documentation https://www.kismetwireless.net/docs/ · Kismet,
  Creating Kismet datasources https://www.kismetwireless.net/docs/devel/datasources/ · Wireshark
  Display Filter Reference: IEEE 802.11 wireless LAN
  https://www.wireshark.org/docs/dfref/w/wlan.html · Wireshark Display Filter Reference: IEEE 802.11
  Radiotap Capture header https://www.wireshark.org/docs/dfref/r/radiotap.html · Radiotap
  https://www.radiotap.org/ · Aircrack-ng https://www.aircrack-ng.org/ · Ubuntu Manpage: airodump-ng
  https://manpages.ubuntu.com/manpages/bionic/man8/airodump-ng.8.html · Wireshark, tshark man page
  https://www.wireshark.org/docs/man-pages/tshark.html · Wireshark, capinfos man page
  https://www.wireshark.org/docs/man-pages/capinfos.html · WiGLE https://wigle.net/ · GPSD
  https://gpsd.gitlab.io/gpsd/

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-wifi-recon - read a scan and turn it into a target list.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_wifi_recon.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py wifi-recon --help
```

Sinopsis: `usage: wifi_recon [-h] [--scan SCAN] [--show SHOW] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py wifi-recon --scan 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py wifi-recon --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--scan SCAN` | — |
| `--show SHOW` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
