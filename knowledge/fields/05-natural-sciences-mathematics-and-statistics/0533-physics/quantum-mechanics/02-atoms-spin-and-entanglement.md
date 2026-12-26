---
title: Atoms, Spin and Entanglement
subject: 0533/quantum-mechanics
order: 2
levels: [6, 7]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, feynman-lectures, nist-codata]
---
# Atoms, Spin and Entanglement

The first lesson built the tools of quantum mechanics: the wavefunction, the Schrödinger equation and the uncertainty principle. This lesson applies them to the questions that made the theory famous. Why does hydrogen glow only at certain colours? What are the "quantum numbers" chemists talk about? What is spin, and why does a rule about electrons never sharing a state explain the whole periodic table? Then come two of the strangest effects in physics: entanglement, tested in Bell experiments that won the 2022 Nobel Prize, and tunnelling through barriers that classical particles could never cross. These ideas underlie chemistry, lasers, microscopes that image single atoms, and the emerging technology of quantum computing.

## The hydrogen atom

Hydrogen is one electron bound to one proton by the electrical attraction U(r) = −k e²/r, where r is their separation. Solving the Schrödinger equation in three dimensions for this potential (a standard but long calculation) gives allowed energies

`E_n = −13.6 eV / n²`  (n = 1, 2, 3, ...)

The constant is the **Rydberg energy**, 13.605 693 eV in the NIST CODATA 2022 values. A tiny correction, about 0.05 %, accounts for the proton not being infinitely heavy. Niels Bohr had found the same formula in 1913 with a model of circular orbits, but the full quantum treatment explains much more, including the shapes of the electron's probability clouds and the number of states at each energy.

The natural length scale is the **Bohr radius**, a₀ ≈ 5.29 × 10⁻¹¹ m (0.0529 nm). In the ground state, the most likely distance at which to find the electron is exactly a₀.

When the electron drops from level n₁ to a lower level n₂, it emits a photon of energy E = 13.6 eV × (1/n₂² − 1/n₁²). Each transition gives a spectral line:

| Series | Final level | Region | Example line |
|---|---|---|---|
| Lyman | n = 1 | ultraviolet | 2 → 1, about 122 nm |
| Balmer | n = 2 | visible | 3 → 2, about 656 nm (red) |
| Paschen | n = 3 | infrared | 4 → 3, about 1875 nm |

Astronomers still use these lines to find what stars and gas clouds are made of and how fast they move.

## Quantum numbers

In three dimensions one number is not enough to label a state. The hydrogen solutions are labelled by three quantum numbers, and a fourth is added for spin:

| Symbol | Name | Allowed values | What it describes |
|---|---|---|---|
| n | principal | 1, 2, 3, ... | energy and overall size |
| l | orbital angular momentum | 0, 1, ..., n − 1 | shape of the orbital |
| m_l | magnetic | −l, ..., 0, ..., +l | orientation of the orbital |
| m_s | spin | +1/2 or −1/2 | spin "up" or "down" |

Chemists name the l values with letters: l = 0 is **s**, 1 is **p**, 2 is **d**, 3 is **f**. So "3d" means n = 3, l = 2. The orbital angular momentum has magnitude √(l(l+1)) ħ, and its component along a chosen axis is m_l ħ; angular momentum, like energy, is quantised.

In pure hydrogen all states with the same n have the same energy. Counting them: for each l there are 2l + 1 values of m_l, and each has two spin states. The total for level n is **2n²**: 2, 8, 18, 32 for n = 1 to 4. In atoms with more than one electron, the inner electrons partly screen the nuclear charge, and s orbitals, which reach closer to the nucleus, end up lower in energy than p, which are lower than d. This splitting is what shapes the periodic table.

## Spin

In 1922 Otto Stern and Walther Gerlach sent a beam of silver atoms through a non-uniform magnetic field. A classical tiny magnet, pointing in a random direction, would be deflected by a random amount, smearing the beam into a band. Instead the beam split cleanly into **two** spots. Some property of the atom could take only two values along the field direction.

In 1925 George Uhlenbeck and Samuel Goudsmit proposed that the electron itself carries an intrinsic angular momentum, called **spin**, whose component along any axis is either +ħ/2 or −ħ/2. We call particles like this **spin-1/2**. Spin is not literally the electron rotating; a point-like electron spinning fast enough would need its surface to move faster than light. It is an intrinsic quantum property, like charge.

