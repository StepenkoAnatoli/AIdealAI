---
title: Stars
subject: 0533/astrophysics
order: 1
levels: [6, 7]
sources: [nasa, light-and-matter, arxiv, wikipedia-en]
further_reading: [openstax-university-physics, nist-codata]
---
# Stars

Astrophysics applies the laws of physics (gravity, thermodynamics, atomic and nuclear physics) to objects in space. Stars are its central case: they are balls of hot plasma held together by their own gravity and powered by nuclear fusion. This lesson shows how astronomers read a star's temperature, size and make-up from its light, how the Hertzsprung–Russell diagram organises stars, how fusion powers them, and how they evolve and end as white dwarfs, neutron stars or black holes, sometimes in a supernova. The astronomy lesson gave the overview; here we work with the equations.

## Reading starlight: thermal radiation and spectra

Almost everything we know about a star comes from its light: the overall shape of its spectrum and the narrow lines on top of it.

**Thermal (blackbody) radiation.** A dense, hot object glows with a continuous spectrum whose shape depends only on its temperature. Stars are close to this ideal. Two laws follow:

- **Wien's displacement law**: the wavelength of peak emission is `λ_max = b / T`, with b ≈ 2.898 × 10⁻³ m K. A hotter star peaks at a shorter (bluer) wavelength.
- **Stefan–Boltzmann law**: the power emitted per square metre is `σT⁴`, with σ ≈ 5.670 × 10⁻⁸ W m⁻² K⁻⁴. A star of radius R therefore has luminosity `L = 4πR²σT⁴`.

So from a star's luminosity (brightness plus distance) and temperature (colour or spectrum) you can find its radius, though most stars are too small to see as discs. The temperature found this way is called the **effective temperature**: the temperature of a perfect blackbody of the same size and luminosity. For the Sun it is 5772 K (the nominal value fixed by the International Astronomical Union in 2015).

**Spectral lines.** In the mid-1800s, Gustav Kirchhoff and Robert Bunsen showed that each chemical element emits and absorbs light only at its own set of wavelengths. A hot, thin gas gives bright **emission lines**; a cooler, thin gas in front of a hotter source gives dark **absorption lines** at the same wavelengths. Light from a star's hot interior passes through its cooler outer atmosphere, so most stars show absorption lines. The lines come from electrons jumping between energy levels in atoms and ions; the photon energy is `E = hc/λ`. Hydrogen's red Hα line, at 656.3 nm, is one of the most familiar.

**Spectral types.** Astronomers at Harvard, notably Annie Jump Cannon, sorted stellar spectra into the sequence **O, B, A, F, G, K, M**, from hottest to coolest. Cecilia Payne showed in her 1925 thesis that the differences are mostly due to temperature (which controls which atoms are ionised or excited), not composition, and that stars are made mainly of hydrogen and helium. Subtypes run 0 to 9, and a Roman numeral gives the **luminosity class** (V main sequence, III giant, I supergiant). The Sun is a **G2V** star.

| Type | Approximate surface temperature | Colour |
|---|---|---|
| O | above 30 000 K | blue |
| B | 10 000–30 000 K | blue-white |
| A | 7 500–10 000 K | white |
| F | 6 000–7 500 K | yellow-white |
| G | 5 200–6 000 K | yellow |
| K | 3 700–5 200 K | orange |
| M | below 3 700 K | red |

## The Hertzsprung–Russell diagram

Around 1911–1913, Ejnar Hertzsprung and Henry Norris Russell independently plotted stars' luminosity against their temperature or spectral type. On this **Hertzsprung–Russell (H–R) diagram**, temperature by tradition increases to the **left** and luminosity (usually logarithmic, in units of the Sun's luminosity L☉) upward. Stars fall into a few groups:

- **The main sequence**: a diagonal band from hot, luminous blue stars at upper left to cool, faint red dwarfs at lower right. About nine in ten stars are here. These stars fuse hydrogen to helium in their cores.
- **Giants and supergiants**: upper right, cool yet luminous. By `L = 4πR²σT⁴`, a cool star can be luminous only if it is huge.
- **White dwarfs**: lower left, hot yet faint, so they must be tiny (about Earth-sized).

