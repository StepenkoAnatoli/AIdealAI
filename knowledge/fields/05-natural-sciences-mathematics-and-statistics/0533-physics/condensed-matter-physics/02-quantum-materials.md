---
title: Quantum Materials
subject: 0533/condensed-matter-physics
order: 2
levels: [7, 8]
sources: [wikipedia-en, light-and-matter]
further_reading: [nist-codata, arxiv]
---
# Quantum Materials

"Quantum materials" is the name for solids whose behaviour cannot be understood without collective quantum effects: superconductors, quantum Hall systems, topological insulators, graphene and its moiré relatives, and strongly correlated oxides. The first lesson in this folder introduced bands, semiconductors and the basics of superconductivity. This graduate lesson recaps band theory in the form needed for topology, develops BCS theory further, surveys high-temperature superconductors, explains the quantum Hall effects and topological insulators, introduces graphene and twisted bilayers, and closes with open problems and how doctoral research in the field is done. It assumes quantum mechanics with spin, basic statistical mechanics and second quantisation.

## Band theory recap, with Berry phases

In a crystal with lattice periodicity, Bloch's theorem (1928) says eigenstates take the form ψ_nk(r) = e^{ik·r} u_nk(r), with u_nk periodic. The crystal momentum k lives in the **Brillouin zone**, which is periodic and so topologically a torus. Each band n gives an energy surface E_n(k). Filled bands carry no current; metals have a partly filled band; insulators have a gap at the Fermi level.

Two refinements matter for quantum materials.

- **Berry phase.** As k moves around a closed loop, the periodic part u_nk can acquire a geometric phase, the Berry phase (Michael Berry, 1984). Its local density in k-space is the **Berry curvature** Ω_n(k). Integrated over the whole two-dimensional Brillouin zone and divided by 2π, it must be an integer, the **Chern number**. An integer cannot change under smooth deformations, so it labels phases of matter that no local measurement distinguishes but that differ globally.
- **Correlations.** Band theory treats electrons as independent. When Coulomb repulsion U is comparable to the bandwidth W, this fails. A half-filled band that band theory calls metallic can be a **Mott insulator**, because putting two electrons on one site costs U. The standard toy model is the **Hubbard model**: electrons hopping between sites with amplitude t and paying U for double occupation. Despite its simple form, its phase diagram in two dimensions is still not fully settled.

## Superconductivity: BCS and beyond

The first lesson described zero resistance, the Meissner effect and Cooper pairs. The key results of the theory by John Bardeen, Leon Cooper and Robert Schrieffer (1957) are quantitative:

- An arbitrarily weak attraction between electrons near a filled Fermi sea creates a bound pair (Cooper, 1956). In conventional metals the attraction comes from exchange of lattice vibrations (phonons).
- The ground state is a coherent superposition of pair states, with an **energy gap** Δ in the excitation spectrum. At zero temperature, weak-coupling BCS theory gives 2Δ(0) = 3.53 k_B T_c.
- Because phonons mediate pairing, T_c depends on ionic mass: T_c ∝ M^(−1/2) in the simplest case. Observing this **isotope effect** in mercury in 1950 was a key clue.

The superconducting state is described by a complex order parameter ψ = |ψ|e^{iφ}, the starting point of the Ginzburg–Landau theory (1950). Its phase leads to two exact quantum effects:

- **Flux quantisation.** The magnetic flux through a superconducting ring is a whole number of flux quanta Φ₀ = h/(2e) = 2.067 833 848 × 10⁻¹⁵ Wb (exact in the 2019 SI). The 2e is direct evidence that the carriers are pairs.
- **Josephson effects** (Brian Josephson, 1962). A supercurrent flows through a thin insulating barrier between two superconductors with no voltage, and a DC voltage V produces an AC current at frequency 2eV/h. The Josephson constant K_J = 2e/h underlies the volt standard, and Josephson junctions are the non-linear elements in superconducting qubits.

Philip Anderson noted in the early 1960s that in a superconductor the photon effectively gains a mass, which is why fields penetrate only a short distance (the London penetration depth). This was one inspiration for the Higgs mechanism in particle physics.

## High-temperature and unconventional superconductors

The copper oxides (cuprates), found by Georg Bednorz and Alex Müller in 1986, broke the BCS mould. Their main features:

- The undoped parent compounds are antiferromagnetic **Mott insulators**. Superconductivity appears when holes or electrons are added by chemical doping, in a dome-shaped region of the phase diagram.
- The pair wavefunction has **d-wave** symmetry: the gap changes sign around the Fermi surface and vanishes along certain directions. Phase-sensitive experiments in the early 1990s, using Josephson interference in SQUIDs and the half flux quantum trapped in tricrystal rings (Chang Tsuei, John Kirtley and colleagues), settled this.
- Above T_c, underdoped samples show a **pseudogap** and, near optimal doping, a **strange metal** whose resistivity rises linearly with temperature down to low temperatures, unlike the T² of ordinary metals.
- The record T_c at ambient pressure, in a mercury-based cuprate, has been about 133 K since 1993.

