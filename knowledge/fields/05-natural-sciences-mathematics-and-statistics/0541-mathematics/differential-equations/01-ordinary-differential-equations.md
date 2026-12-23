---
title: Ordinary differential equations
subject: 0541/differential-equations
order: 1
levels: [6]
sources: [active-calculus, wikipedia-en, wikibooks, proofwiki]
further_reading: [mit-ocw]
---
# Ordinary differential equations

A differential equation states a rule for how something changes, and asks what the something must be. Newton's second law says acceleration equals force divided by mass; a population grows in proportion to its size; a capacitor discharges at a rate set by its voltage. Each of these is an **ordinary differential equation** (ODE): an equation linking an unknown function of one variable, usually time, to its derivatives. This lesson builds on the short introduction at the end of the integrals lesson. It covers the vocabulary of ODEs, separable and linear first-order equations, second-order linear equations with constant coefficients, the mechanical oscillator, systems of equations and their behaviour near equilibria, and how computers solve equations that have no formula solution.

## The language of differential equations

The **order** of an ODE is the highest derivative that appears. `y' = 3y` is first order; `m x'' + k x = 0` is second order. An equation is **linear** if the unknown function and its derivatives appear only to the first power and are not multiplied together, as in `y'' + 3y' + 2y = sin t`. Equations such as `y' = y^2` or `θ'' + sin θ = 0` are **nonlinear**.

A **solution** is a function that makes the equation true. To check a proposed solution, just substitute it: `y = e^(3t)` solves `y' = 3y` because both sides equal `3e^(3t)`. Most ODEs have a whole family of solutions, the **general solution**, containing arbitrary constants, one for each order. An **initial value problem** adds conditions at a starting time (the starting value for a first-order equation; the starting value and slope for a second-order one) that pick out one member of the family.

Does an initial value problem always have exactly one solution? The **existence and uniqueness theorem** (Picard–Lindelöf) says yes for `y' = f(t, y)`, `y(t_0) = y_0`, at least for a while near `t_0`, provided `f` and its derivative `∂f/∂y` are continuous near the starting point. When those conditions fail, uniqueness can break: `y' = 3 y^(2/3)` with `y(0) = 0` is solved both by `y = 0` and by `y = t^3`.

Even without a formula, we can see solutions in a **direction field** (slope field). At many points `(t, y)`, draw a short line segment with slope `f(t, y)`. Points where `y' = 0` for all time are **equilibrium solutions**. An equilibrium is **stable** if nearby solutions move towards it and **unstable** if they move away.

## First-order equations: separable and linear

**Separable equations** have the form `dy/dt = g(t) h(y)`. Move every `y` to one side and every `t` to the other, then integrate:

`∫ dy / h(y) = ∫ g(t) dt`

The **logistic equation** for a population `P` with growth rate `r` and carrying capacity `K` is the classic example:

`dP/dt = r P (1 - P/K)`

Small populations grow almost exponentially, but growth slows as `P` approaches `K`. The equilibria are `P = 0` (unstable) and `P = K` (stable). Separating variables and using partial fractions gives

`P(t) = K / (1 + A e^(-rt))`, where `A = (K - P_0)/P_0`

The graph is the S-shaped **logistic curve**, steepest at `P = K/2`.

**Linear first-order equations** have the form

`y' + p(t) y = q(t)`

The trick is an **integrating factor** `μ(t) = e^(∫ p dt)`. Multiplying through by `μ` turns the left side into the derivative of a product, `(μ y)' = μ q`, which can be integrated directly. For `y' + y = t`: `μ = e^t`, so `(e^t y)' = t e^t`. Integrating by parts gives `e^t y = (t - 1) e^t + C`, so

`y = t - 1 + C e^(-t)`

The answer shows a general feature of linear equations: the general solution is **one particular solution** (`t - 1`) **plus the general solution of the homogeneous equation** `y' + y = 0` (`C e^(-t)`). Here the homogeneous part dies away, so every solution approaches the line `y = t - 1` whatever its start.

They describe mixing tanks, charging capacitors and Newton's law of cooling.

## Second-order linear equations with constant coefficients

Many physical laws involve acceleration, so second-order equations are everywhere. The most important class is

`a y'' + b y' + c y = 0`

with constants `a`, `b`, `c`. Guess a solution `y = e^(rt)`. Substituting gives `e^(rt)(a r^2 + b r + c) = 0`, so `r` must solve the **characteristic equation**

`a r^2 + b r + c = 0`

The three cases of a quadratic give three kinds of solution:

