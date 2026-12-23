---
title: Statistical Mechanics
subject: 0533/thermodynamics-and-statistical-mechanics
order: 1
levels: [6, 7]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, feynman-lectures, nist-codata]
---
# Statistical Mechanics

A glass of water holds about 10²⁵ molecules. Tracking them one by one is hopeless, yet the water has a definite temperature, pressure and heat capacity. Statistical mechanics explains how. It treats the large-scale properties of matter as averages over the enormous number of ways the particles can be arranged, and it turns the laws of thermodynamics from rules found by experiment into consequences of counting and probability. This lesson covers microstates and macrostates, Boltzmann's formula for entropy, where temperature comes from, the Boltzmann distribution, equipartition of energy, the Maxwell–Boltzmann distribution of molecular speeds, and an outline of the quantum statistics that govern electrons in metals and light in a hot oven.

## Microstates and macrostates

A **microstate** is a complete specification of a system at the finest level: which coin shows heads, where each molecule is and how fast it moves. A **macrostate** is what we observe in bulk: the number of heads, or the temperature and pressure of a gas. Many microstates usually give the same macrostate.

Start with four coins. There are 2⁴ = 16 equally likely microstates. Grouping them by the number of heads:

| Heads | Number of microstates W |
|---|---|
| 0 | 1 |
| 1 | 4 |
| 2 | 6 |
| 3 | 4 |
| 4 | 1 |

The **multiplicity** W of a macrostate is the number of microstates that produce it. Here "two heads" is the most likely macrostate, but "all heads" still turns up one time in sixteen.

Now take 100 coins. There are 2¹⁰⁰ ≈ 1.27 × 10³⁰ microstates. The multiplicity of exactly 50 heads is the binomial coefficient C(100, 50) ≈ 1.01 × 10²⁹, while "all heads" has W = 1. Getting between 40 and 60 heads happens about 96 % of the time. As the number of coins grows, the distribution becomes ever more sharply peaked around half heads. For 10²³ particles the peak is so sharp that departures from the most probable macrostate are, for practical purposes, never seen.

The key assumption of statistical mechanics, the **fundamental postulate**, is that an isolated system in equilibrium is equally likely to be in any of its accessible microstates. Everything else follows from counting.

## Entropy as counting: Boltzmann's formula

The Austrian physicist Ludwig Boltzmann, in the 1870s, connected the thermodynamic quantity **entropy** to multiplicity. In the form later written by Max Planck, and engraved on Boltzmann's tombstone:

`S = k ln W`

Here k = 1.380 649 × 10⁻²³ J/K is the **Boltzmann constant**, exact since the 2019 SI redefinition (NIST CODATA).

Why a logarithm? If you combine two independent systems, their multiplicities multiply (each microstate of one can pair with each microstate of the other), but entropy should add, as it does in thermodynamics. The logarithm turns products into sums: ln(W₁W₂) = ln W₁ + ln W₂.

This gives the **second law of thermodynamics** a clear meaning. A system left alone moves from less probable macrostates (small W) towards more probable ones (large W), simply because there are overwhelmingly more microstates there. Gas released into one corner of a box spreads through the whole box; it never gathers itself back into the corner, not because that is forbidden, but because the odds are absurdly small. Entropy increases because the most probable outcome, for large numbers, is effectively certain.

## Temperature from statistics

What is temperature? Consider two systems A and B that can exchange energy but are otherwise isolated. The total energy is fixed. Energy will flow until the combined multiplicity W_A × W_B, and so the total entropy, is as large as possible. At that maximum, a small transfer of energy from B to A changes S_A by as much as it changes S_B, in opposite directions:

`dS_A/dE_A = dS_B/dE_B`

Two systems in thermal equilibrium share a temperature, so this slope must be related to temperature. The definition that matches the thermometer scale is

`1/T = dS/dE`  (at fixed volume and particle number)

A system whose entropy rises steeply when it gains energy has low temperature: it gains a lot of multiplicity per joule, so energy flows into it. A hot system gains little entropy per joule and gives energy away. Heat flows from hot to cold because that direction increases total entropy. Temperature is not "the amount of heat" but a measure of how eager a system is to give energy away.

At room temperature (300 K) the characteristic thermal energy is k T ≈ 0.0259 eV, about 1/40 eV. This number decides a great deal: chemical bonds (a few eV) are stable at room temperature, while weak attractions of a few hundredths of an eV are constantly broken and reformed.

