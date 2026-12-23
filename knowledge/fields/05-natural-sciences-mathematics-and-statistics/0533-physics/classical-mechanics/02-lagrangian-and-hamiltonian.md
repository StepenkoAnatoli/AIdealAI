---
title: Lagrangian and Hamiltonian Mechanics
subject: 0533/classical-mechanics
order: 2
levels: [6, 7]
sources: [light-and-matter, wikipedia-en]
further_reading: [mit-ocw, feynman-lectures]
---
# Lagrangian and Hamiltonian Mechanics

Newton's laws work with forces and vectors, which becomes awkward when a bead slides on a curved wire, a pendulum hangs from a moving cart or many parts are linked together. In the late eighteenth and nineteenth centuries, Lagrange, Hamilton and others reformulated mechanics around energy and a single number called the action. The new forms predict exactly the same motion as Newton's laws, but they handle constraints effortlessly, reveal why conservation laws exist, and supply the language in which quantum mechanics, field theory and the study of chaos are written. This lesson assumes calculus, including partial derivatives, and the Newtonian mechanics of a first university course.

## Generalised coordinates and constraints

To describe a system we need enough numbers to fix the position of every part. A free particle in space needs three. A simple pendulum, though made of a bob in three-dimensional space, needs only one: the angle θ of the string, because the string keeps the bob on a circle in a vertical plane. The number of independent quantities needed is the number of **degrees of freedom**, and any set of quantities that does the job is a set of **generalised coordinates**, usually written q₁, q₂, …, qₙ.

Generalised coordinates need not be lengths. They can be angles, distances along a curve, or any convenient combination. Their time derivatives q̇ᵢ are the **generalised velocities**.

The conditions that cut down the degrees of freedom are **constraints**: the string's fixed length, a bead confined to a wire, a wheel that rolls without slipping. In Newton's approach, constraints act through forces (tension, normal reaction) whose sizes are unknown until the problem is solved. A great advantage of the Lagrangian approach is that, by choosing coordinates that automatically respect the constraints, those forces never need to be found, provided they do no work.

## The principle of least action

Define the **Lagrangian** of a system as its kinetic energy minus its potential energy:

`L(q, q̇, t) = T − V`

For any imagined path q(t) that the system might follow between a starting configuration at time t₁ and a final one at time t₂, define the **action**:

`S = ∫ L dt` (from t₁ to t₂)

The action is a single number for each whole path. **Hamilton's principle** states that the path the system actually follows is one for which the action is **stationary**: changing the path slightly, while keeping the end points fixed, does not change S to first order. It is often called the principle of least action, because for short enough paths the stationary value is a minimum, but in general it can be a saddle point, so "stationary action" is the more accurate name.

The idea has a long history. Maupertuis proposed a principle of least action in the 1740s, Euler and Lagrange developed the mathematics (the **calculus of variations**), Lagrange's Mécanique analytique of 1788 built mechanics on it without a single diagram, and William Rowan Hamilton gave the modern form in the 1830s.

Why should nature minimise anything? A good way to see it is through optics and quantum mechanics. Fermat's principle says light takes the path of stationary travel time, and that follows from waves interfering: paths near the stationary one arrive nearly in phase and reinforce, while others cancel. Feynman showed that quantum mechanics works the same way, with every path contributing a phase proportional to its action. For large objects the action is enormous compared with Planck's constant, so only paths very close to the stationary one survive, and classical mechanics emerges.

## The Euler–Lagrange equations

The calculus of variations turns "S is stationary" into a differential equation for each coordinate:

`d/dt ( ∂L/∂q̇ᵢ ) − ∂L/∂qᵢ = 0`

These are the **Euler–Lagrange equations**, also called Lagrange's equations. They are the equations of motion.

To check that they agree with Newton, take a particle of mass m on a line with potential V(x). Then L = ½mẋ² − V(x), so ∂L/∂ẋ = mẋ and ∂L/∂x = −dV/dx. The equation gives d(mẋ)/dt + dV/dx = 0, that is, mẍ = −dV/dx = F. Newton's second law comes back.

The general recipe is always the same:

1. Choose generalised coordinates that respect the constraints.
2. Write T and V in terms of them and their velocities.
3. Form L = T − V.
4. Apply the Euler–Lagrange equation once for each coordinate.

