---
title: Special Relativity
subject: 0533/relativity
order: 1
levels: [3, 6]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, feynman-lectures, mit-ocw, nist-codata]
---
# Special Relativity

Special relativity, published by Albert Einstein in 1905, is the modern theory of space and time for observers moving at steady speeds. It starts from two simple statements and follows them to startling conclusions: moving clocks run slow, moving objects are shortened, two events that are simultaneous for one observer need not be for another, and mass is a form of energy. None of this is speculation. It is checked daily in particle accelerators, in cosmic-ray muons that reach the ground, and in the satellite navigation in your phone. This lesson builds the theory step by step, from the postulates to the Lorentz transformation and E = mc², and then looks at the evidence.

## Why a new theory was needed

Everyday experience says velocities simply add: walk at 1 m/s along a train moving at 30 m/s and you move at 31 m/s relative to the ground. This is **Galilean relativity**. It also contains an important principle going back to Galileo: you cannot tell, by any experiment inside a smoothly moving ship with no windows, whether the ship is moving or at rest. Only relative motion matters.

In the 1860s James Clerk Maxwell's equations of electromagnetism predicted that light is a wave travelling at a fixed speed, c ≈ 3.00 × 10⁸ m/s. Fixed relative to what? Most physicists assumed relative to an invisible medium, the "luminiferous aether", and that Earth moving through it should make light's speed differ slightly in different directions.

In 1887 Albert Michelson and Edward Morley built an extremely sensitive interferometer to detect this difference. They found none. Later experiments, with ever better precision, agree: the speed of light in vacuum is the same in every direction and for every steadily moving observer. Something in the Galilean picture had to give.

## The two postulates

Einstein built special relativity on two statements:

1. **The principle of relativity.** The laws of physics are the same in every inertial frame (every frame moving at constant velocity, without acceleration). No experiment can single out a frame as "truly at rest".
2. **The constancy of the speed of light.** Light in vacuum travels at the same speed c in every inertial frame, whatever the motion of its source or of the observer.

Since 1983 the metre has been defined using light, so c is now exact by definition: c = 299 792 458 m/s (NIST CODATA).

Postulate 2 sounds harmless but conflicts directly with velocity addition. If you chase a light beam at half the speed of light, you still measure it passing you at c. The only way both postulates can hold is if measurements of time and distance themselves depend on the observer's motion. Rather than reject the experiments, Einstein rebuilt our ideas of time and space.

## Time dilation

Imagine a **light clock**: two mirrors a distance d apart, with a pulse of light bouncing between them. Each round trip is one "tick", taking Δt₀ = 2d/c for an observer at rest beside the clock.

Now let the clock move sideways at speed v past you. From your point of view the light travels along a zigzag: up and forward, then down and forward. Each diagonal leg is longer than d, yet by postulate 2 the light still moves at c. So each tick takes you longer to see. Using Pythagoras on one leg, (c Δt/2)² = d² + (v Δt/2)², which rearranges to

`Δt = γ Δt₀`  where  `γ = 1 / √(1 − v²/c²)`

γ (gamma) is the **Lorentz factor**. Δt₀ is the **proper time**, the time between two events measured by a clock present at both. Every other observer measures a longer time: **moving clocks run slow**. This is not a fault of light clocks; by the principle of relativity, if light clocks slowed and other clocks did not, you could detect absolute motion. All processes slow down together: atomic clocks, radioactive decay, heartbeats.

How big is γ?

| v / c | γ |
|---|---|
| 0.1 | 1.005 |
| 0.5 | 1.155 |
| 0.6 | 1.25 |
| 0.8 | 1.667 |
| 0.9 | 2.294 |
| 0.99 | 7.09 |
| 0.995 | 10.0 |

At airliner speeds γ differs from 1 by less than one part in 10¹², which is why we never notice. Close to c, γ grows without limit.

The effect is symmetric. Each of two observers moving relative to each other sees the other's clock running slow. This is not a contradiction, because comparing clocks that are far apart involves the question of simultaneity, discussed below. In the famous **twin paradox**, the travelling twin who turns round and comes home really is younger, because only she changed inertial frames.

