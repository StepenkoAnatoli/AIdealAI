---
title: The Standard Model and Beyond
subject: 0533/nuclear-and-particle-physics
order: 2
levels: [7, 8]
sources: [wikipedia-en, nasa]
further_reading: [nist-codata, arxiv]
---
# The Standard Model and Beyond

The first lesson in this folder listed the particles of the Standard Model, the forces and the main discoveries. This graduate lesson explains how the model is built: which symmetry groups define it, how each particle sits in them, how the Higgs mechanism gives masses, and how the 2012 discovery was made. It then examines the three clearest pieces of evidence that the model is incomplete (neutrino masses, dark matter and the excess of matter over antimatter) and ends with what doctoral research in particle physics involves. It assumes the quantum field theory lesson, especially gauge symmetry and renormalisation.

## Particle content and quantum numbers

The Standard Model is a renormalisable quantum field theory with gauge group

`SU(3)_c × SU(2)_L × U(1)_Y`

SU(3)_c is colour (quantum chromodynamics, QCD), SU(2)_L is weak isospin, which acts only on left-handed fields, and U(1)_Y is weak hypercharge. Each fermion field is a Weyl spinor of definite chirality placed in a representation of the group. One generation:

| Field | SU(3)_c | SU(2)_L | Y | Contents |
|---|---|---|---|---|
| Q_L | 3 | 2 | +1/6 | (u_L, d_L) |
| u_R | 3 | 1 | +2/3 | u_R |
| d_R | 3 | 1 | −1/3 | d_R |
| L_L | 1 | 2 | −1/2 | (ν_L, e_L) |
| e_R | 1 | 1 | −1 | e_R |
| H | 1 | 2 | +1/2 | Higgs doublet (scalar) |

Electric charge is Q = T₃ + Y, where T₃ = ±1/2 for the upper and lower members of a doublet. For example, u_L has Q = +1/2 + 1/6 = +2/3, and e_L has Q = −1/2 − 1/2 = −1. The pattern repeats for the second and third generations with identical quantum numbers and different masses. There is no right-handed neutrino in the minimal model.

The particle content is not arbitrary. Gauge anomalies must cancel for the theory to be consistent, and with these hypercharges they cancel within each complete generation, quarks and leptons together (Worked example 1). This hints at a deeper structure, such as grand unification, though none has been confirmed.

Counting free parameters in the minimal model gives **19**: six quark masses, three charged-lepton masses, three quark-mixing angles and one CP-violating phase (the Cabibbo–Kobayashi–Maskawa or CKM matrix, after Makoto Kobayashi and Toshihide Maskawa, 1973), three gauge couplings, two Higgs-sector parameters, and the QCD vacuum angle θ. Neutrino masses add at least seven more.

## Forces from symmetry

Each gauge group brings gauge bosons in its adjoint representation:

| Group | Bosons before symmetry breaking | Coupling | Physical bosons |
|---|---|---|---|
| SU(3)_c | 8 gluons | g_s | 8 massless gluons |
| SU(2)_L | W¹, W², W³ | g | W⁺, W⁻, Z (massive) |
| U(1)_Y | B | g′ | photon (a mixture of W³ and B) |

The electroweak theory was built by Sheldon Glashow (1961), Steven Weinberg (1967) and Abdus Salam (1968), who shared the 1979 Nobel Prize. Its key feature is that the photon and Z are two orthogonal mixtures of W³ and B, set by the **weak mixing angle** θ_W:

`A = sin θ_W W³ + cos θ_W B,   Z = cos θ_W W³ − sin θ_W B,   e = g sin θ_W`

The parity violation found in 1956–57, first in cobalt-60 beta decay by Chien-Shiung Wu and colleagues, is built in by letting SU(2)_L act only on left-handed fields. The neutral weak current, a prediction of the theory, was discovered at CERN's Gargamelle bubble chamber in 1973, and the W and Z were produced directly at CERN in 1983.

QCD has the opposite behaviour to QED at high energy (asymptotic freedom) and confines colour at low energy. Most of the visible mass of ordinary matter is QCD binding energy, not Higgs-generated quark mass.

## The Higgs mechanism

Gauge symmetry forbids explicit mass terms for the W and Z, and because SU(2)_L treats left- and right-handed fermions differently, it also forbids fermion masses of the form m ψ̄ψ. Both problems are solved by a complex scalar doublet H with potential

`V(H) = −μ² H†H + λ (H†H)²`

For μ² > 0 the minimum is not at H = 0 but on a circle of states with |⟨H⟩| = v/√2, where v = μ/√λ. Choosing one of them breaks SU(2)_L × U(1)_Y down to U(1) of electromagnetism. This is **spontaneous symmetry breaking**: the laws keep the symmetry, the ground state does not.

