# Radio Basics, Explained: The Physics Under Every Wireless Attack

*You are here: Library ▸ Wireless & RF — up to the [Wireless branch](README.md) · [Library front door](../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"]
    B["Wireless"]
    C["Radio Basics, Explained"]
    A --> B --> C
```

You already know networks: cables, switches, addresses, packets. Wireless looks like the same story with the cables removed. It is not. Underneath every Wi-Fi, Bluetooth, or smart-lock conversation there is a physical event — a wave moving through air — and that wave obeys physics, not software rules. This chapter builds that physical picture slowly and honestly, because every wireless security skill in this library quietly assumes you have it. By the end, words like *channel*, *band*, *monitor mode*, and *handshake* will not be jargon to memorise. They will be things you can picture.

**Before you start:** the trunk foundations first — [Library chapters 01–03](../README.md) cover how Muse-Red thinks about systems, networks, and evidence. You should already know, in ordinary terms, what an IP address, a MAC address, and a packet are. You do **not** need any radio background. You do not need mathematics beyond multiplying and dividing. Every number in this chapter is either computed in front of you or labelled as a rounded, honest simplification.

**The full reference:** this chapter is the friendly front door. The working reference it prepares you for is the [Wi-Fi Security Overview skill](../../Arsenal/wireless/offensive-wifi/SKILL.md), with its companion [Wi-Fi Reconnaissance skill](../../Arsenal/wireless/offensive-wifi-recon/SKILL.md). Those files assume the picture built here and go much deeper.

---

> [!NOTE]
> **At a glance:**
> Under every wireless conversation is a physical event — a wave in an electromagnetic field, described by frequency, wavelength, power, and phase.
> This chapter shows how antennas and modulation put information on that wave, and why the shared medium makes wireless security a different discipline.
> It then walks the meeting conversation — beacons, probes, association, and the four-way handshake — where Wi-Fi's security is decided in public.
> A capture, you will see, is evidence with conditions attached: one radio, one channel, one width, one dwell.

## 1. A radio signal is a wave, not a wire
> **The big idea:** A radio signal is a wave in an electromagnetic field: frequency, wavelength, power, and phase describe every conversation in this branch.


### 1.1 Start with something you can feel

Drop a stone in a pond. Ripples spread outward in circles. The ripples carry energy away from the splash, but the water itself mostly stays where it was. A radio signal is the same kind of event, except nothing material is waving.

What waves is an <mark>electromagnetic field</mark> — a paired electric and magnetic influence in space. That phrase is abstract, so hold the pond picture: something at the transmitter disturbs its surroundings, the disturbance travels outward on its own, and a receiver far away can feel the disturbance arrive.

Three honest simplifications, labelled as such:

- We will picture one clean, repeating wave. Real signals are messier mixtures, but the clean picture predicts the messy behaviour correctly.
- We will treat the wave as travelling in straight lines unless something blocks, bends, or reflects it. That is close enough for every idea in this chapter.
- We will mostly ignore polarisation (the orientation of the wave's electric part). It matters for antenna placement, not for the security ideas built here.

### 1.2 The four numbers that describe a wave

Every radio conversation in this library is described, sooner or later, by four ideas. Learn these four and the rest is vocabulary.

**Frequency — how often the wave repeats.** Frequency counts how many full wave cycles pass a point in one second. The unit is the <mark>hertz</mark>, written Hz. One hertz means one cycle per second. A Wi-Fi signal at 2.4 GHz repeats about 2,400,000,000 times per second. The prefix letters are ordinary size words:

| Prefix | Meaning | Example |
|--------|---------|---------|
| kHz | thousand hertz | 433 kHz would be very low |
| MHz | million hertz | 868 MHz, a smart-meter band |
| GHz | billion hertz (thousand million) | 2.4 GHz, a Wi-Fi band |

Daily-life anchor: mains electricity hums at 50 or 60 Hz. Radio lives millions to billions of times faster than that.

**<mark>Wavelength</mark> — how long one cycle is in space.** If frequency says how *often* the wave repeats, wavelength says how *much room* one repetition takes. Wavelength is written with the Greek letter lambda (λ). It is measured in metres or centimetres like any length.

Frequency and wavelength are locked together by one fact: the wave travels at the speed of light in air, very close to 299,792,458 metres per second. For honest mental arithmetic we round that to 300,000,000 metres per second and say so.

The rule, in plain words:

> wavelength = speed of light ÷ frequency

Worked examples, computed with the rounded speed:

| Frequency | Calculation | Wavelength |
|-----------|-------------|------------|
| 433 MHz | 300,000,000 ÷ 433,000,000 | about 69 cm |
| 868 MHz | 300,000,000 ÷ 868,000,000 | about 35 cm |
| 2.4 GHz | 300,000,000 ÷ 2,400,000,000 | 12.5 cm |
| 5 GHz | 300,000,000 ÷ 5,000,000,000 | 6 cm |
| 6 GHz | 300,000,000 ÷ 6,000,000,000 | 5 cm |

> [!IMPORTANT]
> Read the pattern, because it never stops mattering: **higher frequency means shorter wavelength.** That one sentence explains antenna sizes, how signals pass through walls, and why different bands behave like different worlds.

**Amplitude and power — how strong the wave is.** A taller pond ripple carries more energy than a small one. A radio wave's strength is called its **<mark>power</mark>**. Power decides how far a signal stays usable before it fades into background noise. Section 2 gives power its own careful treatment, because security work talks about it constantly.

**Phase — where in its cycle the wave is.** Two waves of the same frequency can arrive lined up (their peaks together) or opposed (one's peak meeting the other's trough). Lined up, they add. Opposed, they cancel. You will not calculate phase in this chapter, but you need the idea for one later fact: reflections can make a signal strong in one spot and nearly absent a metre away, for no other reason than the copies arriving out of step.

```mermaid
flowchart LR
    A["Transmitter: current wiggles in an antenna"]
    B["Wave travels through the shared medium"]
    C["Walls, distance, and noise take their share"]
    D["Receiver antenna: the wave wiggles a current"]
    E["Demodulation recovers the bits"]
    A --> B --> C --> D --> E
```

### 1.3 The spectrum: a neighbourhood, not a void

All radio waves, of every frequency, form one continuous range called the **<mark>electromagnetic spectrum</mark>**. Visible light is a tiny slice of it, far above Wi-Fi. Radio is the low-frequency end of the same spectrum.

Governments divide the radio part into named slices and license who may transmit where, and how loudly. That is not bureaucracy for its own sake. Two transmitters on the same frequency in the same place are two people shouting the same sentence at once: nobody is understood.

Some slices are set aside as **<mark>ISM bands</mark>** — Industrial, Scientific, and Medical bands — where unlicensed, low-power devices may operate if they follow the rules for that band. Almost every device in this branch lives in an ISM band:

- The 2.4 GHz ISM band runs from 2.400 to 2.4835 GHz. Wi-Fi, Bluetooth, Zigbee, and microwave ovens share it. Yes, the oven. It heats food with radio energy near the same frequencies your laptop uses, which is why a leaky oven can disturb a Wi-Fi call.
- Sub-GHz ISM and short-range bands, such as the 868 MHz region in Europe and the 915 MHz region in North America, host meters, alarms, and sensors.
- The 5 GHz and 6 GHz ranges used by Wi-Fi are regulated differently (they are U-NII bands in United States rules), but the idea is the same: a named slice, with named rules.

Keep one sentence from this section:

> **a frequency is an address in physical space-time — whoever transmits there, at that moment, is heard by everyone tuned to it nearby.**

Wireless security is built on that sentence.

---

## 2. Power, distance, and why walls are opinions
> **The big idea:** There is no wall at the edge of a network — a signal keeps getting weaker until noise wins.


### 2.1 Power is counted in a strange but useful unit

Radio engineers measure power in **<mark>dBm</mark>**: decibels relative to one milliwatt. Decibels are a comparing scale, not a counting scale. You do not need the formula. You need the landmarks, and they are exact:

| Power | In plain units | Everyday meaning |
|-------|----------------|------------------|
| 0 dBm | 1 milliwatt | A very small radio signal |
| 10 dBm | 10 milliwatts | Ten times 0 dBm |
| 20 dBm | 100 milliwatts | A common Wi-Fi transmit level |
| 30 dBm | 1 watt | A thousand times 0 dBm |

The pattern: every +10 dBm multiplies power by ten. Every +3 dBm roughly doubles it. That is the whole trick of the scale: it turns huge multiplications into small additions.

> [!NOTE]
> Received power is usually a negative number, because by the time a signal reaches you, far less than a milliwatt remains. A healthy Wi-Fi reading might be −50 dBm. A weak, barely usable one might be −85 dBm. More negative means weaker. This reading is called **RSSI** — received signal strength indicator — and the reconnaissance skill warns, correctly, that RSSI values are only comparable within the same adapter and antenna. Different hardware reports the same wave differently. RSSI is a local ruler, not a universal one.

### 2.2 Distance eats signal, predictably

In open space, a wave spreads like the surface of an expanding balloon. The same energy covers more and more area, so any one receiver catches less and less of it. The practical consequence is simple and brutal:

- Double the distance, and (in free space) the received power falls to about one quarter.
- There is no wall at the edge of a network. A signal does not stop at your property line. It just keeps getting weaker until noise wins.

**<mark>Noise</mark>** is the background hiss every receiver hears: heat in its own electronics, distant transmitters, electrical machinery, the universe itself. A signal is usable only while it stands clearly above that floor. Engineers call the gap the **<mark>signal-to-noise ratio</mark>**. When the gap closes, first the speed drops, then the connection drops. Nothing dramatic happens at a fixed range, which is why "how far does this network reach?" never has one honest number for an answer.

### 2.3 Materials vote on every wave

Waves do not pass through a building unchanged. Each material takes its share:

| Material | Typical effect on Wi-Fi (honest, general) |
|----------|--------------------------------------------|
| Open air, line of sight | Least loss; the reference case |
| Glass window | Small loss |
| Wooden door, plasterboard wall | Moderate loss |
| Brick wall | Large loss |
| Reinforced concrete | Very large loss |
| Metal sheet, foil-backed insulation | Near-total block; also a mirror |
| Human body | Noticeable loss — mostly water |

Two rules hide inside that table.

First, **shorter wavelengths generally penetrate ordinary building materials worse** than longer ones. That is why 2.4 GHz Wi-Fi (12.5 cm waves) usually reaches further through a house than 5 GHz (6 cm), and why sub-GHz sensors (35 cm and longer waves) can be heard across a farm. Honest limit: this is a tendency, not a law — openings, angles, and materials can reverse any single comparison. A wave slips through a gap comparable to its size, so a doorway is a highway to every band here, and a metal door frame can shadow all of them.

> [!TIP]
> Second, blocked waves often **reflect** instead. Indoors, your receiver hears not one wave but many copies arriving by different paths, at slightly different times and phases. This is called **multipath**. Multipath is why moving a laptop ten centimetres can rescue a dying connection: you moved out of a cancellation spot.

### 2.4 The security meaning of all this physics

Hold these physical facts up to security light:

- A network's real perimeter is wherever its signal stays decodable, not wherever its owner wishes. The skills call measuring that the *perimeter walk*.
- An attacker does not need to touch your building. A car park with line of sight can be close enough.
- A defender cannot switch the air off. They can only lower power, shape coverage, encrypt everything, and watch the airspace.
- A *better antenna* helps an attacker exactly as much as it helps a defender. Physics is neutral.

That neutrality is the subject of Section 5. First, we need to put information onto the wave.

---

```diff
- A network stops at the edge of the property
+ A signal keeps spreading and weakening until noise wins — the perimeter is wherever it stays decodable
```

## 3. Antennas: how electricity becomes a wave
> **The big idea:** An antenna trades current for waves at sizes physics sets, and gain shapes power rather than creating it.


### 3.1 What an antenna actually does

An antenna is a shaped piece of conductor that trades between two worlds: electric current in a wire, and a wave in space. Transmit, and the current's wiggling launches a wave. Receive, and a passing wave wiggles the current. The same antenna does both jobs. There is no separate "sending part" and "listening part" in an ordinary Wi-Fi antenna.

An antenna works best when its size is related to the wavelength it serves. A classic simple antenna is about half a wavelength long; a common compact form is about a quarter wavelength. Now the wavelength table from Section 1 earns its keep:

| Band | Wavelength | Quarter wavelength | What you see in the world |
|------|------------|--------------------|---------------------------|
| 433 MHz | about 69 cm | about 17 cm | Long whips on old remote and alarm kit |
| 868 MHz | about 35 cm | about 9 cm | Stubby aerials on meters and sensors |
| 2.4 GHz | 12.5 cm | about 3 cm | Small sticks and traces inside phones |
| 5 GHz | 6 cm | about 1.5 cm | Antennas that fit inside a laptop lid |

This is why a phone can hide its Wi-Fi antennas but a farm sensor wears a visible aerial: the physics of their bands demands different sizes.

### 3.2 Gain: shaping, not creating

Antenna descriptions often boast **<mark>gain</mark>**, measured in dBi. Gain does **not** mean the antenna creates power. It means the antenna concentrates the same power in some directions at the cost of others — like cupping your hands around your mouth, or swapping a bare light bulb for a torch. The bulb and the torch may use the same energy; the torch throws a smaller, brighter beam.

```diff
- Gain means the antenna creates power
+ Gain means the antenna concentrates the same power in some directions at the cost of others
```

- A low-gain **omnidirectional** antenna spreads signal roughly equally in all horizontal directions, like the bare bulb. Most home access points use these.
- A high-gain **directional** antenna focuses a beam, like the torch. It hears distant signals in its beam far better — and is nearly deaf behind itself.

For security work this cuts both ways, literally. A defender surveys leakage with the same physics an attacker uses to listen from further away. The reconnaissance skill's antenna notes exist because gain changes *where* your evidence came from.

### 3.3 Many antennas: MIMO in one honest paragraph

Modern Wi-Fi often uses several antennas at once, a technique called **MIMO** — multiple input, multiple output. Remember multipath, the many reflected copies? MIMO turns that nuisance into extra capacity, sending different data on different paths, or combining copies to clean up one stream. Honest simplification: we will not open the maths. What matters here is only this: multiple antenna chains mean multiple slightly different views of the same airspace, and capture hardware records which chain heard each frame, when it reports that detail at all.

---

## 4. Putting information on a wave: modulation
> **The big idea:** Modulation writes information onto a wave by varying agreed patterns — trading speed against robustness, moment by moment.


### 4.1 A plain wave says nothing

A pure, unchanging wave carries no message, the way a held musical note carries no words. To send information, the transmitter must *change* the wave in agreed patterns. Changing a wave to carry information is **<mark>modulation</mark>**. Recovering the information at the far end is **demodulation**.

Think of three things you could vary about a note:

- How loud it is — **amplitude** modulation.
- How high its pitch is — **frequency** modulation.
- Where it is in its cycle — **phase** modulation.

Real systems combine these ideas in richer alphabets. The core idea never changes: the sender picks one pattern from an agreed set, the receiver recognises which pattern arrived, and each recognised pattern stands for some bits — a **bit** being one yes-or-no unit of information, the 0s and 1s everything digital is built from.

### 4.2 Symbols, rates, and the speed-versus-robustness trade

Each distinct pattern a sender can make is a **<mark>symbol</mark>**. If a system has only two symbols, each symbol carries one bit. With more symbols, each carries more bits — but the symbols sit closer together in pattern-space, so noise has an easier job confusing one for another.

That trade governs all wireless life:

- Close to the access point, signal strong above noise: the receiver can tell many symbols apart, so the radio uses a dense alphabet and moves fast.
- Far away, or through walls: the radio falls back to a sparse, widely separated alphabet. Slower, but the message survives.

This is why Wi-Fi speed is not a fixed property of a network. It is a moment-by-moment negotiation with physics. The formal name for the chosen scheme at any moment is the **modulation and coding scheme** — *coding* here meaning extra error-correcting bits added so damaged patterns can still be read. When the skills record a frame's rate or MCS value, they are recording which side of this trade that frame was sent on.

### 4.3 Sharing one wave among many bits of housekeeping

A real transmission is not raw symbols end to end. Frames — the addressed, checkable bundles that Section 6 introduces — are wrapped in radio-level structure: a **preamble** the receiver locks onto, headers describing length and rate, and the payload itself. Honest simplification: the details differ per family (Wi-Fi, Bluetooth, and LoRa all wrap differently), but every family pays this tax. Airtime spent on preambles and headers is airtime not spent on your data, which is one reason real-world speeds never match box labels.

---

## 5. Why wireless security is a different discipline
> **The big idea:** On the air, your network has already come to the attacker: the medium is the room, and listening leaves no trace.


### 5.1 The wired picture you already know

On a wired network, the medium is private by default. A cable carries signals between named ports. To listen, an attacker generally must first get physical access, compromise a switch, or own an endpoint. The building, the locked rack, and the cable itself are all quiet parts of the security model — so quiet that people forget they are parts at all.

### 5.2 The wireless picture: the medium is the room

Wireless removes every one of those quiet parts.

- **The medium is shared air.** Every device in range transmits into, and can listen to, the same space.
- **Listening leaves no trace.** A receiver only receives. It draws no attention, asks no permission, and joins nothing. There is no log entry for "someone heard our beacons", because hearing is not an event the transmitter can detect.
- **Identity at the door is weak by design.** A transmitter *claims* an address and a network name. Nothing in the wave itself proves the claim. Proof, where it exists, is added later by protocols — and Section 6 shows exactly where those proofs start and stop.
- **Range is a negotiation, not a boundary.** Power, antennas, noise, and patience decide who is "in range" today. A directional antenna in patient hands extends it well past the car park.

So the honest one-line summary of this whole branch:

> On a wire, an attacker must come to your network.
> On the air, your network has already come to them.

### 5.3 What follows from that, practically

Because anyone in range is on the doorstep, wireless security leans on different pillars than wired security does:

1. **Encryption must be assumed necessary, always.** On a cable, encryption is defence in depth. On the air, it is the only wall there is.
2. **The conversation before encryption matters.** Devices must find each other and agree on keys *in the open, in front of everyone listening*. Protecting that opening conversation is the hard, interesting problem — it is most of Section 6.
3. **Management chatter is attack surface.** The frames that organise the network were, for most of Wi-Fi's history, sent unprotected. Forging them was therefore free, and many classic wireless attacks are exactly that forgery.
4. **Inventory is a security control.** You cannot protect radios you do not know exist. Hence an entire skill devoted to reconnaissance: mapping the airspace before judging it.

> [!IMPORTANT]
> None of this makes wireless hopeless. It makes it *honest*: every control must work in front of an audience that hears everything and can speak in anyone's name until proven otherwise.

---

## 6. Channels and bands: organising the air
> **The big idea:** Channels turn a continuous spectrum into numbered parking spaces — and one radio can sit in exactly one space at a time.


### 6.1 What a channel is

A transmitter does not use one exact frequency. Its signal spreads over a small range of frequencies around a centre, the way a singer's note has body, not just a pitch point. That range is the signal's **<mark>bandwidth</mark>** — its width, measured in hertz like frequency itself.

A **<mark>channel</mark>** is a named, agreed centre frequency (plus an agreed width) inside a band. Channels turn a continuous spectrum into numbered parking spaces that devices can agree on: "tune to <kbd>channel 6</kbd>" is an instruction both ends can follow exactly.

### 6.2 The 2.4 GHz band, honestly crowded

In the 2.4 GHz band, Wi-Fi channels are numbered 1 to 11 in FCC (United States) rules, 1 to 13 in most ETSI (European) rules, and channel 14 exists in Japan for old 802.11b only. Channel centres sit only 5 MHz apart, but a normal 20 MHz-wide Wi-Fi signal is — as its width says — about 20 MHz wide. Do the picture: spaces 5 apart, cars 20 wide. Most neighbouring channels overlap heavily.

That is why the skills repeat one plan like a proverb: **in the FCC plan, only channels 1, 6, and 11 do not overlap each other at 20 MHz width.** Every other combination shares spectrum and therefore shares airtime and interference. Interference, in plain words, is other energy in your channel making your symbols harder to read — a neighbour's Wi-Fi, a Bluetooth hop, a leaky oven.

> [!TIP]
> Wider channels exist here (40 MHz), but in a band this narrow they swallow two of the three clean spaces at once, which is why careful designs usually stay at 20 MHz in 2.4 GHz.

### 6.3 The 5 GHz band: more room, more rules

The 5 GHz range offers many more channels, grouped in blocks called U-NII bands. The plan the skills use, in round terms:

| Block | Channels (examples) | Special rule |
|-------|---------------------|--------------|
| U-NII-1 | 36–48 | Ordinary indoor use |
| U-NII-2A | 52–64 | DFS (see below) |
| U-NII-2C | 100–144 | DFS (see below) |
| U-NII-3 | 149–165 | Ordinary use |

**DFS** means Dynamic Frequency Selection. Some 5 GHz channels are shared with radar. A Wi-Fi device using one must listen for radar, and vacate the channel if radar appears. So an access point that vanishes from a DFS channel may be obeying the law, not failing — a detail the reconnaissance skill insists on, because misreading it corrupts an inventory.

With more room, wider channels become practical: 40, 80, and even 160 MHz widths are normal here. Width buys speed (more spectrum per symbol stream) at a price the skills make you record: **a capture narrower than the network's width misses or mangles the wide frames.** Your listening setup must be at least as wide as the conversation you claim to have heard.

### 6.4 The 6 GHz band: the new, clean estate

Wi-Fi also uses 6 GHz spectrum — 5.925 to 7.125 GHz in the FCC allocation. That is a lot of new room: 59 channels of 20 MHz in the United States plan, before width bonding. Two operating styles exist: low-power indoor use, and standard-power use coordinated by a geolocation system called AFC, which checks the location against incumbents before permitting transmission.

The security-relevant fact is about rules, not room: **in 6 GHz, only WPA3 or Enhanced Open security is permitted. WPA2 is not allowed there, and protected management frames are required.** No legacy fallback means no legacy hiding places. The overview skill calls 6 GHz inventories "cleaner, and misconfigurations more visible" — now you can see why: the band's rulebook removed the old weak options instead of merely discouraging them.

Wi-Fi 7 (802.11be) adds a 320 MHz width in this band. The pattern should feel familiar by now: each generation buys speed with width, and width raises the bar for anyone capturing honestly.

### 6.5 Channel width, one more time, as a single picture

| Width | Where it is normal | What it means for you |
|-------|--------------------|-----------------------|
| 20 MHz | Everywhere; the baseline | The unit channels are counted in |
| 40 MHz | 5/6 GHz; rare wisdom in 2.4 GHz | Two baseline channels bonded |
| 80 MHz | 5/6 GHz, common today | Four bonded; capture must match |
| 160 MHz | 5/6 GHz, high-end | Eight bonded; fewer clean placements |
| 320 MHz | 6 GHz, Wi-Fi 7 only | Sixteen bonded; the widest conversation |

**Bonding** is the everyday word for joining adjacent channels into one wide channel. The network still names one **primary channel** — the one its beacons and management life centre on — which is why inventories record the primary channel and the width separately.

### 6.6 One radio, one channel: the fact that shapes all recon

A single ordinary radio can be tuned to exactly one channel, at one width, at any instant. It cannot hear channel 6 and channel 44 at once, any more than your ears can attend two conversations in different rooms at once. Everything in wireless reconnaissance flows from this:

- To survey, a radio **hops**: it visits channels in turn, dwelling briefly on each.
- While it dwells elsewhere, it is deaf here. A fast hop finds loud networks and misses quiet ones.
- To capture one conversation completely, the radio must **lock** onto that channel and stay. While locked, every other channel goes dark to it.
- Two jobs at once means two radios. Serious survey rigs really do carry several.

> [!TIP]
> Access points beacon about every 102.4 milliseconds by default (the interval is 100 time units, and one time unit is 1024 microseconds). So a dwell of 250–400 ms per channel should catch two or three beacons from a normal access point, while a dwell near 100 ms is a gamble. Those numbers — from the reconnaissance skill — are just the beacon arithmetic of this paragraph.

---

## 7. How Wi-Fi devices meet: the association conversation
> **The big idea:** Wi-Fi's security is decided in the open, in the beacons, probes, association, and four-way handshake, before any data frame is protected.


This section walks the conversation the security skills assume you can already picture. Names first, in plain words:

- An **access point (AP)** is the radio that offers a network: usually the box wired into the building.
- A **station (STA)** is any client device: phone, laptop, sensor.
- The network's human name is its **SSID**.
- One radio on an AP has its own hardware address, the **BSSID** — in practice, that radio's MAC address. One box may host several BSSIDs.
- A set of APs sharing one SSID as one deployment is an **ESS**, an extended service set. Walking between its APs is meant to feel seamless.

```mermaid
flowchart LR
    A["7.1 · Beacons: the AP introduces itself"]
    B["7.2 · Probes: clients call out"]
    C["7.3 · Open System authentication"]
    D["7.3 · Association: the client attaches"]
    E["7.4 · The four-way handshake"]
    F["Encrypted data frames"]
    A --> B --> C --> D --> E --> F
```

### 7.1 Beacons: the network introduces itself, forever

Roughly ten times a second (every 102.4 ms by default), each AP radio broadcasts a **<mark>beacon</mark>**: a management frame saying, in effect, "I exist, my name is this, on this channel, and here is what I can do and what I demand."

The beacon carries capability and security claims in structured fields called information elements. The security heart of it is the **RSN element**, which lists the encryption and authentication methods the network offers. The overview skill's rule deserves its emphasis: **the RSN element in a real beacon is the truth; the label on the box is marketing.** A beacon is also, historically and by design, sent in cleartext and unauthenticated: anyone can read the offer, and anyone can copy it. Remember both halves of that sentence in Section 7.5.

### 7.2 Probes: clients call out for networks they remember

Clients are not silent while searching. A client sends **probe requests** asking, "is anyone here?", in two flavours:

- A **broadcast probe** asks for any network at all.
- A **directed probe** names a specific SSID — one the client remembers and hopes to find.

An AP that matches answers with a **probe response**, which is essentially a beacon addressed to the asker.

Directed probes have a privacy shadow: a device calling out names of networks it has joined is announcing places it has been. Modern phones have learned discretion — they randomise the address they probe from and mostly use broadcast probes — but older and simpler devices still recite their lists. The reconnaissance skill teaches reading this in aggregate, as a population fact, never as a way to follow a person. Hold that line; it is in the skill for legal as much as technical reasons.

A network may also hide its SSID by leaving the name blank in beacons. Honest verdict from the skills: this hides little. The name still appears in probe responses and association frames the moment a real client connects, and it forces every client to probe for the name by name, everywhere it goes — the leak above, made permanent by design.

### 7.3 Authentication and association: joining, in two steps

With a network found, a client joins in two steps whose names mislead almost everyone at first:

1. **Open System authentication.** Despite the grand name, in WPA2/WPA3 networks this step proves almost nothing. It is a two-frame formality: "may I proceed?" "You may." The real proof of identity comes later.
2. **Association.** The client and AP agree the client is now attached: capabilities are confirmed, an association ID is assigned, and the pair can exchange data frames — encrypted ones, once keys exist (next step).

So when a scanner shows a device as "connected", the precise meaning is *associated*. Whether it ever proved it holds the network's secret is a separate question, answered by the exchange that follows. The skills insist on recording which exchange actually completed, because conflating the two is how weak networks get reported as strong ones.

### 7.4 The four-way handshake, in concept

Here is the problem the handshake solves. A client and an AP share a secret in advance — in a home-style network, the Wi-Fi passphrase. They must now prove to each other that both hold it, agree on fresh encryption keys for this session, and do all of it in public, in front of listeners, without ever sending the secret itself.

The WPA2-Personal version works like this, in concept, with names kept only where they matter:

- Both sides can compute the same starting key (the **PMK**, pairwise master key) from the passphrase and the network name, using a slow, deliberate stretching process — in WPA2, the function PBKDF2 with HMAC-SHA1, run 4096 times. Slow is a feature: it taxes every guess.
- **Message 1:** the AP sends a fresh random value (a **nonce** — a number used once).
- **Message 2:** the client makes its own nonce, computes the session key from both nonces and the PMK, and sends back its nonce plus a **MIC** — a message integrity code, a cryptographic checksum — proving it could compute that key.
- **Message 3:** the AP, having verified the MIC, sends its own proof and delivers the group key used for broadcast traffic, encrypted under the new session key.
- **Message 4:** the client confirms. Both sides now encrypt data frames with fresh, per-session keys, and the opening conversation ends.

That traffic travels in frames called **<mark>EAPOL</mark>** frames — the carrier for this key conversation over the air.

> [!IMPORTANT]
> Now the security consequence, stated as plainly as the overview skill states it: **messages 1 and 2 alone can be enough for a listener to test passphrase guesses offline, at home, forever.** Each guess can be stretched, turned into a candidate key, and checked against the captured MIC. Nothing at the AP rate-limits a guess made in private. So on a WPA2-Personal network, the passphrase is not one control among many — after a capture, it is effectively the whole control, and its strength is the finding.

A related shortcut exists on some APs: the **PMKID**, an identifier derived from the PMK, which some APs hand over during the first exchange for roaming reasons. Where present, a listener may not even need a client to capture guessable material — the assessor's own association attempt can elicit it. Where absent, that is a negative result to record, not a failure of method. Both halves are in the skill; both halves belong in an honest report.

WPA3-Personal replaces this opening with **SAE** — Simultaneous Authentication of Equals — a password-authenticated key exchange. Its design goal answers the paragraph above directly: each password guess requires a live interaction with the AP, and a passive capture alone should not yield an offline guessing oracle. Transition mode — offering WPA2 and WPA3 together — re-opens the WPA2 path, which is why the skills always record *which mode was actually negotiated*, never just the headline "WPA3".

### 7.5 Management frames and why protection took so long

Beacons, probes, authentication, association, and their unhappy siblings — **deauthentication** and **disassociation** frames, which end a connection — are all **management frames**. Data frames got encryption from WPA2 onward. Management frames, for most of Wi-Fi's life, had neither encryption nor authentication.

The consequence is a sentence worth memorising: **anyone in range could write a polite note in the AP's handwriting saying "leave now", and clients obeyed it.** That forgery powered disruption attacks and, more usefully to an attacker, a way to force a client to reconnect — performing a fresh four-way handshake in front of the listener.

**Protected Management Frames (PMF)**, standardised as 802.11w, fix the forgery half: after keys exist, important management frames carry cryptographic proof. The skills read two flags in the RSN element:

| PMF state | Flags (plain reading) | Honest meaning |
|-----------|-----------------------|----------------|
| Absent | Not capable, not required | Forged deauth works; classic state |
| Capable / optional | Capable, not required | Only clients that negotiate PMF are protected — a mixed verdict, per client |
| Required | Capable and required | Clients that cannot do PMF cannot join; forgery is resisted |

Two limits the skills insist on, repeated here because they are the most over-claimed point in wireless reporting:

- PMF does not encrypt beacons, and it does not authenticate an AP *before* association. "PMF required, therefore an evil twin is impossible" is false. PMF raises the cost of disruption-assisted tricks; binding a network's identity is the job of SAE or of enterprise certificate checking, each in its own design.
- Frames from before key establishment still have limits. PMF protects the established conversation, not the whole management plane from frame one.

### 7.6 The three frame families, gathered in one place

Everything on the air is one of three types. Reconnaissance lives mostly in the first; the skills sort every observation by them.

| Type | What it does | Examples you now know |
|------|--------------|-----------------------|
| Management | Organises who is on which network | Beacon, probe, authentication, association, deauthentication |
| Control | Organises the airtime itself, frame by frame | RTS/CTS (asking and granting the floor), acknowledgements |
| Data | Carries the actual payload | Your traffic — encrypted after keys exist |

---

## 8. Adapters, monitor mode, and what a capture really is
> **The big idea:** A capture is evidence with conditions attached: one radio, one channel, one width, one spot, one dwell.


### 8.1 An adapter has modes, and the mode is the job

The radio in a laptop can work in different **modes**:

- **Managed mode** is normal life. The adapter joins one network, on one channel, and the hardware quietly throws away almost everything else it hears: other networks, other clients, management frames, damaged frames. The operating system receives tidy Ethernet-style frames, as if Wi-Fi were a cable.
- **<mark>Monitor mode</mark>** is the assessor's mode. The adapter joins nothing and transmits nothing by itself. It sits on one channel and hands *everything it can decode* up to the host, in Wi-Fi's own native frame format, management and control frames included.
- **AP mode** makes the adapter act as an access point. It matters for lab work, not for listening.

Monitor mode is often confused with the wired idea of promiscuous mode. They are cousins, not twins. A wired promiscuous capture sees every frame on its segment. A monitor-mode capture sees every frame **this radio, tuned to this channel, at this width, in this spot, above the noise, during this dwell** could decode. That mouthful is not pedantry. It is the difference between evidence and a guess, and the reconnaissance skill builds its whole method — dwell times, hop patterns, locked captures, repeat passes — on respecting it.

```diff
- Monitor mode hears everything on every channel
+ Monitor mode hears what one radio, on one channel, at one width, in one spot, could decode
```

### 8.2 Radiotap: the capture's lab notebook

A monitor-mode capture does not store bare frames. Each frame is preceded by a **<mark>radiotap header</mark>**: metadata the *driver* adds, which was never part of the over-the-air frame. It records things like:

| Radiotap field | What it tells the analyst |
|----------------|---------------------------|
| Channel and frequency | Which channel this frame was really heard on |
| Antenna signal (dBm) | RSSI for this frame, on this antenna |
| Antenna noise (dBm) | The noise floor at that moment, when reported |
| Rate / MCS | Which modulation trade the sender used |
| Timestamp | The adapter's clock when the frame arrived |
| Antenna index | Which antenna chain heard it |

> [!WARNING]
> Two disciplines follow. First, stripping radiotap destroys channel and location evidence; the skills keep it, always. Second, a field the driver does not supply is *absent*, not zero. A capture with no signal values is a capture whose driver stayed silent about signal — a limitation to write in the method notes, not a gap to fill with invented numbers.

### 8.3 Why chipset and driver are destiny

> [!WARNING]
> Not every adapter can do monitor mode, and marketing claims are not evidence. What decides it is the exact chipset revision and its driver: some combinations are reference-grade (the reconnaissance skill names long-standing examples in the Atheros and MediaTek families), some work only through out-of-tree drivers that kernel updates can break, and some built-in cards are constrained or refuse outright. The skill's rule, in teacher's words: **prove your exact adapter, in your exact machine, at home, before you trust a single frame from it on site.** An adapter that silently drops frames does not produce empty evidence. It produces confident, wrong evidence — the worst kind there is.

### 8.4 Reading a capture, at the level the skills assume

With monitor mode and radiotap understood, a capture file stops being a black box. The working habits the skills expect are few:

- Sort by frame type first: management tells you the network's claims; data tells you its life.
- Isolate one BSSID at a time in a busy airspace, or you will attribute one network's behaviour to its neighbour.
- Watch **sequence numbers**: each transmitter numbers its frames. Gaps in one transmitter's run usually mean your radio was tuned elsewhere when those frames flew — a hole you can prove, not a silence you may interpret.
- Watch the **retry flag**: many retransmissions from one device suggest contention, interference, or a device at the edge of coverage. An observation, the skill notes — not a verdict.

---

## 9. The other wireless families: same physics, different bargains
> **The big idea:** The other families are the same physics wearing different bargains — and the break is almost never in the wave.


Everything so far generalises. Each family below is the same wave physics, the same modulation idea, the same shared-medium problem — tuned to a different bargain among range, speed, power, and cost. Read them as variations, not new subjects.

### 9.1 Bluetooth and BLE: the 2.4 GHz neighbour

Bluetooth lives in the same 2.4 GHz ISM band as Wi-Fi, but slices it far thinner and never sits still. Bluetooth Low Energy (BLE) uses 40 channels of 2 MHz spacing; three of them — channels 37, 38, and 39, at 2402, 2426, and 2480 MHz — are the **advertising channels** where devices announce themselves, much as APs beacon. Bluetooth Classic uses 79 channels of 1 MHz and hops among them about 1600 times per second; connected BLE also hops, following its own channel map. Hopping is partly politeness (share the band) and partly resilience (a bad channel is visited briefly).

The security shape will feel familiar: devices advertise to anyone in range, then pair — Just Works, passkey, numeric comparison, or out-of-band — and the pairing model chosen decides whether the link is merely encrypted or actually authenticated. The Bluetooth skill's refrain mirrors this chapter's: the negotiated reality is the finding, never the version number on the box.

### 9.2 Zigbee, Z-Wave, and Thread: the mesh bargain

Home-automation meshes trade speed for battery life and self-healing paths: devices relay for each other, so no single link must reach far. Zigbee rides on IEEE 802.15.4 — in 2.4 GHz, channels numbered 11 to 26, deliberately interleaved with (and often squeezed between) Wi-Fi's 1/6/11. Z-Wave avoids that crowd entirely, using sub-GHz frequencies — for example 868.42 MHz in Europe and 908.42 MHz in North America — where longer wavelengths (about 35 and 33 cm) thread through buildings kindly.

Their security lesson is about **keys, not ciphers**. These networks commonly share one network key across the whole mesh, distributed by a coordinator at joining time. If the key's transport at that moment is weak — a well-known default key is the historical scandal — or one cheap node's copy is extracted from its memory, the whole mesh is compromised until rekeyed. The mesh skill's line is worth carrying: the cipher is rarely what breaks; the key lifecycle is.

### 9.3 LoRaWAN: whispers that travel for kilometres

LoRa aims the opposite way from Wi-Fi: absurdly low speed, absurdly long range, on sips of battery. It uses a chirp modulation — symbols drawn as tones sweeping up or down in frequency — which a receiver can dig out from *below* the noise floor, trading time for sensitivity. In Europe it works around 868 MHz, in North America around 915 MHz, under strict duty-cycle limits in many sub-bands: a device may only transmit a small fraction of the time.

LoRaWAN, the network layer above it, has real cryptography (AES-128, per-session keys, frame counters). So, exactly as with the meshes, its findings live in provisioning: devices activated with static keys and resetting counters, predictable join values, keys printed in example firmware. The SDR skill's posture governs all of it: receive-only by default; transmitting is a separate, legally weighted decision, taken in shielding, on owned devices, or not at all.

### 9.4 SDR: a radio made of software

A **software-defined radio (SDR)** moves the boundary: instead of fixed hardware that demodulates one family, a general radio front-end samples a slice of spectrum and software does the demodulating. One device can therefore *listen* to almost anything — weather sensors, tyre-pressure senders, pagers, LoRa, things with no name yet — through one pipeline: survey the spectrum, identify the signal, demodulate it, decode it, understand it.

That generality is why SDR is this branch's universal listening instrument, and why the skills surround it with the branch's strictest manners.

> [!CAUTION]
> **The gate:** Hearing is easy and usually harmless to the air. Transmitting is regulated everywhere, dangerous on protected frequencies, and never a casual next step.

### 9.5 GNSS: the signal that arrives weaker than noise

Satellite navigation deserves its own honest awe. GPS's main civil signal, L1, sits at 1575.42 MHz — a wavelength of about 19 cm. Its specified minimum received power at the surface is around −158.5 dBW, roughly 10⁻¹⁶ watts: *below* the thermal noise in its own bandwidth. Receivers recover it by correlation — matching the faint, known code pattern until it accumulates out of the hiss, the way your ear picks one familiar voice out of a crowd.

A receiver listens to several satellites, measures each code's arrival time, and solves for its three position coordinates plus its own clock error — four unknowns, so four satellites are the minimum.

The security moral is the starkest in this branch: the civil codes and message formats are public, the signal carries no proof of origin, and anything that correlates, slightly louder than the sky, is believed. Spoofing is therefore not a bug in a receiver. It is a property of the signal design — which is why the GNSS skill tests *resilience* (does the system notice, alarm, hold over?) inside shielded, cabled laboratory setups, and treats radiated experiments on these bands as a legal line, not a technical one.

### 9.6 The families, side by side

| Family | Typical home | Wavelength scale | Bargain it makes | Where its security usually breaks |
|--------|--------------|------------------|------------------|-----------------------------------|
| Wi-Fi | 2.4 / 5 / 6 GHz | 12.5 / 6 / 5 cm | Speed first | The opening conversation; legacy options |
| Bluetooth / BLE | 2.4 GHz | 12.5 cm | Convenience, low power | Pairing model negotiated down |
| Zigbee / Thread | 2.4 GHz (802.15.4) | 12.5 cm | Mesh, battery | Network-key transport and storage |
| Z-Wave | Sub-GHz, regional | about 33–35 cm | Mesh, wall penetration | Downgrade between security generations |
| LoRaWAN | Sub-GHz, regional | about 33–35 cm | Range, battery | Provisioning: static or leaked keys |
| GNSS | 1575.42 MHz (GPS L1) | about 19 cm | Global position and time | No authentication to break — trust by design |

One physics, six bargains, one recurring moral: **the break is almost never in the wave. It is in what the devices agreed to trust while speaking over it.**

---

## 10. Where to go from here
> **The big idea:** Reconnaissance first, the security map second, the specialists third — passive before active, evidence before claims.


You now hold the picture every wireless skill assumes:

- A signal is a wave: frequency, wavelength, power.
- Antennas trade current for waves at sizes physics sets.
- Modulation writes information onto the wave, trading speed against robustness, moment by moment.
- The medium is shared and observable, so anyone in range is on the doorstep — that is the discipline.
- Wi-Fi's meeting conversation — beacons, probes, association, the four-way handshake — is where its security is decided, in public, before a single data frame is protected.
- A capture is evidence with conditions attached: one radio, one channel, one width, one dwell.
- The other families are the same physics wearing different bargains.

From this front door, the branch opens in order:

1. **Reconnaissance first.** The [Wi-Fi Reconnaissance skill](../../Arsenal/wireless/offensive-wifi-recon/SKILL.md) turns Section 8 into a method: adapter proof, channel plans, dwell discipline, inventories.
2. **The map of Wi-Fi security.** The [Wi-Fi Security Overview skill](../../Arsenal/wireless/offensive-wifi/SKILL.md) classifies what your inventory found and routes each network to its specialist branch.
3. **The specialist branches**, each a skill: WPA2-PSK and the offline-guessing problem; WPA3-SAE and transition-mode downgrades; WPA-Enterprise and certificate validation; WPS enrolment; and evil-twin work — all under [Arsenal/wireless/](../../Arsenal/wireless/).
4. **The other families**, when your target speaks them: the Bluetooth, Zigbee/Z-Wave, LoRaWAN & SDR, and GNSS skills in the same directory — each now readable as a variation on this chapter.

Work them in that order, in a lab or on networks you own or are explicitly authorised to assess. Passive before active, evidence before claims, and the physics — as you can now see for yourself — underneath everything.

## Sources & further reading
> **The big idea:** The 802.11 standard family and the WPA3 specification are the primary sources behind this chapter's picture.


- IEEE 802.11 — the Wireless LAN standard family; the primary source for frames, channels, and PMF (802.11w).
- Wi-Fi Alliance, *WPA3 Specification* — SAE, H2E, and the 6 GHz security rules stated in Section 6.4.
- FCC Part 15 and ETSI EN 300 328 / EN 301 893 — the regulatory texts behind band plans and DFS.
- M. Vanhoef and E. Ronen, "Dragonblood" (IEEE S&P 2020) — the WPA3 transition-mode and side-channel research summarised in Section 7.4.
- M. Vanhoef and F. Piessens, "Key Reinstallation Attacks" (ACM CCS 2017) — KRACK, for handshake depth.
- J. Steube / hashcat project (2018) — the PMKID clientless capture disclosure of Section 7.4.
- Bluetooth SIG, *Bluetooth Core Specification* — BLE channel plan and pairing models of Section 9.1.
- LoRa Alliance, *LoRaWAN Specification* — the network layer summarised in Section 9.3.
- GPS Interface Specification (IS-GPS-200) — the L1 signal and received-power figures of Section 9.5.
- Radiotap project documentation (radiotap.org) — the capture metadata format of Section 8.2.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