Most researchers think magnetic fluctuations play a central role in cuprate pairing, but there is no agreed microscopic theory; this is the field's best-known open problem.

Other families since then:

| Year | Family | Notes |
|---|---|---|
| 2001 | MgB₂ | about 39 K, conventional phonon pairing with two gaps |
| 2008 | iron pnictides and chalcogenides | discovered by Hideo Hosono's group; T_c up to about 55 K in bulk; pairing thought to involve spin fluctuations |
| 2015 | hydrogen sulfide (H₃S) | 203 K at about 150 GPa (Mikhail Eremets's group), phonon-mediated as predicted |
| 2018 | magic-angle twisted bilayer graphene | about 1.7 K, but at very low carrier density, so strongly coupled |
| 2019–2023 | nickelates | thin films (2019); then La₃Ni₂O₇ near 80 K at 14 to 43.5 GPa (Hualei Sun and colleagues, 2023) |

The hydride results revived the old idea that light atoms and stiff lattices can push phonon-mediated T_c very high, though at pressures of over a million atmospheres. The field has also seen controversy: several claims of room-temperature superconductivity, including high-profile hydride papers later retracted and the widely publicised LK-99 claim of 2023, were not confirmed by independent groups. Independent replication, full data sets and both zero resistance and the Meissner effect are now expected for any new claim.

## The quantum Hall effects

Put a clean two-dimensional electron gas, such as at a GaAs/AlGaAs interface or in a silicon transistor, in a strong perpendicular magnetic field at low temperature. Electron orbits are quantised into **Landau levels** of energy ħω_c(n + ½), with ω_c = eB/m*, each holding eB/h states per unit area. The **filling factor** ν = n h /(eB) counts filled levels.

Klaus von Klitzing (1980) found that the Hall resistance forms flat plateaus at

`R_xy = h / (ν e²)` with ν an integer,

while the longitudinal resistance drops to zero. The plateaus are reproducible to better than a part in a billion across different samples and materials. The von Klitzing constant R_K = h/e² = 25 812.807 45 Ω is exact in the 2019 SI and is used worldwide to realise the ohm. He received the 1985 Nobel Prize.

Why so exact? David Thouless, Mahito Kohmoto, Peter Nightingale and Marcel den Nijs (TKNN, 1982) showed that the Hall conductance of a filled band equals (e²/h) times its Chern number. Disorder broadens levels and creates localised states that pin the plateaus, but it cannot change an integer. Each plateau also has gapless **edge states** travelling in one direction only (chiral), so electrons cannot backscatter.

In 1982 Daniel Tsui, Horst Störmer and Arthur Gossard found plateaus at fractional ν such as 1/3. Robert Laughlin (1983) explained them with a many-body wavefunction whose excitations carry charge e/3, later observed in shot-noise experiments. The three shared the 1998 Nobel Prize. The **fractional** effect is a purely interaction-driven phase with topological order and anyonic excitations, a prototype for topological quantum computing proposals.

Duncan Haldane (1988) showed that a Chern number, and so a quantised Hall effect, is possible without any net magnetic field, in a lattice model that breaks time-reversal symmetry. This **quantum anomalous Hall effect** was observed in 2013 by Cui-Zu Chang and colleagues in magnetically doped (Bi,Sb)₂Te₃ thin films. Thouless, Haldane and Michael Kosterlitz shared the 2016 Nobel Prize for topological phases and phase transitions.

## Topological insulators

Without magnetism, time-reversal symmetry forces the total Chern number to zero, but a different invariant can survive. Charles Kane and Eugene Mele (2005) showed that spin–orbit coupling can create a **quantum spin Hall** state: a two-dimensional insulator with a pair of counter-propagating edge channels of opposite spin, labelled by a Z₂ (yes/no) invariant. Andrei Bernevig, Taylor Hughes and Shou-Cheng Zhang (2006) predicted it in HgTe quantum wells thicker than about 6.3 nm, and Markus König and colleagues in Laurens Molenkamp's group observed it in 2007.

The idea extends to three dimensions. A **3D topological insulator** is insulating inside but has metallic surfaces whose states form a single Dirac cone with **spin–momentum locking**: an electron's spin direction is fixed by its direction of motion. Time-reversal symmetry forbids backscattering from non-magnetic impurities. Bi₁₋ₓSbₓ was the first confirmed example (2008, by angle-resolved photoemission in M. Zahid Hasan's group), followed by Bi₂Se₃ and Bi₂Te₃ in 2009, which have larger gaps and a single surface cone.

