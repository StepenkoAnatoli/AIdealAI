---
title: Nuclei and Particles
subject: 0533/nuclear-and-particle-physics
order: 1
levels: [6, 7]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, nist-codata]
---
# Nuclei and Particles

At the centre of every atom is a nucleus tens of thousands of times smaller than the atom, yet holding almost all its mass. Nuclear physics explains what holds nuclei together, why some fall apart, and how splitting or joining them releases millions of times more energy per kilogram than burning fuel; particle physics goes deeper, to quarks, leptons and force carriers. This lesson covers binding energy and the curve that explains fission and fusion, the modes of radioactive decay and the mathematics of half-life, worked energy calculations for fission and fusion, the particles and forces of the Standard Model, the accelerators and detectors used to study them, and the large questions that remain open.

## The nucleus

A nucleus contains **protons** (charge +e) and **neutrons** (no charge), together called **nucleons**. A nuclide is written with its mass number A (total nucleons) and atomic number Z (protons), for example ⁵⁶Fe or iron-56, with Z = 26 and N = A − Z = 30 neutrons. **Isotopes** share Z but differ in N.

Nuclei are tiny. Their radius follows roughly

`R ≈ 1.2 fm × A^(1/3)`  (1 fm = 10⁻¹⁵ m)

so iron-56 has a radius of about 4.6 fm and uranium-238 about 7.4 fm. Because volume grows like A, all nuclei have about the same density, roughly 2 × 10¹⁷ kg/m³; a teaspoon of nuclear matter would weigh about a billion tonnes.

Protons repel each other electrically, so something stronger holds the nucleus together: the **strong nuclear force** (a residual effect of the strong force between quarks). It is very strong over about 1 to 2 fm but falls off rapidly beyond, so each nucleon is held mainly by its neighbours, while electrical repulsion acts between every pair of protons. This competition decides which nuclei are stable. Light stable nuclei have N ≈ Z; heavy ones need extra neutrons to dilute the repulsion (lead-208 has 82 protons and 126 neutrons). No element heavier than lead has a stable isotope.

## Binding energy

Weigh a nucleus and it comes out lighter than the protons and neutrons that make it. The missing mass, the **mass defect** Δm, is the mass equivalent of the **binding energy** B, the energy needed to pull the nucleus completely apart:

`B = Δm c²`

With masses in atomic mass units, use 1 u ↔ 931.494 MeV (NIST CODATA 2022). Tables list masses of neutral atoms, so the standard trick is to use hydrogen-1 atoms in place of protons; the electron masses then cancel.

The most useful measure is the **binding energy per nucleon**, B/A. Plotted against A, it rises steeply through the light nuclei (deuterium 1.1 MeV, helium-4 7.1 MeV), peaks at about 8.8 MeV near iron and nickel (nickel-62 is marginally highest, iron-56 close behind), and then declines slowly to about 7.6 MeV for uranium.

The shape of this curve explains nuclear energy:

- **Fission.** Splitting a very heavy nucleus into two mid-sized ones moves both products up the curve. Each nucleon becomes more tightly bound by nearly 1 MeV, releasing roughly 200 MeV per fission of uranium-235.
- **Fusion.** Joining very light nuclei moves up the steep left-hand side, releasing even more energy per nucleon.

Iron and nickel sit at the top of the hill. Neither fusing them nor splitting them releases energy, which is why the nuclear burning in massive stars ends at an iron core.

## Radioactive decay

Unstable nuclei decay spontaneously. The main modes:

| Mode | What happens | Change in Z, A | Example |
|---|---|---|---|
| alpha (α) | emits a helium-4 nucleus | Z − 2, A − 4 | uranium-238 → thorium-234 |
| beta-minus (β⁻) | a neutron becomes a proton, emitting an electron and an antineutrino | Z + 1, A same | carbon-14 → nitrogen-14 |
| beta-plus (β⁺) | a proton becomes a neutron, emitting a positron and a neutrino | Z − 1, A same | fluorine-18 → oxygen-18 |
| electron capture | the nucleus captures an inner electron | Z − 1, A same | potassium-40 (one of its branches) |
| gamma (γ) | an excited nucleus emits a photon | no change | technetium-99m → technetium-99 |
| spontaneous fission | splits into two large fragments | large changes | californium-252 (a minor branch) |

Alpha decay, common in heavy nuclei, proceeds by quantum tunnelling. Beta decays move a nucleus towards the stable balance of neutrons and protons. The neutrino was proposed by Wolfgang Pauli in 1930 to save energy conservation in beta decay, and detected in 1956.

