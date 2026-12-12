---
name: fault-injection-side-channels
description: Inject faults by voltage, clock, and electromagnetic glitching and analyse power, timing, and EM side channels against owned devices in a laboratory, with honest destructive-risk scoping and measured success rates. Use when an authorized device in hand must be tested for glitch or leakage resistance beyond its debug interfaces.
---
# Fault Injection & Side-Channel Attacks
Break a device's assumptions about its own physics, or listen to what its physics
reveals, under laboratory conditions and with the device owner's written permission.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Every program rests on two physical assumptions that software alone cannot guarantee.
The first is that the processor executes the instructions it fetched, in order, with the
values it loaded. The second is that computation reveals nothing except its inputs and
outputs. Fault injection attacks the first assumption: a precisely timed disturbance to
power, clock, or the silicon itself makes a processor skip an instruction, misread a
value, or take a branch it should not have taken. Side-channel analysis attacks the
second: power consumption, execution time, and electromagnetic emanation all vary with
the data being processed, and measured carefully they leak secrets that the algorithm
was designed to hide.

> **The principle:** Neither attack needs a software vulnerability. A secure-boot check that is logically correct still fails if the comparison instruction is skipped at the moment it executes. An AES implementation that is mathematically correct still leaks its key if the power drawn while it processes each byte correlates with a key-dependent intermediate value. This is why these methods sit at the end of the hardware assessment path: they are what remains when the debug interfaces are locked, the firmware is signed, and the cryptography is sound.

This skill covers both families as laboratory methodologies:

- Fault models: voltage glitching, clock glitching, electromagnetic fault injection
  (EMFI), optical and laser fault injection at survey depth, and body-biasing injection
  named and placed.
- One fault method in full depth: the voltage-glitching workflow from target
  characterization through trigger synchronization, parameter sweeps, and success-rate
  statistics, on the ChipWhisperer open platform as the reference implementation.
- Side-channel methods: simple and differential power analysis (SPA and DPA),
  correlation power analysis (CPA) in practice, timing attacks, and EM emanation
  analysis, with acoustic channels at survey depth.
- Public case studies that show what these methods have actually done: secure-boot and
  readout-protection bypasses published by named researchers against named devices,
  cited as published.
- Building a lab that can do this work safely and repeatably, and the defences that make
  both attack families fail.

Five ideas govern the whole method:

- The device in hand is the whole threat model. These attacks need physical possession
  and usually a bench, a trigger signal, and many repeated executions. They say nothing
  about a remote attacker, and a report must never let a reader think otherwise.
- Fault injection is probabilistic. A result is a success rate over a stated number of
  attempts at stated parameters, never a single dramatic success retold as a guarantee.
- Side channels are statistics, not magic. A key recovery is a correlation that survives
  stated trace counts and is confirmed against a known answer or a second dataset, never
  a promising peak in one plot.
- Devices can die here. Glitching stresses silicon and power rails; laser work needs
  decapsulation. Sacrifice is planned, budgeted, and written into the scope before the
  first attempt.
- A bypass is not yet a finding. What matters is what the fault or the leakage reaches:
  the protected asset, the security decision subverted, and whether the result repeats
  on a second unit.

The work suits security evaluation of microcontrollers, secure-boot chains, readout and
debug protections, hardware wallets and other key-holding devices, smart cards and
secure elements at the level their interfaces allow, and pre-production hardware whose
physical resistance must be measured before it ships. It assumes the bench skills of the
hardware-interfaces skill, working knowledge of the target's architecture, and enough
statistics to know when a correlation is real.

## When to use
Use this skill when any of the following is true:

- You hold an owned or explicitly authorized device and must test whether a security
  decision made at boot or in a single check — signature verification,
  readout-protection level, PIN comparison, secure-boot state — survives fault
  injection.
- Debug interfaces are locked or readout protection is set, the authorization covers
  attempting to defeat that protection on this unit, and the owner accepts the work may
  destroy it.
- You must measure whether a cryptographic implementation on the device leaks key
  material through power, EM, or timing, and to quantify how many traces or measurements
  the leakage needs.
- A product claims glitch or side-channel resistance — a payment, identity, or
  key-storage device, or one evaluated against a protection profile — and the claim must
  be tested, not trusted.
- You are reproducing published research on the same device class to establish whether a
  specific unit or revision is affected.
- A defence must be validated: a glitch detector, a redundant check, a masked
  implementation, or a secure element added precisely so that the attacks in this skill
  stop working.

Do not use this skill when:

- The work is reachable through a debug interface. If UART, JTAG, or SWD already gives
  the access the assessment needs, use the hardware-interfaces skill; glitching a device
  you can simply debug is theatre, and it risks a unit for nothing.
- The goal is firmware extraction as such. Use the firmware skill for obtaining and
  analysing an image. This skill is relevant only when a protection that extraction
  depends on must first be faulted, and the report must keep that boundary clear.
- The attack is on a cryptographic protocol, a network service, or an algorithm in the
  abstract. Protocol flaws, padding oracles, and remote timing over a network belong to
  the cryptography and network skills. Timing here means timing measured on the bench,
  against a device in hand, with controlled inputs.
- The device is someone else's, is deployed in production holding other people's assets
  or data, or the permission covers software testing only and not physical, potentially
  destructive work.
- Only one unit exists and its loss is not accepted in writing. Some techniques in this
  skill — aggressive voltage glitching, decapsulation for optical work — carry a real
  chance of permanent damage on every attempt.
- The target is implanted, life-safety, or otherwise a device whose malfunction outside
  the bench could harm someone. That work belongs in a regulated evaluation facility,
  not this skill.

Readiness test: you can name the device, its owner, the written permission covering
fault injection and possible destruction, the specific security decision or secret under
test, the sacrificial units available, and the laboratory controls for the energy source
you plan to use. If any is missing, authorization comes first.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record the target, the scope, and the permission in writing BEFORE any fault is injected or any trace set is collected against a protection. Characterization reading, datasheet study, and work on your own sacrificial development boards may precede the record; the first glitch against the target unit may not.

Authorization record, completed before Phase 1:

| Field | What to record |
|---|---|
| Device | Make, model, hardware revision, silicon revision if known |
| Owner | Who owns the device and any keys or data stored on it |
| Permission | Who granted physical fault and leakage testing, when |
| Target decision | The named check, protection level, or secret under test |
| Units | How many sacrificial units are supplied and budgeted |
| Scope in | Named fault models, named channels, named operations |
| Scope out | Radio, network, other units, other protections, production |
| Destruction | Accepted loss: glitch stress, decapsulation, board rework |
| Data rules | Handling if keys, seeds, or user data are recovered |
| Energy hazards | Laser class, high voltage, or EM pulse controls in place |
| Stop conditions | Device damage beyond budget, hazard, scope surprise |
| Disposition | How units, recovered material, and traces are handled at end |