The main sequence is a **mass sequence**. A star's position on it is set almost entirely by its mass (and, less strongly, its composition). A rough rule near the Sun's mass is `L ∝ M^3.5` (twice the mass, about 11 times the luminosity). Fuel rises only in proportion to mass, so the main-sequence lifetime scales roughly as `t ∝ M / L ∝ M^-2.5`. The Sun's main-sequence life is about 10 billion years.

The H–R diagram is also a tool for dating. In a star cluster, all stars formed at about the same time. The most massive ones leave the main sequence first, so the **turn-off point**, where the cluster's main sequence ends, reveals the cluster's age.

## What powers a star: nuclear fusion

A star is in **hydrostatic equilibrium**: at each depth, the outward pressure of hot gas balances the inward pull of gravity on the layers above. Because heat leaks out of the surface as light, the star needs an internal energy source. Gravitational contraction could power the Sun for only tens of millions of years, far less than Earth's geological age. The answer, worked out in the 1920s and 1930s (suggested by Arthur Eddington; the reactions worked out by Hans Bethe and others), is **nuclear fusion**.

In the Sun's core, at about 15 million kelvin, protons move fast enough to overcome their electrical repulsion, helped by quantum tunnelling. The **proton–proton chain** turns four protons into one helium-4 nucleus, two positrons and two neutrinos. Overall:

`4 ¹H → ⁴He + 2 e⁺ + 2 ν + energy`

The products weigh about 0.7 % less than the four hydrogen atoms, and `E = mc²` turns the missing mass into about 26.7 MeV per helium nucleus (a small part is carried off by the neutrinos). In stars somewhat more massive than the Sun (above roughly 1.3 solar masses), the **CNO cycle** dominates instead: carbon, nitrogen and oxygen nuclei act as catalysts for the same overall conversion.

Energy made in the core works its way outward by radiation and, in the outer layers of Sun-like stars, by convection. Neutrinos fly straight out, and detecting them confirmed that fusion is happening.

Later in a star's life, heavier fuels burn. At about 100 million kelvin, helium fuses into carbon by the **triple-alpha process** (three helium-4 nuclei make carbon-12), with some oxygen made too. Massive stars go further, to neon, magnesium, silicon and finally the iron group. Fusion beyond the iron group absorbs energy instead of releasing it, because iron-group nuclei have the highest binding energy per nucleon. That fact decides how massive stars die.

## Stellar evolution

A star's life is a sequence of balances, each upset when a fuel runs out.

**Birth.** In cold molecular clouds, a dense clump collapses under gravity and heats up, becoming a **protostar** with a disc around it in which planets may form. When the core reaches about 10 million kelvin, hydrogen fusion starts and the star settles onto the main sequence. Objects below about 0.08 solar masses never get hot enough for sustained hydrogen fusion; they become **brown dwarfs**.

**Main sequence.** The star spends about 90 % of its life fusing hydrogen in its core, slowly brightening as helium builds up.

**Low- and intermediate-mass stars (up to about 8 solar masses).** When core hydrogen runs out, the core contracts and heats, hydrogen burns in a shell around it, and the outer layers swell and cool: the star becomes a **red giant**. Later the core burns helium; when that runs out, the star drives off its outer layers, which glow as a **planetary nebula** (an old name; it has nothing to do with planets). The exposed core is a **white dwarf**. NASA describes the Sun as a little less than halfway through its life, with about 5 billion years to go before it reaches this end.

**Massive stars (above about 8 solar masses).** These burn through successive fuels in ever shorter stages, building an onion-like structure with an iron core at the centre. With no further energy to gain from fusion, the core cannot hold itself up once it grows past about 1.4 solar masses. It collapses in under a second.

## Stellar remnants: white dwarfs, neutron stars and black holes

Dead stars are held up (if at all) not by thermal pressure but by quantum effects.

**White dwarfs.** Electrons are fermions; the Pauli exclusion principle forbids two from sharing the same quantum state. Squeezing them together forces them into higher-momentum states, which produces **electron degeneracy pressure**, present even at zero temperature. A typical white dwarf has about 0.6 solar masses packed into a sphere about the size of Earth, giving densities around 10⁹ kg/m³. Subrahmanyan Chandrasekhar showed in 1930–1931 that degeneracy pressure has a limit: above about 1.4 solar masses (the **Chandrasekhar limit**) no white dwarf can exist. Sirius B, the faint companion of the brightest star in the night sky, is the best-known example.

