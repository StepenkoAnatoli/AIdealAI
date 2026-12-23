---
title: Motion and Forces
subject: 0533/physics
order: 2
levels: [2, 3, 6]
sources: [light-and-matter]
further_reading: [openstax-university-physics, feynman-lectures, mit-ocw, nist-codata]
---
# Motion and Forces

Mechanics is the oldest branch of physics and the foundation for almost everything else. This lesson describes motion with position, velocity and acceleration (kinematics), explains why things move as they do with Newton's three laws (dynamics), and applies those laws to friction, motion in a circle, projectiles and gravity, up to the orbits of satellites. With a handful of equations you will be able to predict how long a ball takes to fall, how hard a car's tyres must grip on a bend, and how fast the International Space Station must travel to stay up.

## Describing motion: position, velocity, acceleration

To describe motion you first choose a reference point and a positive direction. **Displacement** is the change in position, including direction: walking 3 m east and then 3 m west gives a displacement of zero, even though the **distance** travelled is 6 m. Quantities with a direction, such as displacement, are **vectors**; quantities with only a size, such as distance or mass, are **scalars**.

**Velocity** is the rate of change of displacement, v = Δx/Δt, measured in m/s. Its size is the **speed**. **Acceleration** is the rate of change of velocity, a = Δv/Δt, measured in m/s² (metres per second, per second). An acceleration of 3 m/s² means the velocity grows by 3 m/s every second. Slowing down is still acceleration, just in the opposite direction to the velocity; so is changing direction at constant speed.

Graphs make these ideas concrete:

- On a position–time graph, the slope is the velocity.
- On a velocity–time graph, the slope is the acceleration and the area under the line is the displacement.

In calculus language, v = dx/dt and a = dv/dt; displacement is the integral of velocity over time.

## The equations of constant acceleration

When acceleration is constant, five quantities are linked: initial velocity u, final velocity v, acceleration a, time t and displacement s. Four equations connect them, each leaving out one quantity:

| Equation | Leaves out |
|---|---|
| `v = u + a t` | s |
| `s = (u + v) t / 2` | a |
| `s = u t + ½ a t²` | v |
| `v² = u² + 2 a s` | t |

To use them, list the three quantities you know and the one you want, and pick the equation that contains exactly those four.

The most important case is **free fall**. Near Earth's surface, ignoring air resistance, every object accelerates downward at the same rate, g ≈ 9.81 m/s² (the agreed standard value is 9.806 65 m/s²; the real value varies slightly with latitude and height). Galileo's insight that a heavy and a light ball fall together, when air resistance is negligible, overturned two thousand years of belief that heavy things fall faster.

**Projectiles** combine two independent motions: steady horizontal velocity (no horizontal force) and free fall vertically. A ball launched at speed v at angle θ above level ground has horizontal velocity v cos θ and initial vertical velocity v sin θ. Over level ground its range is R = v² sin(2θ)/g, which is greatest at 45°.

## Newton's three laws

Kinematics describes motion; dynamics explains it. Isaac Newton set out three laws in his *Principia* (1687).

**First law (inertia).** An object stays at rest, or keeps moving at constant velocity, unless a net (resultant) force acts on it. Motion does not need a force to keep it going; a change in motion does. A hockey puck slides a long way on ice because very little force acts to slow it.

**Second law.** The net force on an object equals its mass times its acceleration: F_net = m a. The unit of force, the newton, is defined from this: 1 N accelerates 1 kg at 1 m/s². Force and acceleration are vectors and point the same way. **Mass** measures inertia, how hard it is to change an object's motion. A more general form, F = Δp/Δt where p = m v is momentum, also covers objects whose mass changes, such as rockets.

**Third law.** When object A pushes on object B, B pushes back on A with a force of equal size and opposite direction. The two forces act on *different* objects, so they never cancel each other. When you walk, your foot pushes back on the ground and the ground pushes you forward.

To use the second law, draw a **free-body diagram**: the object alone, with an arrow for every force acting on it (weight, normal force, tension, friction, applied pushes). Choose axes, add the components, and set the sum equal to m a along each axis.

**Weight** is the gravitational force on an object, W = m g. A 60 kg person has a weight of about 589 N on Earth but about 97 N on the Moon, where g is about 1.62 m/s²; their mass is 60 kg in both places. The **normal force** is the push of a surface, perpendicular to it, that stops objects sinking into it.

## Friction

Friction is the force that opposes sliding between surfaces. It comes from the microscopic roughness and the molecular attraction between surfaces in contact.

- **Static friction** acts when surfaces are not sliding. It adjusts to whatever is needed to prevent motion, up to a maximum: f_s ≤ μ_s N.
- **Kinetic friction** acts while sliding, and is roughly constant: f_k = μ_k N.