Spin makes the electron a tiny magnet. Its magnetic moment is very close to one **Bohr magneton**, μ_B ≈ 9.274 × 10⁻²⁴ J/T. The small difference (the electron's g-factor is 2.002 319..., not exactly 2) is predicted by quantum electrodynamics and agrees with measurement to about twelve significant figures, one of the most precise matches between theory and experiment in all of science.

Spin shows quantum measurement at its cleanest. Prepare electrons spin-up along z. Measure along x: half up, half down, at random. Measure along z again: now half up, half down, though all were up before. Measuring x erased the z information; spin components along different axes cannot all be sharp at once.

Particles divide into two families by spin. **Fermions** have half-integer spin (1/2, 3/2, ...): electrons, protons, neutrons, quarks. **Bosons** have whole-number spin (0, 1, 2, ...): photons, the Higgs boson, and helium-4 atoms as a whole. The two families behave in profoundly different ways in groups.

## The Pauli exclusion principle and the periodic table

In 1925 Wolfgang Pauli stated the rule that governs fermions: **no two identical fermions can occupy the same quantum state.** For electrons in an atom, no two can share all four quantum numbers n, l, m_l, m_s. Each orbital (fixed n, l, m_l) therefore holds at most two electrons, one spin-up and one spin-down.

Without this rule every electron would sit in the lowest orbital and all atoms would be chemically alike. With it, electrons stack into shells, and the outer ones decide the chemistry.

**Building atoms (the aufbau idea).** Add electrons one at a time to the lowest available orbital. The usual filling order, explained by screening, is:

`1s, 2s, 2p, 3s, 3p, 4s, 3d, 4p, 5s, 4d, 5p, 6s, 4f, 5d, 6p, 7s, 5f, 6d, 7p`

An s subshell holds 2 electrons, p holds 6, d holds 10, f holds 14. This explains the shape of the periodic table:

- **Rows (periods)** have 2, 8, 8, 18, 18, 32, 32 elements, matching how many electrons fit between one noble gas and the next.
- **The s-block** (two left-hand columns), **p-block** (six right-hand columns), **d-block** (transition metals, ten columns) and **f-block** (lanthanides and actinides, fourteen columns) are named after the subshell being filled.
- **Columns (groups)** share the same outer arrangement, hence similar chemistry. Lithium, sodium and potassium each have one s electron outside a closed shell; it is easily lost, so all three are soft, reactive metals.
- **Noble gases** (helium, neon, argon, ...) have completely filled outer shells, which is why they barely react.

There are a few exceptions, such as chromium and copper, but the scheme is remarkably successful. Mendeleev arranged the elements by chemical behaviour in 1869 without knowing why the pattern existed; quantum mechanics supplied the reason.

## Entanglement and Bell tests

When two particles interact, their joint quantum state may not be describable as "particle A in some state, particle B in some state". A famous example is the **spin singlet** of two electrons:

`ψ = (↑↓ − ↓↑) / √2`

Neither electron has a definite spin of its own, yet whenever both are measured along the same axis the results are opposite. This is **entanglement**.

In 1935 Einstein, Boris Podolsky and Nathan Rosen argued that quantum mechanics was therefore incomplete: surely each particle carried hidden instructions, set at the source, saying what result to give. For decades such "local hidden variable" ideas looked like a matter of philosophy.

In 1964 John Bell showed it was experimental. Any local hidden variable theory must satisfy certain inequalities on the correlations between measurements made along different axes, whereas quantum mechanics predicts that suitable entangled states violate them. In the widely used CHSH form, two experimenters each choose between two measurement settings, and a combination S of four correlations must satisfy |S| ≤ 2 for any local hidden-variable theory. Quantum mechanics allows |S| up to 2√2 ≈ 2.83.

The experimental story, as a timeline:

- **1972**: Stuart Freedman and John Clauser observe a violation of a Bell inequality using entangled photons from calcium atoms.
- **1981–1982**: Alain Aspect's group at Orsay strengthens the result, including a version where the measurement settings change while the photons are in flight.
- **1990s onwards**: Anton Zeilinger's group and others use entanglement for quantum teleportation and longer-distance tests.
- **2015**: groups in Delft, Vienna and Boulder report "loophole-free" Bell tests, closing the main remaining gaps (detector inefficiency and possible communication between the two sides) in single experiments.
- **2022**: Aspect, Clauser and Zeilinger share the Nobel Prize in Physics for experiments with entangled photons establishing the violation of Bell inequalities.

The results agree with quantum mechanics. What follows is debated by interpretation: many physicists say nature is non-local in a specific sense, others prefer to give up the assumption that measurement outcomes are fixed in advance, and many-worlds supporters reject a different premise again. But one point is agreed: **entanglement cannot be used to send messages faster than light.** Each experimenter on their own sees completely random results; the correlation appears only when the two lists are compared, which requires ordinary communication. Entanglement is now a resource in quantum cryptography and quantum computing.

## Tunnelling

A classical ball with energy E cannot cross a hill of height U > E; it rolls back. A quantum particle can. Inside the barrier the Schrödinger equation has no wave-like solutions but decaying exponentials, ψ ∝ e^(−κx), with

`κ = √(2m(U − E)) / ħ`

If the barrier is thin enough that ψ has not decayed to nothing by the far side, the wave continues beyond it, and there is a small probability of finding the particle there. For a reasonably wide barrier of width L, the transmission probability is roughly

`T ≈ e^(−2κL)`

The exponential makes tunnelling exquisitely sensitive to width, mass and energy deficit: it matters for electrons over nanometres, much less for protons, and never for tennis balls.

Tunnelling is everywhere once you look:

- **Alpha decay.** In 1928 George Gamow, and independently Ronald Gurney and Edward Condon, explained alpha decay as an alpha particle tunnelling out through the energy barrier around a nucleus. Small differences in barrier thickness explain why half-lives range from fractions of a microsecond to billions of years.
- **Fusion in the Sun.** Protons in the Sun's core do not have enough thermal energy to climb over their mutual repulsion; tunnelling lets a few of them fuse anyway.
- **The scanning tunnelling microscope** (Gerd Binnig and Heinrich Rohrer at IBM Zurich, 1981; Nobel Prize 1986). A sharp metal tip is held a fraction of a nanometre above a surface. Electrons tunnel across the gap, and because the current changes by roughly a factor of ten for every 0.1 nm change in distance, scanning the tip maps individual atoms.
- **Electronics.** Flash memory is written by tunnelling electrons through a thin insulating layer, and the tunnel diode (Leo Esaki, 1957) relies on it directly.

## Worked examples

**Example 1: hydrogen lines.** Find the wavelength of the Lyman-alpha line (2 → 1) and the energy to ionise hydrogen from n = 2.

1. ΔE = 13.606 × (1/1² − 1/2²) = 13.606 × 0.75 = 10.20 eV.
2. λ = 1239.84 / 10.20 ≈ 121.5 nm. Including the small proton-mass correction gives 121.6 nm, matching the measured ultraviolet line.
3. Ionising from n = 2 means going from E₂ to 0: 13.606 / 4 = 3.40 eV.

**Example 2: counting states with n = 3.** List the allowed l and m_l values and count the states.

1. l can be 0, 1 or 2 (3s, 3p, 3d).
2. Values of m_l: for l = 0, just 0 (1 value); for l = 1, −1, 0, +1 (3); for l = 2, −2 to +2 (5).
3. Orbitals: 1 + 3 + 5 = 9. With two spin states each: 18 states, matching 2n² = 2 × 9.

**Example 3: an electron configuration.** Write the ground-state configuration of potassium (Z = 19) and explain its chemistry.

1. Fill in order: 1s² (2), 2s² (4), 2p⁶ (10), 3s² (12), 3p⁶ (18).
2. The 19th electron goes into 4s, which lies below 3d in a many-electron atom: 1s² 2s² 2p⁶ 3s² 3p⁶ 4s¹.
3. One electron outside the argon-like closed core is easily removed, so potassium forms K⁺ ions and reacts like sodium and lithium.

**Example 4: tunnelling probability.** An electron meets a barrier 4.0 eV higher than its energy. Estimate T for widths 0.50 nm and 1.0 nm.

1. κ = √(2 m (U − E)) / ħ = √(2 × 9.109 × 10⁻³¹ × 4.0 × 1.602 × 10⁻¹⁹) / 1.0546 × 10⁻³⁴ = 1.02 × 10¹⁰ m⁻¹.
2. For L = 0.50 nm: 2κL = 10.2, T ≈ e^(−10.2) ≈ 3.5 × 10⁻⁵.
3. For L = 1.0 nm: 2κL = 20.5, T ≈ 1.3 × 10⁻⁹.
4. Doubling the width cut the probability by a factor of about 28 000. For L = 0.60 nm, T ≈ 4.6 × 10⁻⁶, about 8 times smaller than at 0.50 nm, which is why an STM is so sensitive to height.

**Example 5: beating Bell's bound.** For the singlet state, quantum mechanics predicts the correlation between spin measurements along directions at angles a and b to be E(a, b) = −cos(a − b). Take a = 0°, a′ = 90°, b = 45°, b′ = 135°, and compute S = E(a, b) − E(a, b′) + E(a′, b) + E(a′, b′).

1. E(0°, 45°) = −cos 45° = −0.707.
2. E(0°, 135°) = −cos(−135°) = +0.707.
3. E(90°, 45°) = −cos 45° = −0.707.
4. E(90°, 135°) = −cos(−45°) = −0.707.
5. S = −0.707 − 0.707 − 0.707 − 0.707 = −2.83, so |S| = 2√2 ≈ 2.83 > 2. No local hidden-variable theory can produce this.

## Common mistakes

- Thinking electrons orbit the nucleus like planets. Orbitals are probability distributions; the Bohr orbit picture survives only as a formula for hydrogen's energies.
- Believing spin means the electron is physically rotating. It is an intrinsic angular momentum with no classical picture.
- Expecting 3d to fill before 4s. In many-electron atoms, 4s usually fills first.
- Claiming entanglement allows faster-than-light signalling. Each side's results alone are random.
- Treating tunnelling probability as proportional to barrier width. It falls exponentially.

## Key terms

- **Rydberg energy**: 13.6 eV, the ionisation energy of ground-state hydrogen (ignoring the small proton-mass correction).
- **Bohr radius**: a₀ ≈ 0.0529 nm, the natural length scale of the hydrogen atom.
- **Quantum numbers**: n, l, m_l and m_s, which label an electron's state in an atom.
- **Orbital**: a one-electron wavefunction in an atom, labelled by n, l and m_l.
- **Spin**: intrinsic angular momentum of a particle; for an electron, component ±ħ/2 along any axis.
- **Fermion / boson**: particle with half-integer / whole-number spin.
- **Pauli exclusion principle**: no two identical fermions can occupy the same quantum state.
- **Entanglement**: a joint state of several particles that cannot be written as separate states for each.
- **Bell inequality**: a limit on correlations obeyed by every local hidden-variable theory and violated by quantum mechanics.
- **Tunnelling**: passage of a quantum particle through a barrier higher than its energy.

## Check yourself

1. What is the energy of the photon emitted when hydrogen goes from n = 4 to n = 2, and what colour is it?
Answer: 13.6 × (1/4 − 1/16) = 2.55 eV, λ ≈ 1240/2.55 ≈ 486 nm, blue-green.

2. How many electrons can the n = 4 shell hold?
Answer: 2n² = 32.

3. What are the allowed m_l values for a d orbital?
Answer: −2, −1, 0, +1, +2.

4. Why did the Stern–Gerlach beam split into two spots rather than a smear?
Answer: The spin component along the field can take only two values, +ħ/2 or −ħ/2, so atoms are deflected one of two ways.

5. Why are the noble gases unreactive?
Answer: Their outer shells are completely filled, so they neither gain nor lose electrons easily.

6. Alice and Bob each measure one electron of a singlet pair along the same axis. Alice gets "up". What does Bob get, and can Alice use this to send Bob a message?
Answer: Bob gets "down"; but Alice cannot choose her result, and Bob's own results look random, so no message is sent.

7. In a tunnelling problem, 2κL = 10. Roughly how much does T change if the barrier width is doubled?
Answer: 2κL becomes 20, so T falls by a factor e¹⁰ ≈ 22 000.

8. What did the 2015 Bell tests add to earlier experiments?
Answer: They closed the main loopholes, detection efficiency and possible communication between the measurement stations, in the same experiment.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on quantum physics and the atom (also in Crowell's Modern physics book on the same site), covering the hydrogen atom, angular momentum, spin and the Pauli principle.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapters on quantum mechanics (including tunnelling) and atomic structure.
- [MIT OpenCourseWare](https://ocw.mit.edu): quantum physics courses 8.04 and 8.05, covering the hydrogen atom, spin and entanglement.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume III, the chapters on spin one-half and on the hydrogen atom and the periodic table (read online; link only).
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the Rydberg energy, Bohr radius, Bohr magneton and electron g-factor.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Bell test", "Stern–Gerlach experiment" and "Quantum tunnelling".