Since 2017, "topological quantum chemistry" and symmetry-indicator methods have made it possible to classify band topology across large materials databases. Catalogues published in 2019 suggested that a substantial fraction of known non-magnetic materials have topologically non-trivial bands, shifting the question from "is it topological?" to "is it useful?".

## Graphene and moiré materials

Graphene is a single layer of carbon atoms in a honeycomb lattice. Andre Geim, Konstantin Novoselov and colleagues isolated it by mechanical exfoliation and measured its electric-field effect in 2004; Geim and Novoselov received the 2010 Nobel Prize.

Its two sublattices give a band structure in which valence and conduction bands touch at two inequivalent corners of the Brillouin zone (K and K′). Near them, electrons obey a two-dimensional Dirac equation with E = ± ħ v_F |k|, where v_F ≈ 10⁶ m/s: massless Dirac fermions in a tabletop material. Consequences include a Berry phase of π, an unusual "half-integer" quantum Hall sequence (σ_xy = ±4(N + ½)e²/h, the 4 from spin and valley), and a quantum Hall effect observable at room temperature in strong fields, because Landau levels are widely spaced.

Stacking two layers with a small twist produces a **moiré pattern** with period L = a / (2 sin(θ/2)), where a = 0.246 nm. Rafi Bistritzer and Allan MacDonald (2011) predicted that near a "magic angle" of about 1.1° the low-energy bands become almost flat. In 2018 Yuan Cao, Pablo Jarillo-Herrero and colleagues found correlated insulating states and superconductivity there. Flat bands make interactions dominant, so the twist angle becomes a knob for correlation physics. Moiré and multilayer systems have since shown magnetism, Chern insulators, and fractional quantum anomalous Hall states, reported in 2023–2024 in twisted MoTe₂ and in rhombohedral multilayer graphene.

## Open problems and doctoral research

Open problems:

- The pairing mechanism and normal state (pseudogap, strange metal) of the cuprates.
- Whether superconductivity near room temperature at ambient pressure is possible, and how to predict T_c reliably beyond phonon mechanisms.
- Quantum spin liquids: magnets that never order even at zero temperature, with fractionalised excitations. Candidates exist, but unambiguous experimental proof is hard.
- Robust **Majorana** modes for topological qubits. Several claimed signatures have been contested, and at least one prominent paper was retracted (2021); this remains a cautionary area.
- Controlled theory of strongly correlated systems, including the doped Hubbard model, where quantum Monte Carlo suffers from the fermion sign problem.

**What a doctoral researcher does.** Most projects combine a material, a probe and a theory. Experimental students grow crystals or films (flux growth, molecular-beam epitaxy) or assemble van der Waals stacks with a transfer stage, then measure transport in dilution refrigerators at tens of millikelvin, map bands by angle-resolved photoemission (ARPES), image local states by scanning tunnelling microscopy, or study magnetic excitations by neutron scattering at large facilities. Theorists use density functional theory for band structures, dynamical mean-field theory, tensor-network methods such as DMRG, quantum Monte Carlo, and field theory for low-energy phases. A typical good question starts with an anomaly in data, such as a resistance plateau where none was expected, and asks what symmetry or topology could explain it, then which further measurement would rule explanations in or out.

## Worked examples

**Example 1: the BCS gap of niobium.** T_c = 9.25 K. Find Δ(0) and the photon frequency that breaks pairs.

1. Δ(0) = 1.764 k_B T_c = 1.764 × 1.380 649 × 10⁻²³ × 9.25 = 2.25 × 10⁻²² J = 1.41 meV.
2. Breaking a pair needs 2Δ = 2.81 meV.
3. f = 2Δ / h = 680 GHz. Radiation below this frequency is not absorbed, which is why niobium is used in superconducting radio-frequency cavities and sub-millimetre detectors.

**Example 2: reading a quantum Hall plateau.** A two-dimensional electron gas has n = 3.0 × 10¹¹ cm⁻² (3.0 × 10¹⁵ m⁻²) in a field of 6.2 T.

1. ν = n h /(e B) = 3.0 × 10¹⁵ × 6.626 × 10⁻³⁴ / (1.602 × 10⁻¹⁹ × 6.2) = 2.00.
2. The Hall resistance plateau is R_K / 2 = 12 906.4 Ω.
3. At ν = 1/3 it would be 3 R_K = 77 438.4 Ω, a fractional plateau that needs interactions.

**Example 3: why graphene shows the quantum Hall effect hot.** Compare the first Landau level spacing at B = 10 T.