Scope rules that apply to every engagement under this skill:

1. Own devices or written authorization naming this class of work. Permission to "test
   security" in general does not cover deliberately faulting hardware or extracting keys
   by leakage; the record must say so in words.
2. Device sacrifice is an expectation, not an accident. State how many units the owner
   supplies for destruction, and treat running out of units as a stop condition, not a
   surprise.
3. Recovered secrets belong to the owner. A seed, key, or PIN recovered by glitching or
   DPA is the most sensitive evidence the engagement will produce; it is stored,
   reported, and destroyed under the data rules in the record, and never kept as a
   trophy or a test vector.
4. Bench hazards are scoped like device hazards. Laser, high voltage, and high-energy
   pulse work follows the laboratory rules for that energy source; no engagement
   pressure converts an eyewear, interlock, or isolation requirement into an option.
5. One unit, one result. Glitch parameters and leakage counts are properties of a
   silicon revision, a board, and a firmware version. Do not generalize to a product
   line without naming the sample and the revisions actually tested.
6. Stop when the asset is reached. Once the named decision is faulted or the named
   secret is recovered and confirmed, the objective is met. Exploring what else the
   fault reaches is a new scope line, agreed before it is attempted.

## Workflow

```mermaid
flowchart TD
    A["1 · Threat model and target decision"] --> B["2 · Target characterization"] --> C["3 · Observable and trigger"] --> D["4 · Fault parameter search"] --> E["5 · Confirmation and statistics"] --> F["6 · Leakage collection (side-channel path)"] --> G["7 · Analysis and confirmation"] --> H["8 · Defence validation"] --> I["9 · Reporting and disposition"]
```

### Phase 0 - Threat model and target decision
Name the single security decision or secret under test before any equipment is chosen.
"Glitch the chip" is not an objective; "downgrade the readout-protection level loaded at
boot" and "skip the signature-verification branch in the bootloader" are. Record what
reaching it yields, what it does not yield, and how success will be recognized when it
happens — the observable difference between a faulted execution and a normal one.

### Phase 1 - Target characterization
Learn the device as a physical system: processor and silicon revision, clock source and
frequency, core voltage rails and their regulators, reset behaviour and boot timing, and
where the target decision executes in time. Read the datasheet and reference manual for
the protection's documented behaviour. Run the device normally under the capture setup
until its ordinary operation — boot logs, command responses, power signature — is boring
and predictable. A fault campaign against a device you cannot yet run reliably without
faults produces noise, not results.

### Phase 2 - Observable and trigger
Establish two things before any fault: an observable that classifies each attempt
(normal, reset or crash, faulted but wrong, faulted and successful), and a trigger that
marks a repeatable point in time before the target instruction. Triggers come from a
GPIO the firmware raises, a UART pattern, a power signature feature, or the reset line
itself. Measure the distance from trigger to target in clock cycles and its jitter;
jitter wider than the target window must be reduced before sweeping.

### Phase 3 - Fault parameter search
Sweep the fault parameters — timing offset first at conservative strength, then strength
— over a grid, logging every attempt with its parameters and classification. Work from
parameters that merely reset the device toward parameters that corrupt execution without
resetting it; the useful region borders the reset region. Change one parameter family at
a time, keep the attempt rate sustainable for the device and the equipment, and watch
device health throughout: a unit that has stopped responding normally between attempts
has been damaged, not unlocked.

### Phase 4 - Confirmation and statistics
Take the best parameter region and run it long enough to state a success rate with a
denominator: attempts, successes, resets, and the wall-clock cost per success. Repeat
the result after a full power cycle and, where units allow, on a second unit. A single
success that never repeats is a lead worth reporting as such, not a demonstrated bypass.

### Phase 5 - Leakage collection (side-channel path)
For the side-channel path, collect traces under controlled, varying inputs with the
trigger aligned to the operation under test. Validate the setup on a known key or a test
build first: if the method cannot recover a secret you already know, it will not recover
one you do not. Record trace count, sampling rate, alignment method, and any filtering,
as part of the dataset.

### Phase 6 - Analysis and confirmation
Analyse with the stated method — visual inspection for SPA, statistical tests for
leakage detection, correlation for CPA — and confirm any recovered secret independently:
a recovered key must decrypt known data, a recovered PIN must authenticate, on a fresh
execution, before it is reported as recovered. Report the measurements-to-disclosure:
how many traces the result needed.

### Phase 7 - Defence validation
Where a defence is present or added, repeat the campaign against it and report the
change in terms of the same measures: success rate before and after, traces needed
before and after. A defence that merely moves the glitch window or doubles the trace
count is reported as exactly that, not as a fix and not as a failure.

### Phase 8 - Reporting and disposition
Report the threat model, the method, the parameters, the rates, and the asset reached,
in the form set out under Evidence & reporting. Return or dispose of units as recorded,
destroy recovered secret material as agreed, and archive trace sets and attempt logs
under the case data rules: they are re-runnable evidence and, where they encode a
recovered secret, sensitive.

## Techniques

### Fault models at a glance
A fault model names what is disturbed, how precisely, and what effect is expected in the
processor. Choosing one is choosing a laboratory, a budget, and a risk to the device:

| Model | Disturbance | Timing precision | Typical effect | Cost and risk |
|---|---|---|---|---|
| Voltage glitching | Core supply dipped or spiked briefly | Nanoseconds to microseconds | Instruction skip, misread, corrupted fetch | Low cost; cumulative stress, latch-up risk |
| Clock glitching | Clock cycle shortened or dropped | Sub-cycle | Setup-time violation, skipped or duplicated step | Low cost; needs control of the clock source |
| EMFI | Local magnetic pulse induces currents in die | Nanoseconds, spatially selective | Localized fetch or register corruption | Moderate cost; spatially repeatable, low contact |
| Optical / laser | Photons generate carriers in exposed silicon | Nanoseconds, most selective | Single-bit or single-gate flips in principle | High cost; needs decapsulation, laser hazards |
| Body-biasing | Substrate bias shifts transistor thresholds | Microseconds | Timing violations across a region of the die | Research-grade; needs suitable silicon access |

The models are ordered roughly by precision and by laboratory weight. Voltage and clock
glitching are bench techniques a small lab can build around an open platform. EMFI needs
a pulse generator, a coil probe, and positioning, but leaves the package intact. Optical
work needs the die exposed and a laser bench. Body-biasing injection — disturbing the
substrate (body) bias so that transistor threshold voltages shift and timing fails in a
region — is named here because the literature names it and a report may meet it; it is a
research-laboratory technique, not one this skill teaches as a procedure.

### What a fault does inside the processor
A glitch does not insert an instruction; it breaks a physical guarantee the processor
relies on. Shorten a clock cycle or drop the supply at the wrong moment and a flip-flop
samples a value that has not finished propagating: the processor continues with a stale,
corrupted, or skipped result. The effects an attacker can actually use are few, and
naming them precisely keeps a campaign honest:

- Instruction skip: a fetch or decode fails and execution resumes at the next
  instruction. This is the effect that defeats a single branch: the check runs, its
  deciding instruction does not, and execution falls through as if it had passed.
- Corrupted load: an option byte, a configuration word, or a comparison operand is read
  as a different value. Readout protection levels and boot-mode selections are loaded
  this way, which is why they are classic targets.
- Corrupted computation: an arithmetic result is wrong in a way that leaks information —
  the basis of differential fault analysis against cryptographic implementations, where
  a correct and a faulted ciphertext together reveal key material.
- Control-flow diversion: a return address, loop counter, or state variable changes, so
  a parser, a PIN retry counter, or a secure state machine advances further than it
  should.

Most attempts produce none of these. The overwhelmingly common outcomes are a normal
execution (fault too weak or mistimed) and a reset or hang (fault too strong). The
useful faults live in a narrow band between, which is why this work is a search problem
with statistics, not a single clever pulse.


## Deep dive: voltage glitching workflow
Voltage glitching briefly disturbs the core supply — most often a crowbar that pulls the
rail down for tens of nanoseconds — at a chosen moment in execution. It is the most
accessible fault model: the equipment is modest, the target needs no decapsulation, and
public research gives real starting points for several device families. It is also the
model most likely to be oversold, so the workflow below is deliberately procedural.

### Step 1 - Prepare the power path
The glitch must reach the core, not be absorbed before it. Board decoupling capacitance
exists precisely to smooth supply disturbances, so in-situ work often means modifying a
sacrificial board: identifying the core rail, and in published wallet research, removing
or reducing decoupling components near the processor so the crowbar pulse survives to
the die. Every modification is photographed, recorded, and treated as part of the method
— a result obtained on a modified board is reported as such, and the question of whether
it transfers to an unmodified board is asked explicitly, not assumed.

Power the target from the glitch platform where possible, so the same equipment controls
reset, power cycling between attempts, and the glitch itself. A target that browns out
its own regulator or latches up needs a full power cycle per attempt, and the campaign
design — attempts per hour, units consumed — must absorb that.

### Step 2 - Characterize normal boot and execution
Measure the timeline you intend to disturb. For a boot-time target this means: time from
reset release to the protection load, to the bootloader's first output, and to
application start, observed on an oscilloscope against the reset line and the power
trace. The published STM32 work is instructive: researchers measured that the device
takes on the order of a millisecond from power-up before application execution, with the
BootROM executing in the first hundreds of microseconds — the window in which the
protection configuration is loaded, and therefore the window to fault.

### Step 3 - Find the target instruction window
Narrow from the timeline to the window. Methods, in the order a lab usually tries them:

- Read the code. If firmware or a ROM listing is available, count cycles from a known
  event to the target instruction. Even an approximate count converts a blind sweep into
  a bounded one.
- Use the device's own signals. Bootloader UART output, an LED, a GPIO toggled by test
  firmware on a development twin, or the current signature of a known operation all
  bracket the window.
- Sweep coarsely, then finely. A wide timing sweep at a fixed, moderately strong glitch
  finds the neighbourhood where outcomes change from normal to reset; the window lives
  at its edges.

On a development twin of the same processor, running your own firmware with a
deliberately glitchable check — a loop that reports when a comparison is skipped — is
the standard way to learn the device's glitch behaviour before touching the target unit.
Parameters found on the twin transfer approximately, never exactly; board, silicon lot,
and firmware all move them.

### Step 4 - Synchronize the trigger
The glitch fires relative to a trigger, so trigger quality is campaign quality. In
descending order of preference:

- A dedicated GPIO raised by the target immediately before the operation — available on
  test firmware and some production boards as a test point, and the cleanest signal
  there is.
- A UART pattern: the capture platform watches the serial line for a defined byte
  sequence and fires a counted number of cycles after it. ChipWhisperer exposes this as
  a serial-pattern trigger in its capture tooling, and its target boards use a protocol
  in which the host command itself frames the operation.
- A power or EM signature feature — a distinctive spike or pattern the operation always
  produces — used with a pattern trigger.
- The reset edge, for boot-time targets, accepting the jitter of the whole boot sequence
  as the price.

State the trigger, the counted delay from it, and the measured jitter in the log. A
campaign whose trigger is "about when the command is sent" from a host script over USB
has uncontrolled jitter orders of magnitude wider than the window, and its failures
prove nothing about the device's resistance.

### Step 5 - Sweep parameters
Two parameter families decide the fault: when (delay from trigger, in target clock
cycles, plus fine offset within the cycle) and how hard (glitch width, which on the
reference platform is expressed as a percentage of the clock period, and repetition
across consecutive cycles). Sweep timing across the window at a width known to disturb
without always resetting; then sweep width at the most promising timings. Classify and
log every attempt. Plot or tabulate outcome by parameter pair: the map of normal, reset,
and success regions is the campaign's central artefact, and the shape of the success
region — broad plateau or single point — is itself a finding about repeatability.

### Step 6 - Confirm, cost, and bound the result
At the chosen parameters, run a confirmation series long enough to quote a rate — for
example, successes per hundred attempts, median attempts to first success, and time per
success including reset and power-cycle overhead. Report the effect's reliability
honestly: some published bypasses succeed often enough to be a practical extraction
route; others succeed rarely enough that they demonstrate a flaw without making a usable
attack, and the report must say which one this is.

### Clock glitching
Clock glitching replaces one clock cycle with a shortened or malformed one, violating
setup times for that cycle only. It needs control of the target's clock: an externally
clocked device can be fed from the glitch platform's clock generator, whose glitch
output XORs or ORs a narrow pulse into the clock stream. Its parameters mirror voltage
glitching's — offset within the cycle, width as a fraction of the period, delay in
cycles from the trigger — and its search workflow is the same.

Choose it when the clock is already external or easily made so, and when the power path
is too stiff to glitch — heavy decoupling or a regulator that cannot be modified on a
board that must stay intact. Its famous public demonstration is not a microcontroller
protection bypass but a console one: the Xbox 360 reset glitch hack, published by GliGli
and collaborators in 2011, sent a precisely timed reset pulse — a timing fault in the
same family — while the processor ran at a deliberately slowed clock, to make a
bootloader hash comparison fail and accept unsigned code. The lesson it teaches this
skill is general: slowing the target down, where the design allows it, widens every
timing window.

### Electromagnetic fault injection
EMFI couples a short, high-current pulse through a small coil held over the package; the
changing magnetic field induces currents in the die and disturbs a localized region — a
bus, a fetch path, a register file — without any electrical connection to the target and
without removing decoupling. The working parameters are pulse energy and duration, coil
geometry and distance, position over the die in two axes, and timing from the trigger.
Position is EMFI's extra dimension: a campaign sweeps a grid over the package as well as
a timing window, and keeps the probe fixed with a stage or a mount once a sensitive spot
is found, because hand-held position is not repeatable.

