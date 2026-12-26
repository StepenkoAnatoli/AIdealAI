---
title: Rotation and Oscillations
subject: 0533/classical-mechanics
order: 1
levels: [3, 6]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, feynman-lectures]
---
# Rotation and Oscillations

Wheels, turbines, planets, spinning skaters and swinging pendulums all move in ways that repeat or turn rather than travel in a straight line. This lesson builds the rotational versions of Newton's laws (torque, moment of inertia and angular momentum), then studies the most important repeating motion in physics, simple harmonic motion, and what happens when friction damps it or an outside force drives it. The ideas reach far beyond mechanics: the same equations describe electrical circuits, molecules, bridges and musical instruments, and the idea of resonance explains both why a radio can pick out one station and why some structures shake themselves apart.

## Describing rotation

A rigid body turning about a fixed axis is described by an **angle** θ, measured in **radians** (one full turn is 2π rad, about 6.283 rad). Its **angular velocity** ω = dθ/dt is measured in rad/s, and its **angular acceleration** α = dω/dt in rad/s². Every point on the body shares the same θ, ω and α, but points further from the axis move faster: a point at distance r has speed v = rω and tangential acceleration a = rα.

The definitions mirror those of straight-line motion, so the familiar equations carry over with a change of letters:

| Linear | Rotational |
|---|---|
| position x | angle θ |
| velocity v | angular velocity ω |
| acceleration a | angular acceleration α |
| v = u + at | ω = ω₀ + αt |
| x = ut + ½at² | θ = ω₀t + ½αt² |
| mass m | moment of inertia I |
| force F | torque τ |
| momentum p = mv | angular momentum L = Iω |
| F = ma | τ = Iα |
| kinetic energy ½mv² | kinetic energy ½Iω² |

A point moving in a circle always has a **centripetal acceleration** v²/r = ω²r directed toward the centre, even when ω is constant. Something, such as tension, friction or gravity, must supply that inward force.

## Torque: what makes things turn

A force turns an object most effectively when it is applied far from the axis and at right angles to the line joining it to the axis. That is why door handles are placed away from the hinges. The turning effect is the **torque**:

`τ = r F sin φ`

where r is the distance from the axis to the point where the force acts and φ is the angle between that line and the force. The quantity r sin φ is the **lever arm**, the perpendicular distance from the axis to the line of the force. Torque is measured in newton metres (N·m). In vector form, τ = r × F, and the direction of the vector (found with the right-hand rule) points along the axis of rotation.

An object is in **equilibrium** when the net force on it is zero and the net torque about any point is zero. A see-saw balances when the clockwise and anticlockwise torques are equal: a 30 kg child 2 m from the pivot balances a 40 kg child 1.5 m from it, because 30 × 2 = 40 × 1.5.

## Moment of inertia

The rotational version of Newton's second law is τ = Iα. The **moment of inertia** I plays the part of mass: it measures how hard it is to change an object's rotation. Unlike mass, it depends on how the mass is spread out relative to the axis:

`I = Σ m r²` (a sum over all the small pieces of the body)

Mass far from the axis counts much more than mass near it, because of the r². Some standard results for uniform bodies of mass M:

| Body and axis | Moment of inertia |
|---|---|
| thin hoop, radius R, about its centre | MR² |
| solid disc or cylinder, radius R, about its axis | ½MR² |
| solid sphere, radius R, through its centre | (2/5)MR² |
| thin spherical shell, radius R | (2/3)MR² |
| thin rod, length L, about its centre | (1/12)ML² |
| thin rod, length L, about one end | (1/3)ML² |

The **parallel-axis theorem** connects these: if I_cm is the moment of inertia about an axis through the centre of mass, then about a parallel axis a distance d away, I = I_cm + Md². For the rod, (1/12)ML² + M(L/2)² = (1/3)ML², which matches the table.

A rolling object has both translational and rotational kinetic energy, ½Mv² + ½Iω², with v = Rω if it rolls without slipping. Racing a hoop, a disc and a sphere down the same slope shows the effect: whatever their masses and radii, the sphere wins and the hoop comes last, because a larger share of the hoop's energy goes into spinning. In general, released from rest at height h,