Two quantities appear repeatedly. The **generalised momentum** conjugate to qᵢ is pᵢ = ∂L/∂q̇ᵢ. For a Cartesian coordinate it is the ordinary momentum mẋ; for an angle it is usually an angular momentum. The **generalised force** is ∂L/∂qᵢ. In this language Lagrange's equation reads dpᵢ/dt = ∂L/∂qᵢ, which looks just like Newton's "rate of change of momentum equals force".

The method also handles cases Newton's form makes messy. In rotating or accelerating frames, or in polar coordinates, the "fictitious" centrifugal and Coriolis terms appear automatically from the kinetic energy, with no need to reason about them separately.

## Symmetry and conservation: Noether's theorem

Suppose the Lagrangian does not depend on some coordinate q at all; only its velocity q̇ appears. Such a coordinate is called **cyclic** or **ignorable**. Then ∂L/∂q = 0 and Lagrange's equation says d/dt(∂L/∂q̇) = 0: the conjugate momentum is conserved.

That simple observation is a special case of a deep result proved by Emmy Noether and published in 1918. In outline, **Noether's theorem** says that every continuous symmetry of the action corresponds to a conserved quantity:

| Symmetry: the laws do not change if you… | Conserved quantity |
|---|---|
| shift everything in space | linear momentum |
| rotate everything about an axis | angular momentum about that axis |
| shift the starting time | energy |
| change the phase of a quantum field (a more abstract symmetry) | electric charge |

So momentum is conserved because space is the same everywhere, and energy is conserved because the laws of physics do not change with time. Conservation laws stop being lucky facts and become consequences of symmetry. This way of thinking now guides much of modern physics: the theories of the fundamental forces are built by first deciding which symmetries they must have.

A word of caution: the time-shift symmetry gives a conserved energy only when L has no explicit dependence on time. A system pushed by an outside force that changes with time, such as a driven oscillator, does not conserve its own energy.

## The Hamiltonian and Hamilton's equations

Lagrange's equations are second-order differential equations in n coordinates. Hamilton recast them as 2n first-order equations by treating the momenta pᵢ as independent variables on the same footing as the coordinates. Define the **Hamiltonian**:

`H(q, p, t) = Σ pᵢ q̇ᵢ − L`

with every q̇ᵢ rewritten in terms of the p's. (This change of variables is called a Legendre transformation.) For most everyday systems, where the kinetic energy is quadratic in the velocities and the potential depends only on position, H turns out to be simply the total energy, T + V, written in terms of positions and momenta.

The equations of motion become **Hamilton's equations**:

`dqᵢ/dt = ∂H/∂pᵢ`    and    `dpᵢ/dt = −∂H/∂qᵢ`

For a particle on a line, H = p²/(2m) + V(x). The first equation gives ẋ = p/m, the definition of momentum; the second gives ṗ = −dV/dx, Newton's second law. Also, if H has no explicit time dependence, dH/dt = 0 along the motion: energy is conserved.

Hamilton's form looks like extra bookkeeping for simple problems, but its symmetric structure pays off. It underlies statistical mechanics, where one counts states in terms of positions and momenta; it carries over almost directly to quantum mechanics, where the Hamiltonian becomes the operator in the Schrödinger equation; and it is the natural setting for studying long-term behaviour and chaos.

## Phase space

The state of a system at one instant is fully fixed by all its coordinates and momenta. The 2n-dimensional space of all (q, p) is called **phase space**, and each point in it is one complete state. Hamilton's equations give a velocity at every point, so the motion is a flow, and through each point passes exactly one trajectory. Two different trajectories can never cross, because a state determines its own future uniquely.

For a harmonic oscillator, H = p²/(2m) + ½mω²x². Each fixed energy E is an **ellipse** in the (x, p) plane, with semi-axes √(2E/(mω²)) and √(2mE), and the state goes round it once per period. The area enclosed is π × √(2E/(mω²)) × √(2mE) = 2πE/ω. A simple pendulum gives closed loops for small energies (swinging), wavy open curves for large energies (going over the top), and a special boundary curve called the **separatrix** between them.

**Liouville's theorem** says that the Hamiltonian flow preserves volume in phase space: a cloud of starting states may stretch and fold, but the region it fills keeps the same volume. This is the starting point of classical statistical mechanics. When friction is present the system is no longer Hamiltonian, and phase-space volumes shrink as trajectories spiral into attractors.