Choose EMFI when the board cannot be modified, when voltage glitching is defeated by
on-die regulation or sensing, or when spatial selectivity is the question under test.
Open hardware in this class includes NewAE's PicoEMP design — a low-cost EMFI pulse tool
published as open hardware — and commercial laboratory systems add finer energy control,
smaller coils, and motorized positioning. The same statistics discipline applies: an
EMFI result is a rate at a position and a parameter set, and a probe moved between
sessions invalidates yesterday's numbers until they are re-measured.

### Optical and laser fault injection - survey
Shining intense light on exposed silicon generates carriers in the transistors it
reaches; a focused laser extends this to a spot that can, in a research laboratory,
target structures on the scale of individual gates. Sergei Skorobogatov's published work
on optical fault induction, from the early 2000s, established the method against
microcontrollers and smart-card-class devices, and it remains the most spatially precise
fault model — and the most laboratory-bound. It requires decapsulation: removing the
package material, chemically or mechanically, without destroying the die, which is
itself a skilled, hazardous, unit-consuming procedure. Laser benches are classified
laser products with eye-safety controls that are not optional, and the equipment cost is
in a different class from everything above. This skill names the model, its place in the
precision order, and its requirements; a campaign that needs it belongs in a laboratory
equipped and staffed for it, and a report citing optical results should name that
laboratory's published method rather than imply bench work.

### Differential fault analysis - the cryptographic use
Not every fault aims at a branch. Differential fault analysis (DFA) faults a
cryptographic computation near its end and uses the pair of correct and faulted outputs
to solve for the key; against an unprotected AES implementation, a single-byte fault in
a late round reduces the key search to a trivial computation in the published analyses.
DFA matters here twice: it defines a target class (devices that compute on chosen inputs
and return faulted results are exposed even if their boot chain is sound), and a defence
requirement (detect the fault or infect the computation so the faulted output is
useless). Where DFA is in scope, add chosen-input control and output collection to the
campaign, and analyse with published DFA tooling against the named algorithm, not
improvised algebra.

## Deep dive: secure-boot and readout-protection case studies
These cases are included because they are published, named, and checkable. They are the
shape of real results in this field: specific silicon, a specific protection load at
boot, long characterization, and a bypass whose power came from what the silicon did not
have — a secure element — as much as from the glitch itself.

### wallet.fail and the STM32 readout protection (35C3, 2018)
At the 35th Chaos Communication Congress in 2018, the wallet.fail team — Dmitry
Nedospasov, Thomas Roth, and Josh Datko — presented fault-injection attacks against
hardware cryptocurrency wallets, among them voltage glitching of the STM32
microcontroller in the Trezor One. The STM32 family protects its flash with readout
protection (RDP) levels stored in option bytes: at the highest level, RDP2, debug access
is permanently disabled. The published attack faulted the boot-time loading of that
protection so the device came up at a lower level, RDP1, at which the contents of SRAM
could be read over the SWD debug interface. The lesson the case teaches, beyond the
technique: the attack targeted the BootROM's handling of the protection, which no
firmware update to the application could fully repair, because the vulnerable code was
the silicon vendor's, executed before the vendor firmware ran. The same presentation
covered the Ledger Nano S by a different route — its seed was held by a secure element,
and the published work attacked the non-secure microcontroller around it — which is
itself the comparative lesson: the device whose secret lived in a secure element fared
differently from the device whose secret lived behind a general-purpose
microcontroller's option bytes.

### Kraken Security Labs extends the STM32 work (2019-2020)
Kraken Security Labs published a series of write-ups applying and extending the
wallet.fail approach: against the Trezor One and Trezor Model T (STM32F205 and STM32F427
respectively), and against the KeepKey, another STM32F205 device. Their published method
re-enabled the processor's integrated bootloader by fault injection, then applied a
second fault to circumvent the bootloader's own protection-level check, allowing flash
to be read out in blocks; the extracted firmware stored the seed encrypted under the
user's PIN, and their write-ups note the PIN could then be brute-forced offline quickly
for short numeric PINs. Their characterization detail is worth teaching: they measured
the STM32F2's slow boot — on the order of 1.2 to 1.8 milliseconds from power cycle — and
located BootROM execution in the first hundreds of microseconds, using the power
signature and the reset line. Their stated practical summary was that the attack needed
physical possession and, in their hands, on the order of fifteen minutes with laboratory
equipment. The mitigations they and the vendors named were equally instructive: a BIP39
passphrase, which is never stored on the device, made an extracted encrypted seed
useless — a user-side cryptographic control defeating a silicon-level attack — while
countermeasures KeepKey added in firmware after wallet.fail were, in Kraken's published
testing, not effective against an attack rooted in the BootROM.

### LimitedResults and the ESP32 secure boot (2019)
In 2019 the researcher LimitedResults published a voltage- glitching bypass of the
ESP32's secure boot and flash encryption: a fault timed to the boot process made the ROM
bootloader accept and execute unsigned code, defeating both the signature check and the
confidentiality that flash encryption was providing, on a chip revision the publication
identified. The case matters here because the ESP32 is a mass-market IoT part, not a
wallet: it showed the same boot-time fault pattern — one decision, loaded and checked
once, early — deciding the security of a device class deployed in enormous numbers, and
Espressif's response and later silicon revisions form part of the public record of the
case.

### How to cite a case study in your own report
A case study supports a finding only as far as its publication goes: cite the
researchers, venue, exact device and silicon, and protection state attacked. If your
target differs in revision, protection level, or firmware, the case is a reason to test,
not evidence of your result. Never upgrade a demonstration on one device into a claim
about a family, and never present a case study's success rate as your own expected rate:
your rate is the one you measured, on your units, in your log.

## Deep dive: side-channel analysis
A side channel is any observable that depends on secret data. The analysis half of this
skill treats those observables with the same discipline as the fault half: controlled
inputs, aligned measurements, a stated statistical method, and confirmation against a
known answer before any claim about an unknown one.

### Where the leakage comes from
A CMOS processor draws current roughly in proportion to how many transistors switch.
Switching depends on the data: a byte with more bits set costs more to move and to store
than a byte with fewer, and an operation's result drives buses, registers, and memory
cells whose activity is data-dependent. Measure the supply current finely enough, at the
moment a key-dependent value is processed, and the measurement carries information about
that value. EM emanation is the same activity observed through the magnetic and electric
fields the switching produces, with the advantage that a probe can be placed over the
part of the die or board of interest, and the disadvantage of a weaker, noisier signal.
Timing is the coarsest channel: total execution time, or the time to a visible event,
varies when code branches on secret data, skips work for some inputs, or accesses memory
in data-dependent patterns.