Here N is the normal force and μ (mu) is the **coefficient of friction**, a pure number that depends on the pair of surfaces. Usually μ_k is smaller than μ_s, which is why it is harder to start pushing a heavy box than to keep it moving. To a good approximation, friction does not depend on the area of contact.

Friction is not always the enemy: without static friction between tyres and road, cars could neither start, stop nor turn. **Air resistance** (drag) is a different kind of resistive force that grows with speed. A falling object speeds up until drag balances its weight; it then falls at constant **terminal velocity**.

## Circular motion

An object moving in a circle at constant speed is accelerating, because its direction keeps changing. The acceleration points toward the centre of the circle, and its size is

`a_c = v² / r`

where r is the radius. By the second law, something must supply a net inward force of size F_c = m v²/r. This **centripetal force** is not a new kind of force; it is the job done by a real force: tension in a string swinging a ball, friction from the road on a turning car, gravity on an orbiting moon.

If the inward force disappears, the object does not fly "outward"; it continues in a straight line along the tangent, as the first law says. The "outward pull" passengers feel in a turning car is their own inertia, resisting the change of direction.

For motion in a circle it is often convenient to use the **period** T (the time for one revolution) and write v = 2πr/T.

## Gravity and orbits

Newton realised that the force making an apple fall is the same force that holds the Moon in orbit. His **law of universal gravitation** says every pair of masses attracts with a force

`F = G m₁ m₂ / r²`

where r is the distance between their centres and G = 6.674 30 × 10⁻¹¹ N m² kg⁻² (CODATA 2022) is the gravitational constant. The force follows an **inverse-square law**: double the distance and the force falls to a quarter.

