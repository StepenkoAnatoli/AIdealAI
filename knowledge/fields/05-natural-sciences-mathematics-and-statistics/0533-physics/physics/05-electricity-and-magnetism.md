---
title: Electricity and Magnetism
subject: 0533/physics
order: 5
levels: [2, 3, 6]
sources: [light-and-matter]
further_reading: [openstax-university-physics, feynman-lectures, mit-ocw, nist-codata]
---
# Electricity and Magnetism

Electricity and magnetism run the modern world, from phone chargers to power stations, and they turn out to be two faces of a single force. This lesson starts with electric charge and the forces between charges, builds up current, voltage and resistance, analyses simple circuits with Ohm's law, calculates electrical power and energy, and then explains magnetism, the force on a current, electromagnetic induction, generators and transformers. It teaches principles only: real electrical work is governed by local wiring codes and should be done by licensed professionals.

## Electric charge and electric force

Matter is made of atoms, which contain positively charged protons in the nucleus and negatively charged electrons around it. **Electric charge** is measured in coulombs (C). Every proton carries +e and every electron −e, where the **elementary charge** e = 1.602 176 634 × 10⁻¹⁹ C is exact by the 2019 definition of the SI. One coulomb is therefore the charge of about 6.24 × 10¹⁸ electrons.

Three facts about charge:

- Like charges repel; unlike charges attract.
- Charge is **conserved**: it can be moved around but not created or destroyed overall.
- Charge is **quantised**: free objects carry whole-number multiples of e.

Rubbing a balloon on hair moves electrons from one to the other, leaving both charged. Materials in which electrons move freely, such as metals, are **conductors**; materials in which they do not, such as plastic and glass, are **insulators**. **Semiconductors**, such as silicon, are in between, and their conductivity can be controlled, which makes electronics possible.

The force between two point charges is given by **Coulomb's law**:

`F = k q₁ q₂ / r²`

with k = 1/(4π ε₀) ≈ 8.99 × 10⁹ N m² C⁻². Like gravity, it is an inverse-square law, but it is vastly stronger: the electric repulsion between two protons is about 10³⁶ times their gravitational attraction. Gravity dominates on large scales only because large objects are almost perfectly neutral.

An **electric field** E describes the force per unit charge at each point: E = F/q, in newtons per coulomb (or, equivalently, volts per metre). Field lines point away from positive charges and toward negative ones.

## Current, voltage and resistance

**Current** (I) is the rate of flow of charge: I = Q/t, measured in amperes (A), where 1 A = 1 C/s. In metal wires the moving charges are electrons. By a convention fixed before electrons were discovered, **conventional current** is drawn flowing from positive to negative, opposite to the electrons' actual motion. Individual electrons drift surprisingly slowly, often less than a millimetre per second, but the electric field that pushes them spreads along the wire at close to the speed of light, so a lamp lights almost instantly.

**Potential difference** or **voltage** (V) is the energy transferred per unit charge between two points: V = E/Q. One volt is one joule per coulomb. A 9 V battery gives each coulomb that passes through it 9 J of energy. Voltage is always measured *between* two points; a voltmeter is connected across a component, in parallel.

**Resistance** (R) measures how strongly a component opposes current. It is defined as R = V/I and measured in ohms (Ω). Resistance arises because moving electrons collide with vibrating atoms in the material, turning electrical energy into thermal energy. For a uniform wire,

`R = ρ L / A`

where L is length, A is cross-sectional area and ρ (rho) is the **resistivity** of the material. Copper has a resistivity of about 1.7 × 10⁻⁸ Ω m at room temperature, which is why it is used for wiring. Longer, thinner wires have more resistance. The resistance of metals rises with temperature.

## Ohm's law and circuits

For many conductors at constant temperature, current is proportional to voltage. This is **Ohm's law**:

`V = I R`

Components that obey it are **ohmic**. Not all do: a filament lamp's resistance rises as it heats up, and a diode conducts easily in only one direction.

A circuit needs a complete loop. Components can be joined in two basic ways.