Of the doublet's four real components, three would be massless Goldstone bosons in a theory with a global symmetry. In a gauge theory they become the longitudinal polarisations of the W⁺, W⁻ and Z, which thereby gain mass. The fourth is the physical **Higgs boson**. The idea was published in 1964 by François Englert and Robert Brout, by Peter Higgs, and by Gerald Guralnik, Carl Hagen and Tom Kibble; Higgs pointed out the extra massive scalar explicitly.

Tree-level results:

- m_W = g v / 2 and m_Z = m_W / cos θ_W.
- Fermion masses come from Yukawa couplings: m_f = y_f v / √2.
- m_H = √(2λ) v.
- v is fixed by the Fermi constant: v = (√2 G_F)^(−1/2) ≈ 246 GeV.

So the Higgs couples to each particle in proportion to its mass, a sharp prediction now tested at the LHC for the W, Z, top and bottom quarks and tau lepton, with first evidence for the muon. The Yukawa couplings span about six orders of magnitude, from about 3 × 10⁻⁶ for the electron to about 1 for the top quark, with no explanation in the model: the **flavour puzzle**.

## The 2012 discovery

The Large Hadron Collider at CERN collided protons at 7 TeV (2011) and 8 TeV (2012). A Higgs boson near 125 GeV is produced mainly by gluon fusion through a top-quark loop, and is best seen in two clean channels: H → γγ (two photons, a narrow peak on a large smooth background) and H → ZZ* → 4 leptons (very low background).

- **4 July 2012**: the ATLAS and CMS collaborations each announced a new boson with a significance of about 5 standard deviations, combining these and other channels. The papers appeared in Physics Letters B later that year.
- **2013**: Englert and Higgs received the Nobel Prize in Physics.
- **Since then**: its spin and parity were shown to be consistent with 0⁺, and its couplings agree with predictions within current uncertainties. The Particle Data Group's 2026 average mass is 125.13 ± 0.11 GeV.

The measured mass fixes λ ≈ 0.13 and makes the Standard Model fully specified. Two important questions remain open: whether the Higgs potential has the predicted shape, which needs the Higgs self-coupling (measured through pairs of Higgs bosons, expected to need the High-Luminosity LHC, planned from around 2030), and why m_H is so far below the Planck scale despite quantum corrections (the **hierarchy** or naturalness problem). Extrapolating the measured couplings suggests our vacuum may be metastable with an extremely long lifetime, a conclusion that depends sensitively on the top mass.

A research note: in 2022 the CDF experiment at Fermilab reported a W mass well above the Standard Model prediction, which would have been a major anomaly. Later measurements by ATLAS (2024) and CMS (2024) agreed with the prediction, and the world average excluding the outlier fits the model. Resolving such tensions, by finding a systematic error or confirming new physics, is a typical part of the field.

## Neutrino masses

In the minimal model neutrinos are massless. But neutrinos change flavour as they travel, which requires at least two non-zero masses. Super-Kamiokande established oscillations of atmospheric neutrinos in 1998, and the Sudbury Neutrino Observatory showed in 2001–2002 that solar electron neutrinos change flavour (Nobel Prize 2015 to Takaaki Kajita and Arthur McDonald).

For two flavours, the probability of a flavour change after distance L at energy E is

`P = sin²(2θ) sin²(1.267 Δm²[eV²] L[km] / E[GeV])`

Global fits give Δm²₂₁ ≈ 7.4 × 10⁻⁵ eV² and |Δm²₃₁| ≈ 2.5 × 10⁻³ eV², with three mixing angles in the PMNS matrix (Pontecorvo, Maki, Nakagawa, Sakata). What is still unknown:

- **Absolute mass scale.** The KATRIN tritium-decay experiment published in Science in 2025 an upper limit of 0.45 eV on the effective electron-neutrino mass. Cosmological surveys give tighter but model-dependent limits on the sum of masses.
- **Ordering.** Whether ν₃ is the heaviest (normal) or lightest (inverted).
- **CP violation** in the lepton sector, to be measured by long-baseline experiments such as DUNE in the United States and Hyper-Kamiokande in Japan.
- **Dirac or Majorana.** If neutrinos are their own antiparticles, the very rare process neutrinoless double-beta decay must occur. It has not been observed.

A popular explanation of tiny masses is the **seesaw mechanism**: heavy right-handed neutrinos of mass M give light masses of order y²v²/M. With y ~ 1 and M ~ 10¹⁵ GeV this gives a few hundredths of an eV, the observed size, linking neutrino masses to very high energy scales.

## Dark matter

