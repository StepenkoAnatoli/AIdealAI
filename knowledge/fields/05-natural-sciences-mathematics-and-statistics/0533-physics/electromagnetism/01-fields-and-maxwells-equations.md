---
title: Fields and Maxwell's Equations
subject: 0533/electromagnetism
order: 1
levels: [6]
sources: [light-and-matter]
further_reading: [openstax-university-physics, feynman-lectures, mit-ocw, nist-codata]
---
# Fields and Maxwell's Equations

Electromagnetism explains almost everything in daily life that is not gravity: why solids are solid, how motors work, why chemistry happens, and what light is. Following the route of a first university course, this lesson moves from the force between charges to fields, Gauss's law, potential and capacitors, then to magnetic fields from currents and Faraday's law of induction. Completed by Maxwell, these become four equations, and from them follow electromagnetic waves travelling at the speed of light. Calculus is assumed; the vector-calculus forms are shown but explained in words.

## Charge, Coulomb's law and the electric field

Electric charge comes in two kinds, positive and negative. Like charges repel and unlike charges attract. Charge is conserved, and in ordinary matter it comes in whole multiples of the elementary charge e = 1.602 176 634 × 10⁻¹⁹ C, a value that has been exact by definition since the SI revision of 2019.

**Coulomb's law** gives the force between two point charges q₁ and q₂ a distance r apart:

`F = k q₁ q₂ / r²`, with `k = 1/(4πε₀) ≈ 8.988 × 10⁹ N·m²/C²`

Here ε₀ is the **vacuum electric permittivity**, whose 2022 CODATA recommended value is 8.854 187 8188 × 10⁻¹² F/m. The force acts along the line joining the charges. Forces from several charges simply add as vectors (the **superposition principle**).

Physics describes each charge as creating an **electric field** E in the space around it. A test charge q placed at a point feels a force F = qE. The field of a point charge Q points away from it (for positive Q) with strength E = kQ/r², measured in newtons per coulomb, or equivalently volts per metre. **Field lines** start on positive charges, end on negative ones, never cross, and crowd together where the field is strong.

The field is not just a convenience: changes in it travel outward at the speed of light, and it carries energy and momentum of its own.

## Gauss's law

Imagine a closed surface, such as a sphere or a box, surrounding some charges. The **electric flux** through the surface, Φ_E = ∮ E · dA, roughly counts the number of field lines poking out of it. **Gauss's law** says:

`∮ E · dA = Q_enclosed / ε₀`

The flux out of any closed surface depends only on the charge inside it. Charges outside contribute field lines that go in on one side and out on the other, adding nothing net.

Gauss's law holds for any surface, but it gives fields easily only when symmetry makes E constant over a well-chosen surface:

| Charge distribution | Gaussian surface | Field |
|---|---|---|
| point charge or uniform sphere (outside) | concentric sphere | E = Q/(4πε₀r²) |
| infinite line, charge λ per metre | coaxial cylinder | E = λ/(2πε₀r) |
| infinite plane, charge σ per square metre | short cylinder through the plane | E = σ/(2ε₀) |

Gauss's law also explains a key property of **conductors**. In equilibrium, free charges move until the field inside the metal is zero, so by Gauss's law any excess charge sits on the outer surface. A closed metal shell therefore shields its interior from outside electric fields: the principle of the Faraday cage.

## Electric potential

Because the electric force from static charges is conservative, we can define a potential energy. The **electric potential** V at a point is the potential energy per unit charge, measured in volts (1 V = 1 J/C). Moving a charge q through a potential difference ΔV changes its energy by qΔV. An electron accelerated through 1 V gains 1 **electronvolt** (eV), which is 1.602 176 634 × 10⁻¹⁹ J.

For a point charge, V = kQ/r (taking V = 0 far away). Potentials are scalars, so for many charges they simply add as numbers. The field points downhill, from high to low potential, with strength equal to the steepness of the slope. In one dimension E = −dV/dx; in three, E = −∇V.

Surfaces of equal potential are **equipotentials**. They are always perpendicular to field lines, and no work is needed to move a charge along one. The surface of a conductor in equilibrium is an equipotential.

## Capacitance and stored energy

A **capacitor** is two conductors separated by an insulator. Putting charge +Q on one and −Q on the other produces a potential difference V between them, proportional to Q:

`C = Q / V`

The constant C is the **capacitance**, measured in farads (F). For two parallel plates of area A separated by a small gap d in vacuum, Gauss's law gives a uniform field E = Q/(ε₀A) between them, so V = Ed and