### Simple power analysis
Simple power analysis (SPA) reads a single trace, or a few, by eye and by structure:
different instructions and different code paths draw recognizably different patterns, so
a trace of a PIN comparison, an RSA exponentiation, or a boot sequence can reveal which
branches were taken and sometimes the secret directly — the classic textbook case being
square-and-multiply exponentiation, where the sequence of operations spells out the
exponent bits. SPA is the first analysis on any new target because it is also
characterization: one clean trace teaches the operation's shape, its duration, its
trigger alignment, and where a differential attack should look. Its limits are equally
clear: anything not visible in one trace needs statistics.

### Differential and correlation power analysis
Differential power analysis, introduced in the published work of Paul Kocher, Joshua
Jaffe, and Benjamin Jun at the end of the 1990s, recovers secrets that no single trace
shows. The method:

1. Choose an intermediate value that depends on known input (or known output) and a
   small piece of the secret — for AES, the output of the first-round S-box for one key
   byte, which depends on one plaintext byte and one key byte: 256 hypotheses.
2. Collect many traces of the operation with varying known inputs, recording the input
   and the trace for each.
3. For each key hypothesis, predict the intermediate value for every trace, and model
   its expected leakage — most often the Hamming weight of the value, or the Hamming
   distance from a reference state.
4. Correlate the predictions against the measured traces, point by point in time.
   Correlation power analysis (CPA) uses the Pearson correlation coefficient. The
   correct hypothesis predicts values that actually passed through the device, so its
   predictions correlate with the measurements at the moment the intermediate was
   processed; wrong hypotheses predict effectively random values and do not.
5. Read the result as a ranking with a margin: the correct key byte should emerge and
   stay emerged as trace count grows. A peak that appears and dissolves as traces are
   added is noise wearing a costume.

The statistics are the skill. Trace counts in published work range from dozens against a
loudly leaking software implementation to millions against a protected one, and the
honest output of an unsuccessful campaign is "no key byte recovered with N traces at
this setup", which bounds the leakage rather than proving its absence. Leakage-detection
methods such as test-vector leakage assessment (TVLA) — comparing the trace
distributions of fixed versus random inputs, commonly with Welch's t-test — answer the
prior question "does this operation leak at all" without attempting recovery, and are
the right tool for evaluating a device whose key you do not know.

### Trace collection in practice
Analysis quality is decided at collection:

- Measurement point: current is measured across a small shunt resistor in the target's
  supply or ground path, or with a current probe; the reference platform's target boards
  provide a shunt position for exactly this. A noisy regulator or a shared rail
  measuring three chips at once buries the signal.
- Sampling: sample fast enough to resolve the operation — the reference platform samples
  synchronously with the target clock or at a multiple of it — and record enough samples
  to cover the operation with margin on both sides.
- Alignment: traces must line up in time before they are compared point by point. A
  stable trigger is the first alignment; jitter beyond a sample or two is corrected by
  aligning on a distinctive feature, by cross-correlation, or by resynchronization
  methods, and unalignable trace sets are a setup problem, not an analysis problem.
- Input control: randomize inputs, log every one, and interleave known-answer validation
  runs so drift in the setup is caught by the data rather than discovered at the
  write-up.
- Environment: fixed clock, fixed supply, radios and unrelated activity on the target
  quiet where the firmware allows, and the same physical arrangement for the whole set.
  A probe moved halfway through a set makes two sets, neither large enough.

### Timing attacks
Paul Kocher's published timing work in the mid-1990s established that secret-dependent
execution time is a key-recovery channel, not a curiosity. On the bench the method is
direct: measure the time from trigger to response over many controlled inputs, and test
whether the distribution of times depends on a secret- dependent condition — a
byte-by-byte comparison that exits early on the first mismatch is the canonical target,
because each correct prefix byte measurably lengthens the response, letting an attacker
recover a PIN, a password check, or a MAC comparison one byte at a time. The bench
discipline is measurement hygiene: timestamps from the capture hardware or a counter,
not from a host operating system's scheduler; enough repetitions to separate the
per-byte step from jitter; and a control experiment with the comparison made
constant-time, where the step must disappear. CWE-208, Information Exposure Through
Timing Discrepancy, is the weakness entry this work maps to, and the defence —
constant-time comparison — is one of the few in this skill that is purely software and
completely effective when actually implemented.

### EM emanations
EM analysis repeats the power methods against traces captured with a near-field probe
instead of a shunt: SPA by inspection, DPA and CPA unchanged in their statistics,
because the leakage model is the same and only the sensor differs. The practical
differences are placement and selectivity: sweep the probe over the board and die to
find where the target operation is loudest, fix the probe mechanically, and expect to
need more traces than the power channel for the same result. EM is the channel of choice
when the supply cannot be instrumented — a sealed power path, a device that must stay
electrically intact — and the channel that most often finds leakage a power setup
missed, because it can listen to one region of a busy chip at a time.

### Acoustic and other channels - survey
Devices also leak through sound: coil and capacitor noise that varies with computation,
keyboard and PIN-pad acoustics, and — in published research by Daniel Genkin, Adi
Shamir, and Eran Tromer — extraction of RSA key material from the acoustic noise of a
computer's power regulation during decryption, at distances of a metre with a microphone
and further with better sensors. Acoustic work is named here so a report can place it;
it is a specialist method with heavy signal processing, included in a campaign only when
the target's physics make it the plausible channel. The general lesson is the one this
section opened with: any observable that depends on secret data is a channel, and an
evaluation that checks only power has checked only power.

### The boundary: cache and microarchitectural channels
Cache timing, branch-predictor state, speculative-execution effects, and their relatives
are side channels, but they are not this skill's side channels. They are exploited from
software — code running on the same processor, measuring its own timing — with no device
in hand, no probe, and no bench; they belong to the software and exploitation skills and
to the processor vendors' mitigations. The boundary matters in both directions: do not
report a bench DPA result as evidence about a product's cache behaviour, and do not let
a clean bench result be read as clearing microarchitectural exposure. This skill's
claims stop at channels measured through the device's physics from outside.

## Building the lab
A working laboratory for this skill is assembled in layers, and each layer is bought or
built only when a campaign needs it:

- The bench foundation: ESD-safe working surface, mat, and wrist strap used without
  exception — a glitch campaign handles a board hundreds of times, and ESD damage looks
  exactly like glitch damage in the log. Regulated bench supply with current limiting, a
  soldering and rework station for board modification, magnification, and a stock of
  sacrificial development boards for every processor family under test.
- Measurement: an oscilloscope with bandwidth comfortably above the target clock, logic
  analyser for digital characterization, and the shunt, probe, and near-field probe set
  the channels need. The oscilloscope is the lab's ground truth; the capture platform's
  own ADC is a working instrument, not a substitute for knowing what the waveform
  actually looks like.
- The fault and capture platform: an open platform that combines synchronous capture, a
  programmable glitch source, target power control, and scripting — ChipWhisperer is the
  reference in the next section — plus an EMFI tool when that model is in scope.
