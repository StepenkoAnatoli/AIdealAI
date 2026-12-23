---
title: General Relativity
subject: 0533/relativity
order: 2
levels: [6, 7]
sources: [light-and-matter, nasa, arxiv]
further_reading: [openstax-university-physics, mit-ocw, feynman-lectures]
---
# General Relativity

Special relativity deals with observers moving at steady speeds and leaves gravity out. General relativity, completed by Albert Einstein in November 1915, brings gravity in, and in doing so changes what gravity is: not a force pulling across space, but the curvature of spacetime itself. This lesson starts from the simple observation that falling feels like floating, follows it to curved spacetime, and then works through the theory's main predictions with their evidence: clocks running slower in strong gravity, light bending around the Sun, black holes, and the gravitational waves first detected by LIGO in 2015. General relativity is the foundation of modern astrophysics and cosmology, and GPS would fail within hours without it.

## The equivalence principle

Galileo noticed that, air resistance aside, all objects fall with the same acceleration whatever their mass or material. In Newton's theory this is a coincidence: the **inertial mass** in F = m a happens to equal the **gravitational mass** in F = G M m / r². Experiments have since confirmed this equality to extraordinary precision.

Einstein took the coincidence as a clue. In 1907 he realised that a person falling freely would not feel their own weight. Picture someone in a closed lift (an elevator) whose cable snaps: person, coins and everything else fall together, so inside the lift everything floats as if there were no gravity at all. Conversely, a closed room in deep space accelerating upward at 9.8 m/s² would feel exactly like a room resting on Earth: dropped objects would "fall" to the floor, all at the same rate.

This led to the **equivalence principle**: in a small enough region of space and over a short enough time, the effects of gravity cannot be distinguished from those of acceleration. A freely falling frame is, locally, an inertial frame where special relativity holds.

The words "small enough region" matter. In a large falling box, objects at the two sides fall towards Earth's centre along slightly converging lines and drift together; objects at the top and bottom drift apart because gravity weakens with height. These **tidal effects** cannot be removed by any choice of frame. They are the true signature of gravity, and they are what curvature describes.

## Curved spacetime

On a curved surface such as a globe, the straightest possible paths are great circles. Two travellers leaving the equator heading due north, on parallel paths, nonetheless meet at the North Pole. No force pushed them together; the geometry did.

General relativity says the same about gravity. Mass and energy curve the four-dimensional spacetime around them. Objects moving freely, with no forces acting, follow the straightest possible paths through curved spacetime, called **geodesics**. A planet orbiting the Sun is not being pulled sideways by a force; it is following a geodesic in the spacetime curved by the Sun. The physicist John Wheeler summarised the theory as: spacetime tells matter how to move; matter tells spacetime how to curve.

The second half of that sentence is the **Einstein field equation**, which in compact notation reads

`G_μν = (8πG / c⁴) T_μν`

On the left, G_μν (the Einstein tensor) describes curvature; on the right, T_μν (the stress–energy tensor) describes the density and flow of energy and momentum, including mass, pressure and stresses. The small factor 8πG/c⁴ shows why spacetime is very stiff: enormous energy densities are needed for large curvature. Written out, these are ten coupled non-linear equations, solvable exactly only in special cases.

For weak fields and slow motion, the field equations reduce to Newton's law of gravity, which is why Newton's theory works so well for ballistics, spacecraft and most of the Solar System. Differences appear where gravity is strong, speeds are high, or measurements are very precise.

## Gravitational time dilation

Clocks deeper in a gravitational field run slower than clocks higher up. The equivalence principle shows why. Inside a rocket accelerating upward at g, send a light pulse from the floor to a receiver at height h. During the travel time h/c the receiver has gained speed g h/c, so it is moving away from the source and sees the light Doppler-shifted to lower frequency by a fraction g h/c². By equivalence, the same must happen on Earth: light climbing out of a gravitational field is **redshifted**, and a clock lower down is seen to tick slower by that fractional amount:

`Δf / f ≈ g h / c²`  (small heights, weak gravity)

For the general case near a spherical mass M, a clock at radius r ticks slower than a distant clock by the factor

`√(1 − 2GM / (r c²))`

**The evidence:**