## Chaos in outline

Newton's and Hamilton's equations are **deterministic**: the present state fixes the future exactly. For a long time this was taken to mean the future is, in principle, predictable. Systems with one degree of freedom, or with enough conserved quantities (called **integrable** systems, such as a single planet orbiting a star), are indeed regular: their motion is periodic or nearly so.

But most systems are not integrable. Henri Poincaré, studying the problem of three bodies moving under gravity around 1890, found that their motion can be extraordinarily tangled. In the early 1960s the meteorologist Edward Lorenz noticed that a simple computer weather model, restarted from numbers rounded to three decimal places, soon produced a completely different forecast; his 1963 paper on a stripped-down model of convection made the effect famous. These are examples of **deterministic chaos**.

The hallmark of chaos is **sensitive dependence on initial conditions**. Two trajectories that start a tiny distance δ₀ apart separate, on average, roughly exponentially:

`δ(t) ≈ δ₀ e^(λt)`

where λ, the largest **Lyapunov exponent**, is positive for chaotic motion. The consequence is a **prediction horizon**. Since the error grows exponentially, making the starting measurement a thousand times more precise buys only a fixed extra time, ln(1000)/λ, about 6.9/λ, before the prediction fails. Long-range weather forecasts run into exactly this limit.

Chaos is not randomness. The equations contain no chance, the motion stays on well-defined structures in phase space, and short-term prediction works well. A double pendulum (one pendulum hanging from the end of another) is the classic tabletop example: for small swings it behaves regularly, but at higher energies its motion becomes chaotic. In a typical Hamiltonian system, regular and chaotic regions coexist in phase space, and which one you see depends on where you start. Chaos is also why the long-term orbits of the planets can be computed reliably only for a limited span of time, even though the forces are known precisely.

## Worked examples

**Example 1: the simple pendulum.** A bob of mass m hangs on a light rod of length l. Find the equation of motion using θ as the coordinate.

1. The bob moves on a circle of radius l, so its speed is lθ̇ and T = ½ml²θ̇².
2. Its height below the pivot is l cos θ, so V = −mgl cos θ.
3. L = ½ml²θ̇² + mgl cos θ.
4. ∂L/∂θ̇ = ml²θ̇, so d/dt(∂L/∂θ̇) = ml²θ̈. And ∂L/∂θ = −mgl sin θ.
5. Euler–Lagrange: ml²θ̈ + mgl sin θ = 0, so θ̈ = −(g/l) sin θ.
6. For small angles sin θ ≈ θ, giving simple harmonic motion with ω = √(g/l). The rod's tension never appeared.

**Example 2: the Atwood machine.** Masses m₁ = 3.0 kg and m₂ = 2.0 kg hang on either side of a light, frictionless pulley. Find the acceleration and the tension. Use g = 9.81 m/s².

1. One coordinate is enough: let x be the distance m₁ has descended; m₂ rises by the same amount.
2. T = ½(m₁ + m₂)ẋ². Taking heights relative to the start, V = −m₁gx + m₂gx.
3. L = ½(m₁ + m₂)ẋ² + (m₁ − m₂)gx.
4. Euler–Lagrange: (m₁ + m₂)ẍ − (m₁ − m₂)g = 0, so ẍ = (m₁ − m₂)g/(m₁ + m₂).
5. ẍ = (1.0 × 9.81)/5.0 = 1.96 m/s².
6. The tension was not needed. If wanted, apply Newton's law to m₂ alone: T − m₂g = m₂ẍ, so T = 2.0 × (9.81 + 1.96) = 23.5 N, the same as the standard result 2m₁m₂g/(m₁ + m₂).

**Example 3: a conserved quantity from symmetry.** A particle moves in a plane under a central potential V(r), using polar coordinates (r, φ).

1. T = ½m(ṙ² + r²φ̇²), so L = ½m(ṙ² + r²φ̇²) − V(r).
2. φ does not appear in L: it is cyclic, reflecting rotational symmetry.
3. So p_φ = ∂L/∂φ̇ = mr²φ̇ is conserved. That is the angular momentum, and its conservation gives Kepler's law of equal areas.
4. The r equation is mr̈ − mrφ̇² + dV/dr = 0. The term mrφ̇² is the centrifugal term, appearing automatically.

