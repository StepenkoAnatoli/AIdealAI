---
title: Quantum Field Theory
subject: 0533/quantum-mechanics
order: 3
levels: [7, 8]
sources: [arxiv, wikipedia-en]
further_reading: [nist-codata]
---
# Quantum Field Theory

Quantum field theory (QFT) is the language in which the Standard Model of particle physics, much of condensed-matter theory and the early universe are written. It joins quantum mechanics to special relativity, and in doing so replaces particles with fields as the basic objects. This lesson assumes the earlier lessons on quantum foundations and on atoms, spin and entanglement, plus special relativity and Lagrangian mechanics. It explains why fields are needed, how particles arise from quantising them, what Feynman diagrams mean, how renormalisation turns apparently infinite answers into the most precise predictions in science, why gauge symmetry fixes the form of the forces, and which problems remain open. Natural units (ħ = c = 1) are used where formulas are given.

## Why fields?

Relativistic single-particle quantum mechanics has three problems.

1. **Particle number is not fixed.** Once energies exceed 2mc², collisions can create particle–antiparticle pairs. A wavefunction ψ(x, t) for a fixed number of particles cannot describe that.
2. **Causality.** A relativistic single-particle wave packet localised at one point has a small but non-zero amplitude to be found outside the light cone a moment later. In QFT, the contributions of particles and antiparticles cancel in the commutator of observables: field operators at spacelike-separated points commute (**microcausality**), so no measurement can influence another faster than light.
3. **Negative energies.** The Klein–Gordon and Dirac equations have negative-energy solutions. Dirac's 1928 equation, read through his "hole" picture, predicted the positron, found by Carl Anderson in 1932. In QFT the negative-frequency solutions are reinterpreted as antiparticles of positive energy, with no infinite sea needed.

A field assigns an operator to every point of spacetime. Its dynamics follow from a Lorentz-invariant Lagrangian density. For a free real scalar field φ of mass m:

`L = ½ ∂_μφ ∂^μφ − ½ m² φ²`

The Euler–Lagrange equation is the Klein–Gordon equation (∂² + m²)φ = 0. Interactions are added as extra terms, such as −(λ/4!) φ⁴. Symmetries of L give conserved currents through Noether's theorem, exactly as in classical mechanics.

## Second quantisation: particles as excitations

Expand the free field in plane waves of momentum **p** and energy E_p = √(p² + m²). Each mode is a harmonic oscillator. Quantising the oscillators gives operators a_p (annihilate) and a_p† (create) with

`[a_p, a_q†] = (2π)³ δ³(p − q)`

The **vacuum** |0⟩ is the state annihilated by every a_p. The state a_p†|0⟩ is one particle of momentum **p**; applying two creation operators gives two particles, and so on. The space of all such states is **Fock space**. The name "second quantisation" is historical: the wavefunction itself becomes an operator.

Several facts fall out without being put in by hand:

- **Identical particles.** Because a_p† a_q† = a_q† a_p†, two-particle states are automatically symmetric. Fermion fields use anticommutators {b_p, b_q†} = (2π)³ δ³(p − q), so (b_p†)² = 0 and the Pauli exclusion principle follows.
- **Spin and statistics.** Pauli showed in 1940 that, for a consistent relativistic theory with positive energy and microcausality, integer-spin fields must be quantised with commutators and half-integer-spin fields with anticommutators.
- **Antiparticles.** A complex field contains both a and b† operators: it destroys particles and creates antiparticles.
- **Zero-point energy.** Summing ½E_p over all modes gives an infinite vacuum energy. Without gravity only differences matter and it is dropped; with gravity, its mismatch with the observed dark energy is the **cosmological constant problem**.

Historically, Paul Dirac (1927) quantised the electromagnetic field, Pascual Jordan and Eugene Wigner (1928) introduced anticommuting fermion operators, and Enrico Fermi (1934) built a field theory of beta decay.

## Feynman diagrams in words

Most measurable quantities in particle physics come from scattering amplitudes, the amplitudes to go from given incoming to given outgoing particles. For weak interactions they are expanded in powers of the coupling. Richard Feynman (1949) gave a pictorial bookkeeping for each term, and Freeman Dyson (1949) showed it was equivalent to the operator methods of Julian Schwinger and Sin-Itiro Tomonaga.

How to read a diagram:

- **External lines** are the real incoming and outgoing particles.
- **Vertices** are points where the interaction term in L joins lines. In quantum electrodynamics (QED), each vertex joins an electron line, an electron line and a photon line, and contributes a factor of the charge e. Since α = e²/(4π) ≈ 1/137, each extra pair of vertices suppresses a diagram by roughly α.
- **Internal lines** are **propagators**: factors such as i/(p² − m²) that carry momentum between vertices. They are often called virtual particles, but they are terms in a series, not particles that could be detected; their momenta need not satisfy p² = m².
- **Momentum is conserved** at each vertex. A diagram with no closed loops (**tree level**) reproduces the classical field theory. Each closed **loop** leaves one momentum unfixed, which must be integrated over, and corresponds to one more power of ħ: loops are the quantum corrections.

Example: electron–electron scattering at lowest order is one photon exchanged between two electron lines (plus the diagram with the final electrons swapped, with a relative minus sign). Its non-relativistic limit is the Coulomb potential. At the next order the photon can split into an electron–positron loop, an electron can emit and reabsorb a photon, and so on. The squared amplitude, combined with phase-space factors, gives cross-sections and decay rates that experiments measure.

## Renormalisation

Loop integrals over unbounded momenta often diverge. In the 1930s this looked fatal. The way out came after the 1947 measurement by Willis Lamb and Robert Retherford of a small splitting of hydrogen's 2s and 2p levels (the **Lamb shift**), which Hans Bethe estimated within weeks by subtracting an infinite self-energy that was already part of the observed electron mass.

The modern logic:

1. **Regulate.** Make integrals finite with a temporary device: a momentum cutoff Λ, or **dimensional regularisation** (computing in d = 4 − 2ε dimensions), introduced by Gerard 't Hooft and Martinus Veltman in 1972.
2. **Renormalise.** The mass and charge written in L ("bare" parameters) are not what experiments measure. Re-express every prediction in terms of measured quantities, such as the electron's physical mass and the charge defined at some scale μ. The divergences cancel against shifts in the bare parameters.
3. **Predict.** In a **renormalisable** theory a finite number of measured inputs fixes everything else, at every order.

Power counting shows which diagrams can diverge. In four dimensions, a QED diagram with E_f external fermion lines and E_b external photon lines has **superficial degree of divergence**

`D = 4 − (3/2) E_f − E_b`

Only a few combinations have D ≥ 0.

Kenneth Wilson (around 1971) changed how physicists understand this. In his **renormalisation group**, Λ is a real physical scale beyond which the theory stops being valid. Integrating out short-distance modes changes the couplings, which **run** with the energy scale. Terms in L sort themselves by the mass dimension of their couplings:

| Coupling dimension (mass units) | Name | Effect at low energy | Example |
|---|---|---|---|
| positive | relevant | grows | mass terms |
| zero | marginal | changes slowly (logarithmically) | e in QED, g in QCD |
| negative | irrelevant | suppressed by powers of E/Λ | Fermi's four-fermion coupling G_F |

Renormalisable theories are those with only relevant and marginal terms. In the Wilsonian view, irrelevant terms are not forbidden but are small at low energies; this is the idea of **effective field theory** (EFT), which Steven Weinberg (1979) made into a systematic tool. Fermi's theory of beta decay is the EFT of the weak interaction below the W mass; general relativity is a perfectly good EFT of gravity below the Planck scale.

Running couplings are measured. The electromagnetic coupling grows with energy: α⁻¹ is about 137 at low energy and about 128 at the Z mass. The strong coupling α_s falls with energy (**asymptotic freedom**, David Gross and Frank Wilczek, and independently David Politzer, 1973; Nobel Prize 2004), which is why quarks behave almost freely in high-energy collisions but are confined at low energies.

## Gauge symmetry

Take the free Dirac Lagrangian ψ̄(iγ^μ∂_μ − m)ψ. It is unchanged by a global phase change ψ → e^{iθ}ψ; Noether's theorem then gives conservation of electric charge. Now demand invariance when θ(x) varies from point to point. The derivative of ψ picks up an unwanted term ∂_μθ. The cure is to introduce a vector field A_μ that shifts as A_μ → A_μ − (1/e)∂_μθ and to replace ∂_μ by the **covariant derivative** D_μ = ∂_μ + ieA_μ. Adding the simplest gauge-invariant kinetic term gives QED:

`L = ψ̄ (iγ^μ D_μ − m) ψ − ¼ F_μν F^μν,   F_μν = ∂_μA_ν − ∂_νA_μ`

Demanding local symmetry has produced the photon and fixed its coupling to charge. A photon mass term ½m²A_μA^μ is not gauge invariant, so the photon is massless.

Chen Ning Yang and Robert Mills (1954) did the same for non-commuting symmetry groups such as SU(2) and SU(3). The new feature is that the gauge fields carry charge themselves, so gluons interact with gluons; this self-interaction drives asymptotic freedom. Two cautions:

- Gauge "symmetry" is a redundancy in the description, not a symmetry that relates distinct physical states. Physical observables are gauge invariant; quantisation needs gauge fixing and, in non-abelian theories, Faddeev–Popov ghost fields.
- Massive vector bosons seemed to ruin renormalisability. 't Hooft showed in 1971 that Yang–Mills theories with masses generated by spontaneous symmetry breaking (the Higgs mechanism) are renormalisable. 't Hooft and Veltman shared the 1999 Nobel Prize. The next lesson in the particle-physics folder covers the Higgs mechanism.

Quantum effects can break a classical symmetry (an **anomaly**). Gauge symmetries must be anomaly-free, and in the Standard Model this works only because quarks and leptons come in complete generations.

## What QFT predicts best

**The electron's magnetic moment.** Dirac's theory gives g = 2 exactly. Loops make it slightly larger, and the deviation a_e = (g − 2)/2 is the cleanest test of QFT. Schwinger's 1948 one-loop result is a_e = α/(2π). Higher orders have been computed through five loops (more than 12,000 diagrams at that order) by Tatsumi Aoyama, Toichiro Kinoshita, Makiko Nio and colleagues. On the measurement side, a Northwestern University group led by Gerald Gabrielse reported in 2023 a value with a relative uncertainty of 0.13 parts per trillion. CODATA 2022 lists a_e = 1.159 652 180 46(18) × 10⁻³.

Comparing theory and experiment needs α, measured independently by atom-recoil experiments. The two best values, from caesium (Berkeley, 2018) and rubidium (Paris, 2020), disagree by about 5.5 standard deviations. Theory and experiment for a_e then agree to roughly one part in 10¹² of g/2, within the spread caused by that disagreement. The open question is a disagreement among measurements of α, not a failure of QED.

**The muon's magnetic moment.** a_μ is more sensitive to heavy new particles, but its prediction depends on hadronic loops, which cannot be calculated perturbatively. Fermilab's Muon g−2 experiment announced its final result on 3 June 2025: a_μ = 0.001 165 920 705 with an uncertainty of 127 parts per billion. The Muon g−2 Theory Initiative's 2025 prediction, based on lattice QCD calculations of the leading hadronic term, agrees with it. An older data-driven method, using electron–positron collisions to hadrons, gave a lower value. Explaining why the two theory methods differ is active research.

## Open problems

- **Mathematical existence.** No interacting QFT in four spacetime dimensions has been rigorously constructed. Proving that quantum Yang–Mills theory exists and has a mass gap is one of the Clay Mathematics Institute's Millennium Prize Problems (2000).
- **Confinement.** Why quarks never appear alone is supported by lattice simulations but not derived analytically.
- **Naturalness.** Quantum corrections push the Higgs mass towards the highest scale in the theory. Why it is about 125 GeV, and why the vacuum energy is so tiny, are unexplained.
- **Gravity.** Quantised general relativity is non-renormalisable: a good EFT that fails near the Planck scale.
- **Beyond perturbation theory.** Strongly coupled theories call for new methods: lattice field theory, the conformal bootstrap, dualities and the modern study of scattering amplitudes.

**What a doctoral researcher does.** Work splits by method. Perturbative theorists compute multi-loop amplitudes with computer algebra (FORM, FeynArts and FeynCalc are common) and compare with collider data. Lattice theorists simulate QCD on supercomputers and control finite-volume and discretisation errors. EFT practitioners match theories at different scales, for instance in the Standard Model EFT used to interpret LHC data. Formal theorists study dualities, holography, generalised symmetries and rigorous foundations. Good questions usually come from a mismatch: between two calculations, or between a calculation and data.

## Worked examples

**Example 1: which QED quantities diverge?** Use D = 4 − (3/2)E_f − E_b.

1. Electron–photon vertex (E_f = 2, E_b = 1): D = 4 − 3 − 1 = 0, a logarithmic divergence. It renormalises the charge.
2. Electron self-energy (E_f = 2, E_b = 0): D = 1. Symmetry reduces it to a logarithm; it renormalises the mass and the field.
3. Photon self-energy (E_f = 0, E_b = 2): D = 2. Gauge invariance forces it to be logarithmic and keeps the photon massless.
4. Conclusion: QED needs only mass, charge and normalisations renormalised, so it is renormalisable.

**Example 2: Schwinger's term.** Using α = 7.297 352 5643 × 10⁻³ (CODATA 2022):

1. α/(2π) = 0.001 161 410.
2. Measured a_e = 0.001 159 652. One loop is too large by 0.15 %.
3. Add the two-loop term −0.328 479 (α/π)²: the sum is 0.001 159 637, now about 13 parts per million below the measurement.
4. Each extra loop improves agreement by roughly a factor of α/π ≈ 0.0023, which is why five loops are needed for parts-per-trillion precision.

