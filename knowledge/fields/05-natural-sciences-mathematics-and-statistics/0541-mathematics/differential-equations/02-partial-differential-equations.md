---
title: Partial differential equations
subject: 0541/differential-equations
order: 2
levels: [6, 7]
sources: [wikipedia-en, wikibooks, proofwiki]
further_reading: [mit-ocw]
---
# Partial differential equations

When a quantity depends on both position and time, its laws of change involve partial derivatives. The temperature along a metal rod, the shape of a vibrating guitar string, the pressure in a sound wave, the electric potential around a charged object and the price of a financial option all obey **partial differential equations** (PDEs). This lesson studies the three classic equations that every scientist and engineer meets: the heat equation, the wave equation and Laplace's equation. It explains what each describes and how they differ, then teaches the main solution technique, separation of variables, and the tool it needs, Fourier series. It assumes ordinary differential equations (the previous lesson) and partial derivatives (the multivariable calculus lesson).

## What a PDE is, and the three classic types

A PDE is an equation for an unknown function of two or more variables, involving its partial derivatives. We write `u(x, t)` for a function of position `x` and time `t`, and use subscripts for derivatives: `u_t = ∂u/∂t`, `u_xx = ∂²u/∂x²`. The three model equations, in one space dimension, are:

| Equation | Formula | Type | Describes |
|---|---|---|---|
| Heat (diffusion) | `u_t = k u_xx` | parabolic | spreading of heat, dye, chemicals |
| Wave | `u_tt = c^2 u_xx` | hyperbolic | strings, sound, light, water waves |
| Laplace | `u_xx + u_yy = 0` | elliptic | steady states, electrostatics, ideal fluid flow |

The type names come from a classification of second-order linear equations `A u_xx + B u_xy + C u_yy + (lower-order terms) = 0` by the sign of `B^2 - 4AC`, echoing the conic sections: negative means **elliptic**, zero means **parabolic**, positive means **hyperbolic**. The type is not just a label. It predicts how solutions behave and which extra conditions make a sensible problem.

All three are **linear**, so the **superposition principle** holds: if `u_1` and `u_2` are solutions, so is any combination `a u_1 + b u_2`. This is the property that makes the methods below work.

A PDE alone has a huge number of solutions. A physical problem adds **boundary conditions** (what happens at the edges, for example the ends of a rod held at fixed temperatures) and, for time-dependent problems, **initial conditions** (the state at `t = 0`). The mathematician Jacques Hadamard called a problem **well-posed** if a solution exists, is unique, and depends continuously on the data, so that small measurement errors cause only small changes in the answer. Choosing the right conditions for each type of equation is part of the art.

## The heat equation

