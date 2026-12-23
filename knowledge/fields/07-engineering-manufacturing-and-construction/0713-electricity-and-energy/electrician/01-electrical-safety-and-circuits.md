---
title: Electrical Safety and Circuits
subject: 0713/electrician
order: 1
levels: [3, 4, 5]
sources: [light-and-matter, osha-1926, wikipedia-en]
further_reading: [openstax-university-physics, icc-codes]
---
# Electrical Safety and Circuits

Electricity powers almost everything in a modern home, yet most people never think about how it reaches the socket or what stops it from hurting them. This lesson explains the physics behind household electricity, the difference between alternating and direct current, how circuits are arranged, what fuses, circuit breakers, earthing and residual-current devices do, how to read energy use on a bill, and why work on mains wiring must be done by a licensed electrician. It teaches understanding and safety, not how to wire anything. Wiring rules differ between countries and are set out in national codes; in most places it is illegal as well as dangerous for an untrained person to work on fixed mains wiring.

## Charge, voltage, current and resistance

Electricity is the movement of electric **charge**, usually carried by electrons in metal wires. Four quantities describe a circuit:

| Quantity | Symbol | Unit | Meaning | Water analogy |
|---|---|---|---|---|
| Voltage (potential difference) | V | volt (V) | Energy given to each unit of charge; the "push" | Pressure |
| Current | I | ampere (A) | Rate of flow of charge | Flow rate |
| Resistance | R | ohm (Ω) | Opposition to current | Narrowness of a pipe |
| Power | P | watt (W) | Rate of energy transfer | Flow × pressure |

They are linked by two key relationships:

- **Ohm's law**: `V = I × R`. For a fixed resistance, double the voltage and the current doubles.
- **Power**: `P = V × I`. Combining with Ohm's law also gives `P = I² R` and `P = V² / R`.

The formula P = I²R explains why cables get hot: any wire has some resistance, so a current through it turns some energy into heat. A cable that is too thin for its current, or a loose connection with extra resistance, can overheat and start a fire.

A **circuit** must be a complete loop: current leaves the supply, passes through the load (a lamp, a heater) and returns. Break the loop with a switch, and current stops.

### Series and parallel circuits

Components can be connected in two basic ways:

- **Series**: one after another in a single path. The same current flows through each, and the voltages add up. If one part fails open, everything stops. Total resistance R = R₁ + R₂ + ...
- **Parallel**: side by side, each across the same voltage. Currents add up, and each branch works independently. Total resistance follows 1/R = 1/R₁ + 1/R₂ + ...

Household outlets and lights are wired in **parallel**, so every appliance gets the full supply voltage and switching one off does not affect the others. The consequence is that each extra appliance draws more current from the same supply cable. Plug in too many high-power appliances on one circuit and the total current can exceed what the cable can safely carry. That is the job of the protective devices described below.

## AC and DC

**Direct current (DC)** flows steadily in one direction. Batteries, solar panels and the electronics inside phones and computers use DC.

**Alternating current (AC)** reverses direction many times a second, following a smooth wave. Mains electricity in homes is AC. The number of cycles per second is the **frequency**, measured in hertz (Hz). Common mains systems include:

- About **230 V at 50 Hz**: most of Europe, Israel, much of Asia, Africa and Australia.
- About **120 V at 60 Hz**: the United States, Canada and some other countries.
- **100 V** in Japan, with 50 Hz in the east and 60 Hz in the west.

Because AC voltage changes all the time, the figure quoted is the **root-mean-square (RMS)** value: the steady DC voltage that would deliver the same heating power. The peak voltage is higher by a factor of √2, so 230 V RMS peaks at about 325 V and 120 V RMS at about 170 V.

Why use AC for the grid? The main reason is the **transformer**, which can raise or lower AC voltage efficiently but does not work with steady DC. Power stations step voltage up for long-distance transmission. For the same power, higher voltage means lower current (P = VI), and lower current means much lower heating losses in the lines (P = I²R). Transformers near homes step it back down. This advantage helped AC win the "war of the currents" against Thomas Edison's DC systems in the late 1880s and 1890s. Today, power electronics also allow very long high-voltage DC links in some places.

## How electricity reaches your socket

A typical home supply works like this, though details vary by country:

1. The **utility** supplies power through overhead lines or underground cables to a **service head** or main fuse, then a **meter**.
2. A **consumer unit**, **distribution board** or **panel** divides the supply into separate **final circuits**: lights, sockets, cooker, water heater, and so on.
3. Each circuit has its own **protective device** (fuse or circuit breaker) sized for its cable.

Most household circuits have three conductors:

- The **line** (live, phase or hot) conductor, which carries the supply voltage relative to earth.
- The **neutral** conductor, which carries current back and is kept close to earth potential.
- The **protective earth** (ground) conductor, which normally carries no current and connects exposed metal parts to earth for safety.

Colour codes differ between countries and have changed over time, so colours alone must never be trusted to show which wire is which.

## Protection: fuses and circuit breakers

A **fuse** contains a thin wire that melts and breaks the circuit if the current is too high for too long. A **circuit breaker** does the same job with a switch that trips automatically and can be reset. They respond to:

- **Overload**: too much current for too long, for example too many heaters on one circuit. The cable would slowly overheat.
- **Short circuit**: a direct, low-resistance path between line and neutral (or earth), producing a very large current in a fraction of a second.

The essential point is that **fuses and breakers mainly protect the wiring and prevent fires**. They are rated in amps, usually far more than enough to kill a person. A current of a few tens of milliamps through the body can be fatal, while a typical household breaker is rated in amps. A fuse or breaker alone does not protect people from electric shock.

## Earthing and residual-current protection

### Earthing (grounding)

If a fault inside an appliance connects the live wire to its metal case, anyone touching the case could become the path to earth. **Earthing** connects the metal case through the protective earth conductor to the earth. A fault then causes a large current to flow through the earth wire instead of through a person, which makes the fuse or breaker operate quickly and disconnect the supply. **Equipotential bonding** connects metal pipes and other conductive parts so that dangerous voltage differences cannot appear between things a person might touch at the same time.

**Double-insulated** appliances (marked in many countries with a square inside a square) use two layers of insulation instead of an earth connection.

### RCDs and GFCIs

A **residual-current device** (RCD, also called RCCB; in North America a **ground-fault circuit interrupter**, GFCI) protects people directly. In a healthy circuit, the current going out on the line equals the current coming back on the neutral. If some current leaks to earth, perhaps through a person, the two no longer match. The RCD senses this difference and switches off in a fraction of a second.

- RCDs used for added protection of people are commonly rated to trip at **30 mA** of leakage.
- North American GFCIs for personal protection trip at a much lower level, about **4 to 6 mA**.

They do not prevent the shock entirely, but they cut it off quickly enough that it is very unlikely to be fatal in most circumstances. Codes in many countries require them for bathrooms, outdoor sockets, kitchens, construction sites and other wet or high-risk places. The test button should be pressed regularly as the maker advises.

## Electric shock: why mains electricity is dangerous

The harm from electric shock depends mainly on the **current** through the body, the **path** it takes (hand to hand or hand to foot passes through the heart), and how **long** it flows. Approximate effects of AC at mains frequency are often summarised as follows, though thresholds vary widely between people and situations:

- Around 1 mA: just felt as a tingle.
- Around 10 mA and above: muscles can clamp, so a person may be unable to let go.
- Tens of milliamps and above, for long enough: risk of **ventricular fibrillation**, a heart rhythm that stops the heart pumping and is often fatal without immediate treatment.
- Higher currents: severe burns, deep tissue damage.

Body resistance varies hugely. Wet skin, sweat, cuts, standing on a wet floor or in a bath all lower it and raise the current for the same voltage. This is why water and electricity are such a dangerous combination.

Other dangers of mains and higher voltage include **arc flash** (an explosive electrical arc that causes burns and blindness), fires from overheated connections, and falls caused by a shock while on a ladder. On construction sites, contact with **overhead power lines** by cranes, ladders and scaffold poles is a well-known cause of death.

## Why mains work needs a licensed electrician

In many countries, electrical installation work is restricted by law to licensed or registered electricians, and most new work must be inspected or certified. The reasons are practical:

- **Faults can be invisible.** A circuit can work perfectly yet be lethal: a missing earth, a reversed connection or a wrong cable size shows no symptoms until something goes wrong.
- **Testing needs training and instruments.** Electricians verify safe isolation, earth continuity, insulation resistance and the speed of protective devices with proper test equipment and procedures.
- **Codes are detailed and local.** Cable sizes, protective device ratings, RCD requirements and installation methods depend on the country's wiring rules, the cable type, how it is installed and its length. They cannot be reduced to a few rules of thumb.
- **Mistakes harm others.** A fault may injure a family member, a future owner or a firefighter years later.

Safe habits for everyone: never work on fixed wiring yourself; do not overload sockets or daisy-chain extension leads; replace damaged cords and plugs rather than taping them; keep electrical equipment away from water; use RCD protection for outdoor tools; and if someone is receiving a shock, do not touch them until the power is off, then call emergency services.

## Energy and your bill

Power is a rate (watts); **energy** is power multiplied by time. Electricity suppliers sell energy in **kilowatt-hours** (kWh): the energy used by a 1,000 W appliance running for one hour.

`energy (kWh) = power (kW) × time (h)`

`cost = energy (kWh) × price per kWh`

Prices per kWh vary greatly between countries, suppliers and times of day, and many bills add a fixed daily charge. High-power appliances that heat things (kettles, ovens, water heaters, space heaters, tumble dryers) or run for long hours (refrigerators, heating and cooling systems) dominate most household bills. Small devices on standby add up slowly but continuously.

## Worked examples

### Example 1: Current drawn by an appliance

A 2,300 W heater runs on a 230 V supply. Current I = P / V = 2,300 / 230 = **10 A**. Its resistance when hot is R = V² / P = 230² / 2,300 = 52,900 / 2,300 = **23 Ω**.

A 1,500 W heater on a 120 V supply draws I = 1,500 / 120 = **12.5 A**. For the same power, the lower-voltage system needs more current, and so thicker cables.