## The Boltzmann distribution

Now consider a small system, such as one molecule, in contact with a large reservoir at temperature T. The probability that the small system is in a particular state of energy E is

`P(E) ∝ e^(−E / kT)`

The factor e^(−E/kT) is the **Boltzmann factor**. The reasoning: if the small system takes energy E, the reservoir has E less, and its multiplicity drops by a factor e^(−E/kT), using the definition of temperature above. States with energy much more than kT are exponentially rare; states within a few kT are well populated.

To turn proportionality into probability, divide by the sum over all states, the **partition function**:

`Z = Σ e^(−E_i / kT)`  and  `P_i = e^(−E_i / kT) / Z`

If several states share the same energy, count each one; the number of states at a given energy is its **degeneracy** g.

The Boltzmann distribution explains a great deal:

- **The atmosphere thins with height**, because a molecule's potential energy m g h appears in the Boltzmann factor.
- **Reaction rates rise steeply with temperature**, because only molecules with energy above a barrier react, and their fraction grows like e^(−E_a/kT) (the Arrhenius law in chemistry).
- **Stellar spectra** depend on which atomic levels are populated, which depends on temperature.

## Equipartition of energy

For a classical system in equilibrium, a powerful shortcut follows from the Boltzmann distribution: **every quadratic term in the energy has average value ½ k T**. Each such term is called a **degree of freedom**.

- A monatomic gas atom (helium, argon) has kinetic energy ½mv_x² + ½mv_y² + ½mv_z²: three quadratic terms, average energy (3/2) k T.
- A diatomic molecule (nitrogen, oxygen) at room temperature can also rotate about two axes: five terms, (5/2) k T.
- An atom in a solid vibrates in three directions, each with kinetic and potential terms: six terms, 3 k T.

Per mole, multiplying by the Avogadro constant turns k into the gas constant R = 8.314 J/(mol K). So equipartition predicts molar heat capacities at constant volume:

| Substance | Degrees of freedom | Predicted C_V | Typical measured value near room temperature |
|---|---|---|---|
| Monatomic gas | 3 | (3/2)R = 12.5 J/(mol K) | about 12.5 |
| Diatomic gas | 5 | (5/2)R = 20.8 J/(mol K) | about 20.8 for N₂ |
| Simple solid | 6 | 3R = 24.9 J/(mol K) | close to 25 for many metals |

The solid result had been found empirically by Dulong and Petit in 1819.

Equipartition also failed in revealing ways. Why does a diatomic molecule not show its vibrational degrees of freedom at room temperature? Why does the heat capacity of diamond fall far below 3R? Why does a hot oven not radiate infinite energy at short wavelengths, as classical equipartition applied to light predicts (the "ultraviolet catastrophe")? The answer in each case is quantisation: when the spacing between energy levels is much larger than kT, the Boltzmann factor for the first excited level is tiny, and that degree of freedom is **frozen out**. These failures were among the first clues to quantum mechanics.

## The Maxwell–Boltzmann distribution of speeds

In a gas at temperature T, molecules do not all move at the same speed. James Clerk Maxwell derived the distribution in 1860, and Boltzmann later put it on firm statistical ground. The fraction of molecules with speeds between v and v + dv is

`f(v) dv = 4π (m / 2πkT)^(3/2) v² e^(−mv²/2kT) dv`

The v² factor counts the growing number of ways to have speed v (velocity directions on a sphere of radius v), while the exponential is the Boltzmann factor for kinetic energy. The result rises from zero, peaks, and has a long tail at high speeds. Three characteristic speeds:

- most probable speed: `v_p = √(2kT/m)`
- mean speed: `v_mean = √(8kT/πm)`
- root-mean-square speed: `v_rms = √(3kT/m)`

They always come in the order v_p < v_mean < v_rms. Heavier molecules move more slowly at the same temperature; the average kinetic energy, (3/2) k T, is the same for all. The high-speed tail matters: it is why water evaporates below its boiling point and why light gases such as hydrogen and helium slowly escape from Earth's upper atmosphere.

## Quantum statistics in outline

Classical statistics treats particles as distinguishable and lets any number share a state. Quantum mechanics changes both. Identical particles are truly indistinguishable, and they come in two families (see the lesson on spin):

