---
name: offensive-gps-gnss-spoofing
description: Test GNSS receivers for spoofing and jamming resilience in shielded, conducted lab setups: signal structure, meaconing and synthesized-signal spoofing with gps-sdr-sim, carry-off behaviour, receiver observables, and timing-system impact. Use when a receiver, timing appliance, or PNT-dependent system needs an authorized resilience assessment.
---
# GPS & GNSS Spoofing

A satellite navigation signal arrives at the surface of the Earth
weaker than the thermal noise around it, carrying no proof of who
sent it, and yet it decides where ships believe they are, when
mobile networks believe it is, and what timestamp a trade receives.
That combination - vanishingly weak, completely open, and trusted
by default - is the whole subject of this skill.

Spoofing is not a software bug in a receiver. It is a property of
the civil signal design: the codes are public, the navigation
message format is published, the satellites' orbits are published,
and any transmitter that reproduces the structure correctly, at
slightly higher power than the sky, will be believed. The tester's
job is therefore not to find a flaw in the usual sense. It is to
measure, in a laboratory where the experiment harms no one, how a
specific receiver behaves when the sky starts lying to it: does it
notice, does it alarm, does it hold over, does it jump, and what
does the system built on top of it do with a false position or a
false clock?

This skill treats that measurement as a discipline. It covers the
signal only as deeply as testing requires, the three spoofing
classes as the public research literature defines them, the one
open tool - gps-sdr-sim - that made synthesized spoofing a bench
technique rather than a state programme, and the laboratory method
that makes the work lawful: conducted (cabled) testing by default,
radiated testing only inside shielding, and a written legal basis
recorded before any transmitter is connected.

Read the Authorization & scope section as a gate, not as boilerplate.
Of all the skills in this library, this is the one where the gap
between a bench experiment and a criminal act is thinnest, because
the frequencies involved carry safety-of-life services and because
a signal that escapes the lab does not stay in the lab.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Focus | GNSS spoofing and jamming resilience of receivers and PNT-dependent systems |
| Primary band | GPS L1 at 1575.42 MHz; other civil bands and constellations as the receiver under test supports them |
| Default test mode | Conducted (cabled) through attenuators into a shielded enclosure; radiated only inside verified shielding |
| Reference generator | gps-sdr-sim (open source) driving an SDR transmitter, or a commercial GNSS simulator where available |
| Transmitters | HackRF One, bladeRF, USRP-class SDRs with a stable reference clock |
| Receiver side | Receiver under test plus an independent monitoring receiver and logging host |
| Core techniques | Jamming characterization, meaconing concepts, synthesized-signal spoofing, matched-power carry-off observation |
| Key observables | Position/velocity/time (PVT) solution, clock bias and drift, C/N0 per satellite, tracking status, receiver alarms and flags |
| Hard exclusions | No radiated transmission on GNSS bands outside shielding or explicit spectrum authorization; no testing against third-party receivers, vehicles, vessels, or aircraft in service |
| Prerequisites | SDR fundamentals, RF bench practice (attenuation, shielding, spectrum verification), and the general SDR method in the LoRaWAN/Sub-GHz skill |

Global Navigation Satellite Systems provide positioning, navigation,
and timing (PNT) from medium Earth orbit. Four global constellations
are operational - GPS (United States), Galileo (European Union),
GLONASS (Russia), and BeiDou (China) - alongside regional systems
such as QZSS and NavIC. A receiver listens to several satellites at
once, measures the arrival time of each satellite's ranging code
against its own clock, and solves for the three position coordinates
plus its own clock error. Four measurements are the minimum; modern
receivers track a dozen or more signals across constellations and
frequencies and solve a heavily over-determined problem.

Three facts about that arrangement drive everything in this skill:

- **The signals are extraordinarily weak.** GPS specifies a minimum
  received power for L1 C/A around -158.5 dBW at the surface -
  roughly 10^-16 watts - which sits below the thermal noise floor
  in the signal bandwidth. Receivers recover the signal by
  correlation gain against a known code. Anything that correlates
  wins, including a counterfeit, and a counterfeit generated a few
  metres away needs almost no power to be tens of decibels stronger
  than the sky.
- **The civil signals are unauthenticated by design.** The GPS L1
  C/A spreading codes, the navigation message structure, and the
  ephemeris format are published in open interface specifications
  so that any manufacturer can build a receiver. There is no secret
  a genuine satellite holds that a simulator cannot reproduce -
  which is precisely why legitimate GNSS simulators exist for
  factory testing, and why the same capability is a spoofing tool
  the moment it is aimed at someone else's receiver. Galileo's
  OSNMA, covered later, is the first civil exception, and it
  authenticates the navigation data, not the ranging code itself.
- **Timing is a product, not a side effect.** Many receivers exist
  to output time, not position: a 1PPS pulse and a disciplined
  oscillator that steer telecom base stations, power-grid phasor
  measurement units, and financial timestamping systems. Spoofing
  that moves only the clock - slowly, by nanoseconds - can matter
  more than spoofing that moves a position fix by kilometres, and
  it is harder for operators to notice.

The work divides into four questions, in order:

1. **Denial.** What does the receiver do when the signals disappear
   or drown in noise - jamming, in the broad sense? Does it alarm,
   hold over, free-run, or silently degrade?
2. **Deception, simple.** What happens when a complete, consistent,
   but false signal set appears at full strength - the classic
   synthesized-spoofing demonstration? Most receivers accept it
   immediately. That acceptance is a finding about the system design
   (no cross-checks), not a surprise about the receiver.
3. **Deception, gradual.** Can a matched-power signal capture the
   tracking loops and carry the solution away slowly - the carry-off
   attack from the University of Texas Radionavigation Laboratory's
   public research - without triggering the jumps and discontinuities
   that even simple monitors catch? This is the realistic adversary
   model and the hardest test to run well.
4. **System consequence.** Given whatever the receiver does, what
   does the dependent system do? A navigation display jumping is
   visible. A timing receiver steering a clock off by microseconds
   over an hour may be invisible until a post-incident review.

This skill works at proof-of-concept level inside a lab: prove that
this receiver, at this firmware version, in this configuration,
accepts a counterfeit fix, fails to alarm, or steers its clock -
and prove the defensive configuration that changes that outcome.
It never extends to radiating toward, or measuring against, any
receiver the tester does not own and is not authorized to test.

## When to use

Use this skill when any of the following are in scope:

- A product contains a GNSS receiver - vehicle tracker, drone,
  maritime or aviation-adjacent equipment, asset tracker, timing
  module - and its behaviour under false signals is part of a
  product evaluation or penetration test.
- A timing appliance or PNT-dependent system (telecom sync node,
  substation equipment, data-centre time source) needs its GNSS
  loss and GNSS deception behaviour characterized before deployment.
- A vendor claims spoofing detection, jamming detection, RAIM,
  OSNMA support, or multi-constellation resilience, and the claim
  needs verification against a controlled counterfeit signal.
- An incident review asks whether observed position or time
  anomalies are consistent with spoofing, and a lab reproduction
  against the same receiver model would settle the question.
- A defensive design needs a test oracle: the detection feature,
  holdover configuration, or cross-check logic is being built and
  needs a repeatable adversary to develop against.

When NOT to use this skill:

- **General SDR work** - spectrum survey method, demodulation of
  unknown signals, sub-GHz protocols, LoRaWAN - belongs to the
  LoRaWAN, Sub-GHz & SDR skill. This skill assumes that method and
  applies it to one signal family. If the signal is not GNSS, it is
  not this skill.
- **Timing attacks on protocols** - NTP manipulation, PTP attacks,
  timestamp forgery at the network layer - belong to the network
  and protocol skills covering those protocols. This skill is about
  the radio source of time, not the network distribution of it.
- **Receiver firmware exploitation** - parser bugs, NMEA/UBX
  interface flaws, update-mechanism attacks - is firmware and
  protocol testing that happens to involve a GNSS product. The RF
  deception here is a different discipline.
- **Any live-environment question.** If the test idea requires a
  real vessel, vehicle, aircraft, base station, or substation to be
  radiating or in service, the answer is no, and no reframing of
  the engagement changes that. Build the lab replica instead.
- **Military signals.** Encrypted military services (GPS P(Y)/M-code
  and equivalents) are out of scope entirely: not testable with
  civil tooling, and not a legitimate target for this library.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** This is the strictest authorization gate in the library, and it is strict because the law is. In most jurisdictions, transmitting on GNSS frequencies outside shielded conditions is unlawful regardless of intent or power level: the bands are allocated to radionavigation-satellite services, they carry safety-of-life users, and regulators treat deliberate interference with them as a serious offence - examples include the United States (Communications Act and 18 USC provisions applied to jamming devices, enforced by the FCC), the United Kingdom (Wireless Telegraphy Act 2006), and EU member states under their national implementations of the radio equipment and spectrum framework. This skill does not provide legal advice; it requires the engagement to obtain it, in writing, before work starts.