**Half-life.** No one can say when a particular nucleus will decay, but each has a constant probability per unit time, the **decay constant** λ. For a large sample:

`N(t) = N₀ e^(−λt)`

The **half-life** T½ is the time for half to decay: T½ = ln 2 / λ ≈ 0.693/λ. After n half-lives, (1/2)ⁿ remains. The **activity** A = λN is the number of decays per second, measured in **becquerels** (1 Bq = 1 decay per second).

Half-lives span an enormous range. Technetium-99m, widely used in medical imaging, has about 6 hours. Carbon-14 has about 5730 years, ideal for archaeology. Uranium-238 has about 4.5 billion years, close to the age of Earth.

All these radiations ionise atoms and can damage tissue, so radioactive materials are handled behind shielding, under strict regulation.

## Fission and fusion

**Fission** was discovered by Otto Hahn and Fritz Strassmann in Berlin at the end of 1938 and explained in early 1939 by Lise Meitner and Otto Frisch. When uranium-235 absorbs a slow neutron, it splits into two fragments (barium and krypton isotopes are a typical pair) plus two or three neutrons. Those neutrons can cause further fissions: a **chain reaction**. The first controlled chain reaction ran in Chicago on 2 December 1942. In a power reactor, control rods absorb neutrons to hold the reaction exactly steady, and the heat raises steam to drive turbines. The radioactive fragments are the source of long-lived nuclear waste.

**Fusion** powers the stars. The Sun fuses hydrogen into helium in its core at about 15 million kelvin, converting about 4 million tonnes of mass into energy every second. Fusion on Earth focuses on deuterium and tritium:

`²H + ³H → ⁴He + n + 17.6 MeV`

Overcoming the nuclei's electrical repulsion needs temperatures above 100 million kelvin, with the plasma confined by magnetic fields (tokamaks) or by imploding tiny fuel capsules with lasers. On 5 December 2022 the US National Ignition Facility delivered 2.05 MJ of laser energy to a target and released 3.15 MJ of fusion energy, the first laboratory experiment to produce more fusion energy than the laser energy delivered to the target. Powering the lasers took far more energy, and practical fusion power stations remain in development.

## The Standard Model: particles and forces

Experiments since the 1950s have shown that protons and neutrons are made of smaller particles. The **Standard Model**, developed in the 1960s and 1970s, describes all known fundamental particles and three of the four fundamental forces.

**Matter particles** are fermions with spin 1/2, in three generations:

| | Generation 1 | Generation 2 | Generation 3 | Charge |
|---|---|---|---|---|
| up-type quarks | up | charm | top | +2/3 |
| down-type quarks | down | strange | bottom | −1/3 |
| charged leptons | electron | muon | tau | −1 |
| neutrinos | electron neutrino | muon neutrino | tau neutrino | 0 |

Each generation is a heavier copy of the one before. Everything around us is built from the first: a proton is two up quarks and a down (uud), a neutron is udd. Each particle has an **antiparticle** with opposite charge. Quarks are never seen alone; they are always bound into **hadrons**, either three quarks (**baryons**, such as the proton) or a quark and an antiquark (**mesons**, such as the pion).

**Forces** are carried by bosons:

| Force | Carrier | Acts on | Range | Typical role |
|---|---|---|---|---|
| electromagnetic | photon | charged particles | unlimited | atoms, chemistry, light |
| strong | gluons (8 kinds) | quarks and gluons ("colour charge") | about 10⁻¹⁵ m | binds quarks into protons and neutrons |
| weak | W⁺, W⁻, Z⁰ | all fermions | about 10⁻¹⁸ m | beta decay, fusion in the Sun |
| gravity | not in the Standard Model | everything with energy | unlimited | planets, stars, galaxies |

