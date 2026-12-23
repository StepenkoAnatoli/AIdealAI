---
title: Energy and Momentum
subject: 0533/physics
order: 3
levels: [2, 3, 6]
sources: [light-and-matter]
further_reading: [openstax-university-physics, feynman-lectures, mit-ocw]
---
# Energy and Momentum

Forces and accelerations tell you what happens moment by moment, but many problems are far easier when you track two quantities that are conserved: energy and momentum. This lesson defines work, kinetic energy and potential energy, shows how energy is conserved and transformed, introduces power and efficiency, and then turns to momentum, impulse and collisions. Conservation laws are among the deepest ideas in physics: they hold in every branch of the subject, from car crashes to particle physics.

## Work: transferring energy with a force

In physics, **work** has a precise meaning: a force does work on an object when the object moves in the direction of the force. For a constant force F acting while the object moves a displacement d,

`W = F d cos θ`

where θ is the angle between the force and the displacement. The unit is the joule: 1 J = 1 N m, the work done when a force of one newton acts over one metre.

Three cases show what the cos θ does:

- Force along the motion (θ = 0): W = F d, positive. The force adds energy.
- Force against the motion (θ = 180°): W = −F d, negative. Friction braking a car takes energy away.
- Force perpendicular to the motion (θ = 90°): W = 0. Carrying a bag horizontally at steady speed, or a satellite in a circular orbit, involves no work by the perpendicular force.

Holding a heavy box still makes your arms tired, but no work is done on the box because it does not move. Your muscles are using energy internally, which is a different matter. When the force varies, the work is the area under the force–distance graph, or the integral of F dx.

## Kinetic and potential energy

**Energy** is the capacity to do work. It comes in several forms, and physics is largely the bookkeeping of how it moves between them.

**Kinetic energy** is the energy of motion:

`KE = ½ m v²`

Because speed is squared, doubling speed quadruples kinetic energy. This is why stopping distances grow so quickly with speed, and why speed limits matter so much for safety. The **work–energy theorem** links work and kinetic energy: the net work done on an object equals its change in kinetic energy.

**Potential energy** is stored energy that depends on position or arrangement. Two common forms:

- **Gravitational potential energy** near Earth's surface: PE = m g h, where h is the height above a chosen reference level. Only changes in PE matter, so you may choose any level as zero.
- **Elastic potential energy** in a spring stretched or compressed a distance x: PE = ½ k x², where k is the spring constant in N/m. This follows from **Hooke's law**, F = k x, which holds for springs that are not over-stretched.

Far from Earth, g is not constant, and the gravitational potential energy becomes PE = −G M m / r, which is zero at infinite distance and negative closer in.

Other forms of energy include thermal (the random motion of particles), chemical (stored in bonds between atoms), electrical, nuclear and radiant (light). Mass itself is a form of energy, as Einstein's E = m c² shows; that idea returns in the modern physics lesson.

## Conservation of energy

The **law of conservation of energy** states that energy cannot be created or destroyed, only transferred or transformed. The total energy of an isolated system stays constant.

When only gravity and spring forces act (so-called **conservative forces**), mechanical energy, KE + PE, is conserved:

`KE₁ + PE₁ = KE₂ + PE₂`

A roller coaster car trades height for speed and back again. A pendulum swaps kinetic and potential energy twice every swing.

When friction or air resistance acts, mechanical energy is not conserved, but total energy still is: the "lost" mechanical energy becomes thermal energy (and some sound). A useful form is

`KE₁ + PE₁ = KE₂ + PE₂ + energy dissipated`

A remarkable feature of energy methods is that they do not care about the path. A skier's speed at the bottom of a frictionless slope depends only on the height dropped, not on the shape of the slope.

## Power and efficiency

**Power** is the rate at which energy is transferred or work is done:

`P = W / t` or `P = E / t`

The unit is the watt: 1 W = 1 J/s. A 60 W bulb transfers 60 joules every second. For a force moving an object at velocity v, P = F v.

Electricity companies bill energy in kilowatt-hours. One kilowatt-hour is the energy used by a 1 kW device running for one hour: 1 kWh = 1000 W × 3600 s = 3.6 × 10⁶ J.

**Efficiency** compares useful output with total input:

`efficiency = useful energy out / total energy in` (often given as a percentage)

No real machine reaches 100 %, because some energy always ends up as thermal energy that cannot all be recovered. The lesson on thermodynamics explains why there is a hard upper limit for heat engines.

## Momentum and impulse

**Momentum** is mass times velocity:

`p = m v`