Galaxy rotation curves, gravitational lensing, galaxy-cluster dynamics and, most precisely, the cosmic microwave background require non-baryonic matter. The Planck satellite's 2018 results give physical densities Ω_c h² ≈ 0.120 for cold dark matter and Ω_b h² ≈ 0.0224 for ordinary matter: about 5.4 times more dark matter than ordinary matter. No Standard Model particle fits; neutrinos are too light and too fast.

| Candidate | Typical mass | Main searches |
|---|---|---|
| WIMPs (weakly interacting massive particles) | GeV to TeV | xenon detectors (LZ, XENONnT, PandaX), LHC, gamma rays |
| Axions | about 10⁻⁶ eV and wider | microwave cavity haloscopes (such as ADMX) |
| Sterile neutrinos | keV | X-ray lines |
| Primordial black holes | wide range | microlensing, gravitational waves |

The axion was proposed in 1977–78 (Roberto Peccei and Helen Quinn; Weinberg; Frank Wilczek) to solve a different puzzle, the **strong CP problem**: why the QCD angle θ is smaller than about 10⁻¹⁰, as measured by the neutron electric dipole moment. That one particle could solve two problems makes axions attractive. Liquid-xenon experiments have excluded much of the simplest WIMP parameter space and are approaching the "neutrino fog", where solar and atmospheric neutrinos become an irreducible background.

## Matter–antimatter asymmetry

The universe contains about 6 × 10⁻¹⁰ baryons per photon and essentially no primordial antimatter. Andrei Sakharov (1967) stated three conditions any mechanism must meet: baryon-number violation, C and CP violation, and departure from thermal equilibrium.

The Standard Model has all three in principle: CP violation in the CKM matrix, baryon-number violation through non-perturbative electroweak "sphaleron" processes at high temperature, and an expanding universe. But it fails quantitatively. CKM CP violation is many orders of magnitude too weak, and with m_H ≈ 125 GeV the electroweak transition is a smooth crossover rather than the strong first-order transition electroweak baryogenesis needs. Leading alternatives are **leptogenesis** (Masataka Fukugita and Tsutomu Yanagida, 1986), in which decays of heavy seesaw neutrinos create a lepton asymmetry that sphalerons convert to baryons, and extended Higgs sectors that make the transition first order.

## What doctoral research looks like

**Experimental.** A student joins a collaboration of hundreds to thousands of people (ATLAS and CMS each have several thousand members). Typical work includes a share of detector operation or software ("service work"), then a physics analysis: defining event selections, modelling signal and backgrounds with simulation (event generators such as Pythia, detector simulation with Geant4), estimating systematic uncertainties, and setting results with profile-likelihood statistics. Analyses are usually **blinded**: the signal region stays hidden until the method is fixed. Neutrino and dark-matter students often help build and calibrate detectors themselves.

**Theoretical and phenomenological.** Precision calculations of Standard Model processes, effective field theory fits to LHC data, model building (new particles to explain dark matter or neutrino masses, then working out how to test them), lattice QCD, and cosmological connections such as baryogenesis.

Questions come from tensions between data and prediction, from unexplored regions of parameter space, and from new detector capabilities. Planning is long-term: the High-Luminosity LHC, DUNE, Hyper-Kamiokande and proposed future colliders shape careers for decades.

## Worked examples

**Example 1: anomaly cancellation.** Write every field as left-handed, so right-handed fields enter as conjugates with opposite hypercharge. Check Σ Y and Σ Y³ over one generation, counting colours and doublet members.

1. Q_L: 3 colours × 2 = 6 states, Y = 1/6. u_R conjugate: 3 states, Y = −2/3. d_R conjugate: 3 states, Y = +1/3. L_L: 2 states, Y = −1/2. e_R conjugate: 1 state, Y = +1.
2. Σ Y = 6(1/6) + 3(−2/3) + 3(1/3) + 2(−1/2) + 1 = 1 − 2 + 1 − 1 + 1 = 0.
3. Σ Y³ = 6/216 − 3(8/27) + 3/27 − 2/8 + 1 = 1/36 − 32/36 + 4/36 − 9/36 + 36/36 = 0.
4. Both vanish only when quarks and leptons are counted together.

**Example 2: couplings from masses.** Use v = 246.22 GeV, m_W = 80.3625 GeV, m_Z = 91.1879 GeV, m_t ≈ 172.5 GeV, m_e = 0.000 511 GeV, m_H = 125.1 GeV.

1. g = 2m_W/v = 0.653.
2. sin²θ_W = 1 − (m_W/m_Z)² = 0.223 (the on-shell definition).
3. y_t = √2 m_t / v = 0.991; y_e = √2 m_e / v = 2.9 × 10⁻⁶.
4. λ = m_H² / (2v²) = 0.129.