**Neutron stars.** In a collapsing massive core, electrons are pushed into protons, making neutrons and neutrinos, until neutrons are packed as tightly as in an atomic nucleus and neutron degeneracy pressure and nuclear forces halt the collapse. The result is a **neutron star**: one to two solar masses in a sphere roughly 20–25 km across, with a density around 10¹⁷ kg/m³. Collapse makes them spin fast and gives them enormous magnetic fields. Some sweep radio beams past Earth like a lighthouse: these are **pulsars**, discovered in 1967 by Jocelyn Bell Burnell and Antony Hewish. The maximum mass of a neutron star is not precisely known; it is thought to be somewhere around 2 to 2.5 solar masses.

**Black holes.** If the remnant is too massive for any pressure to hold it up, nothing stops the collapse and a **black hole** forms. In general relativity, a non-rotating black hole of mass M has an **event horizon** at the Schwarzschild radius `R_s = 2GM / c²`, from inside which not even light can escape. For one solar mass, R_s is about 3 km. Black holes are found by their effects on gas, nearby stars and spacetime. On 14 September 2015, the LIGO detectors recorded gravitational waves from two black holes merging, each of a few tens of solar masses. In 2019 the Event Horizon Telescope released an image of the shadow of the supermassive black hole in the galaxy M87, and in 2022 an image of Sagittarius A*, the roughly 4-million-solar-mass black hole at the centre of the Milky Way.

## Supernovae

A **supernova** is a stellar explosion that can briefly outshine a whole galaxy. There are two physically different kinds:

- **Core-collapse supernovae** (observed types II, Ib and Ic). The collapsing iron core of a massive star rebounds when it reaches nuclear density, and a flood of neutrinos (carrying away most of the energy released) helps drive a shock wave that blows the star apart. A neutron star or black hole is left behind. Supernova 1987A, in the Large Magellanic Cloud, was the nearest seen in modern times; detectors in Japan and the USA caught about two dozen of its neutrinos, confirming the basic picture.
- **Type Ia supernovae**. A white dwarf in a binary system gains mass (from a companion or by merging with another white dwarf) and undergoes runaway carbon fusion, destroying itself completely. Their fairly uniform peak brightness makes them **standard candles** for cosmic distances.

Supernovae and neutron-star mergers (one was seen in both gravitational waves and light in August 2017) spread heavy elements, from oxygen and iron to gold, into the gas from which new stars and planets form.

## Worked examples

**Example 1: checking the Sun's luminosity.** With R☉ = 6.957 × 10⁸ m and T = 5772 K, find L.

1. Surface area: 4πR² = 4π × (6.957 × 10⁸)² ≈ 6.082 × 10¹⁸ m².
2. Power per square metre: σT⁴ = 5.670 × 10⁻⁸ × 5772⁴ ≈ 6.294 × 10⁷ W/m².
3. L ≈ 6.082 × 10¹⁸ × 6.294 × 10⁷ ≈ 3.83 × 10²⁶ W, matching the IAU nominal value of 3.828 × 10²⁶ W.

**Example 2: sizing a giant.** A red star has L = 100 L☉ and T = 3500 K. How big is it?

1. Rearranging: R = √(L / (4πσT⁴)).
2. With L = 3.828 × 10²⁸ W: R ≈ 1.89 × 10¹⁰ m.
3. That is about 27 solar radii, or 0.13 au: a red giant.

**Example 3: the Sun's fuel consumption.** How much mass does the Sun convert to energy each second, and how much hydrogen does it burn?

1. Mass converted: ṁ = L / c² = 3.828 × 10²⁶ / (2.998 × 10⁸)² ≈ 4.26 × 10⁹ kg/s, about 4 million tonnes per second.
2. Fraction of hydrogen mass converted: (4 × 1.007825 u − 4.002603 u) / (4 × 1.007825 u) = 0.028697 / 4.0313 ≈ 0.0071 (0.71 %).
3. Hydrogen burned: 4.26 × 10⁹ / 0.0071 ≈ 6.0 × 10¹¹ kg/s, about 600 million tonnes per second.
4. The energy per reaction: 0.028697 u × 931.5 MeV/u ≈ 26.7 MeV.