`v = √( 2gh / (1 + I/(MR²)) )`

## Angular momentum

The **angular momentum** of a rigid body about its axis is L = Iω. For a single particle it is L = r × p, with magnitude mvr for circular motion. Newton's second law for rotation can be written τ = dL/dt, so:

**If the net external torque on a system is zero, its angular momentum is conserved.**

This explains many striking effects:

- A figure skater who pulls in their arms reduces I, so ω rises to keep Iω constant. The kinetic energy ½Iω² = L²/(2I) increases; the extra energy comes from the work the skater's muscles do pulling the arms inward.
- A spinning gyroscope or bicycle wheel resists changes in the direction of its axis, because changing the direction of a large L needs a torque. A torque at right angles to L makes the axis swing round slowly instead, which is called **precession**.
- Planets sweep out equal areas in equal times (Kepler's second law) because gravity pulls along the line to the Sun and exerts no torque about it.

## Simple harmonic motion

Many systems have a stable equilibrium: displace them and a **restoring force** pushes them back. For small displacements the restoring force is often proportional to the displacement, as with an ideal spring obeying Hooke's law, F = −kx. Newton's second law then gives

`m d²x/dt² = −k x`

whose solution is **simple harmonic motion (SHM)**:

`x(t) = A cos(ωt + φ)`, with `ω = √(k/m)`

Here A is the amplitude, φ the phase (set by how the motion starts) and ω the **angular frequency**. The period is T = 2π/ω = 2π√(m/k) and the frequency f = 1/T. The key feature is that **the period does not depend on the amplitude**: a heavier swing or a bigger push changes how far the mass goes, not how long a cycle takes.

The velocity and acceleration follow by differentiating:

- v = −Aω sin(ωt + φ), so the maximum speed is Aω, reached at the centre.
- a = −Aω² cos(ωt + φ) = −ω²x, so the maximum acceleration is Aω², reached at the ends.

Energy sloshes between kinetic and potential forms while the total stays fixed: E = ½kA² = ½mv_max².

A **simple pendulum** of length L is another example. The restoring force along the arc is −mg sin θ, and for small angles sin θ ≈ θ (in radians), so the motion is close to SHM with

`T = 2π √(L/g)`

The approximation is very good for swings of a few degrees; for large swings the period grows slightly. The near-independence of period from amplitude is what made pendulum clocks accurate.

A useful way to picture SHM is as the shadow of uniform circular motion: a point going round a circle of radius A at constant angular speed ω, viewed edge-on, moves back and forth exactly as x = A cos(ωt + φ). That is why the same ω appears in both.

## Damped oscillations

Real oscillators lose energy to friction and air resistance. A simple model adds a drag force proportional to velocity, −bv:

`m d²x/dt² + b dx/dt + k x = 0`

Writing γ = b/(2m) and ω₀ = √(k/m) for the undamped angular frequency, there are three cases:

- **Underdamped** (γ < ω₀): the system still oscillates, but the amplitude dies away exponentially: x = A e^(−γt) cos(ω_d t + φ), where ω_d = √(ω₀² − γ²) is slightly less than ω₀. The energy decays as e^(−2γt).
- **Critically damped** (γ = ω₀): the system returns to equilibrium as fast as possible without overshooting. Car suspensions and door closers are designed to be close to this.
- **Overdamped** (γ > ω₀): the system creeps back slowly without oscillating, like a pendulum swinging in thick oil.

How lightly damped an oscillator is can be summed up by its **quality factor**, Q = ω₀/(2γ). Roughly, Q is 2π times the energy stored divided by the energy lost in one cycle, and left alone the amplitude falls by a factor of e (about 2.7) in about Q/π cycles. A tuning fork or a quartz crystal has a very high Q; a car suspension has a Q below 1.

## Driven oscillations and resonance

Now push the oscillator with a periodic force F₀ cos(ωt) at a driving frequency ω that we choose. After the starting transients die away, the system oscillates at the **driving** frequency, not its own, with a steady amplitude

`A(ω) = (F₀/m) / √( (ω₀² − ω²)² + (2γω)² )`

This formula holds the key behaviour:

- Far below ω₀, the amplitude is close to the static stretch F₀/k, and the motion follows the force.
- Near ω₀, the amplitude can become very large. This is **resonance**. At ω = ω₀ exactly, A = F₀/(bω₀), which is Q times the static stretch.
- Far above ω₀, the amplitude falls toward zero, and the motion lags half a cycle behind the force.

The lighter the damping, the higher and narrower the resonance peak. Its width (the range of frequencies over which the power absorbed is at least half its peak) is about ω₀/Q.

Resonance is everywhere. Pushing a child on a swing works because you push once per cycle, at the natural frequency. A radio or phone receiver uses an electrical resonant circuit to respond strongly to one frequency and ignore others. Musical instruments and magnetic resonance imaging also exploit resonance. Engineers must guard against it too, keeping the natural frequencies of machines, buildings and bridges away from those of likely forces, or adding damping. London's Millennium Bridge swayed sideways soon after it opened in 2000 because pedestrians fell into step with its motion, and it was closed and fitted with dampers.

## Worked examples

**Example 1: torque from a spanner.** A mechanic pushes with 80 N on a spanner 0.25 m long.

1. Pushing at right angles: τ = rF sin 90° = 0.25 × 80 = 20 N·m.
2. Pushing at 60° to the handle: τ = 0.25 × 80 × sin 60° = 20 × 0.866 = 17.3 N·m.
3. To get the full 20 N·m at 60°, the force must rise to 20 / (0.25 × 0.866) = 92 N. Pushing at right angles is most efficient.

**Example 2: rolling versus sliding.** A solid cylinder rolls without slipping from rest down a slope, dropping a height of 1.5 m. How fast is it going at the bottom? Use g = 9.81 m/s².

1. For a solid cylinder, I/(MR²) = 1/2.
2. v = √(2gh / (1 + 1/2)) = √(4gh/3) = √(4 × 9.81 × 1.5 / 3) = √19.62 = 4.43 m/s.
3. A block sliding without friction from the same height reaches √(2gh) = 5.42 m/s. The cylinder is slower because a third of its kinetic energy is rotational.

**Example 3: the spinning skater.** A skater spins at 2.0 revolutions per second with moment of inertia 3.5 kg·m², then pulls in their arms to make I = 1.4 kg·m².

1. Angular momentum is conserved: I₁ω₁ = I₂ω₂, so ω₂ = 3.5 × 2.0 / 1.4 = 5.0 rev/s.
2. Kinetic energy is L²/(2I); with L fixed, it rises by the factor I₁/I₂ = 3.5/1.4 = 2.5. The skater's muscles supply the extra energy.

**Example 4: a mass on a spring.** A 0.50 kg mass on a spring with k = 200 N/m is pulled 5.0 cm from equilibrium and released.

1. ω = √(k/m) = √(200/0.50) = √400 = 20 rad/s.
2. f = ω/(2π) = 3.18 Hz and T = 1/f = 0.314 s.
3. Maximum speed: Aω = 0.050 × 20 = 1.0 m/s, at the centre.
4. Maximum acceleration: Aω² = 0.050 × 400 = 20 m/s², at the ends.
5. Total energy: ½kA² = 0.5 × 200 × 0.050² = 0.25 J. Check: ½mv_max² = 0.5 × 0.50 × 1.0² = 0.25 J.

**Example 5: damping and resonance.** The oscillator of Example 4 has light damping: left alone, its amplitude halves every 10 s. It is then driven at its natural frequency by a force of amplitude 0.10 N.

1. Amplitude decays as e^(−γt), so e^(−10γ) = 1/2, giving γ = ln 2 / 10 = 0.0693 s⁻¹.
2. Q = ω₀/(2γ) = 20 / (2 × 0.0693) = 144.
3. Static stretch under 0.10 N: F₀/k = 0.10/200 = 0.000 50 m = 0.50 mm.
4. At resonance: A = F₀/(m × 2γ × ω₀) = 0.10 / (0.50 × 2 × 0.0693 × 20) = 0.072 m, about 7.2 cm.
5. The ratio 72 mm / 0.50 mm = 144 = Q. A small, well-timed force builds a large motion.

## Common mistakes

- Using degrees instead of radians in v = rω, θ = s/r or the small-angle approximation. These formulas need radians.
- Treating moment of inertia as a fixed property of a body. It depends on the axis chosen.
- Thinking a skater's kinetic energy is conserved when the arms are pulled in. Angular momentum is conserved; kinetic energy rises.
- Believing a bigger swing takes longer. For SHM the period is independent of amplitude; for a pendulum this is true only for small swings.
- Confusing ω (angular frequency, rad/s) with f (frequency, Hz). They differ by a factor of 2π.
- Assuming a driven oscillator moves at its own natural frequency. In the steady state it moves at the driving frequency.
- Blaming every bridge failure on simple resonance. The 1940 Tacoma Narrows collapse is usually explained by aeroelastic flutter, in which the wind and the deck's twisting feed energy into each other, not by wind gusts matching a natural frequency.

## Key terms

- **Radian**: the angle at which arc length equals radius; 2π rad make a full turn.
- **Angular velocity**: the rate of change of angle, ω = dθ/dt.
- **Torque**: the turning effect of a force, τ = rF sin φ.
- **Moment of inertia**: resistance to angular acceleration, I = Σmr², depending on mass distribution and axis.
- **Parallel-axis theorem**: I = I_cm + Md² for an axis a distance d from a parallel axis through the centre of mass.
- **Angular momentum**: L = Iω for a rigid body; conserved when no external torque acts.
- **Precession**: the slow turning of a spinning body's axis under a torque.
- **Simple harmonic motion**: oscillation under a restoring force proportional to displacement, x = A cos(ωt + φ).
- **Damping**: loss of energy from an oscillator, making its amplitude fall over time.
- **Critical damping**: the amount of damping that returns a system to rest fastest without overshoot.
- **Quality factor (Q)**: ω₀/(2γ); a measure of how lightly damped an oscillator is.
- **Resonance**: a large response when a system is driven near its natural frequency.

## Check yourself

1. A 2.0 kg hoop of radius 0.30 m spins about its centre at 10 rad/s. What are its angular momentum and kinetic energy?
Answer: I = MR² = 2.0 × 0.09 = 0.18 kg·m², so L = Iω = 1.8 kg·m²/s and KE = ½Iω² = 0.5 × 0.18 × 100 = 9.0 J.

2. A solid sphere and a hoop are released together from the top of the same ramp. Which reaches the bottom first, and why?
Answer: The sphere. Its I/(MR²) is 2/5 compared with 1 for the hoop, so less of its energy goes into rotation and it moves faster.

3. Why does a diver tuck into a ball to somersault quickly?
Answer: In the air there is no external torque, so angular momentum is fixed. Tucking reduces I, so ω increases.

4. What is the period of a 1.0 m simple pendulum on Earth (g = 9.81 m/s²), and on the Moon (g = 1.62 m/s²)?
Answer: T = 2π√(L/g) gives 2.0 s on Earth and about 4.9 s on the Moon.

5. If the mass on a spring is made four times larger, what happens to the period?
Answer: T = 2π√(m/k), so the period doubles.

6. A car's shock absorbers are worn out. How does the car behave after going over a bump, and why?
Answer: It bounces several times, because the suspension has become underdamped; good shock absorbers keep it near critical damping.

7. An oscillator has Q = 50. Driven at its natural frequency, roughly how does its amplitude compare with its stretch under a steady force of the same size?
Answer: About 50 times larger, since at resonance the amplitude is Q times the static displacement.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on rotation and angular momentum and the book on vibrations and waves.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 1, chapters 10 and 11 on rotation and angular momentum, and chapter 15 on oscillations, damping and resonance.
- [MIT OpenCourseWare](https://ocw.mit.edu): the introductory classical mechanics course (8.01) and the vibrations and waves course (8.03), with lecture notes and problem sets.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 18 to 21 on rotation and the harmonic oscillator, and chapters 23 and 24 on resonance and transients (read online; link only).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Moment of inertia", "Harmonic oscillator" and "Q factor".