`C = ε₀ A / d`

Filling the gap with an insulating material (a **dielectric**) of relative permittivity κ multiplies the capacitance by κ, because the material's molecules polarise and partly cancel the field.

Charging a capacitor takes work, which is stored as energy:

`U = ½ C V² = ½ Q V = Q² / (2C)`

Where is this energy? It can be calculated as residing in the field itself, with an **energy density** u_E = ½ε₀E² (joules per cubic metre). Capacitors smooth power supplies, store energy for camera flashes and filter signals. Large ones can hold a dangerous charge after equipment is switched off, one reason electrical work belongs to trained professionals.

## Magnetic fields from currents

Moving charges also create a **magnetic field** B, measured in teslas (T), and are acted on by one. A charge q moving with velocity v feels the **Lorentz force**:

`F = q (E + v × B)`

The magnetic part is perpendicular to both v and B, so it changes the direction of motion but never the speed: it does no work. A wire carrying current I in a field B feels F = I L × B, the basis of every electric motor.

The **Biot–Savart law** gives the field produced by a small piece of current-carrying wire, of length dl, at a point a distance r away:

`dB = (μ₀ / 4π) I dl × r̂ / r²`

where μ₀ is the **vacuum magnetic permeability**, 1.256 637 061 27 × 10⁻⁶ N/A² (2022 CODATA). Adding up the contributions from every piece of a circuit gives its field. For a long straight wire, the result is a field circling the wire with strength

`B = μ₀ I / (2π r)`

**Ampère's law** offers a shortcut when there is symmetry, much as Gauss's law does for electric fields. Going round any closed loop and adding up the component of B along the path gives μ₀ times the current threading the loop:

`∮ B · dl = μ₀ I_enclosed`

Applied to a circle around a straight wire, it reproduces B = μ₀I/(2πr) in one line. Applied to a long **solenoid** (a tightly wound coil) with n turns per metre, it gives a uniform field inside, B = μ₀nI, and nearly zero field outside. Magnetic field lines, unlike electric ones, never start or stop: they always form closed loops. There are no known isolated magnetic charges (**monopoles**).

Magnetic fields store energy too, with density u_B = B²/(2μ₀).

## Faraday's law of induction

In 1831 Michael Faraday discovered that a changing magnetic field produces an electric current in a nearby loop. Define the **magnetic flux** through a loop as Φ_B = ∫ B · dA (for a uniform field perpendicular to a flat loop of area A, simply BA). **Faraday's law** states that the induced electromotive force (emf) around the loop is

`emf = −dΦ_B/dt`

and for a coil of N turns, N times as much. The flux can change because the field changes, the loop moves or turns, or its area changes. **Lenz's law**, contained in the minus sign, says the induced current flows so as to oppose the change that causes it. Otherwise, energy would be created from nothing.

There is a deeper reading. The emf around a loop is the work done per unit charge by an electric field going round it, ∮ E · dl. So Faraday's law says that **a changing magnetic field creates an electric field** whose lines form closed loops, even with no wire present at all. This induced field cannot be described by a potential.

Induction underlies generators, transformers, induction hobs, wireless chargers and guitar pickups.

## Maxwell's equations

By the 1860s these laws were known, but James Clerk Maxwell noticed that Ampère's law, as it stood, contradicted conservation of charge when currents change. Think of a capacitor being charged: a current flows in the wire but no charge crosses the gap, yet a magnetic field is found around the gap too. Maxwell added a term, now called the **displacement current**, ε₀ dΦ_E/dt: **a changing electric field also creates a magnetic field**. With that term, the laws of electricity and magnetism form a complete, consistent set.

In integral form, for any closed surface or closed loop:

| Law | Equation | Meaning |
|---|---|---|
| Gauss (electric) | ∮ E · dA = Q_enc/ε₀ | charges are sources of electric field |
| Gauss (magnetic) | ∮ B · dA = 0 | no magnetic charges; B lines close on themselves |
| Faraday | ∮ E · dl = −dΦ_B/dt | a changing B makes a circulating E |
| Ampère–Maxwell | ∮ B · dl = μ₀I_enc + μ₀ε₀ dΦ_E/dt | currents and a changing E make a circulating B |

In differential form, written with the divergence (∇·, a measure of how much a field spreads out from a point) and the curl (∇×, a measure of how much it circulates around a point), with charge density ρ and current density J:

- ∇ · E = ρ/ε₀
- ∇ · B = 0
- ∇ × E = −∂B/∂t
- ∇ × B = μ₀J + μ₀ε₀ ∂E/∂t

Together with the Lorentz force law, these equations contain all of classical electromagnetism.

## Electromagnetic waves and why c follows

Take empty space, with no charges or currents, so ρ = 0 and J = 0. Faraday's law says a changing B makes E; the Ampère–Maxwell law says a changing E makes B. Each can sustain the other, so a disturbance can travel on its own, with no medium.

The mathematics takes three steps. Take the curl of Faraday's law. A vector identity turns the left side into ∇(∇·E) − ∇²E, and since ∇·E = 0 in empty space, that is just −∇²E. The right side becomes −∂/∂t (∇ × B), and the Ampère–Maxwell law replaces ∇ × B with μ₀ε₀ ∂E/∂t. The result is

`∇²E = μ₀ ε₀ ∂²E/∂t²`

This is the standard **wave equation**, whose solutions are waves moving at speed 1/√(coefficient). B obeys the same equation. So electromagnetic waves travel at

`c = 1 / √(μ₀ ε₀)`

Maxwell computed this from electrical measurements alone, found it matched the measured speed of light, and concluded that light is an electromagnetic wave. Heinrich Hertz generated and detected radio waves in the late 1880s, confirming the prediction.

Properties of these waves in vacuum:

- E and B are perpendicular to each other and to the direction of travel: the waves are transverse.
- Their strengths are linked by E = cB.
- They carry energy. The power per unit area is given by the **Poynting vector**, S = (1/μ₀) E × B, which points along the direction of travel. For a sinusoidal wave the average intensity is I = ½cε₀E₀², where E₀ is the peak field.
- They also carry momentum, so light exerts a small pressure.

Since 2019 the SI fixes c = 299 792 458 m/s exactly, and μ₀ and ε₀ are measured quantities linked by c² = 1/(μ₀ε₀). Before 2019, μ₀ was defined as exactly 4π × 10⁻⁷ N/A²; today it still agrees with that value to better than one part in a billion.

## Worked examples

**Example 1: Coulomb force.** Two charges of +1.0 μC sit 0.10 m apart. What force acts on each?

1. F = kq₁q₂/r² = 8.988 × 10⁹ × (1.0 × 10⁻⁶)² / (0.10)².
2. F = 8.988 × 10⁹ × 10⁻¹² / 10⁻² = 0.899 N, repulsive. Microcoulombs are a lot of charge.

**Example 2: a charged sphere.** A metal sphere of radius 0.10 m carries 5.0 nC. Find the field and potential at its surface, and the field 0.20 m from its centre.

1. By Gauss's law, outside the sphere it acts like a point charge at its centre.
2. At the surface: E = kQ/R² = 8.988 × 10⁹ × 5.0 × 10⁻⁹ / 0.010 = 4490 N/C.
3. V = kQ/R = 8.988 × 10⁹ × 5.0 × 10⁻⁹ / 0.10 = 449 V.
4. At r = 0.20 m, the field falls by a factor 4: E = 1120 N/C. Inside the metal, E = 0.

**Example 3: a parallel-plate capacitor.** Plates of area 0.010 m² are 1.0 mm apart in air (treat as vacuum) and connected to 100 V.

1. C = ε₀A/d = 8.854 × 10⁻¹² × 0.010 / 0.0010 = 8.85 × 10⁻¹¹ F = 88.5 pF.
2. Q = CV = 8.85 × 10⁻⁹ C, about 8.9 nC.
3. U = ½CV² = 0.5 × 8.85 × 10⁻¹¹ × 100² = 4.4 × 10⁻⁷ J.
4. The field between the plates is E = V/d = 100 / 0.0010 = 1.0 × 10⁵ V/m.

**Example 4: the field of a wire.** A long straight wire carries 10 A. What is B at 5.0 cm?

1. B = μ₀I/(2πr) = 1.2566 × 10⁻⁶ × 10 / (2π × 0.050).
2. B = 4.0 × 10⁻⁵ T = 40 μT, comparable to Earth's own magnetic field.

**Example 5: induction.** A coil of 200 turns, area 0.010 m², sits in a uniform field of 0.50 T perpendicular to it. The field falls to zero in 0.10 s at a steady rate. What emf is induced?