**Example 4: lifetimes.** Using t ≈ 10 Gyr × (M/M☉)^-2.5, estimate the main-sequence life of a 10-solar-mass star.

1. 10^-2.5 = 0.00316.
2. t ≈ 10 Gyr × 0.00316 ≈ 0.032 Gyr ≈ 32 million years: 300 times shorter than the Sun's, though the star has 10 times the fuel.

**Example 5: black hole sizes.** Find R_s = 2GM/c² for one solar mass and for Sagittarius A* (about 4.3 million solar masses).

1. One solar mass: 2 × 6.674 × 10⁻¹¹ × 1.989 × 10³⁰ / (2.998 × 10⁸)² ≈ 2.95 × 10³ m, about 3 km.
2. R_s grows in proportion to mass: 2.95 km × 4.3 × 10⁶ ≈ 1.27 × 10¹⁰ m, about 0.085 au (a fifth of Mercury's orbit).

## Common mistakes

- Reading the H–R diagram's temperature axis the wrong way: hot stars are on the left.
- Assuming the main sequence is an evolutionary track that stars move along. A star stays at nearly one point on it for most of its life; the main sequence is a sequence of masses.
- Assuming a more massive star lives longer because it has more fuel. It burns it far faster.
- Thinking a black hole "sucks in" everything around it. At a distance, its gravity is the same as any object of the same mass; the Sun replaced by a 1-solar-mass black hole would not change Earth's orbit.
- Mixing up the two supernova types: Type Ia comes from a white dwarf, not from core collapse.

## Key terms

- **Blackbody radiation**: the continuous spectrum emitted by a dense hot object, set by its temperature alone.
- **Luminosity**: the total power a star emits, `L = 4πR²σT⁴`.
- **Spectral type**: the class O, B, A, F, G, K or M, ordered by surface temperature.
- **Hertzsprung–Russell diagram**: a plot of stellar luminosity against temperature.
- **Main sequence**: the band of the H–R diagram where stars fuse hydrogen in their cores.
- **Degeneracy pressure**: pressure from the Pauli exclusion principle that supports white dwarfs and neutron stars.
- **Chandrasekhar limit**: the maximum mass of a white dwarf, about 1.4 solar masses.
- **Pulsar**: a rotating, magnetised neutron star whose beams sweep past Earth.
- **Schwarzschild radius**: the event horizon radius of a non-rotating black hole, `2GM/c²`.
- **Supernova**: a stellar explosion, either core collapse of a massive star or thermonuclear destruction of a white dwarf (Type Ia).

## Check yourself

1. Star A has the same temperature as Star B but 16 times its luminosity. How do their radii compare?
Answer: L ∝ R² at fixed temperature, so R_A / R_B = √16 = 4; Star A has four times the radius.

2. Why do most stellar spectra show dark absorption lines rather than bright emission lines?
Answer: The light from hotter, denser layers passes through cooler, thinner gas in the star's outer atmosphere, which absorbs at its atoms' characteristic wavelengths.

3. A cluster's main sequence contains no stars hotter than type F. What does that say about the cluster?
Answer: Its more massive O, B and A stars have already left the main sequence, so the cluster is old; the turn-off point gives its age.

4. Why can fusion not power a massive star beyond an iron core?
Answer: Iron-group nuclei have the highest binding energy per nucleon, so fusing them further absorbs energy rather than releasing it.

5. A white dwarf in a binary slowly gains mass until it nears 1.4 solar masses. What is likely to happen?
Answer: It approaches the Chandrasekhar limit, ignites runaway carbon fusion and explodes as a Type Ia supernova, leaving no remnant.

6. What is the Schwarzschild radius of a 10-solar-mass black hole?
Answer: About 10 × 2.95 km ≈ 30 km.

## Sources and further reading
- [NASA media and information](https://www.nasa.gov): the Sun facts page and star life-cycle pages.
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the sections on thermal radiation, atomic spectra, nuclear physics and relativity.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapters on photons and matter waves, atomic structure and nuclear physics.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): values of σ, the Wien constant, G, c and the atomic mass unit used in the examples.
- [arXiv preprints](https://arxiv.org): the paper by Prša and others on IAU 2015 Resolution B3, which fixes the nominal solar radius, luminosity and effective temperature.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Stellar evolution", "Hertzsprung–Russell diagram", "Proton–proton chain" and "Supernova".