- **1959–1960**: Robert Pound and Glen Rebka at Harvard sent gamma rays from iron-57 up and down a 22.5 m vertical path in a laboratory tower. Using the extremely sharp Mössbauer resonance, they measured a fractional frequency shift matching the predicted 2.5 × 10⁻¹⁵ within about 10 %.
- **1971**: the Hafele–Keating flying clocks showed a combination of gravitational and motion effects of the predicted size.
- **Today**: optical atomic clocks are so precise that they detect the difference in tick rate when one is raised by much less than a metre.
- **GPS**: satellites orbit at a radius of about 26 560 km, where gravity is weaker. Gravity makes their clocks gain about 45 µs per day; their orbital speed (special relativity) makes them lose about 7 µs per day; the net gain is about 38 µs per day. Satellite clocks are set to run slightly slow before launch to compensate.

## Bending light and other classic tests

If light falls in a gravitational field like everything else, then starlight passing the Sun should be deflected. Einstein's full theory predicts a deflection at the Sun's edge of

`θ = 4GM / (c² R)` ≈ 1.75 arcseconds

twice what a naive Newtonian calculation gives, because both space and time are curved.

On 29 May 1919, during a total solar eclipse, expeditions organised by Arthur Eddington and Frank Dyson photographed stars near the darkened Sun from Príncipe, off West Africa, and Sobral in Brazil. The measured shifts agreed with Einstein's value rather than the Newtonian one, and the announcement made Einstein world-famous. The 1919 measurements were difficult and their precision modest, and historians have debated how they were analysed; later radio and spacecraft measurements have since confirmed Einstein's value to better than one part in a thousand.

Other classic tests:

- **Mercury's orbit.** The point of Mercury's closest approach to the Sun slowly rotates. After accounting for the pull of the other planets, Newtonian theory left about 43 arcseconds per century unexplained. In 1915 Einstein found that general relativity predicts exactly this extra amount.
- **Gravitational lensing.** Galaxies and clusters bend light from objects behind them, producing arcs, multiple images and rings. Astronomers use lensing to map dark matter.
- **Radar time delay.** Signals passing near the Sun take slightly longer than they would in flat space (the Shapiro delay), confirmed with radar echoes from planets and with spacecraft.

## Black holes

In 1916, within weeks of Einstein's final equations, Karl Schwarzschild found their exact solution outside a spherical, non-rotating mass. It contains a special radius, now called the **Schwarzschild radius**:

`r_s = 2GM / c²`

If a mass is squeezed inside its Schwarzschild radius, nothing can escape, not even light. The surface at r_s is the **event horizon**: a one-way boundary. From far away, a clock lowered towards it would appear to tick ever more slowly and its light to grow ever redder, freezing and fading at the horizon. The falling clock itself notices nothing special as it crosses. Inside, all paths lead inward to a region where the theory predicts infinite density (a **singularity**), which most physicists take as a sign that general relativity must there give way to a quantum theory of gravity.

The Schwarzschild radius of the Sun is about 3 km; of Earth, about 9 mm. Neither is anywhere near collapsing, but the cores of very massive stars can collapse at the end of their lives, forming **stellar-mass black holes** of a few to tens of solar masses. The centres of most large galaxies hold **supermassive black holes** of millions to billions of solar masses.

The evidence, which took decades to accumulate:

- X-ray binaries, from the 1970s onwards, in which a compact unseen companion too heavy to be a neutron star pulls gas from a visible star.
- Stars at the centre of our galaxy orbiting an invisible object of about four million solar masses, tracked over decades (recognised by the 2020 Nobel Prize in Physics).
- **10 April 2019**: the Event Horizon Telescope collaboration released the first image of a black hole's shadow, at the centre of the galaxy M87, about 55 million light-years away, with a mass of about 6.5 billion Suns. It used radio dishes across the world, observing at 1.3 mm wavelength, acting as one Earth-sized telescope. An image of our own galaxy's central black hole, Sagittarius A*, followed in 2022.
- Gravitational waves from merging black holes, below.

## Gravitational waves and LIGO

General relativity predicts that accelerating masses send out ripples in spacetime, travelling at the speed of light. A passing wave stretches distances in one direction while squeezing them in the perpendicular direction, then reverses, oscillating. The size of the effect is the **strain** h = ΔL / L, and even for the most violent events in the universe, by the time the waves reach Earth h is fantastically small.

Indirect evidence came first. In 1974 Russell Hulse and Joseph Taylor discovered a pair of neutron stars, one a pulsar, orbiting each other. Over the following years its orbit shrank at precisely the rate expected if the system was losing energy to gravitational waves (Nobel Prize 1993).