Non-negotiable rules for any work under this skill:

- **Conducted testing is the default.** The counterfeit signal
  travels by cable, through fixed and variable attenuators, into
  the receiver under test - ideally with the receiver inside a
  shielded enclosure as a second layer. A cabled path cannot
  interfere with anyone, and it gives the tester exact, repeatable
  control of the power the receiver sees.
- **Radiated testing only inside verified shielding.** If the
  receiver under test has an integral antenna and cannot be cabled,
  it goes inside a shielded box or Faraday enclosure whose isolation
  has been measured, with the transmitter inside the enclosure with
  it, at minimum power. Before every radiated session, verify with
  an independent receiver and spectrum measurement outside the
  enclosure that nothing measurable escapes.
- **Or explicit spectrum authorization.** The only alternative to
  shielding is a specific authorization from the national spectrum
  regulator for the test, its frequencies, power, place, and time -
  the route test ranges and some government programmes use. A client
  letter is not a spectrum authorization.
- **Record the legal basis in the scope.** The scope record below
  includes a field for the legal basis of transmission. If that
  field cannot be filled in, the engagement is receive-only:
  passive monitoring, receiver-log analysis, configuration review,
  and firmware-side assessment are still a complete engagement.
- **Never aim at the sky's users.** No test may be designed so that
  any receiver other than the receiver under test can hear the
  counterfeit signal. No testing near airports, ports, hospitals,
  or timing infrastructure in service, even "briefly" or "at low
  power" - low power is not low reach for a signal designed to be
  heard from orbit at -160 dBW.

| Field | What to record |
|---|---|
| Asset owner | Owner of the receiver(s) under test and of every dependent system used in the lab |
| Permission | Written authorization naming GNSS spoofing/jamming resilience testing explicitly |
| Legal basis | Shielded/conducted basis, or the spectrum authorization (issuer, reference, conditions) - recorded verbatim |
| Test mode | Conducted, shielded-radiated, or authorized-radiated, per test case |
| Containment | Enclosure model and measured isolation, attenuator chain values, minimum-power settings |
| Frequencies | Exact bands/constellations to be generated (e.g. GPS L1 C/A only) and those explicitly excluded |
| Power ceiling | Maximum power at the receiver port and at the enclosure boundary, with the measurement method |
| Receiver config | Receiver model, firmware, antenna arrangement, and every configuration under test |
| Excluded targets | Any receiver, vehicle, vessel, aircraft, or infrastructure not owned and not in the lab |
| Monitoring | Independent monitoring receiver and spectrum check used to prove containment, and who performs it |
| Time window | Agreed hours, with a named person able to halt transmission immediately |
| Stop conditions | Any signal detected outside containment, any unexpected receiver in range, any doubt at all - transmission stops first, questions after |

If any of the legal basis, containment, or power-ceiling fields is
unresolved, do not transmit. Escalate to the engagement owner; a
receive-only GNSS assessment (log analysis, configuration review,
detection-capability review on recorded data) is the fallback, and
it is a legitimate deliverable, not a failed engagement.

## Workflow

```mermaid
flowchart LR
    A["1 · Scope and legal basis"] --> B["2 · Bench construction"] --> C["3 · Baseline under truth"] --> D["4 · Denial characterization"] --> E["5 · Simple spoofing validation"] --> F["6 · Gradual takeover observation"] --> G["7 · Defence validation"] --> H["8 · Reporting and teardown"]
```

1. **Scope and legal basis.** Complete the authorization record
   above before any equipment is powered. Decide per test case
   whether it is conducted, shielded-radiated, or not run at all.
   Record the receiver under test (model, hardware revision,
   firmware version, configuration export) and photograph the bench.

2. **Bench construction.** Build the conducted path: signal source
   (SDR running a generated file, or a commercial simulator) ->
   fixed attenuator -> variable attenuator -> DC block / bias-tee
   handling as the receiver's antenna port requires -> receiver
   under test inside the shielded enclosure. Add a power splitter
   tap to a monitoring receiver and, where the setup allows, a
   spectrum analyser view of the combined signal. Terminate every
   unused port. Record the full chain with values; the attenuation
   arithmetic is part of the evidence.

3. **Baseline under truth.** Before any deception, record the
   receiver's behaviour under genuine signals (fed from an outdoor
   antenna through the same cabled path via a GNSS repeater in
   receive-only configuration where lawful, or from a simulator
   playing a truthful scenario) and under no signal. Capture at
   least: time to first fix, satellites tracked, C/N0 per satellite,
   PVT output, clock bias/drift if reported, and every status flag
   the receiver exposes. Most spoofing findings are deltas from
   this baseline; without it, there is nothing to compare.

4. **Denial characterization.** With the signal path attenuated to
   nothing, and then with a noise source raised in controlled steps
   (conducted only), record loss-of-lock behaviour, alarm timing,
   holdover entry, and recovery behaviour when truth returns. This
   is the jamming-resilience result, and for many systems it is the
   most operationally important one.

5. **Simple spoofing validation.** Generate a static synthesized
   scenario with gps-sdr-sim (or the simulator) at a location far
   from the true one. Feed it conducted, at a power comparable to
   genuine signals, then stepped up. Record whether and when the
   receiver adopts the false fix, what it reports during transition,
   and whether any flag, alarm, or consistency check fires. Repeat
   for a false-time scenario: correct position, shifted clock.

6. **Gradual takeover observation.** Where the engagement calls for
   the realistic adversary model, run the matched-power carry-off
   procedure described in the deep dive: align the counterfeit with
   the genuine signals, raise power slowly, then drag position or
   time away at a controlled rate. Record the fastest drag rate the
   receiver follows without alarm and the observables that move
   first. This phase is conducted-only without exception.

7. **Defence validation.** Enable or apply the defensive
   configuration under evaluation - multi-constellation and
   multi-frequency tracking, RAIM settings, signal-quality
   monitoring, OSNMA where the receiver supports it, antenna and
   holdover configuration - and repeat phases 4-6 unchanged. The
   deliverable is the comparison, not either run alone.

8. **Reporting and teardown.** Write findings on the
   Evidence -> Finding -> Path chain (see Evidence & reporting).
   Destroy generated scenario files per the engagement's data
   handling if required, restore the receiver's production
   configuration, re-verify containment equipment, and file the
   bench record with the report.

## Techniques

### Jamming characterization (denial)

Raising the noise floor in-band until the receiver can no longer
track. Conducted, this is a calibrated measurement: noise power at
the receiver port versus C/N0 degradation, tracking loss, and
reacquisition time. The finding is quantitative - the interference
level at which this receiver loses lock, how it announces that loss
(or fails to), and how its holdover behaves - not a demonstration
that jamming "works", which has been known for decades.

### Meaconing (record and rebroadcast)

Receiving genuine GNSS signals at one place and time and
rebroadcasting them elsewhere or later, so receivers compute the
position and time of the recording point. Meaconing needs no signal
synthesis and defeats no cryptography, because the signals are
genuine - only displaced. In the lab it is reproduced conducted,
with recorded IQ played back through the same attenuator chain, to
test whether a receiver or system has any defence against genuine-
but-wrong signals (cross-checks, motion plausibility, time sanity).

### Synthesized-signal spoofing

Generating a complete counterfeit constellation from ephemeris data
and a chosen position/time trajectory - the gps-sdr-sim method.
The counterfeit is fully consistent: correct codes, correct
navigation messages, correct relative Doppler and delays for the
claimed position. This is the standard bench adversary and the one
this skill's tooling section supports in detail.

### Matched-power gradual takeover (carry-off)

The refined synthesized attack from the Radionavigation Laboratory's
public work: the counterfeit signals are first aligned in code phase
and Doppler with the genuine ones at matched power, tracking loops
are captured as power is raised slightly, the genuine signal is
nulled or left behind, and the solution is then dragged away slowly
enough to stay inside the receiver's dynamics and sanity checks.
The lab value is measuring drag-rate tolerance and which observable
betrays the attack first.

### Time spoofing

Any of the above aimed at the clock rather than the map: a static
position with a shifted or slowly drifting time. For timing
receivers this is the primary case, and the observables are clock
bias, drift, 1PPS offset against an independent reference, and the
dependent system's steering behaviour.

### Receiver-configuration abuse (non-RF)

Adjacent and in scope for the assessment report: receivers that
accept configuration over unauthenticated interfaces, that output
trust decisions downstream without integrity protection, or whose
"spoofing detected" flag exists but is never wired to anything.
These are found by configuration review in phase 2, not by radio.

## Deep dive: GNSS signal essentials for testers