Consider a thin rod, insulated along its sides, with temperature `u(x, t)`. Two physical facts give the equation. First, heat flows from hot to cold at a rate proportional to the temperature gradient (Fourier's law of conduction). Second, energy is conserved: if more heat flows into a small piece of rod than out, its temperature rises. Combining them gives

`u_t = k u_xx`

where `k > 0` is the **thermal diffusivity** of the material. The equation has a clear meaning: `u_xx > 0` means the temperature graph curves upward, so the point is colder than the average of its neighbours, and it warms up. Bumps flatten and dips fill in.

The same equation models any diffusion, such as dye spreading in still water.

Key properties:

- **Smoothing.** Even if the initial temperature has sharp corners or jumps, the solution is perfectly smooth at every later time.
- **Decay to equilibrium.** With fixed end temperatures, the solution settles to a **steady state** where `u_t = 0`, so `u_xx = 0` and `u` is a straight line between the end values.
- **Maximum principle.** The highest temperature over a stretch of time occurs either at the start or at the ends of the rod, never in the interior at a later time. Heat cannot spontaneously concentrate.
- **Infinite speed.** On an infinite rod, a hot spot at `x = 0` produces the solution `u = (1/√(4πkt)) e^(-x^2/(4kt))`, a bell curve that widens over time. It is positive everywhere for every `t > 0`, so in this model the effect is felt everywhere instantly, though very faintly far away.

## The wave equation

For a stretched string with small vertical displacement `u(x, t)`, Newton's second law applied to a small piece (tension pulling on each end, the net pull depending on how the string curves) gives

`u_tt = c^2 u_xx`

where `c = √(T/ρ)`, with `T` the tension and `ρ` the mass per unit length. Here curvature produces acceleration rather than a rate of change, and that one difference changes everything.

On an infinite string, the general solution, found by d'Alembert in the eighteenth century, is

`u(x, t) = F(x - ct) + G(x + ct)`

for any two functions `F` and `G`. `F(x - ct)` is a shape moving right at speed `c` without changing form; `G(x + ct)` moves left. With initial displacement `f(x)` and initial velocity `g(x)`, **d'Alembert's formula** gives

`u(x, t) = [f(x - ct) + f(x + ct)]/2 + (1/(2c)) ∫ from x - ct to x + ct of g(s) ds`

A pluck released from rest splits into two half-height copies travelling in opposite directions.

Compare with the heat equation:

| Property | Heat equation | Wave equation |
|---|---|---|
| Speed of signals | infinite (in the model) | finite, exactly `c` |
| Sharp features | smoothed out instantly | carried along unchanged |
| Energy | dissipates | conserved (without friction) |
| Time reversal | ill-posed | works just as well backwards |

A string of length `L` fixed at both ends vibrates in **normal modes** `sin(nπx/L)`, each oscillating at frequency `f_n = n c / (2L)`. The lowest, `f_1`, is the **fundamental**; the others are whole-number multiples, the **harmonics** or overtones. Their mix gives an instrument its tone.

## Laplace's equation

When a heat problem reaches its steady state in two dimensions, `u_t = 0` and the heat equation `u_t = k(u_xx + u_yy)` becomes

`u_xx + u_yy = 0`, written `∇²u = 0`

This is **Laplace's equation**, and its solutions are called **harmonic functions**. It also describes the electric potential in a region free of charge, the gravitational potential in empty space, and the velocity potential of an ideal fluid. With a source term, `∇²u = f`, it is **Poisson's equation**.

Harmonic functions have two beautiful properties:

- **Mean value property.** The value at any point equals the average of the values on any circle centred there (inside the region).
- **Maximum principle.** A non-constant harmonic function has no maximum or minimum inside the region; extremes occur on the boundary. A steady temperature distribution has no interior hot spots.

The natural problem is the **Dirichlet problem**: given the values of `u` on the boundary of a region, find the harmonic function inside. Initial conditions make no sense here, since there is no time; Laplace's equation is elliptic, and elliptic problems are posed with conditions all around the boundary.

## Separation of variables

Here is the main method for solving these equations on simple domains, shown on the heat equation for a rod of length `L` with both ends held at 0 degrees:

`u_t = k u_xx`, `u(0, t) = u(L, t) = 0`, `u(x, 0) = f(x)`

**Step 1: assume a product.** Look for solutions of the form `u(x, t) = X(x) T(t)`. Substituting gives `X T' = k X'' T`. Divide by `k X T`:

`T'/(k T) = X''/X`

The left side depends only on `t` and the right side only on `x`. The only way they can be equal for all `x` and `t` is for both to equal a constant, which we call `-λ`.

**Step 2: solve two ODEs.** We get `X'' + λ X = 0` and `T' = -λ k T`.

**Step 3: apply the boundary conditions.** We need `X(0) = X(L) = 0` with `X` not identically zero. This is an **eigenvalue problem**, and it has solutions only for special values

`λ_n = (nπ/L)^2`, with `X_n(x) = sin(nπx/L)`, for `n = 1, 2, 3, ...`

Then `T_n(t) = e^(-k (nπ/L)^2 t)`.

**Step 4: superpose.** Each product is a solution, so by linearity so is any sum:

`u(x, t) = Σ b_n e^(-k (nπ/L)^2 t) sin(nπx/L)`

**Step 5: match the initial condition.** At `t = 0` we need `f(x) = Σ b_n sin(nπx/L)`. So the remaining question is whether any reasonable function can be written as a sum of sines, and how to find the coefficients. That is the subject of Fourier series.

The answer reveals the physics. The `n`-th mode decays at a rate proportional to `n^2`, so fine-scale wiggles (large `n`) die out quickly, and after a while only the first, smoothest mode is visible. That is the smoothing property in formula form. For the wave equation, the same steps give `T'' = -c^2 λ T`, so each mode oscillates forever instead of decaying, which is where the normal modes of the string come from.

## Fourier series

Joseph Fourier, studying heat conduction in a book published in 1822, claimed that essentially any function on an interval can be written as a sum of sines and cosines. The claim was controversial at the time and took mathematicians the rest of the century to make precise, but it turned out to be one of the most useful ideas in science.

For a function `f` on `[-π, π]`, the **Fourier series** is

`f(x) ~ a_0/2 + Σ (a_n cos nx + b_n sin nx)`

with coefficients

`a_n = (1/π) ∫ from -π to π of f(x) cos nx dx`, `b_n = (1/π) ∫ from -π to π of f(x) sin nx dx`

Why these formulas? The functions `1, cos x, sin x, cos 2x, sin 2x, ...` are **orthogonal**: the integral over `[-π, π]` of the product of any two different ones is zero. Multiplying the series by `sin mx` and integrating kills every term except the `sin mx` term, which isolates `b_m`. This is the same idea as finding the components of a vector using perpendicular axes, with integrals playing the role of dot products.

Useful facts:

- An **odd** function (`f(-x) = -f(x)`) has only sine terms; an **even** function only cosine terms.
- On `[0, L]`, any function can be expanded as a **Fourier sine series** `Σ b_n sin(nπx/L)` with `b_n = (2/L) ∫ from 0 to L of f(x) sin(nπx/L) dx`. This is exactly what Step 5 above needs.
- **Convergence.** For a piecewise smooth function, the series converges to `f(x)` wherever `f` is continuous, and to the midpoint of the jump where it jumps.
- **Gibbs phenomenon.** Near a jump, partial sums overshoot by about 9% of the jump size, and adding more terms makes the overshoot narrower but not smaller.
- **Parseval's identity**: `(1/π) ∫ from -π to π of f^2 dx = a_0^2/2 + Σ (a_n^2 + b_n^2)`. The total "energy" of the function is shared among its frequencies.

## Worked examples

**Example 1: Fourier series of a square wave.** Let `f(x) = 1` for `0 < x < π` and `f(x) = -1` for `-π < x < 0`.

1. `f` is odd, so all `a_n = 0`.
2. `b_n = (2/π) ∫ from 0 to π of sin nx dx = (2/π)(1 - cos nπ)/n = 2(1 - (-1)^n)/(nπ)`.
3. So `b_n = 4/(nπ)` for odd `n` and 0 for even `n`:
   `f(x) ~ (4/π)(sin x + sin 3x/3 + sin 5x/5 + ...)`
4. At the jump `x = 0` every term is 0, which is the midpoint of -1 and 1, as the convergence theorem predicts. Near the jump the partial sums peak at about 1.179, the Gibbs overshoot.

**Example 2: a cooling rod.** A rod of length `π` with `k = 1` starts at a uniform 100 degrees, and at `t = 0` both ends are plunged into ice at 0 degrees. Find the temperature at the centre at `t = 1`.

1. We need the sine series of the constant 100 on `[0, π]`. From Example 1, `100 = (400/π)(sin x + sin 3x/3 + sin 5x/5 + ...)` on `(0, π)`.
2. With `L = π`, the mode `sin nx` decays like `e^(-n^2 t)`. So
   `u(x, t) = (400/π) Σ over odd n of e^(-n^2 t) sin(nx)/n`
3. At `x = π/2`, `t = 1`: the first term is `(400/π) e^(-1) ≈ 46.84`. The `n = 3` term is `(400/(3π)) e^(-9) sin(3π/2) ≈ -0.005`. Later terms are far smaller.
4. The centre temperature is about 46.83 degrees. After one time unit, only the first mode matters.

**Example 3: Laplace's equation on a square.** Find `u` harmonic on the square `0 ≤ x, y ≤ π` with `u = sin x` on the top edge `y = π` and `u = 0` on the other three edges. Evaluate at the centre.

1. Separate `u = X(x) Y(y)`: `X'' + λX = 0` with `X(0) = X(π) = 0` gives `X = sin nx`, `λ = n^2`, and then `Y'' = n^2 Y` with `Y(0) = 0` gives `Y = sinh(ny)`.
2. The top edge needs only `n = 1`: `u(x, y) = sin x sinh y / sinh π`.
3. At the centre: `u(π/2, π/2) = sinh(π/2)/sinh(π) ≈ 0.199`. The boundary values range from 0 to 1, and as the maximum principle requires, the interior value lies between them.

**Example 4: d'Alembert's formula.** Solve `u_tt = 4 u_xx` on the whole line with `u(x, 0) = e^(-x^2)` and `u_t(x, 0) = 0`. Find `u(2, 1)`.

1. Here `c = 2` and the initial velocity is zero, so `u(x, t) = [e^(-(x - 2t)^2) + e^(-(x + 2t)^2)]/2`.
2. At `x = 2`, `t = 1`: `[e^0 + e^(-16)]/2 ≈ 0.5`. The right-moving half of the bump, travelling at speed 2, has just arrived at `x = 2`.

## Common mistakes

- Forgetting boundary or initial conditions: a PDE alone does not have a unique solution.
- Choosing the wrong sign for the separation constant. With zero end values, only negative `X''/X` gives non-zero solutions; check all three cases if unsure.
- Dropping the factor `2/L` (or `1/π`) in Fourier coefficient formulas, or integrating over the wrong interval.
- Expecting a Fourier series to equal the function at a jump. It converges to the midpoint.
- Thinking more terms remove the Gibbs overshoot. The overshoot moves closer to the jump but stays at about 9% of the jump.
- Using superposition on a nonlinear equation. It only works for linear equations.

## Key terms

- **Partial differential equation**: an equation for a function of several variables involving its partial derivatives.
- **Heat (diffusion) equation**: `u_t = k u_xx`, a parabolic equation describing diffusion.
- **Wave equation**: `u_tt = c^2 u_xx`, a hyperbolic equation describing waves with speed `c`.
- **Laplace's equation**: `∇²u = 0`, an elliptic equation describing steady states; its solutions are harmonic functions.
- **Well-posed problem**: one with a unique solution that depends continuously on the data.
- **Superposition principle**: sums of solutions of a linear homogeneous equation are again solutions.
- **Separation of variables**: seeking solutions as products of functions of one variable each.
- **Eigenvalue problem**: finding the values of `λ` for which `X'' + λX = 0` has non-zero solutions meeting the boundary conditions.
- **Normal mode**: a single separated solution, oscillating or decaying at its own rate.
- **Fourier series**: an expansion of a function as a sum of sines and cosines.
- **Gibbs phenomenon**: the persistent overshoot of Fourier partial sums near a jump.

## Check yourself

1. Classify `u_xx + 4u_xy + u_yy = 0`.
Answer: `B^2 - 4AC = 16 - 4 = 12 > 0`, so it is hyperbolic.

2. Check that `u = e^(-4t) sin 2x` solves `u_t = u_xx`.
Answer: `u_t = -4 e^(-4t) sin 2x` and `u_xx = -4 e^(-4t) sin 2x`. They are equal.

3. A rod on `[0, 1]` has its ends held at 0 and 100 degrees. What is its steady-state temperature?
Answer: In the steady state `u_xx = 0`, so `u` is linear: `u(x) = 100x`.

4. Find the Fourier series of `f(x) = x` on `(-π, π)`.
Answer: `f` is odd, so only sines. `b_n = (1/π) ∫ x sin nx dx = 2(-1)^(n+1)/n`, giving `x ~ 2(sin x - sin 2x/2 + sin 3x/3 - ...)`.

5. Use Parseval's identity with the series in question 4 to find `Σ 1/n^2`.
Answer: `(1/π) ∫ from -π to π of x^2 dx = 2π^2/3`, and `Σ b_n^2 = 4 Σ 1/n^2`. So `Σ 1/n^2 = π^2/6`.

6. A string 0.5 m long carries waves at speed 440 m/s. What are its first three frequencies?
Answer: `f_n = n c/(2L) = n × 440 Hz`: 440 Hz, 880 Hz and 1320 Hz.

7. In the heat equation solution on `[0, π]` with `k = 1`, how much faster does the `sin 3x` mode decay than the `sin x` mode?
Answer: The rates are `n^2`: 9 versus 1, so it decays 9 times as fast (its exponent is `-9t` against `-t`).

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): the differential equations course (18.03) for Fourier series and the heat and wave equations, and the introductory partial differential equations course (18.303) for going further.
- [English Wikipedia](https://en.wikipedia.org): articles "Heat equation", "Wave equation", "Laplace's equation", "Separation of variables", "Fourier series", "Gibbs phenomenon" and "Well-posed problem".
- [Wikibooks](https://en.wikibooks.org): the Partial Differential Equations book, which goes on to more advanced theory, and the Calculus book's short chapter on partial differential equations.
- [ProofWiki](https://proofwiki.org): derivations of the Fourier coefficient formulas, Parseval's theorem and the Basel problem.