Direct detection needed a new kind of instrument. The **Laser Interferometer Gravitational-Wave Observatory (LIGO)** has two detectors, at Hanford in Washington and Livingston in Louisiana. Each is an L-shaped interferometer with arms 4 km long. Laser light bounces along both arms and is recombined. A gravitational wave changes the two arm lengths differently, which changes how the light waves interfere at the output.

The first detection, as a timeline:

- **14 September 2015, 09:50:45 UTC**: both LIGO detectors record a signal about 7 milliseconds apart, now called **GW150914**. Its frequency sweeps upward from about 35 Hz to 250 Hz in a fraction of a second: a "chirp".
- **What it was**: two black holes of about 36 and 29 solar masses spiralling together and merging into one of about 62 solar masses, at a distance of roughly 410 megaparsecs (about 1.3 billion light-years). About 3 solar masses were converted into gravitational-wave energy. The peak strain at Earth was about 1.0 × 10⁻²¹.
- **11 February 2016**: the LIGO and Virgo collaborations announce the discovery.
- **2017**: Rainer Weiss, Barry Barish and Kip Thorne receive the Nobel Prize in Physics for decisive contributions to LIGO and the observation of gravitational waves. In August that year a merger of two neutron stars was seen in both gravitational waves and light.

LIGO, Virgo and KAGRA have since recorded many more mergers.

General relativity has passed every test so far. Its open problem is at the other end of scale: it has not been successfully combined with quantum mechanics, and a theory of **quantum gravity** remains one of the great unsolved problems in physics.

## Worked examples

**Example 1: the Pound–Rebka shift.** Predict the fractional frequency shift for light travelling 22.5 m vertically near Earth's surface.

1. Δf / f = g h / c² = 9.81 × 22.5 / (2.998 × 10⁸)².
2. = 220.7 / 8.988 × 10¹⁶ = 2.46 × 10⁻¹⁵.
3. This matches the value of about 2.5 × 10⁻¹⁵ that Pound and Rebka tested.

**Example 2: GPS clocks.** Satellites orbit at r = 26 560 km. Earth's GM = 3.986 × 10¹⁴ m³/s² and its radius is 6371 km. Estimate both relativistic effects per day.

1. Orbital speed: v = √(GM / r) = √(3.986 × 10¹⁴ / 2.656 × 10⁷) = 3874 m/s.
2. Special relativity: fractional slowing ≈ v² / (2c²) = 3874² / (2 × 8.988 × 10¹⁶) = 8.35 × 10⁻¹¹. Per day (86 400 s): about −7.2 µs.
3. General relativity: fractional gain ≈ (GM / c²)(1/R_E − 1/r) = (3.986 × 10¹⁴ / 8.988 × 10¹⁶) × (1/6.371 × 10⁶ − 1/2.656 × 10⁷) = 5.29 × 10⁻¹⁰. Per day: about +45.7 µs.
4. Net: about +38.5 µs per day. Times c, that is roughly 11.5 km of ranging error per day if uncorrected.

**Example 3: Schwarzschild radii.** Find r_s for the Sun (GM = 1.327 × 10²⁰ m³/s²) and for Earth.

1. Sun: r_s = 2 × 1.327 × 10²⁰ / (2.998 × 10⁸)² = 2.95 × 10³ m, about 3 km.
2. Earth: r_s = 2 × 3.986 × 10¹⁴ / 8.988 × 10¹⁶ = 8.87 × 10⁻³ m, about 9 mm.
3. M87's black hole, 6.5 × 10⁹ solar masses: 6.5 × 10⁹ × 2.95 km ≈ 1.9 × 10¹⁰ km, about 130 times the Earth–Sun distance.

**Example 4: light bending at the Sun.** Using the Sun's radius R = 6.957 × 10⁸ m:

1. θ = 4GM / (c² R) = 4 × 1.327 × 10²⁰ / (8.988 × 10¹⁶ × 6.957 × 10⁸).
2. = 8.49 × 10⁻⁶ radians.
3. Convert: 8.49 × 10⁻⁶ × 206 265 ≈ 1.75 arcseconds.

**Example 5: LIGO's challenge.** For a strain of 1.0 × 10⁻²¹ on a 4.0 km arm, by how much does the arm length change?