- Positioning and fixtures: probe holders, a stage for EM work, target fixtures that
  hold a board and its connections in exactly the same arrangement for a whole campaign.
  Repeatability is a mechanical property before it is a statistical one.
- Compute and storage: trace sets are large and attempt logs are long; store them as
  case data with the inputs and parameters that produced them, on storage the case rules
  allow.

Costs, stated qualitatively because prices move: the entry point — an open capture
platform, a bench supply, ESD basics, and development targets — is a modest laboratory
purchase, in the range of a good oscilloscope rather than a car. EMFI adds a similar
order again. Optical and laser capability is a step change, not an increment:
decapsulation equipment, a laser bench with its safety controls, and the expertise to
run both put it in institutional-laboratory territory, which is why this skill surveys
it rather than teaching it.

Safety, collected in one place because it is scattered by nature:

- ESD discipline on every board, every time, including boards already considered dead.
- Current limiting on every supply feeding a board under fault; a crowbar glitch into an
  unlimited supply is a fire and silicon-destruction hazard, not a technique.
- EMFI pulsers store energy and deliver it fast; treat the pulse head and its cabling as
  energized equipment, and keep magnetic media, implanted devices, and bystanders'
  electronics in mind.
- Laser work only under the laboratory's laser rules: correct eyewear for the
  wavelength, beam containment, interlocks where fitted, and no exceptions for "a quick
  look".
- Chemical decapsulation only with the training, ventilation, and waste handling the
  reagents require — or not at all, using mechanical methods or an equipped facility
  instead.
- Mains-powered targets stay out of this skill until isolated and qualified under the
  hardware-interfaces safety rules; glitching equipment is never connected across an
  isolation boundary.

## Tooling
Capability first, tools second. The capabilities a campaign needs are: synchronous trace
capture aligned to the target clock; a programmable fault source (crowbar voltage glitch
and clock glitch) with cycle-counted delay from a trigger; target power and reset
control from the same script that fires the fault; a serial or GPIO trigger path; and an
analysis environment that keeps traces, inputs, parameters, and classifications in one
dataset. Any stack that provides those can run this skill's workflows.

ChipWhisperer, by NewAE Technology, is the reference open platform because it provides
all of them in one published, scriptable system: capture hardware (Nano, Lite, Pro, and
Husky models, differing in sampling, glitch resolution, and features), a Python package
(`chipwhisperer`), target boards for common processors, and open training material. Its
glitch parameters, stated as documented: `scope.glitch.clk_src` selects the glitch clock
source; `scope.glitch.output` selects `"clock_xor"`, `"clock_or"`, or `"glitch_only"`
(the crowbar output for voltage glitching, enabled on the IO lines with
`scope.io.glitch_hp` for high-power or `scope.io.glitch_lp` for low-power crowbar);
`scope.glitch.trigger_src` selects the trigger, commonly `"tio4"`;
`scope.glitch.ext_offset` is the delay from trigger to glitch in target clock cycles;
`scope.glitch.repeat` repeats the glitch over consecutive cycles; and
`scope.glitch.width` and `scope.glitch.offset` shape the pulse as a percentage of one
clock period on Lite and Pro, while on Husky they are expressed in MMCM phase-shift
steps instead — the single most common unit error in published scripts. Check
`help(scope.glitch)` for the connected hardware before trusting any number.

```python
import time
import chipwhisperer as cw

scope = cw.scope()
target = cw.target(scope)
scope.default_setup()

# Voltage glitching: crowbar output, triggered from the target's
# serial activity line (TIO4), clocked from the generated clock.
scope.glitch.clk_src = "clkgen"
scope.glitch.output = "glitch_only"
scope.glitch.trigger_src = "tio4"
scope.io.glitch_lp = True
scope.glitch.repeat = 1

def run_attempt(ext_offset, width, offset):
    """One glitch attempt; returns the target's raw response."""
    scope.glitch.ext_offset = ext_offset
    scope.glitch.width = width        # % of period (Lite/Pro)
    scope.glitch.offset = offset      # % of period (Lite/Pro)
    target.flush()
    scope.arm()
    target.simpleserial_write("p", bytearray(16))  # trigger op
    if scope.capture():
        raise TimeoutError("no trigger seen")
    return target.simpleserial_read("r", 16, timeout=250)

results = {}
for ext_offset in range(1180, 1220):
    for width in [4.0, 6.0, 8.0, 10.0]:
        outcomes = {"normal": 0, "reset": 0, "success": 0}
        for _ in range(20):
            try:
                resp = run_attempt(ext_offset, width, 10.0)
                key = "success" if resp and resp[0] == 0x99 else "normal"
            except Exception:
                key = "reset"
                scope.io.target_pwr = False   # full power cycle
                time.sleep(0.05)
                scope.io.target_pwr = True
                time.sleep(0.05)
            outcomes[key] += 1
        results[(ext_offset, width)] = outcomes
        print(ext_offset, width, outcomes)
```

The target-side contract in that loop is the SimpleSerial-style one the platform's
training targets use: a command byte starts the operation under test, the target raises
its trigger line, and the response byte classifies the attempt — here `0x99` stands for
the faulted-success signature the operator defines for their own test firmware. On a
production target the classifier is whatever observable Phase 2 established, and the
loop's structure — sweep, classify, power-cycle on hang, log everything — does not
change.

For CPA, the analysis is plain statistics and needs no special library; this recovers
one AES first-round key byte from traces and known plaintexts using a Hamming-weight
leakage model:

The S-box below is built from its definition — GF(2^8) inverse followed by the AES
affine transform — rather than pasted as a table, so every value in it can be checked:

```python
import numpy as np

def gf_mul(a, b):
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return p

def gf_inv(a):
    return 0 if a == 0 else next(i for i in range(1, 256)
                                 if gf_mul(a, i) == 1)

def sbox_byte(x):
    v = gf_inv(x)
    s = v
    for shift in (1, 2, 3, 4):
        s ^= ((v << shift) | (v >> (8 - shift))) & 0xFF
    return (s ^ 0x63) & 0xFF

SBOX = np.array([sbox_byte(i) for i in range(256)], dtype=np.uint8)
HW = np.array([bin(i).count("1") for i in range(256)], dtype=float)

def cpa_byte(traces, plaintexts, byte=0):
    """traces: (n_traces, n_samples); plaintexts: (n_traces, 16)."""
    best_guess, best_corr = None, -1.0
    pt_byte = plaintexts[:, byte].astype(np.uint8)
    for guess in range(256):
        intermediate = SBOX[pt_byte ^ guess]
        model = HW[intermediate]
        corr = np.array([
            np.corrcoef(model, traces[:, s])[0, 1]
            for s in range(traces.shape[1])
        ])
        peak = np.nanmax(np.abs(corr))
        if peak > best_corr:
            best_guess, best_corr = guess, peak
    return best_guess, best_corr
```