| | Series | Parallel |
|---|---|---|
| Current | the same through each component | splits between branches; branch currents add to the total |
| Voltage | shared; component voltages add to the supply voltage | the same across each branch |
| Total resistance | R = R₁ + R₂ + ... | 1/R = 1/R₁ + 1/R₂ + ... |
| If one part fails | everything stops | the other branches keep working |

Adding a resistor in parallel always *lowers* the total resistance, because it gives the current an extra path. Household sockets are wired in parallel, so each appliance gets the full supply voltage and can be switched independently.

Two rules, named after Gustav Kirchhoff, underlie all circuit analysis:

- **Junction rule**: the total current into a junction equals the total current out (charge is conserved).
- **Loop rule**: around any closed loop, the voltage rises equal the voltage drops (energy is conserved).

An ammeter measures current and is connected in series; it should have very low resistance. A voltmeter is connected in parallel and should have very high resistance.

Batteries supply **direct current** (DC), which flows one way. The mains supply is **alternating current** (AC), which reverses direction many times a second: 50 times in most of Europe, Asia, Africa and Australia (at about 230 V), and 60 times in North America (at about 120 V). Quoted AC voltages are root-mean-square (rms) values, which give the same heating effect as a DC voltage of that size.

## Electrical power, energy and safety

The power transferred in a component is

`P = V I`

and using Ohm's law this can also be written P = I² R or P = V²/R. Energy is power times time: E = P t. Electricity bills charge for energy in kilowatt-hours (1 kWh = 3.6 MJ).

The heating effect of current (P = I² R) is useful in kettles and heaters but dangerous in wiring. Too much current in a cable can overheat it and start a fire. Safety features work on simple principles:

- **Fuses and circuit breakers** cut the circuit if current exceeds a set value, protecting the wiring.
- **Earthing (grounding)** connects metal cases to the ground so that a fault sends current safely to earth and trips the protection, rather than through a person.
- **Residual-current devices** (RCDs, also called GFCIs in North America) compare the current going out and coming back and switch off quickly if some is leaking, for example through a body.
- **Double insulation** keeps live parts fully enclosed in insulating material.

It is current through the body that harms people; even currents of tens of milliamperes across the chest can be fatal. Mains electricity can kill. Never open or modify mains equipment or wiring yourself: follow local electrical codes and use a licensed electrician. Experiments in school use low-voltage supplies for this reason.

## Magnetism and the magnetic force

Magnets have two poles, north and south; like poles repel and unlike poles attract. Unlike electric charges, magnetic poles always come in pairs: cutting a magnet in half gives two smaller magnets. A **magnetic field** B, measured in teslas (T), surrounds every magnet. Earth itself has a magnetic field, which is why a compass needle points roughly north.

In 1820 Hans Christian Ørsted noticed that a wire carrying current deflects a nearby compass: **electric currents create magnetic fields**. A long straight wire is circled by field lines; a coil of wire (a solenoid) produces a field like a bar magnet, and an iron core strengthens it enormously, giving an **electromagnet** that can be switched on and off. At root, all magnetism comes from moving charges and from the intrinsic magnetic property (spin) of particles such as electrons.

A magnetic field also pushes on moving charges. A straight wire of length L carrying current I at right angles to a field B feels a force

`F = B I L`

The direction is perpendicular to both the current and the field (given by the left-hand rule or the right-hand rule, depending on which convention your course uses). For a single charge q moving at velocity v perpendicular to B, F = q v B. This force is the basis of the **electric motor**: a current-carrying coil in a magnetic field feels a turning effect, and a device called a commutator (or the electronics in modern motors) reverses the current at the right moments to keep it spinning.

## Electromagnetic induction, generators and transformers

In 1831 Michael Faraday discovered the reverse effect: a *changing* magnetic field can create a current. Moving a magnet into a coil, or moving a wire through a field, produces a voltage called an **induced electromotive force** (emf). A steady field and a stationary coil produce nothing; there must be change.