### GPS L1 C/A, at the depth testing needs

GPS L1 is centred at 1575.42 MHz. The civil signal a consumer or
timing receiver tracks there, L1 C/A, has three layers:

- **Carrier.** 1575.42 MHz, right-hand circularly polarized. The
  frequency is 154 times the 10.23 MHz fundamental clock of the GPS
  system design - a fact that matters when choosing SDR clocks and
  understanding why frequency accuracy dominates spoofer design.
- **Ranging code.** Each satellite transmits a unique Coarse/
  Acquisition (C/A) code: a 1,023-chip Gold code (a PRN sequence,
  one per satellite) clocked at 1.023 Mchips/s, repeating every
  1 millisecond. The receiver correlates the incoming stream against
  local replicas of every PRN; correlation peaks identify which
  satellites are present and, from code phase, the signal's travel
  time - the pseudorange. Correlation is also the receiver's only
  real filter: anything carrying the right code at the right phase
  is, to the correlator, that satellite.
- **Navigation message.** A 50 bit/s data stream modulates the code,
  organized in 30-second frames of five subframes. Subframes 1-3
  carry the transmitting satellite's clock correction and ephemeris
  (its precise orbit); subframes 4-5 carry almanac and system data.
  A receiver needs at least subframes 1-3 - 30 seconds of clean
  reception - before a satellite's ephemeris supports a first fix,
  which is why cold-start time to first fix is measured in tens of
  seconds and why a spoofer must transmit well-formed, current
  ephemeris data, not just codes.

Pseudorange from code phase is precise to metres; carrier-phase
tracking refines it further. The navigation solution then solves
four unknowns (x, y, z, receiver clock bias) from four or more
pseudoranges. Two consequences for testers:

- A counterfeit needs internal consistency across all of these
  layers at once - code, data, relative timing between satellites -
  which is exactly what a real simulator (or gps-sdr-sim) computes
  and what a naive single-PRN replay lacks.
- The receiver clock is part of the solution, so position and time
  spoofing are the same attack seen from two sides. Shifting every
  pseudorange equally moves the clock and leaves the position;
  shifting them differentially moves the position.

Other GPS signals exist - L1C, L2C, and L5 (1176.45 MHz) civil
signals, the L2 P(Y) and M-code military signals - and modern
receivers increasingly track L5 for its higher chipping rate,
stronger signal, and better multipath behaviour. For testing, what
matters is which signals the receiver under test actually uses in
its solution; a receiver that solves on L1 C/A alone is fully
addressed by an L1-only counterfeit, while a dual-frequency
receiver forces the counterfeit to be consistent across bands or
exposes the inconsistency - if its firmware bothers to check.

Signal strength deserves one more statement, because it is the
physical root of the whole problem. The specified minimum received
power for L1 C/A is about -158.5 dBW; typical open-sky reception is
only a few decibels above that. A bench transmitter delivering even
-120 dBm at a receiver port is therefore shouting roughly 40 dB
above the sky. Power discipline in the lab - attenuation arithmetic,
minimum necessary levels - is not pedantry; it is what keeps a
bench signal a bench signal, and it is why the workflow insists on
matched-power work rather than brute force.

### The other constellations, honestly

- **Galileo (EU).** Open Service on E1 (1575.42 MHz, shared with
  GPS L1) and E5a/E5b (1176.45 / 1207.14 MHz). E1 uses a CBOC
  modulation and a memory-code structure more complex than C/A, but
  the Open Service codes and message (I/NAV, F/NAV) are equally
  public and equally unauthenticated at the ranging layer. Galileo's
  distinction is OSNMA (below): navigation-data authentication
  layered onto E1-B I/NAV. For a tester, a Galileo-capable receiver
  under test widens the counterfeit problem - a GPS-only counterfeit
  against a receiver solving on both constellations creates a
  cross-constellation inconsistency that good firmware can catch.
- **GLONASS (Russia).** Historically FDMA: each satellite on its own
  frequency around 1602 MHz (L1) and 1246 MHz (L2), spaced 562.5 kHz,
  with a common 511-chip code at 0.511 Mchips/s; newer satellites add
  CDMA signals (L3OC and others). The FDMA structure makes full
  GLONASS synthesis a different generator problem from GPS, and open
  tooling concentrates on GPS (and increasingly Galileo/BeiDou via
  other projects). In most lab engagements GLONASS appears as a
  diversity input whose presence or absence during a GPS-only
  counterfeit is itself an observable.
- **BeiDou (China).** B1I at 1561.098 MHz and B1C at 1575.42 MHz,
  B2a at 1176.45 MHz, with published open-service specifications.
  Same structural story: public codes, public message, no ranging
  authentication on the open services.
- **Regional systems.** QZSS (Japan) deliberately mirrors GPS
  frequencies for augmentation over East Asia and Oceania; NavIC
  (India) operates on L5 and S-band. They matter to a test when the
  receiver under test uses them, and not before.

The honest summary for reports: no civil open service authenticates
its ranging code; one (Galileo) now authenticates its navigation
data; and multi-constellation diversity helps only when receiver
firmware actively cross-checks constellations instead of simply
pooling every measurement into one solution - pooling without
checking gives the spoofer more channels to lie on, not fewer.

### Acquisition, tracking, and where the receiver is soft

A receiver's life has three states, and spoofing interacts with
each differently:

- **Acquisition** is a search over PRN, code phase, and Doppler: the
  receiver correlates across a grid and declares a satellite found
  where correlation peaks. Acquisition thresholds are deliberately
  sensitive - the receiver is designed to find signals at the edge
  of noise - which makes a counterfeit at even modest power the
  loudest, easiest thing in the search space. A receiver that loses
  lock and reacquires in the presence of a strong counterfeit will
  almost always reacquire onto the counterfeit.
- **Tracking** uses two loops per channel: a delay-locked loop
  (DLL) keeps the local code replica aligned to the incoming code
  phase, and a phase/frequency-locked loop (PLL/FLL) tracks carrier
  phase and Doppler. Tracking is where carry-off lives: the loops
  follow gradual change by design, because real satellites and real
  receivers move gradually. A counterfeit that starts aligned with
  the genuine signal and moves slowly is, to the loops, just a
  signal behaving slightly oddly - well inside their design envelope.
- **Solution** takes pseudoranges and ephemerides and computes PVT,
  typically with least squares and, in better receivers, integrity
  logic (RAIM and friends) that looks for a measurement that
  disagrees with the consensus. Solution-level checks are the
  receiver's last line, and the only one that can catch a fully
  consistent counterfeit set - by noticing it disagrees with
  something else: the other constellation, the inertial sensors,
  the clock's own physics, or reality as reported by the operator.

A test report that names which state a finding belongs to is worth
more than one that says "the receiver was spoofed". "Reacquires
onto a counterfeit within 4 seconds of signal restoration, with no
alarm" and "tracks a 5 m/s carry-off without a RAIM exclusion" are
different findings with different fixes.

### Why civil signals are unauthenticated - and the limits of fixing it

This was a design choice, not an oversight discovered later. GPS was
built as a military system whose civil signal was a by-product:
deliberately open so receiver manufacture would be cheap and
universal, with authenticity provided - for those who needed it -
by the encrypted military signal. Civil aviation, maritime, and
timing users then built safety- and money-critical systems on the
open signal because it was there, free, and superb. Retrofitting
authentication is hard for structural reasons a tester should be
able to state:

- Authenticating the ranging code (spreading-code encryption or
  watermarking) breaks every legacy receiver that does not hold the
  key or the verification logic.
- Authenticating only the navigation data (the OSNMA approach)
  proves the ephemeris came from the system operator, but a
  spoofer can still replay genuine data with manipulated delays -
  which is why OSNMA raises the bar (it defeats naive synthesis
  from stale or fabricated ephemeris and enables cross-checks)
  without ending the problem.
- Any one-way broadcast authentication faces the delay problem:
  a receiver must be sure data was not recorded and replayed
  later, which is why OSNMA uses a TESLA-style delayed-key-disclosure
  chain and a loose time-synchronization requirement rather than
  ordinary signatures on every message.

## Deep dive: Spoofing classes in detail

### Jamming versus spoofing - keep the words separate

Reports that blur these lose credibility with any informed reader.
**Jamming** is denial: energy in-band that prevents tracking. The
receiver knows it has lost the sky (or should - failure to announce
loss is itself a finding). **Spoofing** is deception: structured,
plausible signals that produce a wrong answer the receiver believes.
The defences differ, the legal exposure differs, and the system
consequences differ: jamming tends to trigger fallback procedures;
spoofing defeats them by never announcing a problem. Meaconing sits
between the families - deception achieved with genuine signals.

### Meaconing in the lab

