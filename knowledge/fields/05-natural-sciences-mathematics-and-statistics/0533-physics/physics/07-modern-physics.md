---
title: Modern Physics
subject: 0533/physics
order: 7
levels: [3, 6]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, feynman-lectures, nist-codata]
---
# Modern Physics

Around 1900, physics seemed almost complete. Within thirty years two revolutions, relativity and quantum theory, had rebuilt its foundations. This lesson introduces special relativity and E = m c², the quantum ideas of photons, energy levels and wave–particle duality, the structure of the atom and its nucleus, radioactivity and half-life, nuclear fission and fusion, and finally the Standard Model of particle physics in outline. These ideas sound strange, but they are tested every day: in GPS satellites, lasers, smartphone chips, medical scanners and nuclear power stations.

## Special relativity

In 1905 Albert Einstein built special relativity on two postulates:

1. The laws of physics are the same for all observers moving at constant velocity relative to one another.
2. The speed of light in vacuum, c = 299 792 458 m/s, is the same for all such observers, whatever the motion of the source.

This defies common sense (surely running toward a torch beam makes it pass you faster?), but experiments confirm it, so time and space must adjust instead.

**Time dilation.** A clock moving relative to you runs slow by the **Lorentz factor**

`γ = 1 / √(1 − v²/c²)`

At everyday speeds γ is indistinguishable from 1, but at 80 % of c it is 1.67, and at 99.5 % of c it is about 10. Muons, unstable particles created by cosmic rays high in the atmosphere, live only about 2.2 microseconds on average when at rest. Without time dilation, most would decay within a few hundred metres; in fact many reach the ground, because their clocks run slow from our point of view.

**Length contraction.** An object moving relative to you is shorter along its direction of motion by the same factor γ.

**Simultaneity is relative.** Two events that happen at the same time for one observer may happen at different times for another moving observer.

**Mass and energy.** Einstein showed that mass is a form of energy:

`E = m c²`

Because c² is enormous (about 9 × 10¹⁶ m²/s²), a tiny mass corresponds to a vast energy. This equation explains the energy released in nuclear reactions. It also means nothing with mass can be accelerated to the speed of light: its energy would become infinite.

In 1915 Einstein extended these ideas to **general relativity**, which treats gravity as the curvature of spacetime by mass and energy; clocks run slower in stronger gravity. GPS satellites must correct for both effects, or their clocks would drift by roughly 38 microseconds per day and position fixes would soon fail.

## Quanta: light as particles

In 1900 Max Planck found that he could explain the spectrum of light from hot objects only by assuming energy is emitted in small packets, or **quanta**, of size

`E = h f`

where f is frequency and h = 6.626 070 15 × 10⁻³⁴ J s is the **Planck constant** (exact since 2019). In 1905 Einstein went further: light itself comes in quanta, later called **photons**.

The evidence was the **photoelectric effect**. Light shining on a metal can knock out electrons, but only if its frequency is above a threshold; bright red light may eject nothing while dim ultraviolet light ejects electrons at once. A wave picture cannot explain this, but photons can: each photon gives its whole energy h f to one electron. If h f is less than the **work function** φ (the minimum energy to free an electron), no electron escapes, however many photons arrive. Otherwise the electron leaves with kinetic energy up to

`KE_max = h f − φ`

Einstein received the 1921 Nobel Prize in Physics for this explanation.

Atomic-scale energies are usually given in **electronvolts**: 1 eV = 1.602 176 634 × 10⁻¹⁹ J, the energy an electron gains crossing a potential difference of 1 V. A handy combination is h c ≈ 1240 eV nm, so a photon of wavelength λ (in nm) has energy about 1240/λ eV.

## Matter as waves and the uncertainty principle

In 1924 Louis de Broglie proposed that particles also behave as waves, with wavelength

`λ = h / p`

where p is momentum. For everyday objects this wavelength is absurdly small, but for electrons it is about the size of atoms. Electron beams do diffract from crystals, as experiments in 1927 confirmed, and electron microscopes exploit their short wavelength to see far finer detail than light allows.