- **Fermions** (electrons, protons, neutrons) obey the Pauli exclusion principle: at most one per quantum state. They follow **Fermi–Dirac statistics**: the average number in a state of energy E is 1 / (e^((E − μ)/kT) + 1), where μ is the chemical potential.
- **Bosons** (photons, helium-4 atoms) can pile into the same state without limit. They follow **Bose–Einstein statistics**: average number 1 / (e^((E − μ)/kT) − 1).

When states are sparsely occupied (high temperature, low density), both reduce to the classical Boltzmann factor. When they are crowded, the differences are dramatic:

- **Electrons in metals** fill states up to the **Fermi energy**, about 7 eV for copper, far above kT. Only the few electrons within about kT of the top can absorb heat, which is why electrons contribute so little to a metal's heat capacity, a puzzle classical physics could not solve.
- **White dwarf and neutron stars** are held up against gravity by the exclusion principle (degeneracy pressure).
- **Blackbody radiation**: treating light as a gas of photons obeying Bose–Einstein statistics gives Planck's 1900 radiation law, which removes the ultraviolet catastrophe.
- **Bose–Einstein condensation**: predicted by Satyendra Nath Bose and Einstein in 1924–1925, in which a large fraction of bosons drop into the single lowest state. It was first made in a dilute gas on 5 June 1995 by Eric Cornell and Carl Wieman, using rubidium atoms cooled below 170 nanokelvin (Nobel Prize 2001, shared with Wolfgang Ketterle). Superfluid helium is a related phenomenon.

## Worked examples

**Example 1: counting coins.** For 100 fair coins, compare the probability of exactly 50 heads with that of all heads.

1. Total microstates: 2¹⁰⁰ = 1.268 × 10³⁰.
2. W(50 heads) = C(100, 50) = 100! / (50! 50!) ≈ 1.009 × 10²⁹, so P = 1.009 × 10²⁹ / 1.268 × 10³⁰ ≈ 0.080.
3. W(all heads) = 1, so P = 1 / 1.268 × 10³⁰ ≈ 7.9 × 10⁻³¹.
4. Even the single most likely macrostate has only an 8 % chance; but the range 40 to 60 heads covers about 96 %. With more coins the peak narrows further.

**Example 2: sharing energy.** Two tiny "Einstein solids", A and B, each have 3 oscillators. They share 6 indivisible units of energy. The number of ways to put q units into N oscillators is C(q + N − 1, q). Find the most probable split.

1. For A with q_A units: W_A = C(q_A + 2, q_A); W_B uses q_B = 6 − q_A.
2. q_A = 0: 1 × 28 = 28. q_A = 1: 3 × 21 = 63. q_A = 2: 6 × 15 = 90. q_A = 3: 10 × 10 = 100. q_A = 4: 90. q_A = 5: 63. q_A = 6: 28.
3. Total: 462 microstates. The even split (3, 3) is most probable, with probability 100/462 ≈ 0.22.
4. With 10²³ oscillators the same counting gives a peak so narrow that the even split, which corresponds to equal temperatures, is effectively certain.

**Example 3: Boltzmann factors.** (a) At 300 K, what is the population ratio of two states 0.10 eV apart? (b) In the Sun's photosphere (about 5800 K), what is the ratio of hydrogen atoms in n = 2 to n = 1? The energy gap is 10.2 eV, and the degeneracies are 8 and 2.

1. (a) kT = 1.380 649 × 10⁻²³ × 300 / 1.602 × 10⁻¹⁹ = 0.0259 eV. Ratio = e^(−0.10/0.0259) = e^(−3.87) ≈ 0.021.
2. (b) kT = 0.500 eV. Ratio = (8/2) × e^(−10.2/0.500) = 4 × e^(−20.4) ≈ 5.4 × 10⁻⁹.
3. Only about five in a billion hydrogen atoms are ready to absorb Balmer lines, which is why these lines are strongest in hotter stars of around 10 000 K.

**Example 4: molecular speeds.** Find the three characteristic speeds of nitrogen molecules (mass 28.01 u, with 1 u = 1.661 × 10⁻²⁷ kg) at 300 K.

1. m = 28.01 × 1.661 × 10⁻²⁷ = 4.652 × 10⁻²⁶ kg, and k T = 4.142 × 10⁻²¹ J.
2. v_p = √(2kT/m) = √(1.781 × 10⁵) ≈ 422 m/s.
3. v_mean = √(8kT/πm) ≈ 476 m/s.
4. v_rms = √(3kT/m) ≈ 517 m/s, faster than the speed of sound in air (about 343 m/s at 20 °C), as you would expect since sound is carried by molecular motion.