The W and Z are heavy, about 80 and 91 GeV/c² (roughly 86 and 97 times the proton's mass), which is why the weak force has such a short range. The **Higgs boson** is the visible sign of the Higgs field, through which the W and Z bosons, quarks and charged leptons acquire their masses. Most of the mass of a proton, however, comes not from the Higgs mechanism but from the energy of the strong-force field binding its quarks.

Some landmark discoveries:

- **1932**: James Chadwick identifies the neutron.
- **1983**: the W and Z bosons are found at CERN.
- **1995**: the top quark is discovered at Fermilab, near Chicago.
- **2000**: the tau neutrino is observed at Fermilab.
- **July 2012**: the ATLAS and CMS experiments at CERN announce the Higgs boson, with a mass of about 125 GeV; François Englert and Peter Higgs receive the 2013 Nobel Prize for predicting it.

## Accelerators and detectors

Probing smaller distances needs shorter wavelengths, so higher energies, and creating heavy particles needs at least their rest energy. Hence **accelerators**: electric fields accelerate charged particles and magnetic fields steer them. Ernest Lawrence's **cyclotron** of the early 1930s spiralled particles outward in a fixed magnetic field; modern **synchrotrons** keep them in a ring of fixed radius, raising the field as the energy grows.

The largest is CERN's **Large Hadron Collider (LHC)** near Geneva, a ring about 27 km in circumference that started operating in 2008. Its superconducting magnets are cooled to −271.3 °C. Since 2022 it has collided protons at a total energy of 13.6 TeV, that is 6.8 TeV per beam.

Collisions produce sprays of particles, recorded by **detectors** built in layers around the collision point:

- **Tracking detectors**, mostly silicon, record charged particles' paths; a magnetic field bends them, and the curvature gives momentum and charge sign.
- **Calorimeters** absorb electrons and photons (electromagnetic) or hadrons (hadronic) and measure their energy.
- **Muon chambers**, outermost, catch muons, which pass through everything else.
- **Neutrinos** escape unseen and show up as "missing" momentum.

Short-lived particles such as the Higgs boson are identified from their decay products: their combined **invariant mass**, √(E² − p²c²)/c², shows a peak above the smooth background.

## What is still unknown

The Standard Model has passed thousands of tests, but physicists know it is incomplete:

- **Gravity** is not included, and no tested quantum theory of gravity exists.
- **Dark matter.** Galaxy rotation, gravitational lensing and the cosmic microwave background indicate about five times more matter than the ordinary kind, made of something that is not in the Standard Model.
- **Dark energy**, which drives the accelerating expansion of the universe, is unexplained; together, dark matter and dark energy make up roughly 95 % of the universe's energy content.
- **Neutrino mass.** The Standard Model originally had massless neutrinos, but neutrinos change type as they travel (oscillation, established by Super-Kamiokande in 1998 and the Sudbury Neutrino Observatory, Nobel Prize 2015), which requires mass. How they get it, and their exact masses, are unknown.
- **Matter over antimatter.** The Big Bang should have made equal amounts; why matter won is not explained.
- **Why these particles?** The model's three generations and its couple of dozen measured parameters have no deeper explanation.

## Worked examples

**Example 1: binding energy of iron-56.** Atomic masses: hydrogen-1 = 1.007 825 u, neutron = 1.008 665 u, iron-56 = 55.934 936 u.

1. Parts: 26 × 1.007 825 + 30 × 1.008 665 = 26.203 451 + 30.259 947 = 56.463 398 u.
2. Mass defect: 56.463 398 − 55.934 936 = 0.528 462 u.
3. B = 0.528 462 × 931.494 = 492.3 MeV.
4. Per nucleon: 492.3 / 56 = 8.79 MeV, near the top of the curve.

**Example 2: fusion energy.** Find the energy released in ²H + ³H → ⁴He + n, using atomic masses D = 2.014 102 u, T = 3.016 049 u, ⁴He = 4.002 603 u, n = 1.008 665 u.

1. Before: 2.014 102 + 3.016 049 = 5.030 151 u. After: 4.002 603 + 1.008 665 = 5.011 268 u.
2. Δm = 0.018 883 u, so Q = 0.018 883 × 931.494 = 17.6 MeV.
3. Momentum is shared so that the lighter neutron takes about 4/5 of the energy: about 14.1 MeV to the neutron and 3.5 MeV to the helium nucleus.
4. Per kilogram of fuel: 17.6 MeV per 5.03 u gives about 3.4 × 10¹⁴ J/kg.

**Example 3: fission energy per kilogram.** Each fission of uranium-235 (235.04 u) releases about 200 MeV. Find the energy from 1.0 kg.

1. Number of nuclei: N = (1000 g / 235.04 g/mol) × 6.022 × 10²³ /mol = 2.56 × 10²⁴.
2. Energy: 2.56 × 10²⁴ × 200 × 10⁶ × 1.602 × 10⁻¹⁹ J = 8.2 × 10¹³ J, about 2.3 × 10⁷ kWh.
3. Coal releases a few tens of megajoules per kilogram (say 30 MJ/kg), so 1 kg of uranium-235 fully fissioned is worth roughly 2700 tonnes of coal.
4. Only about 0.09 % of the uranium's rest mass becomes energy; for D–T fusion it is about 0.38 %.

**Example 4: half-life and activity.** A sample contains 1.0 × 10¹² nuclei of technetium-99m (half-life 6.0 h). Find the decay constant, the initial activity and the fraction left after one day.

1. λ = 0.693 / 6.0 h = 0.116 per hour = 3.21 × 10⁻⁵ per second.
2. Activity: A = λN = 3.21 × 10⁻⁵ × 1.0 × 10¹² = 3.2 × 10⁷ Bq.
3. After 24 h, four half-lives: fraction = (1/2)⁴ = 1/16 ≈ 6.3 %.

**Example 5: radiocarbon dating.** A wooden tool has 30 % of the carbon-14 activity of living wood. How old is it? (T½ = 5730 years.)

1. N/N₀ = 0.30 = e^(−λt), so t = ln(1/0.30) / λ = T½ × ln(1/0.30) / ln 2.
2. t = 5730 × 1.204 / 0.693 ≈ 9950 years, about 10 000 years.

**Example 6: free neutron decay.** Rest energies: neutron 939.565 MeV, proton 938.272 MeV, electron 0.511 MeV. Find the energy released when n → p + e⁻ + antineutrino.

1. Q = 939.565 − 938.272 − 0.511 = 0.782 MeV.
2. This energy is shared between the electron and the antineutrino, which is why beta electrons have a range of energies up to about 0.78 MeV.
3. In quark terms one down quark became an up quark, via a W⁻ boson.

## Common mistakes

- Thinking binding energy is energy stored in the nucleus that comes out when it breaks. It is the energy you must supply to break it; more binding means lower mass.
- Forgetting the electrons when subtracting nuclear masses. Use atomic masses and hydrogen-1 atoms so they cancel.
- Believing a sample is gone after two half-lives. A quarter remains.
- Confusing fission (splitting heavy nuclei) with fusion (joining light ones), or thinking either can release energy for iron.
- Treating the Standard Model as complete. It omits gravity, dark matter and an explanation of neutrino masses.

## Key terms

- **Nucleon**: a proton or neutron.
- **Mass defect**: the difference between the mass of the separate nucleons and the mass of the nucleus.
- **Binding energy**: the energy needed to separate a nucleus into its nucleons, B = Δm c².
- **Decay constant**: the probability per unit time that a nucleus decays.
- **Half-life**: the time for half the nuclei in a sample to decay, T½ = ln 2 / λ.
- **Activity**: decays per second, measured in becquerels.
- **Quark**: a fundamental fermion that feels the strong force; quarks make up hadrons.
- **Lepton**: a fundamental fermion that does not feel the strong force, such as the electron or neutrino.
- **Higgs boson**: the particle associated with the field that gives mass to the W, Z, quarks and charged leptons.
- **Invariant mass**: the mass computed from the total energy and momentum of a set of particles, the same in every frame.

## Check yourself

1. Radium-226 (Z = 88) decays by alpha emission. What is the product?
Answer: Z = 86, A = 222: radon-222.

2. Why do both fission of uranium and fusion of hydrogen release energy?
Answer: Both produce nuclei with higher binding energy per nucleon, closer to the iron–nickel peak, so the products have less mass.

3. An isotope has a half-life of 8 days. What fraction remains after 40 days?
Answer: Five half-lives: (1/2)⁵ = 1/32, about 3 %.

4. What is the quark content and charge of a neutron?
Answer: udd: 2/3 − 1/3 − 1/3 = 0.

5. What is the radius of a helium-4 nucleus according to R ≈ 1.2 fm × A^(1/3)?
Answer: 1.2 × 4^(1/3) ≈ 1.2 × 1.59 ≈ 1.9 fm.

6. In a collider detector, how is a neutrino's presence inferred?
Answer: From missing momentum: the visible products do not balance, so something unseen carried momentum away.

7. Name two observations the Standard Model cannot explain.
Answer: Any two of: gravity, dark matter, dark energy, neutrino masses, the excess of matter over antimatter.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on the atom and the nucleus, including radioactivity and nuclear energy.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapter 10 on nuclear physics and chapter 11 on particle physics and cosmology.
- [MIT OpenCourseWare](https://ocw.mit.edu): the course 22.02, Introduction to Applied Nuclear Physics, and the nuclear and particle physics course 8.701.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the atomic mass unit's energy equivalent and the proton, neutron and electron rest energies.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Nuclear binding energy", "Standard Model" and "Large Hadron Collider".