## Length contraction

An object of length L₀ measured in its own rest frame (its **proper length**) is measured by an observer who sees it moving along its length to be shorter:

`L = L₀ / γ`

Only the length along the direction of motion shrinks; widths at right angles are unchanged. Length contraction is the partner of time dilation. Consider a muon falling through the atmosphere. Ground observers say: the muon's clock runs slow, so it survives long enough to reach the ground. The muon says: my clock is fine, but the atmosphere is rushing towards me and is contracted to a fraction of its height, so the ground arrives quickly. Both accounts predict the same number of muons reaching the surface, as they must.

## The relativity of simultaneity

Picture a long train moving at speed v. A lamp at its exact middle flashes. For a passenger on the train, light travels the same distance at the same speed to the front and back doors, so it arrives at both **at the same time**.

For an observer on the platform, the light still moves at c in both directions (postulate 2), but the back of the train is moving towards the flash and the front is moving away. The light reaches the back door **first**.

Both are right. Whether two separated events are simultaneous depends on the observer's frame, an idea that resolves most of the apparent paradoxes. There is a limit, though: if one event could cause another (a signal at or below light speed could connect them), every observer agrees on their order. Cause always comes before effect.

## The Lorentz transformation

The **Lorentz transformation** collects all these effects into one set of equations. Let frame S′ move at velocity v along the x-axis of frame S, with their origins coinciding at t = t′ = 0. An event with coordinates (x, t) in S has coordinates in S′:

`x′ = γ (x − v t)`
`t′ = γ (t − v x / c²)`
`y′ = y,  z′ = z`

At low speeds γ ≈ 1 and v x/c² ≈ 0, so these reduce to the Galilean x′ = x − v t, t′ = t. The term v x/c² in the time equation is the relativity of simultaneity: events at the same t but different x get different t′.

Two useful results follow.

**Velocity addition.** An object moving at u in S moves in S′ at

`u′ = (u − v) / (1 − u v / c²)`

or, combining two velocities in the same direction, `(u + v) / (1 + u v / c²)`. Put in u = c and you always get c, as postulate 2 demands. No combination of speeds below c ever exceeds c.

**The spacetime interval.** Observers disagree about times and distances separately, but all agree on

`s² = (c Δt)² − (Δx)² − (Δy)² − (Δz)²`

just as different rotated axes disagree about x and y but agree on the length √(x² + y²). This is why Hermann Minkowski, in 1908, described space and time as a single four-dimensional **spacetime**.

## Energy, momentum and E = mc²

Newton's momentum p = m v cannot be conserved in every frame once the Lorentz transformation is used. The relativistic versions that do work are

`p = γ m v`   and   `E = γ m c²`

where m is the ordinary (rest) mass. Even at rest, a body has energy

`E₀ = m c²`

the **rest energy**. Its kinetic energy is the extra: KE = (γ − 1) m c², which for small speeds reduces to the familiar ½ m v². A neat relation links them all:

`E² = (p c)² + (m c²)²`

For a photon, m = 0 and E = p c.

E = mc² says that mass and energy are two measures of the same thing. A hot cup of tea is very slightly heavier than a cold one; a compressed spring weighs very slightly more than a relaxed one. The effect is tiny in chemistry (the mass change is around a billionth or less), but in nuclear reactions, where energies per particle are millions of times larger, it becomes measurable and accounts for the energy of the Sun and of nuclear power.

Because γ grows without limit as v approaches c, accelerating any object with mass to c would require infinite energy. The speed of light is a universal speed limit for matter, energy and information.

## The evidence

Special relativity is one of the most thoroughly tested theories in physics. Some key tests:

- **1887**: Michelson and Morley find no change in light's speed with Earth's motion.
- **1941**: Bruno Rossi and David Hall compare muon numbers at different altitudes in Colorado and confirm that fast muons live longer, as time dilation predicts.
- **1962**: David Frisch and James Smith count muons near the summit of Mount Washington (about 1917 m) and near sea level. Far more survive the descent than the muons' rest lifetime of 2.197 µs would allow without time dilation.
- **1971**: Joseph Hafele and Richard Keating fly caesium atomic clocks around the world eastward and westward on airliners. The clocks disagree with ground clocks by tens to hundreds of nanoseconds, matching the combined predictions of special and general relativity.
- **Today**: particle accelerators routinely store particles with γ in the thousands, and unstable particles moving near c live longer by exactly γ.
- **GPS**: satellites orbit at about 3.9 km/s. Their speed alone makes their clocks lose about 7 microseconds per day relative to the ground. Gravity (general relativity, the next lesson) makes them gain about 45 µs per day, so the net gain is about 38 µs per day. Since light travels about 11 km in 38 µs, uncorrected clocks would make positions drift by kilometres within a day. The system builds the corrections in.

## Worked examples

**Example 1: muons and the mountain.** Muons travel at 0.995 c from a height of 1917 m to sea level. Their mean lifetime at rest is 2.197 µs. (This ignores the muons slowing in air, so it is a simplified model.) What fraction survive the trip, with and without time dilation?

1. Time in the Earth frame: t = 1917 / (0.995 × 2.998 × 10⁸) = 6.43 µs.
2. Without time dilation, surviving fraction = e^(−t/τ) = e^(−6.43/2.197) = e^(−2.93) ≈ 0.054, about 5 %.
3. With time dilation: γ = 1/√(1 − 0.995²) = 10.0. The muons' own clocks record only 6.43 / 10.0 = 0.642 µs.
4. Surviving fraction = e^(−0.642/2.197) = e^(−0.292) ≈ 0.75, about 75 %.
5. Muon's view: the 1917 m column of air is contracted to 1917 / 10.0 ≈ 191 m, which passes in 0.642 µs. Same answer, as it must be.

**Example 2: transforming an event.** In frame S an event happens at x = 1200 m, t = 5.00 µs. Find its coordinates in frame S′ moving at v = 0.6 c along x, and check the interval.

1. γ = 1/√(1 − 0.36) = 1.25.
2. v t = 0.6 × 2.998 × 10⁸ × 5.00 × 10⁻⁶ = 899.4 m, so x′ = 1.25 × (1200 − 899.4) = 375.8 m.
3. v x / c² = 0.6 × 1200 / 2.998 × 10⁸ = 2.402 µs, so t′ = 1.25 × (5.000 − 2.402) = 3.248 µs.
4. Interval in S: (c t)² − x² = (1499.0 m)² − (1200 m)² ≈ 8.069 × 10⁵ m².
5. Interval in S′: (c t′)² − x′² = (973.7 m)² − (375.8 m)² ≈ 8.069 × 10⁵ m². The same, as required.

**Example 3: simultaneity.** Two lamps 1 light-second apart (3.00 × 10⁸ m) flash at the same moment in frame S. When do they flash for an observer moving at 0.6 c along the line joining them?

1. Δt = 0 and Δx = 3.00 × 10⁸ m.
2. Δt′ = γ (Δt − v Δx / c²) = 1.25 × (0 − 0.6 × 1 s) = −0.75 s.
3. The moving observer says the lamp farther along the direction of motion flashed 0.75 s earlier. Not simultaneous.

**Example 4: adding velocities.** A spaceship moving at 0.8 c relative to Earth fires a probe forward at 0.8 c relative to the ship. How fast is the probe relative to Earth?

1. Galilean answer: 1.6 c, impossible.
2. Relativistic: (0.8 + 0.8) / (1 + 0.8 × 0.8) = 1.6 / 1.64 = 0.976 c.

**Example 5: a fast proton.** A proton (rest energy 938.3 MeV) moves at 0.90 c. Find γ, its kinetic energy and momentum.