A meaconing chain is conceptually simple: a receive antenna at a
known point, amplification, and re-radiation (in the lab: playback
of a recorded IQ capture through the conducted chain). The victim
solves for the recording antenna's position and the recording time's
clock, offset by the chain delay. Lab uses:

- Testing whether a moving platform's plausibility checks (speed,
  acceleration, position-versus-route) catch an instantaneous
  teleport to the recorded point.
- Testing time consumers against genuine-but-stale time.
- Regression-testing detection logic against the hardest input
  class: signals that pass every signal-level check because they
  are real signals.

The limits are equally instructive: the meaconed position is fixed
to the recording site, the delay is hard to hide from a receiver
that sanity-checks clock bias, and simultaneous meaconing of
multiple constellations with consistent delays is a substantial
engineering exercise - which is why synthesized spoofing, not
meaconing, is the standard bench adversary.

### Synthesized spoofing and gps-sdr-sim

A synthesized spoofer computes the signal a constellation would
produce at a claimed position and time: for each satellite above the
horizon at that place and moment, the correct code, Doppler shift,
code phase, navigation data, and relative power, summed into one
baseband stream. gps-sdr-sim, by Takuji Ebinuma, is the reference
open implementation for GPS L1 C/A and the tool that moved this
from classified programmes and commercial simulators (which do the
same thing legitimately for manufacturing test) onto any bench.

How it works, from the project's own documentation:

- **Input 1 - ephemeris.** A GPS broadcast ephemeris file in RINEX
  navigation format (the daily `brdc` file, a merge of the day's
  station navigation files) tells the generator where the satellites
  actually are. The public archive is NASA's CDDIS (access now
  requires free registration). The ephemeris must correspond to the
  scenario time; the generator selects the ephemeris epoch from the
  file, or the time the user specifies.
- **Input 2 - the claimed trajectory.** Either a static location
  (latitude/longitude/height with `-l`, or ECEF coordinates with
  `-c`), or a dynamic trajectory: a CSV of ECEF positions sampled at
  10 Hz (`-u`), a CSV of latitude/longitude/height at 10 Hz (`-x`),
  or an NMEA GGA stream (`-g`). Dynamic scenarios are limited in
  duration by the build's `USER_MOTION_SIZE` (300 seconds by default
  in the documented options); static scenarios can run far longer
  (documented maximum 86,400 seconds).
- **Input 3 - time.** `-t` sets the scenario start time
  (`YYYY/MM/DD,hh:mm:ss`); `-T` additionally overwrites the
  ephemeris TOC/TOE to the scenario start time, the standard trick
  for reusing a recent ephemeris file for a scenario dated "now".
- **Output.** An IQ sample file (default `gpssim.bin`) at the chosen
  sampling frequency (`-s`, default 2,600,000 Hz) and sample format
  (`-b`: 1, 8, or 16 bits; default 16). Format choice is dictated by
  the transmitter: bladeRF and ADALM-Pluto tooling expects signed
  16-bit IQ pairs, while `hackrf_transfer` works with signed 8-bit
  samples - generating at the wrong depth produces a file the player
  either rejects or plays as noise. `-o -` writes to stdout for
  piping. Options `-i` (disable ionospheric delay, for spacecraft
  scenarios), `-p` (hold power constant instead of modelling path
  loss), and `-v` (verbose channel detail) complete the documented
  set in current versions.

The generator is only half the chain: the IQ file is played through
an SDR transmitter tuned to 1575.42 MHz - in this skill, into the
conducted chain, never into an antenna outside shielding. The
project documents playback paths for bladeRF (its `player`
utilities), HackRF (`hackrf_transfer`), USRP (a UHD Python player),
and ADALM-Pluto. Exact commands are in the Tooling section.

What gps-sdr-sim does not do is equally important for honest
reporting: it generates GPS L1 C/A only (single constellation,
single frequency), with no OSNMA, no L5, and no automatic power
alignment against live signals - carry-off alignment is an
operator procedure built around it, not a feature of it. A finding
that says "spoofed with gps-sdr-sim" therefore means specifically
an L1 C/A synthesized counterfeit, and a receiver that resists it
by requiring Galileo or L5 consistency has been tested against
exactly the adversary that result claims - no more.

### Matched-power carry-off, as published

The technique that separates a demonstration from an adversary
model comes from Todd Humphreys' Radionavigation Laboratory at the
University of Texas at Austin, in a line of public work running from
the late 2000s through the laboratory's well-documented receiver-
spoofer designs and the 2013 demonstration in which the laboratory's
spoofer diverted the superyacht *White Rose of Drachs* in the
Mediterranean without triggering its alarms (conducted with the
vessel's cooperation and widely reported). The published structure
of a sophisticated carry-off:

1. **Reconnoitre.** The spoofer first acts as a receiver at (or
   near) the victim, learning exactly which satellites the victim
   sees, at what code phases, Dopplers, and data-bit boundaries.
2. **Align.** Counterfeit signals are generated aligned to the
   genuine ones in code phase (within a fraction of a chip) and
   Doppler, initially at or below genuine power, so the victim's
   correlators see one merged signal rather than two competing ones.
3. **Capture.** Counterfeit power is raised gradually - on the order
   of a decibel or two above genuine - so the tracking loops settle
   onto the counterfeit correlation peak as the peaks separate.
4. **Null or abandon the genuine.** In the laboratory's designs, the
   genuine signal can be suppressed with a nulling transmission;
   in simpler variants the counterfeit simply walks away from it.
5. **Carry off.** The counterfeit code phases are then dragged,
   slowly, so the victim's solved position (or clock) follows a
   false trajectory at a rate chosen to stay inside the victim's
   expected dynamics - metres per second for a vessel, far slower
   for a clock.

The defensive lesson the laboratory itself drew, and which this
skill's defence sections follow: power monitoring alone does not
stop a matched-power attack (the excess is a decibel, not forty),
single-antenna civil receivers have no angle-of-arrival defence,
and the practical mitigations are cross-checks - vestigial-signal
monitoring, multi-element antennas (CRPA) where justified, inertial
and independent-sensor fusion, data authentication such as OSNMA,
and solution-level sanity logic. In the lab, reproducing even a
simplified carry-off (steps 2, 3, and 5 with a signal generator and
a second receiver providing alignment data) converts "resistant to
spoofing" from a brochure claim into a measured drag rate.

## Deep dive: Laboratory methodology

### Conducted versus radiated, decided properly

| Property | Conducted (cabled) | Radiated (in enclosure) | Radiated (open) |
|---|---|---|---|
| Legality | Lawful as a bench measurement; no emission leaves the cable | Lawful if enclosure isolation is verified; nothing measurable escapes | Requires explicit spectrum authorization; otherwise unlawful in most jurisdictions |
| Power control | Exact: attenuator arithmetic sets power at the port | Approximate: antenna coupling varies with placement | Poor and irrelevant - do not do it |
| Repeatability | High - same chain, same numbers | Moderate - fix antenna geometry rigidly | Not applicable |
| Receivers testable | Any with an antenna port or a coupler/injection point | Integral-antenna devices (phones, sealed trackers) | Not applicable |
| This skill's status | **Default for all phases** | Permitted inside verified shielding only | **Prohibited** without regulator authorization |

Practical conducted-chain notes from bench practice:

- **Attenuation budget.** A typical SDR transmitter output near
  0 dBm must reach a receiver port at roughly -130 dBm to imitate
  the sky: that is about 130 dB of attenuation, split between fixed
  pads and a step/variable attenuator for adjustment. Verify the
  arithmetic with a power meter or spectrum analyser at the port
  before connecting the receiver; a receiver front end can be
  damaged by a bench mistake that the sky could never make.
- **Antenna-port realities.** Many receivers feed antenna power
  (bias, commonly 3-5 V) up the coax for an active antenna. The
  chain needs a DC block or a bias arrangement the receiver tolerates,
  and the receiver's antenna-fault detection (open/short sensing)
  may alarm on a cabled feed - record that behaviour rather than
  defeating it silently; it is part of the product's real posture.
- **Combining truth and counterfeit.** Carry-off and transition
  tests need genuine and counterfeit signals summed at controlled
  relative power: a resistive or hybrid combiner after two
  independently attenuated arms, each arm measurable in isolation.
  Build and calibrate both arms before the receiver is connected.
- **Shielding verification.** An enclosure's datasheet isolation is
  a claim about a new, empty box with its door sealed correctly.
  Verify the actual setup - transmitter running the actual test
  file - with a monitoring receiver and a near-field probe outside
  the enclosure, and log the result for every session. Gaskets age,
  feed-throughs leak, and an unfiltered USB cable through the wall
  is an antenna.

### Receiver-under-test configuration

Test the receiver as it ships, then as it is defended, and record
both configurations completely:

- Firmware version, configuration export, enabled constellations
  and frequencies, update rate, dynamic model (stationary,
  pedestrian, automotive, maritime, airborne) - the dynamic model
  sets the plausibility limits a carry-off must respect, so it is
  a test parameter, not a detail.
- Integrity settings: RAIM on/off and its thresholds, any
  spoofing/jamming indicator settings, SBAS usage, RTK/PPP modes
  (correction inputs are another trust path; note them even when
  out of scope).
- Output recording: log the receiver's native protocol (for example
  u-blox UBX or Trimble messages) in addition to NMEA - NMEA alone
  discards exactly the observables (per-satellite C/N0, tracking
  state, clock bias, integrity flags) that spoofing analysis lives
  on. Time-stamp logs against an independent clock.