At Earth's surface, setting G M m / R² equal to m g gives g = G M / R². With Earth's mass M ≈ 5.972 × 10²⁴ kg and mean radius R ≈ 6.371 × 10⁶ m, this gives g ≈ 9.82 m/s², in close agreement with what is measured (Earth's rotation and its slightly flattened shape account for the small differences).

A satellite in a circular orbit is in continuous free fall: gravity supplies exactly the centripetal force. Setting G M m / r² = m v² / r gives the orbital speed

`v = √(G M / r)`

Notice that the satellite's own mass cancels. Astronauts on the International Space Station feel weightless not because gravity has vanished (at about 400 km up it is still about 90 % of its surface value) but because they and the station fall together.

Johannes Kepler had found, from planetary observations, that the square of a planet's orbital period is proportional to the cube of its average distance from the Sun. Newton showed that this follows from inverse-square gravity: for circular orbits, T² = (4π² / G M) r³.

## Beyond Newton

Newton's laws work superbly for everyday speeds and sizes, and they are still used to steer spacecraft. They fail in three regimes: at speeds near the speed of light (special relativity), in very strong gravity (general relativity, which treats gravity as the curvature of spacetime) and at atomic scales (quantum mechanics). Those theories reduce to Newton's in everyday conditions, which is why Newtonian mechanics remains the starting point. In a first university course, mechanics is extended with calculus to variable forces, rotation and torque, and oscillations; later, the Lagrangian and Hamiltonian formulations restate the same physics in terms of energy.

## Worked examples

**Example 1: a car accelerating.** A car starts from rest and reaches 27 m/s in 9.0 s with constant acceleration. Find its acceleration and the distance covered.

1. Known: u = 0, v = 27 m/s, t = 9.0 s. Wanted: a and s.
2. a = (v − u)/t = 27/9.0 = 3.0 m/s².
3. s = (u + v) t / 2 = (0 + 27) × 9.0 / 2 = 121.5 m, about 120 m to two significant figures.
4. Check with s = ½ a t² = 0.5 × 3.0 × 81 = 121.5 m. The two methods agree.

**Example 2: a dropped ball.** A ball is dropped from a height of 20.0 m. Ignoring air resistance, how long does it take to land, and how fast is it moving?

1. Take down as positive. u = 0, a = g = 9.81 m/s², s = 20.0 m.
2. From s = ½ g t²: t = √(2s/g) = √(40.0/9.81) = √4.077 = 2.02 s.
3. v = g t = 9.81 × 2.019 = 19.8 m/s.
4. Check with v² = 2 g s = 2 × 9.81 × 20.0 = 392.4, so v = 19.8 m/s.

**Example 3: pushing a box against friction.** A 10 kg box is pushed across a floor with a horizontal force of 50 N. The coefficient of kinetic friction is 0.30. Find the acceleration.

1. Normal force: N = m g = 10 × 9.81 = 98.1 N (the floor is level and the push is horizontal).
2. Kinetic friction: f = μ_k N = 0.30 × 98.1 = 29.4 N, opposing the motion.
3. Net force: 50 − 29.4 = 20.6 N.
4. Acceleration: a = F_net / m = 20.6 / 10 = 2.06 m/s², about 2.1 m/s².

**Example 4: a car on a bend.** A 1200 kg car takes a flat curve of radius 50 m at 15 m/s. What friction force is needed, and what is the smallest coefficient of static friction that will do?

1. Needed centripetal force: F = m v²/r = 1200 × 15² / 50 = 1200 × 225 / 50 = 5400 N.
2. Static friction must supply this. The maximum available is μ_s m g.
3. Set μ_s m g = m v²/r, so μ_s = v²/(r g) = 225/(50 × 9.81) = 0.46.
4. The mass cancels: a lorry needs the same grip coefficient as a car. Dry asphalt typically offers more than this; ice offers much less, which is why cars slide off icy bends.

**Example 5: the International Space Station.** Estimate the orbital speed and period of a satellite 400 km above Earth.

1. Orbital radius: r = 6.371 × 10⁶ + 0.400 × 10⁶ = 6.771 × 10⁶ m.
2. v = √(G M / r) = √(6.674 × 10⁻¹¹ × 5.972 × 10²⁴ / 6.771 × 10⁶) ≈ 7670 m/s, about 7.7 km/s.
3. Period: T = 2π r / v = 2π × 6.771 × 10⁶ / 7672 ≈ 5545 s ≈ 92 minutes.
4. This agrees with the roughly 90-minute orbits reported for the ISS (its height varies over time).

## Common mistakes

- Treating speed and velocity, or distance and displacement, as the same thing.
- Believing a moving object needs a force to keep moving; it only needs one to change its velocity.
- Thinking that the two forces in a Newton's third law pair cancel. They act on different objects.
- Forgetting that deceleration and changing direction are both accelerations.
- Writing "centripetal force" as an extra arrow on a free-body diagram. It is the net inward result of real forces.
- Saying objects in circular motion are pushed outward. Without an inward force they move off along a tangent.
- Confusing mass (kg, the same everywhere) with weight (N, depends on g).
- Thinking astronauts in orbit are beyond gravity. They are in free fall.
- Using the constant-acceleration equations when acceleration is not constant.

## Key terms

- **Displacement**: change of position, with direction.
- **Velocity**: rate of change of displacement; a vector whose size is speed.
- **Acceleration**: rate of change of velocity.
- **Vector**: a quantity with size and direction.
- **Free fall**: motion under gravity alone.
- **Inertia**: the tendency of an object to keep its state of motion; measured by mass.
- **Net force**: the vector sum of all forces acting on an object.
- **Newton (N)**: the force that gives 1 kg an acceleration of 1 m/s².
- **Normal force**: the perpendicular push of a surface on an object.
- **Coefficient of friction**: the ratio of the friction force to the normal force.
- **Centripetal acceleration**: acceleration toward the centre of a circular path, v²/r.
- **Gravitational constant (G)**: the constant in Newton's law of gravitation, 6.674 30 × 10⁻¹¹ N m² kg⁻².
- **Orbit**: the path of an object in continuous free fall around a larger body.

## Check yourself

1. A runner covers one lap of a 400 m track in 80 s and finishes at the starting line. What are the average speed and average velocity?
Answer: Average speed is 400/80 = 5.0 m/s; average velocity is zero because the displacement is zero.

2. A cyclist moving at 8.0 m/s brakes to a stop in 4.0 s. What is the acceleration, and how far does the bike travel while braking?
Answer: a = (0 − 8.0)/4.0 = −2.0 m/s²; s = (8.0 + 0) × 4.0 / 2 = 16 m.

3. A 2.0 kg trolley experiences a net force of 6.0 N. What is its acceleration?
Answer: a = F/m = 6.0/2.0 = 3.0 m/s².

4. A book rests on a table. Its weight is one force; what is the third-law partner of that weight?
Answer: The book's gravitational pull on the Earth, acting upward on the Earth. (The table's normal force is a different force, not the third-law partner.)

5. If the distance between two masses is tripled, what happens to the gravitational force between them?
Answer: It falls to one ninth of its original value (inverse-square law).

6. A ball on a string moves in a horizontal circle. The string breaks. In what direction does the ball move?
Answer: Along the tangent to the circle at the point where it broke, then curving down under gravity; it does not fly radially outward.

7. Why does a heavier satellite not need a different speed to orbit at the same height?
Answer: In v = √(G M / r) the satellite's own mass cancels; only the planet's mass and the orbit radius matter.

8. Over level ground, ignoring air resistance, what launch angle gives the longest range, and what is the range for 20 m/s?
Answer: 45°, giving R = v²/g = 400/9.81 ≈ 41 m. (At 30° the range would be about 35 m.)

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the volume on Newtonian physics, covering kinematics, Newton's laws, circular motion and gravity.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 1, chapters 2 to 6 and 13, on vectors, motion, Newton's laws, friction, circular motion and gravitation.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 7 to 9, on gravitation and Newton's laws (read online; link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): course 8.01, Classical Mechanics, with lecture notes, videos and problem sets.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the current value and uncertainty of G and the standard acceleration of gravity.