1. Graphene: E₁ = √(2eħ v_F² B) = √(2 × 1.602 × 10⁻¹⁹ × 1.055 × 10⁻³⁴ × 10¹² × 10) = 1.84 × 10⁻²⁰ J = 115 meV, about 1330 K in temperature units.
2. GaAs, with effective mass m* = 0.067 m_e: ħω_c = ħeB/m* = 17.3 meV, about 200 K.
3. Thermal energy at room temperature is about 26 meV. Graphene's gap is several times larger; GaAs's is smaller. Graphene's room-temperature quantum Hall effect was demonstrated in 2007 at fields near 45 T.

**Example 4: magic-angle moiré cells.** For θ = 1.1° and a = 0.246 nm:

1. L = 0.246 / (2 sin 0.55°) = 12.8 nm, about 50 times the atomic lattice constant.
2. The moiré cell area is (√3/2) L² = 1.42 × 10⁻¹⁶ m².
3. Filling the flat bands, which hold 4 electrons per moiré cell (spin times valley), needs n = 4 / A = 2.8 × 10¹² cm⁻², easily reached by an electrostatic gate. That is why one device can be tuned through insulating and superconducting states.

## Common mistakes

- Assuming every superconductor is BCS with phonon pairing. Cuprates, iron-based and many others are unconventional.
- Thinking zero resistance alone proves superconductivity. The Meissner effect and reproducible thermodynamic signatures are needed too.
- Believing quantum Hall plateaus are exact because samples are clean. Disorder is needed to form plateaus; topology fixes their values.
- Calling topological insulators "conductors". Their bulk is insulating; only surfaces or edges conduct.
- Treating graphene's Dirac electrons as relativistic particles moving near c. Their speed is about c/300.

## Key terms

- **Berry curvature**: a geometric property of Bloch states in k-space whose integral gives topological invariants.
- **Chern number**: an integer invariant of a two-dimensional band, equal to its Hall conductance in units of e²/h.
- **Mott insulator**: an insulator caused by electron repulsion in a band that would otherwise be partly filled.
- **Flux quantum**: Φ₀ = h/(2e), the unit of magnetic flux in a superconducting loop.
- **Josephson effect**: supercurrent through a thin barrier between superconductors.
- **Landau level**: a quantised energy level of a charged particle in a magnetic field.
- **Edge state**: a conducting channel at the boundary of a topological phase.
- **Spin–momentum locking**: surface-state property in which spin direction is fixed by momentum.
- **Dirac cone**: a linear crossing of bands, as in graphene and topological insulator surfaces.
- **Moiré pattern**: a long-wavelength superlattice formed by stacking twisted or mismatched layers.

## Check yourself

1. Why must the Chern number be an integer, and why does that matter?
Answer: The Brillouin zone is closed, so the integrated Berry curvature is a multiple of 2π; integers cannot change under smooth deformation, making the Hall conductance robust.

2. What does flux quantisation in units of h/(2e) reveal?
Answer: The charge carriers in a superconductor are pairs of electrons.

3. Give two ways cuprates differ from BCS superconductors.
Answer: Their parents are Mott insulators and their gap has d-wave symmetry (also: pseudogap, strange-metal normal state).

4. A 2D electron gas shows a Hall plateau of 8604.3 Ω. What is ν?
Answer: R_K / 8604.3 = 3.

5. Why can non-magnetic impurities not backscatter topological insulator surface electrons?
Answer: Spin–momentum locking means reversing momentum requires flipping spin, which time-reversal symmetry forbids for non-magnetic scattering.

6. What sets graphene's Fermi energy at a density of 10¹² cm⁻² (with v_F = 10⁶ m/s)?
Answer: k_F = √(πn) = 1.77 × 10⁸ m⁻¹, so E_F = ħ v_F k_F ≈ 0.12 eV.

7. Why does twisting bilayer graphene to about 1.1° strengthen correlations?
Answer: The moiré bands become nearly flat, so kinetic energy is small compared with Coulomb repulsion.

## Sources and further reading
- [arXiv preprints](https://arxiv.org): M. Z. Hasan and C. L. Kane, "Topological Insulators" (Reviews of Modern Physics colloquium, arXiv:1002.3895); A. H. Castro Neto et al., "The electronic properties of graphene" (arXiv:0709.1163); H. Sun et al., "Superconductivity near 80 Kelvin in single crystals of La3Ni2O7 under pressure" (arXiv:2305.09586). Check each paper's licence before reuse.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): "BCS theory", "High-temperature superconductivity", "Quantum Hall effect", "Topological insulator" and "Twistronics".
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): background on quantum mechanics and solids for readers who want a refresher.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the magnetic flux quantum, Josephson constant and von Klitzing constant (2022 values).