**Faraday's law** states that the induced emf equals the rate of change of **magnetic flux linkage**, where flux Φ = B A (field times the area it passes through, for a field perpendicular to the area) and the linkage is N Φ for a coil of N turns:

`emf = −N ΔΦ / Δt`

The minus sign expresses **Lenz's law**: the induced current flows in the direction that opposes the change causing it. This is energy conservation in action: you must do work to push a magnet into a coil, and that work becomes the electrical energy delivered.

A **generator** turns a coil in a magnetic field (or turns a magnet inside coils). The flux through the coil changes continuously, producing an alternating emf. For a coil of N turns and area A spinning at angular speed ω in a field B, the peak emf is N B A ω. Almost all the world's electricity, whether the turbine is driven by steam, water or wind, comes from generators working on this principle.

A **transformer** has two coils wound on a shared iron core. Alternating current in the primary coil creates a changing field in the core, which induces an alternating voltage in the secondary coil. For an ideal transformer,

`V_s / V_p = N_s / N_p`

A **step-up** transformer has more secondary turns and raises the voltage; a **step-down** transformer lowers it. Transformers only work with AC, because they need a changing flux. Since power in equals power out (very nearly, for a good transformer), raising the voltage lowers the current. Power grids transmit at high voltage for exactly this reason: the heat lost in the cables, I² R, falls sharply when the current is small.

At university level, Maxwell's equations (1860s) unify all of this. They show that a changing magnetic field makes an electric field and a changing electric field makes a magnetic field, and that together they travel as electromagnetic waves at the speed of light.

## Worked examples

**Example 1: Ohm's law.** A 9.0 V battery is connected across a 450 Ω resistor. What current flows, and how much charge passes in one hour?

1. I = V / R = 9.0 / 450 = 0.020 A = 20 mA.
2. Charge Q = I t = 0.020 × 3600 = 72 C.

**Example 2: a combined circuit.** A 6.0 Ω and a 3.0 Ω resistor are connected in parallel, and this pair is in series with a 4.0 Ω resistor across a 12 V supply. Find the current from the supply and the current in each parallel resistor.

1. Parallel pair: 1/R = 1/6.0 + 1/3.0 = 1/6.0 + 2/6.0 = 3/6.0, so R = 2.0 Ω.
2. Total: 2.0 + 4.0 = 6.0 Ω.
3. Supply current: I = 12 / 6.0 = 2.0 A.
4. Voltage across the 4.0 Ω resistor: 2.0 × 4.0 = 8.0 V; across the parallel pair: 2.0 × 2.0 = 4.0 V. Check: 8.0 + 4.0 = 12 V.
5. Branch currents: 4.0 / 6.0 = 0.67 A and 4.0 / 3.0 = 1.33 A. Check: 0.67 + 1.33 = 2.0 A, matching the junction rule.

**Example 3: a kettle.** A 2.0 kW kettle runs on a 230 V supply for 3.0 minutes. Find the current, the kettle's resistance and the energy used.

1. I = P / V = 2000 / 230 = 8.7 A.
2. R = V² / P = 230² / 2000 = 52 900 / 2000 = 26.5 Ω.
3. Energy = P t = 2000 × 180 = 360 000 J = 360 kJ.
4. In kilowatt-hours: 2.0 kW × 0.050 h = 0.10 kWh.

**Example 4: why grids use high voltage.** A power station sends 1.0 MW through a line whose total resistance is 5.0 Ω. Compare the losses when transmitting at 10 kV and at 100 kV.

1. At 10 kV: I = P / V = 1 000 000 / 10 000 = 100 A; loss = I² R = 100² × 5.0 = 50 000 W = 50 kW (5 % of the power).
2. At 100 kV: I = 10 A; loss = 10² × 5.0 = 500 W (0.05 %).
3. Ten times the voltage gives one-hundredth of the loss.

**Example 5: a transformer.** A phone charger steps 230 V mains down to 12 V. The primary coil has 2300 turns. How many turns does the secondary need (ideal transformer)?

1. N_s = N_p × V_s / V_p = 2300 × 12 / 230 = 120 turns.