**Example 5: entropy of free expansion.** One mole of an ideal gas expands into a vacuum, doubling its volume at constant temperature. Find the entropy change.

1. Each molecule now has twice as many places to be, so W is multiplied by 2 for each molecule: W_final / W_initial = 2^N.
2. ΔS = k ln(2^N) = N k ln 2.
3. For one mole, N k = R: ΔS = 8.314 × 0.693 = 5.76 J/K. This matches the thermodynamic result n R ln(V₂/V₁).

**Example 6: heat capacity by equipartition.** Predict the energy needed to raise 2.0 mol of helium and 2.0 mol of nitrogen by 10 K at constant volume.

1. Helium: C_V = (3/2)R = 12.47 J/(mol K). Q = 2.0 × 12.47 × 10 = 249 J.
2. Nitrogen: C_V = (5/2)R = 20.79 J/(mol K). Q = 2.0 × 20.79 × 10 = 416 J.
3. Nitrogen needs more because its energy is also stored in rotation.

## Common mistakes

- Saying entropy simply "is disorder". It is a count of microstates; "disorder" is a loose image that can mislead, for example with liquid crystals.
- Thinking the second law is broken whenever a local entropy decrease happens. A fridge or a living cell lowers entropy locally while raising it more in the surroundings.
- Treating temperature as the total energy. A bathtub of warm water has more thermal energy than a red-hot pin, but a lower temperature.
- Applying equipartition to quantised modes with level spacing much larger than kT; those are frozen out.
- Forgetting degeneracy when comparing populations with Boltzmann factors.

## Key terms

- **Microstate**: a complete microscopic specification of a system.
- **Macrostate**: a description by bulk quantities such as energy, volume and particle number.
- **Multiplicity (W)**: the number of microstates corresponding to a macrostate.
- **Boltzmann entropy**: S = k ln W.
- **Boltzmann constant**: k = 1.380 649 × 10⁻²³ J/K, exact.
- **Temperature (statistical)**: defined by 1/T = dS/dE.
- **Boltzmann factor**: e^(−E/kT), the relative probability of a state of energy E at temperature T.
- **Partition function**: Z = Σ e^(−E_i/kT), the normalising sum over states.
- **Equipartition theorem**: each quadratic term in a classical system's energy averages ½kT.
- **Maxwell–Boltzmann distribution**: the distribution of molecular speeds in a classical gas.
- **Fermi–Dirac / Bose–Einstein statistics**: occupation rules for identical fermions / bosons.

## Check yourself

1. Five coins are tossed. How many microstates have exactly two heads?
Answer: C(5, 2) = 10 (out of 32).

2. If a system's multiplicity is multiplied by 1000, by how much does its entropy increase?
Answer: ΔS = k ln 1000 ≈ 6.9 k ≈ 9.5 × 10⁻²³ J/K.

3. Why does heat flow from a hot body to a cold one, in statistical terms?
Answer: Moving energy to the colder body increases its entropy more than it decreases the hot body's, so the total number of microstates grows.

4. At 600 K, by what factor does the population ratio of two states 0.10 eV apart change compared with 300 K?
Answer: kT = 0.0517 eV; ratio = e^(−0.10/0.0517) ≈ 0.145, about 7 times the 300 K value of 0.021.

5. If the absolute temperature of a gas is quadrupled, what happens to the rms speed of its molecules?
Answer: v_rms ∝ √T, so it doubles.

6. Why is the measured heat capacity of hydrogen gas at room temperature about (5/2)R rather than (7/2)R?
Answer: Its vibrational levels are spaced far more widely than kT, so vibration is frozen out; only translation and rotation contribute.

7. Why do conduction electrons contribute little to a metal's heat capacity?
Answer: They are fermions filling states up to a Fermi energy of several eV; only those within about kT of the top can change state and absorb heat.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on thermodynamics, which treat entropy and temperature statistically.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 2, chapters 2 to 4, on the kinetic theory of gases, the Maxwell–Boltzmann distribution and the second law with its statistical interpretation.
- [MIT OpenCourseWare](https://ocw.mit.edu): the course 8.044, Statistical Physics I, with notes and problem sets.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 39 to 41 on kinetic theory and statistical mechanics, and chapter 44 on the laws of thermodynamics (read online; link only).
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): exact values of k and the Avogadro constant, and the molar gas constant.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Boltzmann distribution", "Equipartition theorem" and "Maxwell–Boltzmann distribution".