It is a vector, pointing in the direction of motion, with units kg m/s. A slow lorry and a fast bullet can have similar momentum.

Newton's second law in its general form says that net force equals the rate of change of momentum, F = Δp/Δt. Rearranged:

`impulse = F Δt = Δp`

**Impulse** is the change in momentum, and it equals the average force times the time over which it acts. For a given change in momentum, a longer contact time means a smaller force. This is the principle behind airbags, crumple zones, bending your knees when you land and padded helmets: they all stretch out the time of the collision, reducing the peak force on the body.

## Conservation of momentum and collisions

The **law of conservation of momentum** says that the total momentum of an isolated system (no external net force) stays constant. It follows from Newton's third law: in any interaction, the forces between two objects are equal and opposite and act for the same time, so the momentum one gains, the other loses.

`m₁ u₁ + m₂ u₂ = m₁ v₁ + m₂ v₂`

where u are velocities before and v after. Remember that velocities are vectors: in one dimension, pick a positive direction and give velocities in the opposite direction a minus sign.

Momentum is conserved in every collision. Kinetic energy is not always:

| Type | Momentum | Kinetic energy | Example |
|---|---|---|---|
| Elastic | conserved | conserved | idealised billiard balls, gas molecules |
| Inelastic | conserved | partly lost | most real collisions |
| Perfectly inelastic | conserved | largest possible loss; objects stick | a dart in a board, a coupling of railway wagons |

In an inelastic collision the missing kinetic energy turns into heat, sound and the work of bending metal.

For a one-dimensional elastic collision where object 2 starts at rest, solving both conservation laws together gives

`v₁ = (m₁ − m₂) u₁ / (m₁ + m₂)` and `v₂ = 2 m₁ u₁ / (m₁ + m₂)`

If the masses are equal, the first object stops dead and the second moves off with the original velocity, which you can see in a Newton's cradle or a good snooker shot.

**Recoil and rockets** are momentum conservation too. When a rifle fires, the bullet gains forward momentum and the rifle gains equal backward momentum. A rocket pushes exhaust gas backward at high speed; the rocket gains forward momentum. It needs nothing to push against, which is why rockets work in space.

## Why conservation laws are so powerful

Conservation laws let you jump from "before" to "after" without knowing the messy details in between. In a car crash the forces change wildly over a few hundredths of a second, but momentum conservation still gives the velocity just afterward.

At university level you learn that conservation laws come from symmetries of nature, a result proved by the mathematician Emmy Noether in 1918. Energy is conserved because the laws of physics do not change with time; momentum is conserved because they do not change from place to place; angular momentum (the rotational version of momentum) is conserved because they do not depend on direction. This connection between symmetry and conservation is one of the guiding principles of modern physics.

## Worked examples

**Example 1: a skateboarder on a ramp.** A 50 kg skateboarder starts from rest at the top of a 5.0 m high ramp. Ignoring friction, how fast is the skateboarder moving at the bottom?

1. Energy at top: PE = m g h, KE = 0.
2. Energy at bottom: PE = 0, KE = ½ m v².
3. Set equal: m g h = ½ m v². The mass cancels: v = √(2 g h).
4. v = √(2 × 9.81 × 5.0) = √98.1 = 9.9 m/s.
5. Notice the answer does not depend on the mass or the shape of the ramp.

**Example 2: lifting and power.** A worker lifts an 80 kg load up 3.0 m in 4.0 s at steady speed. How much work is done on the load, and at what average power?

1. At steady speed, the lifting force equals the weight: F = m g = 80 × 9.81 = 784.8 N.
2. Work = F d = 784.8 × 3.0 = 2354 J, about 2.4 kJ (this equals the gain in potential energy).
3. Power = W/t = 2354 / 4.0 = 589 W, about 0.59 kW.

**Example 3: a perfectly inelastic collision.** A 1000 kg car moving at 20 m/s hits a stationary 1500 kg car, and the two lock together. Find their common speed and the kinetic energy lost.

1. Momentum before: 1000 × 20 + 1500 × 0 = 20 000 kg m/s.
2. After, combined mass 2500 kg moves at v: 2500 v = 20 000, so v = 8.0 m/s.
3. KE before: ½ × 1000 × 20² = 200 000 J = 200 kJ.
4. KE after: ½ × 2500 × 8.0² = 80 000 J = 80 kJ.
5. Lost: 200 − 80 = 120 kJ, or 60 % of the original kinetic energy, mostly to deformation and heat.

**Example 4: an elastic collision.** A 2.0 kg ball moving at 3.0 m/s strikes a stationary 1.0 kg ball head-on, elastically. Find the velocities afterward.

