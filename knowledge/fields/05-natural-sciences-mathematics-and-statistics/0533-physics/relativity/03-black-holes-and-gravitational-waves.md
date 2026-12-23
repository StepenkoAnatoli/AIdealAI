---
title: Black Holes and Gravitational Waves
subject: 0533/relativity
order: 3
levels: [7, 8]
sources: [arxiv, nasa, wikipedia-en, light-and-matter]
further_reading: [nist-codata]
---
# Black Holes and Gravitational Waves

The general relativity lesson introduced the Schwarzschild radius, the first gravitational-wave detection and the first black-hole image. This graduate lesson goes deeper: the Schwarzschild metric and its horizon, rotation through the Kerr solution, black-hole entropy, Hawking radiation and the information paradox, then how gravitational-wave signals encode masses and spins, how the Event Horizon Telescope tests the predicted shadow, and what researchers in these fields do. Some formulas use G = c = 1; worked examples use SI values.

## The Schwarzschild solution

Karl Schwarzschild found in 1916 the unique spherically symmetric vacuum solution of Einstein's equations (uniqueness was later proved as Birkhoff's theorem). In Schwarzschild coordinates:

`ds² = −(1 − 2M/r) dt² + (1 − 2M/r)⁻¹ dr² + r² dΩ²`

Three radii organise everything:

| Radius | In units of M | Meaning |
|---|---|---|
| event horizon | r = 2M | boundary of the region from which no signal escapes |
| photon sphere | r = 3M | unstable circular orbits of light |
| innermost stable circular orbit (ISCO) | r = 6M | inner edge of a thin accretion disc |

The metric looks singular at r = 2M, but that is a failure of the coordinates. In ingoing Eddington–Finkelstein coordinates, or in Kruskal–Szekeres coordinates (1960), the metric is smooth there, and a falling observer crosses in finite proper time feeling nothing locally special if the hole is large enough for tides to be gentle. Curvature invariants such as the Kretschmann scalar, 48M²/r⁶, are finite at r = 2M and diverge only at r = 0.

Inside the horizon, r becomes a timelike coordinate: decreasing r is as unavoidable as the passage of time, so every future-directed path ends at r = 0. Roger Penrose's 1965 singularity theorem showed that this is not an artefact of perfect symmetry: once a **trapped surface** forms and reasonable energy conditions hold, spacetime must be geodesically incomplete. Penrose shared the 2020 Nobel Prize in Physics for this work.

Gas spiralling inward through a thin disc radiates its binding energy before plunging from the ISCO. At the Schwarzschild ISCO that binding energy is 1 − √(8/9) ≈ 5.7 % of the rest mass, far more than nuclear fusion's 0.7 %, which is why accreting black holes power quasars and X-ray binaries.

## Horizons and the no-hair idea

An **event horizon** is defined globally, as the boundary of the region that can never signal to distant observers, so locating it needs the entire future. Numerical relativity therefore uses local **apparent horizons** (outermost trapped surfaces), which coincide with it once the hole settles.

Results from the 1960s and 1970s, by Werner Israel, Brandon Carter, Stephen Hawking and David Robinson, show that a stationary black hole in four-dimensional vacuum general relativity is fully described by mass, spin and (if any) electric charge. Everything else about the collapsing star is radiated away or swallowed: the **no-hair** result. Astrophysical black holes should be nearly uncharged, since plasma neutralises any charge, so two numbers, M and spin, should describe them. Testing this is a major goal of gravitational-wave astronomy.

## Rotating black holes: the Kerr solution

Roy Kerr published the exact solution for a rotating black hole in 1963. It is labelled by mass M and angular momentum J, usually through the dimensionless spin χ = J/M² (in G = c = 1 units), with 0 ≤ χ ≤ 1. New features:

- **Two horizons.** The outer (event) horizon sits at r₊ = M(1 + √(1 − χ²)), shrinking from 2M at χ = 0 to M at χ = 1. An inner (Cauchy) horizon lies within it and is believed to be unstable.
- **Frame dragging.** Spacetime near the hole is dragged round with it. Inside the **ergosphere**, between the horizon and a surface that touches it at the poles, nothing can stay at rest relative to distant stars.
- **Energy extraction.** Penrose (1969) showed that a particle splitting inside the ergosphere can send one fragment into the hole with negative energy, so the other escapes with more energy than the original. Rotational energy can be mined. Magnetic versions of this idea (the Blandford–Znajek process, 1977) are leading explanations of relativistic jets such as the one from M87.
- **A smaller ISCO.** For orbits co-rotating with a maximally spinning hole, the ISCO moves in to r = M and the radiative efficiency rises to 1 − 1/√3 ≈ 42 %.