- The independent witness: a second receiver, on genuine signals
  outside the enclosure, logging the same epoch. Every "the counterfeit
  said X while truth was Y" claim in the report rests on this pairing.

### Safety and housekeeping

- One named person owns the transmitter enable for each session;
  the SDR is disconnected or terminated when unattended.
- Keep a session log: file generated, hash, chain values, power at
  port, start/stop times, containment check result. If a result is
  ever questioned - by the client, a regulator, or an incident
  review - this log is the difference between a laboratory and a
  story.
- Generated IQ files are inert on disk but are, in effect, loaded
  weapons for any SDR. Store and dispose of them per the
  engagement's data-handling rules, and never email one to a
  colleague "to try".

## Deep dive: Receiver effects and observables

What to watch, in the order it usually moves during an attack:

- **C/N0 anomalies.** Carrier-to-noise-density per satellite is the
  cheapest spoofing observable. Signatures: many satellites rising
  together to suspiciously uniform values (a single transmitter's
  power control, not the sky's varied geometry), C/N0 inconsistent
  with reported elevation, or a step change at takeover. A simple
  synthesized attack at bench power is blatant here; a matched-power
  carry-off is designed to be quiet here - which is why C/N0 is a
  detector for simple attacks and merely a clue for good ones.
- **Automatic gain control (AGC) behaviour.** Where the receiver
  exposes AGC or jamming indicators (u-blox, for example, reports
  jamming state and a CW interference suppression indicator), a
  rising noise floor or a strong in-band signal moves them before
  the solution moves. Record them during both jamming and spoofing
  phases; a receiver whose AGC screams while its solution calmly
  walks away has a monitoring-integration finding.
- **Position and velocity jumps.** Instantaneous adoption of a false
  static fix teleports the solution - hundreds of metres to
  thousands of kilometres in one epoch. Any system that accepts a
  teleport from a moving platform without a plausibility objection
  has a system-level finding independent of the receiver.
- **Clock bias and drift.** Time spoofing shows as clock-bias steps
  or a drift rate inconsistent with the receiver's oscillator class.
  A temperature-compensated oscillator does not drift microseconds
  per hour; a solution claiming it did is claiming an attack or a
  fault, and the receiver should say so.
- **Satellite-set discontinuities.** Satellites appearing or
  vanishing in groups, PRNs tracked that should be below the horizon
  at the claimed position, or geometry (DOP) that does not match the
  claimed location's sky - all visible in native-protocol logs, all
  invisible in a position-only feed.
- **Loss-of-lock and reacquisition behaviour.** Under jamming: time
  to declare loss, behaviour of the 1PPS output during loss (held,
  free-run, stopped, or - worst - continuing as if locked), and
  reacquisition target when signal returns. Under spoofing: whether
  reacquisition after a forced loss lands on truth or counterfeit
  at equal power says a great deal about acquisition thresholds.
- **Flag honesty.** Many receivers compute the right suspicions and
  report them on a flag nobody reads. The observable that matters
  for the report is end-to-end: does the *system* - display, alarm,
  downstream consumer - change behaviour when the flag sets?

## Deep dive: Documented incidents, at the level public reporting supports

Incident history justifies the work; it must be cited with the
same care as any other evidence. State what public reporting
establishes, attribute it, and do not decorate it.

- **Black Sea, June 2017.** The master of a vessel near
  Novorossiysk reported to the U.S. Coast Guard Navigation Center
  that the vessel's GPS showed its position at an inland airport -
  Gelendzhik Airport, roughly 32 km from the vessel's true position -
  and that more than 20 nearby vessels showed the same false
  position. The U.S. Maritime Administration issued advisories
  (2017-005A and follow-ups) noting GPS interference in the area.
  Public reporting establishes the event and its multi-vessel
  character; formal public attribution was not made, and a careful
  report says exactly that.
- **C4ADS, "Above Us Only Stars" (2019).** The Washington-based
  nonprofit C4ADS published a year-long investigation (data from
  February 2016 to November 2018) using public AIS data and other
  open sources. Its headline findings: 9,883 suspected GNSS spoofing
  instances across 10 locations in and around Russia, Crimea, and
  Syria, affecting 1,311 civilian vessel navigation systems; patterns
  consistent with facility protection; and a correlation between
  spoofing events and the movements of the Russian head of state,
  which the authors assess as VIP protection, with Todd Humphreys
  among the study's contributors. The report's method - inferring
  spoofing from AIS position anomalies at scale - is itself a
  detection lesson: the anomalies were visible in public data to
  anyone who looked systematically.
- **Aviation interference, eastern Mediterranean and Baltic,
  2023-2024.** Through 2023 and 2024, aviation authorities and
  industry monitoring (including EASA bulletins and operator
  reporting aggregated by services such as GPSWise and the OPSGROUP
  community) documented a sharp rise in GNSS jamming and spoofing
  affecting civil aviation in the eastern Mediterranean (around
  Israel, Lebanon, Cyprus, and Egypt) and in the Baltic region
  (around Kaliningrad, affecting traffic over the Baltic states and
  the Gulf of Finland). Reported effects in public sources include
  false position indications, spurious terrain and clock anomalies,
  and in the Baltic case the suspension in April 2024 of flights to
  Tartu, Estonia, whose approaches depended on GNSS, until
  alternative procedures were arranged. The careful generality is
  deliberate: specific cockpit-level details vary by report, and
  this skill cites the phenomenon and its operational consequence -
  spoofing reached scheduled civil aviation as a routine operational
  hazard - rather than any single flight's story.
- **The laboratory demonstrations.** The 2013 *White Rose of Drachs*
  carry-off (above) and the Radionavigation Laboratory's earlier
  work remain the canonical proof that civil receivers, including
  professional maritime equipment, can be captured gradually without
  alarming. They were authorized, cooperative demonstrations - the
  model for how this skill's own work must be framed.

The pattern across all four: none of these required breaking any
cryptography, because there is none to break on the civil ranging
signals. That sentence, sourced this way, is the strongest scope
justification a GNSS resilience engagement can carry.

## Deep dive: Timing-infrastructure impact

A large share of GNSS receivers never move and never navigate.
They sit in racks and output time. Testing them means testing the
systems that eat their time:

- **Telecom synchronization.** LTE and 5G TDD networks require base
  stations aligned in phase - commonly cited requirements are on
  the order of ±1.5 microseconds for TDD phase synchronization -
  typically delivered by GNSS-disciplined clocks, often with PTP as
  distribution or backup. A timing receiver carried off slowly can
  push cells out of alignment, degrading capacity and causing
  interference between cells, with symptoms that look like radio
  faults rather than a time attack. In the lab, the observable is
  the 1PPS and 10 MHz outputs against an independent reference
  (a rubidium or a second, differently-sourced disciplined clock),
  measured with a time-interval counter or a good oscilloscope -
  never the receiver's own reported offset alone.
- **Power grid.** Phasor measurement units (PMUs) timestamp voltage
  and current phasors against GNSS time to compare phase angles
  across a grid; microsecond-class errors translate directly into
  phase-angle error (at 50 Hz, 1 microsecond is 0.018 degrees) and
  corrupt wide-area monitoring and some protection-adjacent
  analytics. Grid codes and utility practice increasingly require
  holdover and alternative time sources for exactly this reason;
  the lab test is whether the specific device alarms and holds
  over, or steers obediently.
- **Financial timestamping.** Regulatory regimes such as MiFID II
  require business clocks traceable to UTC with accuracies from
  100 microseconds (high-frequency trading) to 1 millisecond,
  depending on activity. GNSS is a common UTC source. A spoofed or
  jammed source that is silently believed is a compliance breach
  manufactured by radio; one that alarms and fails over is a
  control working. The assessment language should use the client's
  own regulatory accuracy budget as the pass/fail line.
- **The common thread.** Timing victims share three properties the
  report should test for: a single GNSS source trusted without
  cross-check, steering loops slow enough to follow a patient
  carry-off exactly because they are designed to ignore noise, and
  holdover oscillators whose quality decides how long the system
  can coast on truth after the sky is lost. Holdover is a purchasable,
  testable property - OCXO, rubidium, and chip-scale atomic clocks
  differ by orders of magnitude in coast time - and "we have
  holdover" without a measured drift curve is a claim, not a control.

## Deep dive: Detection and defence in depth

No single civil defence stops a determined spoofer; the engineering
goal is a stack in which each layer catches the class the others
miss, and in which detection reaches a human or a fallback in time.

- **Multi-constellation, multi-frequency - used actively.** Diversity
  helps when firmware cross-checks: GPS versus Galileo solutions
  computed separately and compared, L1 versus L5 pseudoranges
  checked for consistency, a constellation excluded when it
  disagrees with the consensus. A receiver that pools everything
  into one least-squares solution gains availability, not integrity.
  In testing, the GPS-only counterfeit against a dual-constellation
  receiver is precisely the experiment that reveals which design
  the firmware implements.
- **RAIM and solution-level integrity.** Receiver Autonomous
  Integrity Monitoring, standardized for aviation in RTCA DO-229
  (the MOPS for airborne GPS/SBAS equipment) and its successors,
  uses redundant pseudoranges to detect and exclude a faulty
  measurement. Classic RAIM catches a single inconsistent satellite;
  a fully consistent counterfeit constellation defeats naive RAIM,
  which is why advanced variants (ARAIM) and cross-checks against
  non-GNSS data exist. Report RAIM results precisely: which
  counterfeit class it caught, which it structurally cannot.
- **Signal-quality monitoring.** C/N0 pattern analysis, AGC and
  jamming indicators, correlation-peak shape monitoring (vestigial
  signal detection - looking for the genuine peak still present
  beside the counterfeit one), power-versus-elevation consistency,
  and clock-bias sanity against the oscillator's known behaviour.
  These are the detectors that fire on real receivers today; the
  lab's job is to measure their thresholds, not to assume them.
- **Galileo OSNMA.** Open Service Navigation Message Authentication
  authenticates Galileo navigation data using a TESLA delayed-key
  chain: satellites broadcast message authentication codes (tags)
  for the navigation data in the E1-B I/NAV message, then disclose
  the key that produced them about 30 seconds later; receivers
  verify tags against keys chained back to a root key whose public
  key is obtained from the European GNSS Service Centre (GSC) and
  anchored by a Merkle tree. OSNMA authenticates ephemeris, clock,
  and timing parameters (the ADKD0/12 and ADKD4 tag types in the
  OSNMA SIS ICD) and requires the receiver to hold time loosely
  synchronized (within the ICD's stated tolerance) for the TESLA
  logic to be sound. Its honest limits: it authenticates data, not
  ranging - a record-and-replay of genuine authenticated data with
  manipulated delays (meaconing's descendant) remains possible -
  and it protects only receivers that implement and enforce it.
  Testing OSNMA means testing enforcement: does the receiver merely
  decode OSNMA, or does it distrust unauthenticated data when
  authentication fails?
- **Antenna discipline.** Antenna placement with a clear sky view
  and a horizon mask that rejects low-elevation signals removes the
  easiest terrestrial attack geometry; choke-ring and multi-element
  (CRPA) antennas add null-steering against a single terrestrial
  source for high-value fixed sites; antenna cable and bias
  monitoring catches some conducted attacks. For a fixed timing
  site, the antenna and its environment are half the defence, and
  they are assessable by inspection before any radio is switched on.
- **Holdover and independent time.** A quality oscillator, a second
  time source on a different principle (network time from an
  authenticated source, a terrestrial broadcast, another GNSS with
  separate antenna and receiver), and steering logic that alarms on
  disagreement rather than averaging truth and lies together.
- **System-level plausibility.** Motion models, route and geofence
  checks, cross-checks against inertial sensors, odometry, cellular
  or chart data - the checks that caught the Black Sea anomaly for
  human observers (a ship cannot be at an airport) belong in
  software, alarming automatically, not in a mariner's surprise.

## Tooling

> [!WARNING]
> Capability first, in the order the workflow needs it. Every transmit-capable entry below is bound by the Authorization & scope gate: conducted or verified-shielded use only.

### Signal generation (capability: synthesize a constellation)

- **gps-sdr-sim** - the reference open GPS L1 C/A generator.
  Build and generate exactly as the project documents:

```bash
# Build (project README): single C file, math library, optimisation on
git clone https://github.com/osqzss/gps-sdr-sim.git
cd gps-sdr-sim
gcc gpssim.c -lm -O3 -o gps-sdr-sim

# Static scenario: RINEX ephemeris + claimed position.
# -l is Lat,Lon,Hgt; -b 8 matches hackrf_transfer's sample format.
./gps-sdr-sim -e brdc0010.25n -l 35.681298,139.766247,10 -b 8 -d 300

# Same scenario for bladeRF/Pluto playback: 16-bit IQ pairs.
./gps-sdr-sim -e brdc0010.25n -l 35.681298,139.766247,10 -b 16 -d 300

# Dynamic scenario from a 10 Hz ECEF trajectory CSV
./gps-sdr-sim -e brdc0010.25n -u circle.csv -b 8

# Dynamic scenario from an NMEA GGA stream
./gps-sdr-sim -e brdc0010.25n -g track.gga -b 8

# Reuse today's ephemeris for a scenario starting now:
# -T overwrites TOC/TOE to the -t scenario start time.
./gps-sdr-sim -e brdc0010.25n -t 2025/01/10,12:00:00 -T \
    -l 35.681298,139.766247,10 -b 8 -d 300 -v
```

  The ephemeris file (`brdcDDD0.YYn`) is the daily RINEX navigation
  file from NASA CDDIS (`https://cddis.nasa.gov/archive/gnss/data/daily/`,
  free registration required). An ephemeris/scenario-time mismatch is
  the most common cause of a generated file no receiver will track -
  check it before checking the radio chain.

- **Commercial GNSS simulators** (Spirent, Rohde & Schwarz,
  Safran/Skydel class) - multi-constellation, multi-frequency,
  with calibrated power and scenario control. Where the engagement
  has one, it is the better instrument; the methodology in this
  skill is unchanged, and gps-sdr-sim remains the reference for
  what a low-cost adversary can do.

### Transmission (capability: play IQ at 1575.42 MHz, conducted)

- **HackRF One** - the project's documented low-cost path. Playback
  of an 8-bit gps-sdr-sim file, into the conducted chain only:

```bash
# -t: transmit file; -f: L1 centre frequency in Hz;
# -s: sample rate matching generation (2.6 MSPS default);
# -a 1: enable RF amp stage; -x: TX VGA gain - start at 0 and
# let the attenuator chain, not the gain, set the level.
hackrf_transfer -t gpssim.bin -f 1575420000 -s 2600000 -a 1 -x 0
```

  HackRF's stock TCXO is not accurate enough for reliable GNSS
  work; the gps-sdr-sim project maintains external-clock guidance
  (a 10 MHz reference into the HackRF clock input). A generator
  whose frequency is off produces a constellation no receiver
  tracks - or worse, one that tracks oddly and pollutes results.

- **bladeRF** - 16-bit playback via the project's `player`
  utilities, or `bladeRF-cli` scripted loads. The bladeRF's better
  clock options make it the steadier bench source of the two.
- **USRP** - via the project's UHD Python player
  (`gps-sdr-sim-uhd.py` in the ecosystem around the project) or
  GNU Radio; the natural choice when the same bench already runs
  USRP-based monitoring.
- **Reference clocks** - a GPS-disciplined oscillator (GPSDO) or
  rubidium 10 MHz reference feeding the SDR is close to mandatory
  for repeatable work, and effectively mandatory for any carry-off
  attempt, where the counterfeit must sit on top of the genuine
  signal's frequency, not merely near it.

### Reception and observation (capability: see truth and see lies)

- **The receiver under test's own tooling** - u-center for u-blox,
  vendor equivalents elsewhere - logging native protocol at full
  rate. This is the primary evidence source.
- **gpsd / gpsmon / cgps** - vendor-neutral NMEA and solution
  monitoring for a witness receiver, useful for the independent
  truth log:

```bash
# Witness receiver on /dev/ttyACM0, logged for the session record
gpsd /dev/ttyACM0
gpsmon
cgps -s
```

- **GNSS-SDR** - the open software receiver: invaluable for
  analysis because it exposes correlators and tracking internals
  that product receivers hide. Use it on recorded IQ to study what
  a counterfeit does at correlation level, offline, after the
  session.
- **Spectrum analyser / monitoring receiver** - for the containment
  verification and the attenuation calibration. A second SDR with a
  waterfall at 1575.42 MHz is the minimum; a calibrated analyser is
  the standard for the session log's power figures.
- **Time-interval measurement** - for timing engagements: a counter
  or oscilloscope comparing the receiver's 1PPS against the
  independent reference, logged continuously through every phase.

### Bench hardware (capability: keep the signal where it belongs)

- Shielded enclosure with measured isolation and filtered
  feed-throughs; fixed attenuators and a calibrated step attenuator
  totalling roughly 130 dB of available range; a combiner for
  truth-plus-counterfeit work; DC blocks; 50-ohm terminations for
  every unused port; quality coax, kept short and logged. This list
  is the containment claim - if an item is missing, the claim is
  weaker and the scope record must say so.

## Evidence & reporting

Build every finding on the chain **Evidence -> Finding -> Path**:

- **Evidence**: the artefacts - the generated scenario file and its
  hash, the ephemeris file used, the bench record (chain, attenuation,
  measured power at the port), the containment verification log, the
  receiver's native-protocol logs for baseline and attack runs, the
  witness receiver's truth log for the same epochs, and 1PPS
  measurements for timing findings.
- **Finding**: the precise, bounded statement the evidence supports -
  "Receiver model X, firmware Y, configuration Z (GPS+Galileo,
  RAIM on): adopts a synthesized L1 C/A static fix 28 km from truth
  within 45 seconds at matched-plus-3 dB conducted power, with no
  integrity flag asserted in UBX output and no change in the
  product's displayed status" - with model, firmware, configuration,
  power, and containment named.
- **Path**: the adversary's steps in order, with the access each
  step needs stated plainly (radio proximity to the victim antenna,
  power advantage required, time on target, knowledge required),
  ending at the demonstrated lab impact - never at an extrapolated
  real-world one.

Per-finding record:

| Field | Content |
|---|---|
| Target | Receiver/system, model, hardware revision, firmware, role (navigation, timing, both) |
| Configuration | Constellations/frequencies enabled, dynamic model, RAIM/integrity settings, OSNMA state |
| Test mode | Conducted or shielded-radiated; chain and attenuation; power at receiver port |
| Scenario | Static/dynamic/time-shift; ephemeris file; claimed position/time versus truth |
| Preconditions | Proximity and power advantage the attack needed; alignment procedure if carry-off |
| Evidence | Log references with timestamps, scenario file hash, witness-receiver comparison |
| Demonstrated impact | The exact lab effect: fix adopted, drag rate followed, clock offset steered, alarms (or their absence) |
| Severity reasoning | What the dependent system does with the false PVT; single-source trust; holdover quality |
| Remediation | The specific configuration or design change (see Defence notes) and the retest that proves it |
| Containment proof | Session containment verification result covering this test |

Handling rules:

- Separate **observed** from **inferred** without mercy. "Followed a
  3 m/s carry-off for 400 m without a flag" is observed. "Therefore
  the fleet is divertible" is an inference - label it, and tie it to
  the configuration review that supports it.
- Report negative results for headline techniques. "OSNMA-enforced
  configuration rejected the synthesized Galileo scenario; GPS-only
  fallback engaged and alarmed" is assurance the client paid for.
- Never report a power figure without its measurement point.
  "Spoofed at -130 dBm at the receiver port through 118 dB of
  attenuation" is a result; "spoofed with a HackRF" is an anecdote.
- The report must state the legal basis and containment for every
  transmission, in the methodology section, without being asked.
  For this skill, that statement is part of the evidence.

## Defence notes

Pair each finding with its fix:

- **Architecture**: never let a safety- or money-relevant decision
  rest on a single civil GNSS input. Cross-check against an
  independent source - inertial, terrestrial, network, or a second
  GNSS path with its own antenna and receiver - and alarm on
  disagreement instead of averaging.
- **Receiver selection and configuration**: prefer receivers with
  multi-constellation and multi-frequency tracking *and* documented
  cross-checking behaviour, signal-quality monitoring outputs wired
  to real alarms, RAIM enabled with sane thresholds, and OSNMA
  enforcement where Galileo is used. Verify each property in the
  lab; datasheets overstate.
- **Signal monitoring**: baseline C/N0, AGC, and satellite-geometry
  behaviour per site, and monitor for the signatures in the
  observables section - uniform C/N0 rises, impossible geometry,
  clock behaviour inconsistent with the oscillator. Monitoring that
  pages no one is logging, not defence.
- **Timing-specific**: specify holdover by measured drift budget,
  not by the word "holdover"; discipline steering loops with rate
  limits a patient carry-off cannot ride; compare 1PPS against an
  independent reference continuously; and document the failover to
  the backup source as a tested procedure, not a diagram.
- **Antenna and site**: clear-sky placement with horizon masking,
  choke-ring or CRPA antennas for high-value fixed sites, cable
  and bias monitoring, and physical control of the antenna
  environment - a spoofer needs proximity to the antenna, so antenna
  siting is access control.
- **Procurement**: require spoofing/jamming test evidence - conducted,
  against the actual firmware - for any PNT-dependent product, and
  re-test on firmware updates. Receiver behaviour changes between
  firmware versions in both directions.
- **Operations**: train operators on the incident signatures
  (position at an airport, clocks disagreeing with network time,
  multiple users reporting the same anomaly) and give them a
  procedure that starts with "believe the anomaly report" - the
  Black Sea event was reported by a human who noticed, and the
  C4ADS pattern was visible in public data for years.

## Common mistakes

- **Radiating to "just check it works".** The single disqualifying
  error for this skill. A five-second open-air transmission on L1
  is unlawful in most jurisdictions and can affect receivers -
  including aviation and timing users - far beyond line of sight
  expectations. The conducted chain exists so this never needs to
  happen.
- **Brute-force power and calling it spoofing.** Blasting a receiver
  at 40 dB above the sky proves it can be jammed into reacquisition,
  not that it is spoofable. Matched-power work is slower and is the
  result that means something.
- **Testing on NMEA alone.** Position-only logs hide C/N0, tracking
  state, clock bias, and flags - the observables that distinguish a
  finding from a screenshot. Native protocol or it did not happen.
- **No baseline, no witness.** Without a truth baseline and an
  independent witness log, "it jumped" cannot be quantified and
  "truth was fine at the time" cannot be shown.
- **Trusting the SDR's stock clock.** Frequency error is the silent
  cause of "gps-sdr-sim does not work" - and of subtly wrong results
  when it half-works. External reference, verified, every session.
- **Ephemeris/time mismatch.** A scenario dated outside its
  ephemeris validity produces a constellation that is wrong in ways
  that look like receiver bugs. Check `-t`/`-T` handling first.
- **Claiming OSNMA (or RAIM, or multi-constellation) "defeats
  spoofing".** Each defence defeats a class. The report names the
  class tested and the class that remains - meaconing against
  OSNMA, consistent-constellation synthesis against naive RAIM -
  or it is marketing, not assessment.
- **Extrapolating the lab to the world.** A conducted result at a
  stated power and proximity supports a statement about this
  receiver and configuration. Range, antenna, and geometry in the
  field change the numbers; say so.
- **Forgetting the dependent system.** The receiver is rarely the
  victim; the network, grid application, or trading system eating
  its output is. A report that stops at the receiver's display has
  done half the engagement.
- **Keeping generated IQ files casually.** Scenario files left in
  shared drives or sent around for curiosity are uncontrolled
  spoofing capability. Handle them as the engagement's rules require.

## Worked walkthrough

End-to-end resilience check using a tester-owned receiver log:
generate a synthetic NMEA stream with a planted position jump,
run a detector over it, and prove the monitoring catches what a
spoofed carry-off would look like — without radiating anything.
Conducted/shielded signal work belongs in the lab setup described
in this skill; the analysis half is exercised here on data alone.

> [!CAUTION]
> **Authorization gate.** Never radiate GNSS-like signals outside
> a shielded, conducted lab setup. This walkthrough transmits
> nothing; it analyses a log file you generate yourself.

### Step 1 — Generate the synthetic receiver log

Save as `make_log.py`. It emits `$GPGGA` sentences for a fixed
lab position, then jumps the reported position roughly 5 km in
one epoch — the signature of a carry-off completing — while the
satellite count stays implausibly constant.

```python
def checksum(body):
    value = 0
    for ch in body:
        value ^= ord(ch)
    return f"{value:02X}"

def gga(time, lat, ns, lon, ew, sats):
    body = (f"GPGGA,{time},{lat},{ns},{lon},{ew},1,{sats:02d},"
            f"0.9,10.0,M,0.0,M,,")
    return f"${body}*{checksum(body)}"

# Fixed lab position, then a one-epoch jump north.
rows = []
for i in range(5):
    rows.append(gga(f"12000{i}.00", "5150.0000", "N",
                    "00007.0000", "W", 9))
for i in range(5, 8):
    rows.append(gga(f"12000{i}.00", "5152.7000", "N",
                    "00007.0000", "W", 9))

with open("receiver.log", "w", encoding="utf-8") as fh:
    fh.write("\n".join(rows) + "\n")
print(f"wrote {len(rows)} sentences to receiver.log")
```

```bash
python3 make_log.py
cat receiver.log
```

### Step 2 — Detect the jump mechanically

Save as `detect_jump.py`. It verifies each sentence checksum,
converts coordinates, and flags epoch-to-epoch movement beyond
a plausible speed for a static lab receiver.

```python
import math
import sys

def parse_gga(line):
    line = line.strip()
    if not line.startswith("$GPGGA"):
        return None
    body, _, given = line[1:].partition("*")
    value = 0
    for ch in body:
        value ^= ord(ch)
    if f"{value:02X}" != given.upper():
        print(f"[WARN] bad checksum, skipping: {line}")
        return None
    f = body.split(",")
    lat = float(f[2][:2]) + float(f[2][2:]) / 60
    if f[3] == "S":
        lat = -lat
    lon = float(f[4][:3]) + float(f[4][3:]) / 60
    if f[5] == "W":
        lon = -lon
    return f[1], lat, lon, int(f[7])

def haversine_m(a, b):
    r = 6_371_000
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp = math.radians(b[0] - a[0])
    dl = math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))

def main(path, max_step_m=100.0):
    prev = None
    alerts = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            fix = parse_gga(line)
            if fix is None:
                continue
            when, lat, lon, sats = fix
            if prev is not None:
                step = haversine_m(prev, (lat, lon))
                flag = "ALERT" if step > max_step_m else "ok"
                if step > max_step_m:
                    alerts += 1
                print(f"{when} step={step:9.1f} m sats={sats} [{flag}]")
            prev = (lat, lon)
    print(f"{alerts} jump alerts")
    return 1 if alerts else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
```

```bash
python3 detect_jump.py receiver.log
echo "exit code: $?"
```

Expected: quiet epochs, one `ALERT` step of roughly 5,000 m at
the jump, exit code 1. A static receiver cannot move 5 km in a
second; the detector says so without any RF involvement.

### Step 3 — Corroborate before calling it spoofing

A position jump alone has innocent causes. The lab report
separates them:

| Observable | Spoofing-consistent | Innocent explanation |
|---|---|---|
| Position step | Instant, then stable at false fix | Receiver reset, reacquisition |
| Satellite count | Unchanged through the jump | Drops and rebuilds on reset |
| Signal strength (C/N0) | Uniform rise across satellites | Varies per satellite |
| Clock offset | Steps with position | Drifts or resets independently |
| Other constellations | Disagree with GPS fix | Agree after reacquisition |

In the conducted lab, the same detector runs over the receiver's
real output while the signal generator performs the carry-off,
and the table is filled from receiver observables — that pairing
of stimulus and detection is the finding.

### Step 4 — Finding and retest

| Stage | Content |
|---|---|
| Evidence | Receiver log, detector output, lab stimulus record |
| Finding | Receiver accepts false fix; jump unalarmed by default |
| Path | Conducted spoof → carry-off → false position/time trusted |

Retest criterion: with jump/C/N0/clock monitoring enabled, the
same stimulus raises an alert within the agreed epoch budget and
the dependent system holds last-known-good instead of the false fix.

## Self-check

Before closing the engagement, confirm each item:

- [ ] Authorization record completed - owner, permission, legal basis
      for transmission recorded verbatim, test mode per case - before
      any transmitter was connected.
- [ ] Containment verified and logged for every session: conducted
      chain arithmetic checked, or enclosure isolation measured with
      the actual test running.
- [ ] Bench record complete: chain values, power at the port,
      SDR reference clock source, receiver model/firmware/config.
- [ ] Baseline captured under truth and under no-signal, in native
      protocol, with a witness receiver logging the same epochs.
- [ ] Denial behaviour characterized: loss declaration, holdover
      entry and drift, recovery and reacquisition target.
- [ ] Simple spoofing tested at stated, measured power for position
      and for time separately.
- [ ] Carry-off attempted (where in scope) with the drag rate
      measured, and the first observable to move identified.
- [ ] Defence configuration retested with identical scenarios; the
      comparison, not a single run, is the reported result.
- [ ] OSNMA/RAIM/multi-constellation claims reported by attack class
      defeated and class remaining - no blanket "resistant" language.
- [ ] Every finding follows Evidence -> Finding -> Path, with power,
      proximity, and configuration stated honestly.
- [ ] Scenario files and logs handled per the engagement's data rules;
      receiver restored to production configuration.

## Sources & references

Primary specifications, project documentation, and public research
consulted for the signal, tooling, and incident details in this
skill. Consult the revision in force for the system under test.

- gps-sdr-sim project documentation (Takuji Ebinuma) - generator
  usage, options (`-e`, `-u`, `-x`, `-g`, `-c`, `-l`, `-t`, `-T`,
  `-d`, `-o`, `-s`, `-b`, `-i`, `-p`, `-v`), RINEX ephemeris inputs,
  10 Hz trajectory formats, and the documented bladeRF, HackRF,
  USRP, and ADALM-Pluto playback paths.
  https://github.com/osqzss/gps-sdr-sim
- NASA Crustal Dynamics Data Information System (CDDIS) - the daily
  GPS broadcast ephemeris (`brdc`) archive the generator consumes.
  https://cddis.nasa.gov/archive/gnss/data/daily/
- GPS.gov and the GPS Interface Specification IS-GPS-200 - L1 C/A
  signal structure (1575.42 MHz carrier, 1.023 Mchips/s 1,023-chip
  codes, 50 bit/s navigation message), signal power specifications,
  and the official system documentation for the civil service.
  https://www.gps.gov/technical/icwg/ (IS-GPS-200 and interface control documents)
- C4ADS, *Above Us Only Stars: Exposing GPS Spoofing in Russia and
  Syria* (2019) - the year-long AIS-based investigation: 9,883
  suspected spoofing instances, 10 locations, 1,311 civilian vessel
  systems affected, and the VIP-protection correlation analysis.
  https://www.c4ads.org/reports/above-us-only-stars
- Todd Humphreys and the Radionavigation Laboratory, University of
  Texas at Austin - public papers and documented demonstrations on
  civil GPS spoofing, receiver-spoofer design, matched-power
  carry-off, and spoofing detection, including the 2013 *White Rose
  of Drachs* demonstration and the laboratory's contributions to
  the C4ADS study. https://radionavlab.ae.utexas.edu
- U.S. Maritime Administration advisories 2017-005A and successors,
  and U.S. Coast Guard Navigation Center reporting - the official
  record of the June 2017 Black Sea GPS interference event near
  Novorossiysk/Gelendzhik.
  https://www.maritime.dot.gov and https://www.navcen.uscg.gov
- European Union Agency for the Space Programme (EUSPA) and the
  European GNSS Service Centre (GSC) - Galileo Open Service and
  OSNMA documentation: the OSNMA Signal-in-Space ICD, OSNMA Receiver
  Guidelines, and OSNMA Internet Data Distribution ICD, covering the
  TESLA chain, tag types (ADKD0/12, ADKD4), and receiver time-
  synchronization requirements.
  https://www.gsc-europa.eu and https://www.euspa.europa.eu
- RTCA DO-229 (Minimum Operational Performance Standards for GPS/
  WAAS airborne equipment), at reference level - the aviation
  integrity and RAIM context for airborne GNSS receivers.
  https://www.rtca.org (DO-229-series MOPS catalogue)
- EASA and industry interference reporting, 2023-2024 - bulletins
  and aggregated operator reporting on GNSS jamming and spoofing in
  the eastern Mediterranean and Baltic regions, including the
  April 2024 Tartu GNSS-approach suspension as publicly reported.
  https://www.easa.europa.eu (GNSS interference safety information bulletins)
- HackRF documentation (Great Scott Gadgets) - `hackrf_transfer`
  transmit options, sample formats, gain staging, and external
  clock input guidance used with gps-sdr-sim playback.
  https://hackrf.readthedocs.io
- GNSS-SDR project documentation - open software receiver used for
  offline correlation-level analysis of recorded signals.
  https://gnss-sdr.org

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-gps-gnss-spoofing - parse NMEA, build a spoofed track, feed gpsd.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_gnss.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py gnss --help
```

Sinopsis: `usage: offensive_gnss [-h] [--input INPUT] [--out OUT] [--lat-offset LAT_OFFSET] [--lon-offset LON_OFFSET] [--time-offset TIME_OFFSET] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py gnss --input 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py gnss --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--input INPUT` | — |
| `--out OUT` | — |
| `--lat-offset LAT_OFFSET` | — |
| `--lon-offset LON_OFFSET` | — |
| `--time-offset TIME_OFFSET` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