Supporting tools by role: an oscilloscope for waveform ground truth; a logic analyser
for trigger and boot characterization; EMFI pulsers in the PicoEMP class (open,
low-cost) up to commercial laboratory systems; near-field probe sets for EM capture; and
published DFA tooling for the cryptographic fault path. Every tool's settings file or
script is case evidence and is archived with the results it produced.

## Evidence & reporting
The evidence chain for this skill is: authorization record with destruction budget;
board photographs before and after any modification; characterization notes (clock,
rails, boot timeline); trigger definition with measured jitter; the complete attempt log
(parameters, classification, device health) for fault work; the trace set with its
inputs and collection settings for leakage work; the analysis code and its validation
against a known answer; and the confirmation runs. Report, in order: the threat model in
one paragraph (possession, lab, time, units consumed); the target decision or secret;
the method and fault model or channel; the parameter region and the measured success
rate with its denominator, or the traces-to-recovery with its method; what the result
reaches and what it does not; the defence, if any, and its measured effect; and the
limits — revisions tested, units consumed, and whether the board was modified. A finding
without a rate or a trace count is an anecdote, and is labelled as one or not reported
as a finding.

## Defence notes
- Design the decision to survive a fault: make security-critical checks redundant in
  time and form — check twice, at separated points, with different instructions and data
  representations — and default to the safe state, so a single skipped instruction lands
  on denial, not acceptance. This maps to CWE-1247, Improper Protection Against Voltage
  and Clock Glitches.
- Detect the disturbance: voltage, clock, light, and temperature sensors on security
  silicon raise alarms or reset the device when the environment leaves its operating
  envelope; a detector that firmware can ignore after one fault is decoration.
- Put secrets in silicon built for this: a secure element or a secure enclave with
  evaluated physical resistance is the structural answer the wallet cases teach — the
  devices whose seeds lived in a secure element were not emptied by glitching the
  application processor beside it.
- Make faulted outputs useless: infective computation and output verification defeat
  DFA; a device that detects an internal inconsistency must not return the faulted
  result for analysis.
- Hide and mask against leakage: masking splits secrets into shares so no single
  intermediate depends on the secret alone; hiding — noise, shuffling, random delays,
  balanced logic — raises the trace count. Both are measured defences: quote the
  traces-to-recovery before and after, per CWE-1300, Improper Protection of Physical
  Side Channels.
- Write timing-sensitive code constant-time: no early-exit comparisons on secrets, no
  secret-dependent branches or memory access in the compared path, verified by
  measurement, per CWE-208.
- Accept the residual honestly: physical resistance is a cost curve, not a wall. The
  defence goal is to push the required equipment, time, and unit count beyond the
  asset's value to the attacker the threat model actually names.

## Common mistakes
- Sweeping with an uncontrolled trigger, then reporting the device as resistant because
  nothing worked.
- Quoting width and offset across platforms without their units — percent of period on
  Lite/Pro, phase steps on Husky.
- Reporting one success with no denominator, no rate, and no confirmation run.
- Glitching a device that an open debug interface already answers, and damaging it for a
  lesser result.
- Collecting traces with drifting setup, unlogged inputs, or no known-answer validation,
  then trusting the correlation peak.
- Claiming "no leakage" from a failed recovery instead of reporting the trace count and
  setup that bound the claim.
- Treating a case study on another revision as a result on this one — or a result on a
  modified board as one on a stock board.
- Continuing past the agreed unit budget because a success felt close; the budget is a
  scope line, not a mood.

## Worked walkthrough

A complete voltage-glitching campaign against a target the operator
owns outright: a development board running analyst-written test
firmware with a deliberately glitchable check. This is the standard
way to learn a processor family's glitch behaviour before any
production unit is touched, and it produces the statistics discipline
— classifier, sweep, denominator — that a real campaign must reuse.

**Target decision.** The test firmware compares a supplied byte
against a stored value and answers `0x00` for reject, `0x99` for
accept. The security decision under test is the comparison branch:
can a crowbar glitch timed to that branch make a wrong byte be
accepted? Success is observable and unambiguous — a `0x99` response
to a byte that is not the stored value. The board is sacrificial,
current-limited, and photographed before modification; no decoupling
is removed in this first campaign, so the result is explicitly a
stock-board result.

**Trigger and observable.** The firmware raises its trigger line
immediately before the comparison and answers over the serial
protocol after it. Baseline first: 100 unglitched attempts with the
wrong byte must return 100 rejects and zero resets. A campaign whose
baseline is not boring cannot classify its faults.

```python
#!/usr/bin/env python3
"""Voltage-glitch sweep against analyst-owned test firmware.

ChipWhisperer API as documented for Lite/Pro-class hardware:
width/offset are percent of one clock period on those models
(Husky uses phase-shift steps - check help(scope.glitch) first).
Classifier: 0x99 = faulted accept, 0x00 = normal reject,
exception/timeout = reset or hang. Every attempt is logged.
"""
import csv
import time

import chipwhisperer as cw

scope = cw.scope()
target = cw.target(scope)
scope.default_setup()
scope.glitch.clk_src = "clkgen"
scope.glitch.output = "glitch_only"     # crowbar voltage glitch
scope.glitch.trigger_src = "tio4"       # target trigger line
scope.io.glitch_lp = True               # low-power crowbar
scope.glitch.repeat = 1

WRONG_BYTE = 0x42  # stored value is different; accept == fault


def attempt(ext_offset, width, offset):
    scope.glitch.ext_offset = ext_offset
    scope.glitch.width = width
    scope.glitch.offset = offset
    target.flush()
    scope.arm()
    target.simpleserial_write("p", bytearray([WRONG_BYTE]))
    if scope.capture():
        return "reset"                  # no trigger: hung or reset
    resp = target.simpleserial_read("r", 1, timeout=250)
    if not resp:
        return "reset"
    return "success" if resp[0] == 0x99 else "normal"


def power_cycle():
    scope.io.target_pwr = False
    time.sleep(0.05)
    scope.io.target_pwr = True
    time.sleep(0.05)


rows = []
for ext_offset in range(40, 81, 4):          # timing sweep first
    for width in (4.0, 6.0, 8.0, 10.0):     # then strength
        counts = {"normal": 0, "reset": 0, "success": 0}
        for _ in range(20):
            try:
                outcome = attempt(ext_offset, width, 10.0)
            except Exception:
                outcome = "reset"
            if outcome == "reset":
                power_cycle()
            counts[outcome] += 1
        rows.append((ext_offset, width, counts))
        print(ext_offset, width, counts)

with open("glitch_sweep.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["ext_offset", "width_pct", "normal", "reset", "success"])
    for ext_offset, width, c in rows:
        w.writerow([ext_offset, width, c["normal"], c["reset"], c["success"]])
```