| Roots of `a r^2 + b r + c = 0` | General solution |
|---|---|
| Two real roots `r_1 ≠ r_2` | `y = C_1 e^(r_1 t) + C_2 e^(r_2 t)` |
| One repeated root `r` | `y = (C_1 + C_2 t) e^(rt)` |
| Complex roots `α ± iβ` | `y = e^(αt) (C_1 cos βt + C_2 sin βt)` |

The complex case follows from Euler's formula (see the complex numbers lesson): `e^((α + iβ)t) = e^(αt)(cos βt + i sin βt)`, and the real and imaginary parts are both real solutions.

Examples:

- `y'' - 5y' + 6y = 0`: `r^2 - 5r + 6 = (r - 2)(r - 3)`, so `y = C_1 e^(2t) + C_2 e^(3t)`.
- `y'' + 4y' + 4y = 0`: `(r + 2)^2 = 0`, so `y = (C_1 + C_2 t) e^(-2t)`.
- `y'' + 2y' + 5y = 0`: `r = -1 ± 2i`, so `y = e^(-t)(C_1 cos 2t + C_2 sin 2t)`, a decaying oscillation.

**Forced (non-homogeneous) equations** `a y'' + b y' + c y = g(t)` again have solution = particular solution + homogeneous solution. For simple right-hand sides (exponentials, polynomials, sines and cosines) the **method of undetermined coefficients** guesses a particular solution of the same shape. For `y'' + y = 3 e^(2t)`, try `y_p = A e^(2t)`: then `4A + A = 3`, so `A = 3/5`, and the general solution is `y = C_1 cos t + C_2 sin t + (3/5) e^(2t)`. If the guess already solves the homogeneous equation, multiply it by `t`.

## Oscillators

A mass `m` on a spring with stiffness `k`, slowed by a damper with coefficient `c` and pushed by an outside force `F(t)`, obeys

`m x'' + c x' + k x = F(t)`

where `x` is the displacement from equilibrium. The same equation describes small pendulum swings and electrical circuits.

**No damping, no force** (`c = 0`, `F = 0`): the solutions are `x = C_1 cos ω_0 t + C_2 sin ω_0 t`, **simple harmonic motion** with **natural angular frequency** `ω_0 = √(k/m)` and period `2π/ω_0`. A stiffer spring or a lighter mass oscillates faster.

**With damping** (`F = 0`), the characteristic equation `m r^2 + c r + k = 0` has discriminant `c^2 - 4mk`, which sorts the behaviour:

| Case | Condition | Behaviour |
|---|---|---|
| Underdamped | `c^2 < 4mk` | oscillates with shrinking amplitude |
| Critically damped | `c^2 = 4mk` | returns to rest as fast as possible without oscillating |
| Overdamped | `c^2 > 4mk` | creeps back to rest without oscillating |

**Forcing and resonance.** Drive an undamped oscillator with `F(t) = F_0 cos ωt`. If `ω` is far from `ω_0`, the response is a bounded mix of two frequencies. If `ω` is close to `ω_0` the amplitude becomes large, and when `ω = ω_0` exactly the particular solution has the form `t sin ω_0 t`, whose amplitude grows without limit. This is **resonance**. Real systems have some damping, which caps the amplitude, but it can still be very large near `ω_0`. Engineers design structures so that expected forcing frequencies avoid natural frequencies.

## Systems of differential equations

Interacting quantities, such as predators and prey, lead to **systems** such as

`x' = a x + b y`
`y' = c x + d y`

written compactly as `X' = A X`, with `X = (x, y)` and `A` the matrix of coefficients. Any higher-order equation can be turned into a system: for `x'' + 3x' + 2x = 0`, set `v = x'`, giving `x' = v` and `v' = -2x - 3v`. This is how computers handle second-order equations.

For a linear system, look for solutions `X = e^(λt) V`. Substituting gives `A V = λ V`: `λ` must be an **eigenvalue** of `A` and `V` an **eigenvector** (see the vectors and matrices lesson). With two different real eigenvalues,

`X(t) = C_1 e^(λ_1 t) V_1 + C_2 e^(λ_2 t) V_2`

The eigenvalues decide what happens near the equilibrium at the origin:

| Eigenvalues | Picture near the origin |
|---|---|
| Both real and negative | stable node: everything flows in |
| Both real and positive | unstable node: everything flows out |
| Real, opposite signs | saddle: in along one direction, out along another |
| Complex, negative real part | stable spiral |
| Complex, positive real part | unstable spiral |
| Purely imaginary | centre: closed orbits round and round |