This **wave–particle duality** applies to everything: light and matter both show wave behaviour (interference, diffraction) and particle behaviour (arriving in discrete lumps). Quantum mechanics, developed in the mid-1920s by Werner Heisenberg, Erwin Schrödinger, Paul Dirac and others, describes a particle by a **wavefunction** whose squared size gives the *probability* of finding it in a place.

A consequence is Heisenberg's **uncertainty principle**: a particle's position and momentum cannot both be known with unlimited precision. In symbols, Δx Δp ≥ ħ/2, where ħ = h/2π. This is not a limit of our instruments; it is a property of nature.

## The atom and its energy levels

In experiments around 1909, Hans Geiger and Ernest Marsden, working under Ernest Rutherford, fired alpha particles at thin gold foil. Most passed straight through, but a few bounced back. Rutherford concluded in 1911 that an atom's positive charge and almost all its mass are concentrated in a tiny **nucleus**, tens of thousands of times smaller across than the atom, with electrons occupying the space around it.

In 1913 Niels Bohr proposed that electrons in an atom can have only certain **energy levels**. For hydrogen these are, to a good approximation,

`E_n = −13.6 eV / n²`  (n = 1, 2, 3, ...)

The negative sign means the electron is bound; 13.6 eV is needed to remove it from the lowest level (the **ground state**). When an electron drops from a higher level to a lower one, the atom emits a photon whose energy equals the difference between levels. Because the levels are fixed, each element emits and absorbs only particular wavelengths: its **line spectrum**, a fingerprint used to identify elements in a lab or in distant stars. Lasers, fluorescent lights and LEDs all depend on these transitions.

Bohr's orbits were later replaced by quantum-mechanical orbitals (probability clouds), but his hydrogen energy formula survives.

## The nucleus and radioactivity

A nucleus contains **protons** and **neutrons** (together, **nucleons**). The **atomic number** Z is the number of protons and fixes the element; the **mass number** A is the total number of nucleons. **Isotopes** are atoms of one element with different numbers of neutrons, written for example as carbon-12 and carbon-14.

Protons repel one another electrically, so what holds a nucleus together? The **strong nuclear force**, which is very strong but acts only over distances of about the size of a nucleus.

Some nuclei are unstable and decay spontaneously, emitting **radiation**. Henri Becquerel discovered this in 1896, and Marie and Pierre Curie studied it in depth. The main types:

| Type | What it is | Charge | Stopped by | Effect on nucleus |
|---|---|---|---|---|
| alpha (α) | helium-4 nucleus, 2 protons and 2 neutrons | +2e | a sheet of paper or a few cm of air | Z falls by 2, A by 4 |
| beta-minus (β⁻) | fast electron | −e | a few mm of aluminium | a neutron becomes a proton; Z rises by 1 |
| gamma (γ) | high-energy photon | 0 | reduced by thick lead or concrete | energy lost, Z and A unchanged |

All three are **ionising**: they knock electrons out of atoms, which can damage living cells and DNA. Exposure is limited by time, distance and shielding, and handling radioactive materials is regulated.

Decay is random for each nucleus, but a large sample follows a strict rule. The **half-life** is the time for half the nuclei in a sample to decay. After n half-lives, the fraction remaining is (1/2)ⁿ. Half-lives range from tiny fractions of a second to billions of years; iodine-131, used in medicine, has a half-life of about 8 days, and carbon-14 about 5730 years. **Radiocarbon dating** uses carbon-14 to date once-living material up to roughly 50 000 years old.

## Binding energy, fission and fusion

A nucleus has slightly less mass than the protons and neutrons that make it up. This **mass defect** Δm corresponds, through E = m c², to the **binding energy**: the energy that would be needed to pull the nucleus apart. A convenient conversion is that 1 atomic mass unit (u) of mass is equivalent to about 931.5 MeV.

Binding energy per nucleon is highest for nuclei near iron and nickel. Moving toward that peak releases energy, in two ways:

- **Fission**: a heavy nucleus such as uranium-235 absorbs a neutron and splits into two medium-sized nuclei plus two or three neutrons, releasing about 200 MeV. Fission was discovered in 1938–1939 by Otto Hahn and Fritz Strassmann, and explained by Lise Meitner and Otto Frisch. The released neutrons can trigger further fissions, a **chain reaction**. Nuclear power stations control the chain reaction with control rods that absorb neutrons; the energy heats water to drive turbines, as in other power stations.
- **Fusion**: light nuclei join to form heavier ones. The Sun fuses hydrogen into helium in its core, which is where sunlight's energy ultimately comes from. On Earth the most studied reaction joins deuterium and tritium (two hydrogen isotopes) into helium-4 and a neutron, releasing about 17.6 MeV. Fusion needs temperatures of many millions of kelvin to overcome the repulsion between nuclei, which is why controlled fusion power has proved so hard to achieve.

Per kilogram, nuclear fuel releases millions of times more energy than chemical fuel: nuclear energies are MeV, chemical ones a few eV.

## The Standard Model in outline

Experiments with particle accelerators in the twentieth century revealed that protons and neutrons are not fundamental: each is made of three **quarks**. The **Standard Model** of particle physics, assembled in the 1960s and 1970s, describes all known fundamental particles and three of the four fundamental forces.

**Matter particles (fermions)** come in three generations of increasing mass:

| | Generation 1 | Generation 2 | Generation 3 |
|---|---|---|---|
| Quarks (charge +2/3) | up | charm | top |
| Quarks (charge −1/3) | down | strange | bottom |
| Leptons (charge −1) | electron | muon | tau |
| Neutrinos (charge 0) | electron neutrino | muon neutrino | tau neutrino |

Everyday matter is made from the first generation only: a proton is two up quarks and one down; a neutron is one up and two down. Each particle also has an **antiparticle** with opposite charge.

**Force carriers (bosons)**:

- The **photon** carries the electromagnetic force.
- **Gluons** carry the strong force, binding quarks into protons and neutrons.
- The **W and Z bosons** carry the weak force, responsible for beta decay.
- The **Higgs boson** is linked to the field that gives the fundamental particles their mass. It was discovered at CERN's Large Hadron Collider by the ATLAS and CMS experiments, announced in July 2012.