1. v₁ = (m₁ − m₂) u₁ / (m₁ + m₂) = (2.0 − 1.0) × 3.0 / 3.0 = 1.0 m/s (still forward).
2. v₂ = 2 m₁ u₁ / (m₁ + m₂) = 2 × 2.0 × 3.0 / 3.0 = 4.0 m/s.
3. Check momentum: before 2.0 × 3.0 = 6.0; after 2.0 × 1.0 + 1.0 × 4.0 = 6.0 kg m/s. Correct.
4. Check kinetic energy: before ½ × 2.0 × 9.0 = 9.0 J; after ½ × 2.0 × 1.0 + ½ × 1.0 × 16 = 1.0 + 8.0 = 9.0 J. Correct.

**Example 5: a spring launcher.** A spring with k = 200 N/m is compressed 0.15 m and launches a 0.050 kg ball horizontally. Ignoring friction, what is the launch speed?

1. Stored energy: ½ k x² = 0.5 × 200 × 0.15² = 2.25 J.
2. All of it becomes kinetic energy: ½ m v² = 2.25 J.
3. v = √(2 × 2.25 / 0.050) = √90 = 9.5 m/s.

## Common mistakes

- Thinking any effort counts as work. Work needs a displacement with a component along the force.
- Forgetting that kinetic energy depends on speed squared: twice as fast means four times the energy.
- Treating momentum as a scalar and ignoring signs for opposite directions.
- Assuming kinetic energy is conserved in every collision. Only momentum always is (for an isolated system).
- Saying energy is "used up" or "lost". It is transformed, often into thermal energy that is hard to use.
- Confusing power (rate, in watts) with energy (amount, in joules or kilowatt-hours).
- Using PE = m g h far from Earth's surface, where g is not constant.

## Key terms

- **Work**: energy transferred by a force acting through a displacement, W = F d cos θ.
- **Joule (J)**: the SI unit of energy and work, equal to one newton-metre.
- **Kinetic energy**: energy of motion, ½ m v².
- **Potential energy**: stored energy due to position or arrangement.
- **Conservative force**: a force, such as gravity or an ideal spring force, whose work depends only on start and end points.
- **Conservation of energy**: the total energy of an isolated system is constant.
- **Power**: rate of transfer of energy, measured in watts.
- **Efficiency**: useful energy output divided by total energy input.
- **Momentum**: mass times velocity, a vector.
- **Impulse**: force times the time it acts, equal to the change in momentum.
- **Elastic collision**: a collision in which kinetic energy is conserved.
- **Inelastic collision**: a collision in which some kinetic energy is transformed into other forms.

## Check yourself

1. You push a crate with 120 N along a floor for 5.0 m, pushing in the direction of motion. How much work do you do?
Answer: W = F d = 120 × 5.0 = 600 J.

2. A car's speed rises from 10 m/s to 30 m/s. By what factor does its kinetic energy increase?
Answer: By 3² = 9.

3. A 0.50 kg ball is thrown upward at 12 m/s. Ignoring air resistance, how high does it rise?
Answer: h = v²/(2g) = 144/19.62 ≈ 7.3 m.

4. A motor does 9000 J of work in 30 s. What is its power output?
Answer: P = 9000/30 = 300 W.

5. A 60 kg skater at rest pushes off a 90 kg skater, also at rest. The 60 kg skater moves away at 3.0 m/s. What is the other skater's velocity?
Answer: Total momentum stays zero, so 90 v = −60 × 3.0 and v = −2.0 m/s: 2.0 m/s in the opposite direction.

6. Why does an airbag reduce injury in a crash?
Answer: It increases the time over which the person's momentum changes, so the same impulse is delivered with a smaller average force.

7. A machine takes in 500 J and delivers 350 J of useful work. What is its efficiency, and where does the rest go?
Answer: 350/500 = 70 %; the other 150 J becomes mostly thermal energy (and some sound).

8. In a collision two objects stick together. Which quantity is certainly conserved, and which certainly is not?
Answer: Momentum is conserved; kinetic energy is not: some is always transformed into heat, sound and deformation.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the volume on conservation laws, covering energy, momentum and angular momentum.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 1, chapters 7 to 9, on work, kinetic energy, potential energy and conservation, momentum and collisions.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapter 4 (conservation of energy) and chapter 10 (conservation of momentum); read online, link only.
- [MIT OpenCourseWare](https://ocw.mit.edu): course 8.01, Classical Mechanics, units on energy and momentum.