**Nonlinear systems** rarely have formula solutions, but the same table applies near each equilibrium after replacing the system by its linear approximation (the **Jacobian matrix** of partial derivatives). The **Lotka–Volterra** predator-prey model, `x' = a x - b x y`, `y' = -c y + d x y` (with `x` prey and `y` predators), has an equilibrium whose linearisation is a centre, and its populations rise and fall in repeating cycles.

## Numerical solution

Most ODEs met in practice have no formula solution, so computers solve them step by step.

**Euler's method**, introduced in the integrals lesson, steps along the tangent line: `y_(n+1) = y_n + h f(t_n, y_n)`. Its global error is roughly proportional to the step size `h` (a **first-order method**), which is too slow for serious work.

**Improved methods** sample the slope at several points within each step and average them:

- **Heun's method** (improved Euler): take a trial Euler step, compute the slope at its end, and use the average of the start and end slopes. Global error about proportional to `h^2`.
- **The classical Runge–Kutta method (RK4)** combines four slope samples:
  - `k_1 = f(t_n, y_n)`
  - `k_2 = f(t_n + h/2, y_n + h k_1/2)`
  - `k_3 = f(t_n + h/2, y_n + h k_2/2)`
  - `k_4 = f(t_n + h, y_n + h k_3)`
  - `y_(n+1) = y_n + (h/6)(k_1 + 2k_2 + 2k_3 + k_4)`

  Its global error is about proportional to `h^4`, so halving the step cuts the error by a factor of about 16.

Modern software uses **adaptive** methods that estimate the error as they go and adjust the step size automatically. Good practice is to repeat with a smaller tolerance and confirm the answer barely changes.

## Worked examples

**Example 1: a mixing tank.** A tank holds 100 L of brine containing 10 kg of salt. Brine with 0.2 kg of salt per litre flows in at 5 L/min, and the well-mixed solution flows out at the same rate. How much salt is in the tank after 20 minutes?