The Standard Model is extraordinarily successful, but it is known to be incomplete. It does not include gravity, it does not explain dark matter or dark energy (which astronomy shows dominate the universe's contents), and in its original form it gave neutrinos no mass, although experiments show they have a little. Finding a deeper theory is one of the great open problems of physics.

## Worked examples

**Example 1: time dilation of a muon.** A muon at rest lives on average 2.2 µs. How long does it live, as measured from the ground, if it moves at 0.80 c?

1. γ = 1 / √(1 − 0.80²) = 1 / √0.36 = 1 / 0.60 = 1.67.
2. Dilated lifetime = γ × 2.2 µs = 1.667 × 2.2 = 3.7 µs.
3. At 0.995 c, γ is about 10, so a muon would on average travel about 10 times farther (around 6.6 km instead of about 660 m) before decaying, which is why so many reach sea level.

**Example 2: the energy in one gram.** How much energy is equivalent to 1.0 g of mass?

1. E = m c² = 1.0 × 10⁻³ kg × (2.998 × 10⁸ m/s)² = 9.0 × 10¹³ J.
2. That is about 2.5 × 10⁷ kWh, roughly a large power station's output for a day.

**Example 3: the photoelectric effect.** Light of wavelength 400 nm falls on a metal with work function 2.0 eV. What is the maximum kinetic energy of the ejected electrons?

1. Photon energy: E = h c / λ ≈ 1240 eV nm / 400 nm = 3.10 eV.
2. KE_max = 3.10 − 2.0 = 1.10 eV, about 1.1 eV (1.8 × 10⁻¹⁹ J).

**Example 4: a hydrogen spectral line.** Find the wavelength of the photon emitted when a hydrogen electron drops from n = 3 to n = 2.

1. E₃ = −13.6/9 = −1.51 eV; E₂ = −13.6/4 = −3.40 eV.
2. Photon energy = −1.51 − (−3.40) = 1.89 eV.
3. λ = 1240 / 1.89 ≈ 656 nm, a red line. This is the bright red Hα line seen in nebulae and the Sun's spectrum.

**Example 5: half-life.** A hospital receives 80 mg of iodine-131, half-life 8.0 days. How much is left after 24 days?

1. Number of half-lives: 24 / 8.0 = 3.
2. Remaining: 80 × (1/2)³ = 80 / 8 = 10 mg.

**Example 6: binding energy of helium-4.** Using atomic masses (in u), hydrogen-1 = 1.007 825, neutron = 1.008 665, helium-4 = 4.002 603, find the binding energy of a helium-4 nucleus.

1. Mass of the parts: 2 × 1.007 825 + 2 × 1.008 665 = 4.032 980 u. (Using hydrogen atoms rather than bare protons keeps the electron count equal on both sides.)
2. Mass defect: 4.032 980 − 4.002 603 = 0.030 377 u.
3. Binding energy: 0.030 377 × 931.5 MeV ≈ 28.3 MeV, or about 7.1 MeV per nucleon.

## Common mistakes

- Thinking relativity only matters near light speed. GPS must correct for it every day.
- Saying "mass turns into energy" only in nuclear reactions. Every release of energy, even chemical, involves a (tiny) change in mass.
- Believing brighter light gives photoelectrons more energy. It gives more electrons; their maximum energy depends on frequency.
- Picturing electrons as tiny planets in fixed orbits. Quantum mechanics gives probability clouds.
- Assuming that after two half-lives a sample is gone. Three-quarters has decayed; a quarter remains.
- Confusing fission (splitting heavy nuclei) with fusion (joining light nuclei).
- Treating the Standard Model as a theory of everything. It leaves out gravity and dark matter.

## Key terms

- **Special relativity**: Einstein's 1905 theory based on the constancy of the speed of light for all inertial observers.
- **Lorentz factor**: γ = 1/√(1 − v²/c²), the factor for time dilation and length contraction.
- **Photon**: a quantum of electromagnetic radiation with energy h f.
- **Planck constant**: h = 6.626 070 15 × 10⁻³⁴ J s, exact.
- **Work function**: the minimum energy needed to remove an electron from a metal surface.
- **Electronvolt**: 1.602 176 634 × 10⁻¹⁹ J, the energy gained by an electron crossing 1 V.
- **De Broglie wavelength**: λ = h/p, the wavelength associated with a moving particle.
- **Energy level**: an allowed energy for an electron bound in an atom.
- **Half-life**: the time for half the radioactive nuclei in a sample to decay.
- **Binding energy**: the energy needed to separate a nucleus into its nucleons, equal to the mass defect times c².
- **Fission / fusion**: splitting of a heavy nucleus / joining of light nuclei, both releasing energy.
- **Quark**: a fundamental particle that makes up protons, neutrons and other hadrons.
- **Standard Model**: the theory of fundamental particles and the electromagnetic, weak and strong forces.

## Check yourself

1. What is γ for an object moving at 0.60 c?
Answer: γ = 1/√(1 − 0.36) = 1/0.80 = 1.25.

2. What is the energy, in eV, of a photon of wavelength 620 nm?
Answer: About 1240/620 = 2.0 eV.

3. Why does dim ultraviolet light eject electrons from zinc while bright red light does not?
Answer: Each ultraviolet photon has enough energy to exceed the work function; each red photon has too little, and electrons absorb photons one at a time, so brightness cannot make up the difference.

4. Uranium-238 decays by alpha emission (Z = 92). What are the atomic number and mass number of the product?
Answer: Z = 90 and A = 234 (it is thorium-234).

5. A sample of wood has a quarter of the carbon-14 activity of living wood. About how old is it?
Answer: Two half-lives, about 2 × 5730 = 11 460 years, roughly 11 500 years.

6. Why do both fission of uranium and fusion of hydrogen release energy?
Answer: Both move toward nuclei with higher binding energy per nucleon (closer to iron), so the products have less mass than the starting nuclei and the mass difference is released as energy.

7. Which quarks make up a proton, and what is its total charge?
Answer: Two up quarks and one down quark: 2/3 + 2/3 − 1/3 = +1.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the volumes on relativity and on quantum physics, including the atom and the nucleus.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapters 5 to 11, on relativity, photons and matter waves, quantum mechanics, atomic structure, nuclear physics and particle physics.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 15 to 17 on relativity and spacetime, chapters 37 and 38 on quantum behaviour, and Volume III on quantum mechanics (read online; link only).
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): exact values of h, e and c, and measured values for the electron mass and atomic mass unit.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Standard Model", "Photoelectric effect" and "Nuclear binding energy".