1. ΔL = h × L = 1.0 × 10⁻²¹ × 4000 m = 4.0 × 10⁻¹⁸ m.
2. A proton's radius is about 0.84 × 10⁻¹⁵ m, so this is roughly one two-hundredth of a proton's radius.

**Example 6: the energy of GW150914.** Three solar masses (M☉ ≈ 1.989 × 10³⁰ kg) were radiated.

1. E = m c² = 3 × 1.989 × 10³⁰ × 8.988 × 10¹⁶ ≈ 5.4 × 10⁴⁷ J.
2. The Sun radiates about 3.8 × 10²⁶ W, so this is what the Sun would emit in about 4 × 10¹³ years, thousands of times the age of the universe, released in a fraction of a second.

## Common mistakes

- Thinking astronauts in orbit are weightless because there is no gravity there. Gravity at the International Space Station's height is about 90 % of surface gravity; they float because they are in free fall.
- Picturing a black hole as a cosmic vacuum cleaner. Far from it, its gravity is the same as any object of equal mass; if the Sun became a black hole, Earth's orbit would not change.
- Taking the rubber-sheet picture too literally. It illustrates curvature of space, but much of everyday gravity comes from the curvature of time.
- Confusing gravitational waves with gravity waves in fluids such as ocean waves.
- Assuming general relativity has replaced Newton for everyday problems. Newton's law is its accurate limit for weak fields and low speeds.
- Mixing up the direction of gravitational time dilation: lower clocks run slower, not faster.

## Key terms

- **Equivalence principle**: locally, the effects of gravity cannot be distinguished from those of acceleration.
- **Tidal effect**: the difference in gravitational acceleration across an extended region; the true sign of spacetime curvature.
- **Geodesic**: the straightest possible path in curved spacetime, followed by freely falling bodies.
- **Einstein field equation**: the equation relating spacetime curvature to the energy and momentum present.
- **Gravitational redshift**: the lowering of frequency of light climbing out of a gravitational field.
- **Schwarzschild radius**: r_s = 2GM/c², the radius of the event horizon of a non-rotating black hole.
- **Event horizon**: the boundary beyond which nothing can escape a black hole.
- **Gravitational lensing**: bending of light by mass, producing distorted or multiple images.
- **Gravitational wave**: a ripple in spacetime curvature travelling at the speed of light.
- **Strain**: the fractional length change ΔL/L produced by a gravitational wave.

## Check yourself

1. Why does a person in a falling lift feel weightless?
Answer: Everything in the lift falls with the same acceleration, so nothing presses on anything else; locally, free fall is equivalent to no gravity.

2. A clock is carried from sea level to the top of a mountain. Does it run faster or slower than one left at sea level?
Answer: Faster, because it is higher in Earth's gravitational field.

3. What is the Schwarzschild radius of a black hole of 10 solar masses?
Answer: About 10 × 2.95 km ≈ 30 km.

4. What did the Eddington expedition of 1919 test, and what did it find?
Answer: The bending of starlight by the Sun; the shifts agreed with Einstein's prediction of about 1.75 arcseconds rather than the Newtonian half-value.

5. Why does LIGO use two widely separated detectors?
Answer: A real gravitational wave appears in both with a delay of no more than the light travel time between them, which helps rule out local noise and locate the source.

6. Estimate the fractional rate difference between two clocks 100 m apart in height on Earth.
Answer: g h / c² = 9.81 × 100 / 8.99 × 10¹⁶ ≈ 1.1 × 10⁻¹⁴, about 1 ns per day.

7. Name two pieces of evidence for black holes other than gravitational waves.
Answer: Any two of: X-ray binaries with heavy unseen companions; stars orbiting an invisible four-million-solar-mass object at our galaxy's centre; the Event Horizon Telescope images of M87* and Sagittarius A*.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on relativity, and Crowell's separate General relativity book on the same site.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 1, chapter 13 on gravitation, including its section on Einstein's theory of gravity and black holes.
- [MIT OpenCourseWare](https://ocw.mit.edu): the general relativity course 8.962, for the full mathematics.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume II, chapter 42, "Curved Space" (read online; link only).
- [NASA media and information](https://www.nasa.gov): explanations of black holes, gravitational lensing and gravitational waves.
- [arXiv preprints](https://arxiv.org): the LIGO and Virgo discovery paper "Observation of Gravitational Waves from a Binary Black Hole Merger" (arXiv:1602.03837).