1. Let `S(t)` be the salt in kg. Salt enters at `5 × 0.2 = 1` kg/min. It leaves at `5 × S/100 = S/20` kg/min.
2. So `dS/dt = 1 - S/20`, a linear equation with equilibrium `S = 20` kg (where the tank's concentration matches the inflow).
3. Solution: `S(t) = 20 + C e^(-t/20)`. From `S(0) = 10`, `C = -10`, so `S(t) = 20 - 10 e^(-t/20)`.
4. At `t = 20`: `S = 20 - 10 e^(-1) ≈ 20 - 3.68 = 16.32` kg.

**Example 2: a damped spring.** A 1 kg mass on a spring with `k = 16` N/m is pulled 0.1 m from equilibrium and released from rest.

1. Without damping: `ω_0 = √16 = 4` rad/s, and `x(t) = 0.1 cos 4t`. Period `2π/4 = π/2 ≈ 1.57` s.
2. With a damper `c = 2`: the characteristic equation `r^2 + 2r + 16 = 0` gives `r = -1 ± i√15`. Since `c^2 = 4 < 4mk = 64`, the motion is underdamped: `x(t) = e^(-t)(C_1 cos √15 t + C_2 sin √15 t)`.
3. Initial conditions: `x(0) = C_1 = 0.1`; `x'(0) = -C_1 + √15 C_2 = 0`, so `C_2 = 0.1/√15 ≈ 0.0258`.
4. The oscillation now has period `2π/√15 ≈ 1.62` s, slightly longer than before, and its amplitude shrinks by a factor of `e` every second.

**Example 3: a linear system.** Solve `x' = x + 2y`, `y' = 2x + y` with `x(0) = 3`, `y(0) = 1`.

1. Matrix `A = [[1, 2], [2, 1]]`. Characteristic equation: `(1 - λ)^2 - 4 = 0`, so `λ = 3` or `λ = -1`.
2. Eigenvectors: for `λ = 3`, `(1, 1)`; for `λ = -1`, `(1, -1)`.
3. General solution: `X = C_1 e^(3t) (1, 1) + C_2 e^(-t) (1, -1)`.
4. At `t = 0`: `C_1 + C_2 = 3` and `C_1 - C_2 = 1`, so `C_1 = 2`, `C_2 = 1`.
5. `x(t) = 2e^(3t) + e^(-t)` and `y(t) = 2e^(3t) - e^(-t)`. The eigenvalues have opposite signs, so the origin is a saddle.

**Example 4: one step of RK4.** For `y' = y`, `y(0) = 1`, take one step with `h = 0.1`.

1. `k_1 = 1`; `k_2 = 1 + 0.05 × 1 = 1.05`; `k_3 = 1 + 0.05 × 1.05 = 1.0525`; `k_4 = 1 + 0.1 × 1.0525 = 1.10525`.
2. `y(0.1) ≈ 1 + (0.1/6)(1 + 2.1 + 2.105 + 1.10525) = 1.10517083`.
3. The exact value `e^0.1 ≈ 1.10517092` differs by less than `10^-7`. One Euler step would give 1.1, and one Heun step 1.105.

## Common mistakes

- Forgetting the constant of integration when separating variables, or adding it only at the very end after dividing by something.
- Dividing by `y` when separating variables and losing the equilibrium solution `y = 0`.
- In the repeated-root case, writing `C_1 e^(rt) + C_2 e^(rt)`, which is really only one constant. The second solution is `t e^(rt)`.
- Applying initial conditions to the homogeneous part alone, before adding the particular solution.
- Guessing a particular solution that already solves the homogeneous equation (for example `A cos t` for `y'' + y = cos t`). Multiply the guess by `t`.
- Trusting a numerical answer without checking it with a smaller step or tighter tolerance.

## Key terms

- **Ordinary differential equation**: an equation linking an unknown function of one variable to its derivatives.
- **Linear equation**: one in which the unknown and its derivatives appear only to the first power, not multiplied together.
- **Initial value problem**: an ODE with starting conditions that pick out one solution.
- **Equilibrium solution**: a constant solution; it may be stable or unstable.
- **Separable equation**: one that can be written `dy/dt = g(t) h(y)`.
- **Integrating factor**: the multiplier `e^(∫ p dt)` that makes a linear first-order equation integrable.
- **Characteristic equation**: the polynomial equation for `r` obtained by trying `y = e^(rt)`.
- **Natural frequency**: `ω_0 = √(k/m)`, the frequency of free undamped oscillation.
- **Damping**: a force opposing motion; it may make a system under-, critically or overdamped.
- **Resonance**: large response when the forcing frequency is close to a natural frequency.
- **Runge–Kutta method**: a family of numerical methods that average several slope samples per step; RK4 is the classic one.

## Check yourself

1. Solve `y' = 3y` with `y(0) = 2`.
Answer: `y = 2e^(3t)`.

2. Solve `dy/dx = x/y` with `y(0) = 2`.
Answer: Separate: `y dy = x dx`, so `y^2/2 = x^2/2 + C`. From `y(0) = 2`, `y^2 = x^2 + 4`, and taking the positive root, `y = √(x^2 + 4)`.

3. Find the general solution of `y'' - y' - 2y = 0`.
Answer: `r^2 - r - 2 = (r - 2)(r + 1) = 0`, so `y = C_1 e^(2t) + C_2 e^(-t)`.

4. Find the general solution of `y'' + 9y = 0` and the period of its oscillations.
Answer: `r = ±3i`, so `y = C_1 cos 3t + C_2 sin 3t`, with period `2π/3`.

5. A system has `m = 2`, `c = 4`, `k = 8`. Is it under-, critically or overdamped?
Answer: `c^2 = 16` and `4mk = 64`. Since `16 < 64`, it is underdamped. (The roots of `2r^2 + 4r + 8 = 0` are `-1 ± i√3`.)

6. Use Euler's method with `h = 0.1` to estimate `y(0.2)` for `y' = x + y`, `y(0) = 1`, and compare with the exact solution `y = 2e^x - x - 1`.
Answer: `y(0.1) ≈ 1 + 0.1(0 + 1) = 1.1`; `y(0.2) ≈ 1.1 + 0.1(0.1 + 1.1) = 1.22`. The exact value is `2e^0.2 - 1.2 ≈ 1.2428`, so Euler underestimates by about 0.023.

7. Find and classify the equilibria of the logistic equation `P' = rP(1 - P/K)` with `r, K > 0`.
Answer: `P = 0` and `P = K`. For `0 < P < K`, `P' > 0`; for `P > K`, `P' < 0`. So solutions move away from 0 (unstable) and towards `K` (stable).

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): the differential equations course (18.03), with lecture notes and videos on linear equations, oscillators, systems and numerical methods.
- [Matt Boelkins, Active Calculus](https://activecalculus.org): chapter 7 on differential equations, slope fields, Euler's method, separable equations and population growth.
- [English Wikipedia](https://en.wikipedia.org): articles "Ordinary differential equation", "Logistic function", "Harmonic oscillator", "Resonance", "Lotka–Volterra equations" and "Runge–Kutta methods".
- [Wikibooks](https://en.wikibooks.org): the Ordinary Differential Equations book, including existence and uniqueness of solutions.
- [ProofWiki](https://proofwiki.org): the Picard–Lindelöf theorem and the solution of linear second-order equations with constant coefficients.