1. Change in flux per turn: ΔΦ = 0.50 × 0.010 = 0.0050 Wb.
2. emf = NΔΦ/Δt = 200 × 0.0050 / 0.10 = 10 V.

**Example 6: c from the constants, and the fields in sunlight.**

1. c = 1/√(μ₀ε₀) = 1/√(1.256 637 061 27 × 10⁻⁶ × 8.854 187 8188 × 10⁻¹²) = 2.997 924 58 × 10⁸ m/s.
2. Sunlight above Earth's atmosphere has an average intensity of about 1361 W/m². Using I = ½cε₀E₀², E₀ = √(2I/(cε₀)) = √(2 × 1361 / (2.998 × 10⁸ × 8.854 × 10⁻¹²)) ≈ 1010 V/m.
3. B₀ = E₀/c ≈ 3.4 × 10⁻⁶ T, a few microtesla.

## Common mistakes

- Adding field strengths as plain numbers. Fields are vectors; add components.
- Thinking Gauss's law fails without symmetry. It always holds; symmetry is only needed to use it to find E easily.
- Confusing potential (volts, a scalar) with field (volts per metre, a vector). A point can have zero field but non-zero potential, as inside a charged conductor.
- Believing magnetic forces can speed up a charge. The magnetic force is perpendicular to velocity and does no work.
- Forgetting the minus sign (Lenz's law) in Faraday's law, or thinking only a moving magnet can induce an emf. Any change in flux will do.
- Treating the displacement current as a flow of charge. It is a changing electric field, not moving charge.

## Key terms

- **Electric field**: force per unit charge, E = F/q.
- **Gauss's law**: the electric flux out of a closed surface equals the enclosed charge divided by ε₀.
- **Electric potential**: potential energy per unit charge, in volts.
- **Capacitance**: charge stored per volt, C = Q/V, in farads.
- **Lorentz force**: F = q(E + v × B), the force on a moving charge.
- **Biot–Savart law**: the field produced by each small element of current.
- **Ampère's law**: the circulation of B around a loop equals μ₀ times the current through it.
- **Faraday's law**: a changing magnetic flux induces an emf, emf = −dΦ_B/dt.
- **Lenz's law**: induced currents oppose the change that caused them.
- **Displacement current**: Maxwell's term ε₀ dΦ_E/dt, a changing electric field acting as a source of B.
- **Maxwell's equations**: the four laws that together describe all classical electromagnetic fields.
- **Poynting vector**: S = E × B/μ₀, the energy flow per unit area in an EM field.

## Check yourself

1. The distance between two charges is tripled. What happens to the force between them?
Answer: It falls to one ninth, since F is proportional to 1/r².

2. A closed surface surrounds a +3 nC and a −3 nC charge. What is the net electric flux through it?
Answer: Zero, because the enclosed charge totals zero.

3. A parallel-plate capacitor's gap is halved while it stays connected to the same battery. What happens to C and to the stored energy?
Answer: C doubles (C = ε₀A/d), and with V fixed, U = ½CV² also doubles.

4. Use Ampère's law to find B inside a solenoid with 1000 turns per metre carrying 2.0 A.
Answer: B = μ₀nI = 1.2566 × 10⁻⁶ × 1000 × 2.0 = 2.5 × 10⁻³ T, or 2.5 mT.

5. A magnet is pushed toward a loop with its north pole first. Which way does the induced current flow, as seen from the magnet?
Answer: Anticlockwise, so that the loop's face toward the magnet becomes a north pole that opposes the approach.

6. What problem with Ampère's law did Maxwell's displacement current solve?
Answer: Without it, the law gave contradictory answers for changing currents, such as around a charging capacitor, and broke conservation of charge.

7. In an electromagnetic wave in vacuum the electric field peaks at 300 V/m. What is the peak magnetic field?
Answer: B = E/c = 300 / (3.00 × 10⁸) = 1.0 × 10⁻⁶ T, or 1 μT.

## Sources and further reading
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 2, chapters 5 to 8 (charges, Gauss's law, potential, capacitance) and 11 to 13 and 16 (magnetic forces and fields, induction, EM waves).
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume II, chapters 1 to 4 on fields and electrostatics, and chapter 18 on Maxwell's equations (read online; link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): the electricity and magnetism course 8.02, with lecture notes, worked problems and demonstrations.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): current values of ε₀, μ₀, e and c, and notes on the 2019 SI.
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the volume on electricity and magnetism, including fields and electromagnetic waves.