**Example 3: range and scale of the weak force.** A force carried by a particle of mass m has range about ħ/(mc) = (197.327 MeV fm)/(mc²).

1. Pion (139.57 MeV), Yukawa's carrier of the nuclear force: range 1.41 fm.
2. W boson (80 362.5 MeV): range 0.002 46 fm, about 2.5 × 10⁻¹⁸ m.
3. Fermi's constant G_F = 1.166 × 10⁻⁵ GeV⁻² has negative mass dimension, so the four-fermion theory is non-renormalisable. Its scale is G_F^(−1/2) ≈ 293 GeV: the EFT must fail near there, and the W and Z appear below that.

**Example 4: running of α_s at one loop.** α_s(Q) = α_s(M_Z) / [1 + (b₀ α_s(M_Z)/(4π)) ln(Q²/M_Z²)], with b₀ = 11 − (2/3)n_f, α_s(M_Z) = 0.118 and M_Z = 91.19 GeV.

1. At Q = 10 GeV with n_f = 5: b₀ = 23/3, ln(Q²/M_Z²) = −4.42, so α_s ≈ 0.173.
2. At Q = 1000 GeV with n_f = 6: b₀ = 7, ln(Q²/M_Z²) = +4.79, so α_s ≈ 0.090.
3. The coupling falls as Q rises because b₀ > 0, which holds while n_f ≤ 16. Higher-loop terms shift these values by a few per cent.

## Common mistakes

- Treating virtual particles as real particles that briefly exist. They are terms in a perturbative expansion and are not observable.
- Thinking renormalisation hides infinities by a trick. It re-expresses predictions in terms of measured quantities; the results are finite and tested.
- Calling non-renormalisable theories useless. As effective theories they are predictive below their cutoff.
- Claiming the electron g−2 disagrees with QED. The current spread comes from disagreeing measurements of α.

## Key terms

- **Fock space**: the space of states with any number of particles, built by creation operators acting on the vacuum.
- **Propagator**: the factor carrying momentum along an internal line of a Feynman diagram.
- **Loop**: a closed cycle in a diagram; each one is a quantum correction with an integrated momentum.
- **Regularisation**: a temporary device that makes divergent integrals finite.
- **Renormalisation**: re-expressing predictions in terms of measured parameters so divergences cancel.
- **Running coupling**: a coupling whose effective strength depends on the energy scale.
- **Effective field theory**: a theory valid below a cutoff, with corrections suppressed by powers of E/Λ.
- **Gauge symmetry**: invariance under transformations that vary from point to point, which requires gauge fields.
- **Anomaly**: a classical symmetry broken by quantum effects.
- **Asymptotic freedom**: weakening of a coupling at high energy, as in QCD.

## Check yourself

1. Give two reasons why a fixed-number wavefunction fails in relativistic quantum theory.
Answer: Particles can be created and destroyed above threshold energies, and single-particle propagation leaks outside the light cone; fields fix both.

2. Why does the anticommutator {b_p, b_q†} imply the exclusion principle?
Answer: It implies (b_p†)² = 0, so a second fermion cannot be put in the same mode.

3. What does each closed loop in a Feynman diagram represent?
Answer: An integral over an unconstrained momentum and one more power of ħ: a quantum correction.

4. Why is a photon mass term forbidden in QED?
Answer: ½m²A_μA^μ is not invariant under A_μ → A_μ − (1/e)∂_μθ.

5. Is G_F a relevant, marginal or irrelevant coupling, and what does that imply?
Answer: Irrelevant (dimension mass⁻²); the theory is an EFT that must break down near G_F^(−1/2) ≈ 300 GeV.

6. What limits the comparison between the measured and predicted electron g−2 today?
Answer: The 5.5σ disagreement between caesium and rubidium measurements of α.

7. Why do gluons, but not photons, cause asymptotic freedom?
Answer: Gluons carry colour charge and interact with each other; their loops give the opposite sign to fermion loops.

## Sources and further reading
- [arXiv preprints](https://arxiv.org): X. Fan et al., "Measurement of the Electron Magnetic Moment" (arXiv:2209.13084); A. V. Manohar, "Introduction to Effective Field Theories" (Les Houches lectures, arXiv:1804.05863); R. Aliberti et al., "The anomalous magnetic moment of the muon in the Standard Model: an update" (arXiv:2505.21476). Check each paper's licence before reusing anything.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Quantum field theory", "Renormalization", "Gauge theory", "Feynman diagram" and "Anomalous magnetic dipole moment".
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the fine-structure constant and the electron magnetic moment anomaly (2022 values).