**Example 3: designing an oscillation baseline.** For |Δm²₃₁| = 2.5 × 10⁻³ eV², the first oscillation maximum is where 1.267 Δm² L/E = π/2.

1. L/E = (π/2) / (1.267 × 2.5 × 10⁻³) = 496 km/GeV.
2. For DUNE's 1300 km baseline, the first maximum is at E ≈ 1300/496 = 2.6 GeV, which sets the beam energy.
3. In the normal ordering with the lightest neutrino massless, m₂ = √(7.4 × 10⁻⁵) = 0.0086 eV and m₃ = √(2.5 × 10⁻³) = 0.050 eV, so the sum is at least about 0.059 eV.

**Example 4: what "5 sigma" means.** A one-sided 5σ excess has p-value 2.9 × 10⁻⁷: the chance that background alone fluctuates this high.

1. A counting experiment expects b = 100 background events and sees s = 30 extra. The simple estimate s/√b = 3.0σ.
2. The more accurate formula Z = √(2[(s + b) ln(1 + s/b) − s]) gives 2.87σ.
3. With b = 1 and s = 10, s/√b = 10 badly overstates it; the formula gives 5.7σ.
4. Real analyses also correct for searching many mass values (the look-elsewhere effect) and include systematic uncertainties, which reduce significance.

## Common mistakes

- Saying the Higgs gives all mass. Most of the proton's mass is QCD energy.
- Thinking the weak force acts equally on both chiralities. SU(2)_L acts only on left-handed fields.
- Treating oscillation experiments as measuring neutrino masses. They measure mass-squared differences.
- Calling dark matter "missing ordinary matter". The CMB and nucleosynthesis fix the ordinary-matter density independently.
- Equating 5σ with certainty. It is a convention; systematic errors can produce false signals.

## Key terms

- **Hypercharge (Y)**: the U(1)_Y charge; electric charge is Q = T₃ + Y.
- **Chirality**: handedness of a fermion field; only left-handed fields carry weak isospin.
- **Weak mixing angle**: the angle that mixes W³ and B into the Z and photon.
- **Spontaneous symmetry breaking**: a symmetric theory with a non-symmetric ground state.
- **Vacuum expectation value (v)**: about 246 GeV, the Higgs field's value in the ground state.
- **Yukawa coupling**: the coupling between the Higgs and a fermion, proportional to its mass.
- **CKM / PMNS matrix**: mixing matrices for quarks and leptons.
- **Seesaw mechanism**: light neutrino masses from heavy partner states.
- **Sakharov conditions**: the requirements for generating a baryon asymmetry.
- **Strong CP problem**: why the QCD angle θ is so small.

## Check yourself

1. What is the electric charge of d_L, using Q = T₃ + Y?
Answer: T₃ = −1/2, Y = 1/6, so Q = −1/3.

2. Why can't the Standard Model write a mass term m ψ̄ψ for the electron directly?
Answer: It would join a left-handed doublet with a right-handed singlet, breaking SU(2)_L × U(1)_Y; the Higgs Yukawa coupling fixes this.

3. How many of the Higgs doublet's four real components become a physical particle?
Answer: One; the other three become longitudinal modes of the W⁺, W⁻ and Z.

4. Why were H → γγ and H → 4 leptons the discovery channels?
Answer: They give clean, fully reconstructed final states with good mass resolution and manageable backgrounds.

5. What can oscillation experiments not tell us about neutrinos?
Answer: The absolute mass scale and whether neutrinos are Majorana particles.

6. State Sakharov's three conditions.
Answer: Baryon-number violation; C and CP violation; departure from thermal equilibrium.

7. Using the seesaw formula with y = 1, v = 246 GeV and M = 10¹⁵ GeV, estimate the neutrino mass.
Answer: v²/M = 6.06 × 10⁴ / 10¹⁵ GeV = 6 × 10⁻¹¹ GeV ≈ 0.06 eV.

## Sources and further reading
- [arXiv preprints](https://arxiv.org): ATLAS, "Observation of a new particle in the search for the Standard Model Higgs boson with the ATLAS detector at the LHC" (arXiv:1207.7214); CMS, "Observation of a new boson at a mass of 125 GeV with the CMS experiment at the LHC" (arXiv:1207.7235); Planck Collaboration, "Planck 2018 results. VI. Cosmological parameters" (arXiv:1807.06209); KATRIN, "Direct neutrino-mass measurement based on 259 days of KATRIN data" (arXiv:2406.13516). Check each paper's licence before reuse.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): "Standard Model", "Higgs mechanism", "Neutrino oscillation", "Dark matter" and "Baryogenesis".
- [NASA media and information](https://www.nasa.gov): NASA's dark matter and cosmic microwave background pages.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the Fermi coupling constant and the weak mixing angle.