**Reading the sweep.** The map, not any single cell, is the result.
Normal outcomes at small widths, resets dominating at large widths,
and successes — if any — in a band between them is the expected
shape. Successes scattered uniformly, including at width settings
too weak to disturb anything, indicate a classifier or firmware bug
(the wrong byte is sometimes accepted without a glitch), and the
campaign stops until the baseline is clean again.

**Confirmation with a denominator.** Take the best cell and run it
long enough to quote a rate with a confidence interval, computed
from the log rather than asserted:

```python
#!/usr/bin/env python3
"""Success rate + Wilson 95% interval from a confirmation log."""
import math

def wilson(successes, attempts, z=1.96):
    if attempts == 0:
        return (0.0, 0.0, 0.0)
    p = successes / attempts
    denom = 1 + z * z / attempts
    centre = (p + z * z / (2 * attempts)) / denom
    half = z * math.sqrt(p * (1 - p) / attempts
                         + z * z / (4 * attempts * attempts)) / denom
    return p, max(0.0, centre - half), min(1.0, centre + half)

# Example confirmation counts from the log (replace with your run):
p, lo, hi = wilson(successes=17, attempts=200)
print(f"success rate {p:.1%}  (95% Wilson interval {lo:.1%}-{hi:.1%})")
print(f"median attempts to first success ~= {1/p:.0f}" if p else "no success")
```

**Defence validation, same measures.** The firmware is rebuilt with
the comparison checked twice, at separated points, defaulting to
reject, and the identical sweep and confirmation are re-run. The
report states the change in the same units: success rate before and
after, resets before and after, wall-clock cost per success. A
defence that merely moves the success band to a different
`ext_offset` is reported as exactly that.

**Disposition.** Board health is verified with a final unglitched
baseline; the sweep CSV, scope settings (with units and hardware
model), firmware source and hash, and board photographs are archived
as the evidence set. The result is claimed for this board, this
silicon revision, and this firmware only — transfer to a production
unit is a new campaign, not an extrapolation.

## Self-check
- [ ] The target decision or secret is named, and success has an observable definition,
  before any fault or trace.
- [ ] Authorization names fault and leakage work and a unit destruction budget, in
  writing.
- [ ] The trigger, its delay, and its jitter are measured and logged; parameters are
  quoted with their platform units.
- [ ] Every attempt or trace is logged with its inputs and classification; rates carry
  denominators.
- [ ] Recovered secrets are confirmed independently and handled under the case data
  rules.
- [ ] Defences are reported by measured change in rate or trace count, and limits name
  the revisions and units tested.

## Sources & references
- NewAE Technology, ChipWhisperer documentation — glitch and capture API, target boards,
  and training material: https://chipwhisperer.readthedocs.io/
- wallet.fail (Nedospasov, Roth, Datko), "wallet.fail" talk, 35th Chaos Communication
  Congress, 2018 — STM32 glitching and hardware-wallet attacks: https://wallet.fail/
- Kraken Security Labs, "Kraken Identifies Critical Flaw in Trezor Hardware Wallets"
  (2020) and the KeepKey STM32F205 glitching write-up (2019): https://blog.kraken.com/
- LimitedResults, "ESP32 Flash Encryption and Secured Boot Bypass" (2019):
  https://limitedresults.com/
- Kocher, Jaffe, Jun, "Differential Power Analysis", CRYPTO 1999; and Kocher, "Timing
  Attacks on Implementations of Diffie-Hellman, RSA, DSS, and Other Systems", CRYPTO
  1996.
- Skorobogatov and Anderson, "Optical Fault Induction Attacks", CHES 2002.
- Genkin, Shamir, Tromer, "RSA Key Extraction via Low-Bandwidth Acoustic Cryptanalysis",
  CRYPTO 2014.
- GliGli et al., the Xbox 360 Reset Glitch Hack (2011), as published at the time.
- CWE-1247: Improper Protection Against Voltage and Clock Glitches:
  https://cwe.mitre.org/data/definitions/1247.html
- CWE-1300: Improper Protection of Physical Side Channels:
  https://cwe.mitre.org/data/definitions/1300.html
- CWE-208: Information Exposure Through Timing Discrepancy:
  https://cwe.mitre.org/data/definitions/208.html
- Ledger Donjon and Riscure public research blogs — secure element evaluation, EMFI, and
  laser fault injection write-ups: https://donjon.ledger.com/ and
  https://www.riscure.com/

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| ChipWhisperer documentation | https://chipwhisperer.readthedocs.io/ | Capture/glitch API, target boards and training; check units per hardware model |
| NewAE Technology — PicoEMP | https://github.com/newaetech/chipshouter-picoemp | Open-hardware EMFI pulse tool class named in the EMFI section |
| wallet.fail — 35C3 | https://wallet.fail/ | Published STM32/hardware-wallet fault-injection case study |
| Kraken Security Labs — Kraken Identifies Critical Flaw in Trezor Hardware Wallets | https://blog.kraken.com/product/security/kraken-identifies-critical-flaw-in-trezor-hardware-wallets | STM32 extension, boot-timing characterization and passphrase mitigation |
| LimitedResults — ESP32 Flash Encryption and Secured Boot Bypass | https://www.limitedresults.com/results/pwn-the-esp32-forever-flash-encryption-and-sec-boot-keys-extraction | ESP32 secure-boot/flash-encryption glitching case |
| CWE-1247: Improper Protection Against Voltage and Clock Glitches | https://cwe.mitre.org/data/definitions/1247.html | Weakness mapping for redundant, fail-safe security decisions |
| CWE-1300: Improper Protection of Physical Side Channels | https://cwe.mitre.org/data/definitions/1300.html | Weakness mapping for masking/hiding defence measurement |
| CWE-208: Information Exposure Through Timing Discrepancy | https://cwe.mitre.org/data/definitions/208.html | Timing-channel mapping and constant-time defence |
| Ledger Donjon | https://donjon.ledger.com/ | Secure-element evaluation and physical-attack research |
| Riscure | https://www.riscure.com/ | EMFI/laser and side-channel evaluation research index |

*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

fault-injection-side-channels - plan and measure before you glitch.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/fault_injection.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py fault-injection --help
```

Sinopsis: `usage: fault_injection [-h] [--url URL] [--host HOST] [--port PORT] [--n N] [--target TARGET] [--trigger TRIGGER] [--oracle ORACLE] [--lo LO] [--hi HI] [--step STEP] [--timeout TIMEOUT] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py fault-injection --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py fault-injection --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | — |
| `--host HOST` | — |
| `--port PORT` | — |
| `--n N` | — |
| `--target TARGET` | — |
| `--trigger TRIGGER` | — |
| `--oracle ORACLE` | — |
| `--lo LO` | — |
| `--hi HI` | — |
| `--step STEP` | — |
| `--timeout TIMEOUT` | — |
| `--out OUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