**Example 4: Hamilton's equations for an oscillator.** Take H = p²/(2m) + ½kx².

1. ẋ = ∂H/∂p = p/m.
2. ṗ = −∂H/∂x = −kx.
3. Combining: mẍ = −kx, simple harmonic motion with ω = √(k/m), as expected.
4. The phase-space orbit at energy E encloses area 2πE/ω; doubling the energy doubles the area.

**Example 5: the prediction horizon.** A chaotic system has a Lyapunov exponent λ = 1 per day. The initial state is known to within 10⁻¹⁰ of the size at which predictions become useless. How long can it be forecast?

1. The error reaches 1 when 10⁻¹⁰ e^(λt) = 1, so t = ln(10¹⁰)/λ = 23.0 days.
2. Improving the measurement a thousandfold adds only ln(1000) = 6.9 days.

## Common mistakes

- Writing L = T + V. The Lagrangian is T − V; the Hamiltonian is usually T + V.
- Forgetting that the time derivative in d/dt(∂L/∂q̇) is a total derivative, which acts on q and q̇ through their time dependence.
- Assuming generalised momentum is always mv. For an angular coordinate it is an angular momentum, and in a magnetic field it includes an extra term from the field.
- Saying the action is always a minimum. It is stationary; it may be a saddle point.
- Assuming the Hamiltonian always equals the total energy, or is always conserved. Both can fail when constraints or forces depend on time.
- Equating chaos with randomness. Chaotic systems are deterministic; they are unpredictable in the long run because tiny uncertainties grow exponentially.

## Key terms

- **Degrees of freedom**: the number of independent quantities needed to specify a system's configuration.
- **Generalised coordinates**: any set of independent quantities that fixes the configuration.
- **Lagrangian**: L = T − V, written in generalised coordinates and velocities.
- **Action**: the time integral of the Lagrangian along a path.
- **Hamilton's principle**: the actual path makes the action stationary.
- **Euler–Lagrange equations**: d/dt(∂L/∂q̇) − ∂L/∂q = 0, the equations of motion.
- **Generalised momentum**: p = ∂L/∂q̇.
- **Cyclic coordinate**: a coordinate absent from L, whose conjugate momentum is conserved.
- **Noether's theorem**: each continuous symmetry of the action gives a conserved quantity.
- **Hamiltonian**: H = Σpq̇ − L, usually the total energy in terms of positions and momenta.
- **Phase space**: the space of all coordinates and momenta; each point is a complete state.
- **Lyapunov exponent**: the average exponential rate at which nearby trajectories separate.
- **Deterministic chaos**: irregular, unpredictable-in-practice motion of a deterministic system.

## Check yourself

1. How many degrees of freedom does a bead sliding on a fixed circular hoop have?
Answer: One; its angle around the hoop fixes its position.

2. For a free particle in three dimensions, L = ½m(ẋ² + ẏ² + ż²). What is conserved, and which symmetry is responsible?
Answer: All three momentum components, because x, y and z are cyclic; the symmetry is invariance under shifts in space.

3. Apply the Euler–Lagrange equation to L = ½mẏ² − mgy for a falling body.
Answer: mÿ + mg = 0, so ÿ = −g.

4. A Lagrangian depends explicitly on time. What conserved quantity may be lost?
Answer: Energy (the Hamiltonian), since energy conservation comes from symmetry under shifts in time.

5. Why can two trajectories in phase space never cross?
Answer: Each point is a complete state, and Hamilton's equations give it a unique future, so two trajectories through one point would be the same trajectory.

6. For a pendulum, what is the separatrix?
Answer: The phase-space curve dividing back-and-forth swinging from motion over the top, at the energy needed to just reach the top.

7. A chaotic system has λ = 0.5 per hour. By how much does the forecast horizon grow if the initial error is made 100 times smaller?
Answer: By ln(100)/0.5 = 4.6/0.5, about 9.2 hours.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the volume on conservation laws, for energy, momentum and angular momentum as a Newtonian background to this lesson.
- [MIT OpenCourseWare](https://ocw.mit.edu): the classical mechanics course 8.09 and the nonlinear dynamics course 12.006J, with notes on Lagrangians, Hamiltonians and chaos.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume II, chapter 19, "The Principle of Least Action" (read online; link only).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Lagrangian mechanics", "Noether's theorem", "Hamiltonian mechanics" and "Chaos theory".