If χ exceeded 1 there would be no horizon and a **naked singularity**. Penrose's **weak cosmic censorship** conjecture says realistic collapse never produces one. It remains unproved in general and is an active area for mathematical relativists.

## Black-hole thermodynamics and Hawking radiation

Hawking proved in 1971 that, classically, the total horizon area never decreases: the **area theorem**. Jacob Bekenstein (1973) argued that area must be a form of entropy, since otherwise throwing a hot object into a black hole would reduce the entropy of the universe. James Bardeen, Brandon Carter and Hawking (1973) then wrote four laws of black-hole mechanics that mirror the laws of thermodynamics, with surface gravity in the role of temperature.

It looked like an analogy until Hawking (1974, in Nature, and in detail in 1975) applied quantum field theory on a curved background. He found that a black hole emits thermal radiation at

`T_H = ħ c³ / (8π G M k_B)`

and the entropy becomes exact:

`S_BH = k_B c³ A / (4 G ħ)`

Consequences:

- A solar-mass black hole has T_H ≈ 6.2 × 10⁻⁸ K, far colder than the 2.7 K cosmic microwave background, so today it absorbs more than it emits.
- Its entropy is about 10⁷⁷ k_B, vastly more than the entropy of the star that formed it.
- Because T_H rises as M falls, a black hole that radiates heats up and loses mass ever faster. Counting photons alone, the lifetime is t ≈ 5120 π G² M³ / (ħ c⁴), about 2 × 10⁶⁷ years for one solar mass.
- Only very light **primordial** black holes, if any formed in the early universe, could be evaporating today. None has been detected.

Hawking radiation from astrophysical black holes is far too faint to observe. Analogue experiments in fluids and Bose–Einstein condensates show related effects, supporting the field-theory argument but not the gravitational case itself. Andrew Strominger and Cumrun Vafa (1996) counted microscopic states of certain extremal black holes in string theory and recovered A/4 exactly, the first microscopic derivation of the entropy formula.

## The information paradox

If a black hole forms from a pure quantum state and evaporates into exactly thermal radiation, the final state is mixed and information seems destroyed, violating unitarity. Hawking made this argument in 1976.

How the debate has developed:

- **1993**: Don Page showed that if evaporation is unitary, the entanglement entropy of the radiation must rise and then fall back to zero, peaking at about the halfway point (the **Page time**). Hawking's calculation gives a curve that only rises.
- **1997**: Juan Maldacena's AdS/CFT correspondence related gravity in anti-de Sitter space to an ordinary unitary quantum field theory on its boundary. Many physicists took this as strong evidence that black-hole evaporation is unitary; Hawking conceded his 1997 bet on the question in 2004.
- **2012**: Ahmed Almheiri, Donald Marolf, Joseph Polchinski and James Sully (AMPS) argued that unitarity, smooth horizons and ordinary effective field theory outside the hole cannot all hold together; one proposed escape was a "firewall" at the horizon.
- **2019**: Geoff Penington, and independently Almheiri, Netta Engelhardt, Marolf and Henry Maxfield, showed that semiclassical gravity itself, with a new rule for computing entanglement entropy that includes **islands** inside the horizon, reproduces the Page curve. Follow-up work on replica wormholes put this on firmer footing.

The Page curve is now calculable in models, but the mechanism that carries information out, and whether the results apply to realistic black holes rather than anti-de Sitter models, are still debated.

## Gravitational waves from merging black holes