**Example 6: a generator.** A coil of 100 turns, each of area 0.010 m², spins 50 times per second in a 0.20 T field. Find the peak emf.

1. ω = 2π f = 2π × 50 = 314 rad/s.
2. Peak emf = N B A ω = 100 × 0.20 × 0.010 × 314 = 62.8 V, about 63 V.

## Common mistakes

- Thinking current is "used up" in a component. The same current flows in and out; it is energy that is transferred.
- Confusing voltage (energy per charge, measured across a component) with current (flow of charge, measured through it).
- Connecting a voltmeter in series or an ammeter in parallel.
- Thinking adding resistors in parallel increases the total resistance. It always lowers it.
- Assuming Ohm's law applies to every component, including lamps and diodes.
- Believing a steady magnetic field induces a current. Only a change in flux does.
- Thinking transformers work with DC from a battery.
- Treating mains electricity as safe to experiment with. It is not; that work is for licensed professionals under local codes.

## Key terms

- **Electric charge**: a property of particles that causes electric forces, measured in coulombs.
- **Elementary charge**: the charge of a proton, e = 1.602 176 634 × 10⁻¹⁹ C, exact.
- **Electric field**: force per unit charge at a point.
- **Current**: the rate of flow of charge, in amperes.
- **Potential difference (voltage)**: energy transferred per unit charge, in volts.
- **Resistance**: the ratio of voltage to current, in ohms.
- **Resistivity**: a material property giving the resistance of a standard-sized sample.
- **Ohm's law**: V = I R, for components at constant temperature.
- **Series / parallel**: connection end-to-end on one path / across the same two points on separate paths.
- **Alternating current**: current that repeatedly reverses direction.
- **Magnetic field**: the region around a magnet or current where magnetic forces act, measured in teslas.
- **Electromagnetic induction**: production of an emf by a changing magnetic flux.
- **Lenz's law**: an induced current opposes the change that produces it.
- **Transformer**: a device that changes AC voltage using two coils on a shared core.

## Check yourself

1. How many electrons pass a point each second when the current is 1.0 A?
Answer: About 6.24 × 10¹⁸, since 1 C/s divided by 1.602 × 10⁻¹⁹ C per electron gives that number.

2. A lamp draws 0.50 A from a 12 V supply. What are its resistance and power?
Answer: R = 12 / 0.50 = 24 Ω; P = 12 × 0.50 = 6.0 W.

3. Two 10 Ω resistors are connected first in series and then in parallel. What is the total resistance each time?
Answer: 20 Ω in series; 5.0 Ω in parallel.

4. A copper wire 10 m long has a cross-sectional area of 1.0 mm². Using ρ = 1.68 × 10⁻⁸ Ω m, find its resistance.
Answer: R = ρ L / A = 1.68 × 10⁻⁸ × 10 / 1.0 × 10⁻⁶ = 0.168 Ω, about 0.17 Ω.

5. A 5.0 V charger supplies 2.0 A for one hour. How much energy is delivered, in joules and in kilowatt-hours?
Answer: E = V I t = 5.0 × 2.0 × 3600 = 36 000 J = 0.010 kWh.

6. A 0.10 m wire carrying 2.0 A lies at right angles to a 0.50 T field. What force acts on it?
Answer: F = B I L = 0.50 × 2.0 × 0.10 = 0.10 N.

7. Why must you do work to push a magnet into a coil connected in a closed circuit?
Answer: By Lenz's law, the induced current creates a field that opposes the magnet's motion, so you must push against it; that work becomes the electrical energy in the circuit.

8. What does a residual-current device do?
Answer: It compares the current flowing out on the live wire with the current returning on the neutral, and cuts the power quickly if they differ, because the difference may be flowing through a person.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the volume on electricity and magnetism, covering charge, circuits, fields and induction.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 2, chapters 5 to 14, from electric charge and fields through circuits to induction and AC circuits.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume II, on electromagnetism, including Maxwell's equations (read online; link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): course 8.02, Physics II: Electricity and Magnetism.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): exact values of e and the measured values of ε₀ and μ₀.