### Example 2: Will the breaker trip?

A 230 V circuit is protected by a 16 A breaker (an example rating). The maximum power it can supply continuously is about 16 × 230 = **3,680 W**. A 3,000 W kettle and a 2,000 W heater together draw (3,000 + 2,000) / 230 ≈ **21.7 A**, more than 16 A, so the breaker should trip on overload. It is doing its job of protecting the cable; the fix is to spread the load across circuits, not to fit a bigger breaker.

### Example 3: Energy and cost

Using an example price of 0.30 per kWh (in whatever local currency):

- A 2 kW kettle running for 3 minutes uses 2 × (3/60) = **0.1 kWh**, costing 0.1 × 0.30 = **0.03**.
- Replacing a 60 W bulb with a 10 W LED, used 5 hours a day for a year, saves (60 - 10) × 5 × 365 / 1,000 = **91.25 kWh**, worth 91.25 × 0.30 ≈ **27.38** a year.

### Example 4: Why a breaker does not protect a person

As an illustration only, suppose the total resistance of a current path through a person with wet hands is 1,000 Ω (real values vary widely). At 230 V, Ohm's law gives I = 230 / 1,000 = 0.23 A = **230 mA**, far above the level that can cause fibrillation. A 16 A breaker would not trip, because 0.23 A is tiny compared with 16 A, but a 30 mA RCD would.

## Common mistakes

- Thinking a fuse or circuit breaker protects people from shock. It protects wiring; RCDs or GFCIs protect people.
- Replacing a fuse or breaker with a higher rating because it "keeps tripping", which hides an overload or fault and risks fire.
- Trusting wire colours to identify conductors, especially in older installations or other countries.
- Assuming a switched-off appliance or light fitting is safe to touch inside; switches may break only one conductor, and other circuits may be present.
- Confusing power (kW) with energy (kWh).
- Using indoor extension leads outdoors or in wet areas without RCD protection.
- Treating one country's voltage, cable sizes or breaker ratings as universal.
- Attempting mains wiring without being qualified and licensed where the law requires.

## Key terms

- **Voltage**: energy per unit charge; the electrical "push", in volts.
- **Current**: rate of flow of charge, in amperes.
- **Resistance**: opposition to current, in ohms.
- **Ohm's law**: V = I R.
- **Power**: rate of energy transfer, P = V I, in watts.
- **Kilowatt-hour (kWh)**: energy used by 1 kW for 1 hour; the unit on electricity bills.
- **AC / DC**: alternating current that reverses direction / direct current in one direction.
- **RMS voltage**: the effective value of an AC voltage.
- **Transformer**: a device that changes AC voltage.
- **Line, neutral, earth**: the supply conductor, the return conductor, and the protective safety conductor.
- **Overload / short circuit**: too much current for too long / a very low-resistance fault path.
- **Fuse / circuit breaker**: devices that cut off excessive current to protect wiring.
- **Earthing (grounding)**: connecting exposed metal parts to earth so faults operate protective devices.
- **RCD / GFCI**: a device that trips when current leaks to earth, protecting people from shock.
- **Ventricular fibrillation**: a dangerous heart rhythm that electric shock can cause.

## Check yourself

1. A 1,200 W microwave runs on 230 V. What current does it draw?
Answer: 1,200 / 230 ≈ 5.2 A.

2. Why are household sockets wired in parallel rather than series?
Answer: So each appliance gets the full supply voltage and works independently of the others.

3. What does an RCD detect, and why does that protect people?
Answer: A difference between line and neutral currents, meaning current is leaking to earth, possibly through a person; it disconnects the supply quickly, before a shock is likely to be fatal.

4. Why does the power grid transmit electricity at high voltage?
Answer: For the same power, higher voltage means lower current, and heating losses in the lines depend on current squared (I²R).

5. What is the peak voltage of a 230 V RMS supply?
Answer: About 230 × √2 ≈ 325 V.

6. A 1.5 kW heater runs for 4 hours a day for 30 days. How much energy does it use?
Answer: 1.5 × 4 × 30 = 180 kWh.

7. A breaker keeps tripping on a circuit. Why is fitting a higher-rated breaker dangerous?
Answer: The breaker is sized to protect the cable; a higher rating lets the cable overheat and can cause a fire. The cause should be found by a qualified electrician.

8. Give two reasons why mains wiring work should be done by a licensed electrician.
Answer: Faults can be invisible and lethal, safe work needs proper testing and instruments, local codes are detailed, and mistakes can harm other people later (any two).

## Sources and further reading

- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): open physics text covering charge, current, voltage, resistance and circuits.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): the electricity and circuits chapters in volume 2 of the series, including AC, RMS values and electrical safety.
- [US OSHA construction safety standards, 29 CFR 1926](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1926): Subpart K (electrical) for one country's site rules, including ground-fault protection.
- [International Code Council building codes](https://codes.iccsafe.org): an example of how building codes reference electrical requirements; national wiring rules elsewhere differ.
- [English Wikipedia](https://en.wikipedia.org): articles on "Mains electricity", "Residual-current device", "Electric shock", "War of the currents" and "Kilowatt-hour".