Far from a source, a weak gravitational wave is a transverse ripple with two polarisations, h₊ and h×. At leading order its amplitude comes from the changing mass quadrupole (Einstein's quadrupole formula). For a compact binary, the early inspiral is controlled by a single combination of the masses, the **chirp mass**

`M_c = (m₁ m₂)^(3/5) / (m₁ + m₂)^(1/5)`

through df/dt = (96/5) π^(8/3) (G M_c / c³)^(5/3) f^(11/3), where f is the gravitational-wave frequency, twice the orbital frequency. The sweep rate weighs the system. Higher-order post-Newtonian terms bring in the mass ratio and spins; distance comes from the amplitude.

The signal has three phases: **inspiral** (post-Newtonian theory), **merger** (only numerical relativity can solve it), and **ringdown**, in which the distorted remnant settles to a Kerr black hole by emitting damped **quasinormal modes** whose frequencies and damping times depend only on M and χ. Frans Pretorius achieved the first stable binary black-hole simulation in 2005, and "moving puncture" groups followed soon after. Searches use template banks built from such simulations and analytic models.

Since **GW150914** (two black holes of about 36 and 29 solar masses, detected 14 September 2015), the field has grown fast:

- **2017**: the neutron-star merger GW170817 was seen in gravitational waves, a gamma-ray burst and across the electromagnetic spectrum, measuring the speed of gravity equal to that of light within about one part in 10¹⁵.
- **August 2025**: the GWTC-4.0 catalogue added 128 significant candidates from the first part of the fourth observing run (24 May 2023 to 16 January 2024), taking the published total well past 200.
- **September 2025**: the LIGO–Virgo–KAGRA collaboration published GW250114, a merger of two black holes of about 30 solar masses each, detected early in 2025 with far less noise than GW150914. It gave the clearest test so far of Hawking's area theorem and of the Kerr ringdown spectrum.

## Imaging black holes

For a Schwarzschild black hole, light rays that graze the photon sphere define a **shadow** whose apparent radius, for a distant observer, is √27 GM/c² ≈ 5.2 GM/c², about 2.6 times the Schwarzschild radius. Spin changes this by only a few per cent, so the shadow size is a fairly clean measure of M/D, the mass-to-distance ratio.

The **Event Horizon Telescope** links radio dishes across the Earth by very-long-baseline interferometry at 1.3 mm, reaching an angular resolution of roughly 20 to 25 microarcseconds. Its results:

- **10 April 2019**: M87*, with a ring of emission about 42 microarcseconds across, consistent with a black hole of about 6.5 billion solar masses at the distance of M87.
- **12 May 2022**: Sagittarius A*, at the centre of our galaxy, with a ring about 52 microarcseconds across, consistent with the roughly four million solar masses inferred from stellar orbits.

The bright ring is light from hot plasma bent around the hole, interpreted with general-relativistic magnetohydrodynamic (GRMHD) simulations.

## What doctoral research looks like

- **Gravitational-wave data analysis.** Matched filtering against template banks, Bayesian parameter estimation (the open-source LALSuite and Bilby libraries are widely used), population studies of black-hole masses and spins, and tests of general relativity. LIGO, Virgo and KAGRA release strain data publicly through the Gravitational Wave Open Science Center, so students can reanalyse real events.
- **Waveform modelling and numerical relativity.** Solving Einstein's equations on supercomputers for precessing, eccentric or unequal-mass binaries, and building fast surrogate models. Detectors planned for the 2030s, such as the space mission LISA and the ground-based Einstein Telescope and Cosmic Explorer, need much more accurate waveforms.
- **Horizon-scale imaging.** Calibrating interferometric data, GRMHD simulations, and tests of the no-hair theorem from shadow shapes.
- **Theory.** Quantum information in gravity (Page curves, islands), cosmic censorship, the mathematical stability of the Kerr solution, and black holes in modified gravity.

Good questions often start from a systematic error, such as a waveform model that disagrees with simulations in some corner of parameter space.

## Worked examples

**Example 1: shadow size of M87*.** Take M = 6.5 × 10⁹ solar masses (M_☉ = 1.988 × 10³⁰ kg) and D = 16.8 Mpc.

1. GM/c² = 6.674 × 10⁻¹¹ × 1.293 × 10⁴⁰ / (2.998 × 10⁸)² = 9.60 × 10¹² m. The Schwarzschild radius is twice this, 1.92 × 10¹³ m, about 128 au.
2. Shadow diameter = 2√27 GM/c² = 9.98 × 10¹³ m.
3. D = 16.8 × 3.086 × 10²² m = 5.18 × 10²³ m.
4. Angle = 9.98 × 10¹³ / 5.18 × 10²³ = 1.92 × 10⁻¹⁰ rad = 39.7 microarcseconds.
5. The observed ring is about 42 microarcseconds, close to this estimate given the uncertainties in mass and in where the emission sits.

**Example 2: checking the area theorem on GW150914.** Use A = 8πM²(1 + √(1 − χ²)) in G = c = 1 units. Initial masses 36 and 29 with small spins (take χ = 0); final mass 62 with χ = 0.67.

1. Initial total, in units of 8π M_☉²: each non-spinning hole gives 2M², so 2 × (36² + 29²) = 2 × (1296 + 841) = 4274.
2. Final, in the same units: 62² × (1 + √(1 − 0.67²)) = 3844 × 1.742 = 6698.
3. The area grew by a factor of about 1.57, as the theorem requires, even though mass fell from 65 to 62 solar masses.
4. The lost 3 M_☉ became gravitational-wave energy: 3 × 1.988 × 10³⁰ × (2.998 × 10⁸)² ≈ 5.4 × 10⁴⁷ J.

**Example 3: Hawking temperature and the CMB.** Which mass of black hole is in equilibrium with the 2.725 K cosmic microwave background?

1. Set T_H = ħc³/(8πGMk_B) = 2.725 K.
2. M = ħc³/(8πG k_B × 2.725) = 4.5 × 10²² kg, a little less than the Moon's mass.
3. Lighter holes are hotter than the CMB and lose mass; heavier ones, including all known astrophysical black holes, are colder and grow.

**Example 4: reading the chirp.** For masses 36 and 29 M_☉:

1. M_c = (36 × 29)^0.6 / 65^0.2 = 28.1 M_☉.
2. With G M_c/c³ = 1.38 × 10⁻⁴ s, at f = 35 Hz the formula gives df/dt ≈ 69 Hz/s; at 100 Hz, about 3200 Hz/s. The steep rise is the chirp.
3. The leading-order time left from 35 Hz to merger is (5/256)(πf)^(−8/3)(G M_c/c³)^(−5/3) ≈ 0.19 s, matching a signal lasting a fraction of a second in the detectors.

## Common mistakes

- Treating r = 2M as a physical singularity. It is a coordinate singularity; curvature is finite there.
- Saying the shadow is the horizon. The shadow is set by the photon sphere and is about 2.6 times larger than the horizon radius.
- Assuming the area theorem forbids evaporation. It is a classical result; Hawking radiation violates its assumptions, and the generalised second law (black-hole plus outside entropy) takes its place.
- Claiming the information paradox is solved. Page curves are reproduced in models, but the mechanism and the application to realistic black holes are open.

## Key terms

- **Event horizon**: the boundary of the region that can never signal to distant observers.
- **Photon sphere**: the radius (3M for Schwarzschild) of unstable circular light orbits.
- **ISCO**: the innermost stable circular orbit, 6M for Schwarzschild.
- **Ergosphere**: the region outside a Kerr horizon where everything must co-rotate.
- **No-hair result**: stationary vacuum black holes are described by mass, spin and charge only.
- **Hawking temperature**: T_H = ħc³/(8πGMk_B).
- **Bekenstein–Hawking entropy**: S = k_B c³A/(4Għ).
- **Page curve**: the rise and fall of radiation entropy expected for unitary evaporation.
- **Chirp mass**: the mass combination that sets the leading-order frequency sweep of a binary.
- **Quasinormal modes**: damped oscillations of a perturbed black hole, set by M and χ.

## Check yourself

1. Why is r = 2M not a true singularity of the Schwarzschild metric?
Answer: Curvature invariants are finite there and other coordinates (Eddington–Finkelstein, Kruskal) are regular.

2. What is the horizon radius of a Kerr black hole with χ = 0.9, in units of M?
Answer: 1 + √(1 − 0.81) = 1.44.

3. Why does a disc around a fast co-rotating black hole radiate more efficiently?
Answer: Its ISCO lies deeper in the potential, so gas loses more binding energy (up to 42 % of rest mass) before plunging.

4. A black hole has half the Sun's mass. What is its Hawking temperature?
Answer: Twice the solar-mass value, about 1.2 × 10⁻⁷ K.

5. What does Page's argument predict for the entropy of Hawking radiation?
Answer: It rises until about the halfway point of evaporation and then falls to zero if the process is unitary.

6. Which phase of a merger signal is used to test the no-hair result, and why?
Answer: The ringdown, because its quasinormal mode frequencies and damping times depend only on the final mass and spin.

7. Sgr A* is about 1,500 times less massive than M87* but has a slightly larger ring on the sky. Why?
Answer: It is about 2,000 times closer, so its smaller physical size subtends a similar angle.

## Sources and further reading
- [arXiv preprints](https://arxiv.org): LIGO and Virgo, "Observation of Gravitational Waves from a Binary Black Hole Merger" (arXiv:1602.03837); EHT Collaboration, "First M87 Event Horizon Telescope Results. I." (arXiv:1906.11238); Almheiri, Marolf, Polchinski and Sully, "Black Holes: Complementarity or Firewalls?" (arXiv:1207.3123); G. Penington, "Entanglement Wedge Reconstruction and the Information Paradox" (arXiv:1905.08255); LIGO–Virgo–KAGRA, "GWTC-4.0: An Introduction to Version 4.0 of the Gravitational-Wave Transient Catalog" (arXiv:2508.18080) and its companion papers. Check each paper's licence before reuse.
- [NASA media and information](https://www.nasa.gov): NASA's black-hole and gravitational-wave pages, including plans for the LISA mission with ESA.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): "Kerr metric", "Hawking radiation", "Black hole information paradox" and "Event Horizon Telescope".
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): Crowell's free book General Relativity on the same site, for the Schwarzschild metric and horizons.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): G, ħ, c and k_B used in the calculations.