1. γ = 1/√(1 − 0.81) = 1/√0.19 = 2.294.
2. Total energy E = γ m c² = 2.294 × 938.3 = 2153 MeV.
3. Kinetic energy = E − m c² = 2153 − 938 = 1214 MeV. The Newtonian formula would give only ½ m v² = 0.5 × 938.3 × 0.81 = 380 MeV, badly wrong.
4. p c = γ m v c = 2.294 × 0.90 × 938.3 = 1937 MeV, so p = 1937 MeV/c. Check: √(1937² + 938.3²) = 2153 MeV = E.

**Example 6: the energy of one gram.** E = m c² = 1.0 × 10⁻³ × (2.998 × 10⁸)² = 8.99 × 10¹³ J, about 2.5 × 10⁷ kWh, roughly a gigawatt power station's output over a day.

## Common mistakes

- Thinking time dilation is an illusion or a delay in signals reaching you. It remains after signal delays are corrected; clocks brought back together really disagree.
- Using the wrong time as Δt₀. Proper time belongs to the clock present at both events.
- Contracting lengths at right angles to the motion. Only the length along the motion shrinks.
- Adding speeds near c by simple addition.
- Saying "mass increases with speed". Modern usage keeps m as the invariant rest mass; it is energy and momentum that grow with γ.
- Concluding that relativity makes "everything relative". The speed of light, the spacetime interval and the order of causally connected events are the same for all observers.

## Key terms

- **Inertial frame**: a frame of reference moving at constant velocity, in which Newton's first law holds.
- **Postulates of special relativity**: the laws of physics are the same in all inertial frames, and light in vacuum moves at c in all of them.
- **Lorentz factor**: γ = 1/√(1 − v²/c²).
- **Proper time**: the time between two events measured by a clock present at both.
- **Time dilation**: moving clocks run slow by the factor γ.
- **Proper length**: the length of an object in its own rest frame.
- **Length contraction**: a moving object is shorter along its motion by the factor γ.
- **Relativity of simultaneity**: separated events simultaneous in one frame may not be in another.
- **Lorentz transformation**: the equations converting coordinates between inertial frames.
- **Spacetime interval**: s² = (cΔt)² − Δx² − Δy² − Δz², the same for all inertial observers.
- **Rest energy**: E₀ = m c², the energy a body has because of its mass.

## Check yourself

1. A spaceship passes Earth at 0.8 c. Its clock records 6.0 years for a journey. How long does the journey take according to Earth?
Answer: γ = 1/√(1 − 0.64) = 1/0.6 = 1.667, so Earth measures 1.667 × 6.0 = 10 years.

2. A rod 2.0 m long in its rest frame moves along its length at 0.6 c. What length do you measure?
Answer: L = 2.0 / 1.25 = 1.6 m.

3. Why can't a light clock be the only kind of clock that slows down?
Answer: Then comparing it with other clocks inside a moving lab would reveal the lab's motion, breaking the principle of relativity.

4. A particle moves at 0.5 c relative to a rocket moving at 0.5 c relative to the ground, in the same direction. How fast is it relative to the ground?
Answer: (0.5 + 0.5)/(1 + 0.25) = 0.8 c.

5. An electron's kinetic energy equals its rest energy. What is γ?
Answer: KE = (γ − 1) m c² = m c², so γ = 2.

6. Two events are simultaneous in one frame and happen at the same place. Are they simultaneous in every frame?
Answer: Yes. With Δx = 0 and Δt = 0, the Lorentz transformation gives Δt′ = 0 in every frame.

7. Which effect makes GPS satellite clocks run slow, and which makes them run fast?
Answer: Their orbital speed (special relativity) makes them lose about 7 µs per day; weaker gravity at their altitude (general relativity) makes them gain about 45 µs per day.

8. Why can no material object reach the speed of light?
Answer: Its energy γ m c² grows without limit as v approaches c, so infinite energy would be needed.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on relativity, and Crowell's separate Special relativity book on the same site.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapter 5, "Relativity", with time dilation, the Lorentz transformation and relativistic energy.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 15 to 17, on relativity and space-time (read online; link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): the special relativity course 8.20, with notes and problem sets.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the exact value of c and the proton rest energy.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Michelson–Morley experiment", "Experimental testing of time dilation" and "Hafele–Keating experiment".
