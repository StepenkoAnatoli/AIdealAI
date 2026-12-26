---
title: Multivariable calculus
subject: 0541/calculus
order: 4
levels: [6]
sources: [active-calculus, wikipedia-en, wikibooks, proofwiki]
further_reading: [mit-ocw]
---
# Multivariable calculus

Most quantities in the real world depend on more than one thing. The temperature in a room depends on three position coordinates and on time; the profit of a firm depends on several prices; the pressure of a gas depends on its volume and its temperature. Multivariable calculus extends derivatives and integrals to such functions. This lesson covers partial derivatives, the gradient and the multivariable chain rule, finding maxima and minima, double and triple integrals, vector fields with their divergence and curl, and finally the great integral theorems of Green, Stokes and Gauss, which tie the whole subject together and underpin physics from fluid flow to electromagnetism. It assumes single-variable calculus and basic vectors (dot and cross products).

## Functions of several variables and partial derivatives

A function of two variables, `z = f(x, y)`, assigns a number to each point of the plane. Its graph is a surface in three dimensions. A useful way to draw it on paper is with **level curves** (contour lines), the curves where `f(x, y)` equals a constant, as on a hiking map. For `f(x, y) = x^2 + y^2` the level curves are circles centred at the origin and the graph is a bowl.

To differentiate, we let one variable change and hold the others fixed. The **partial derivative** with respect to `x` is

`∂f/∂x = lim (h -> 0) [f(x + h, y) - f(x, y)] / h`

and similarly for `y`. It is written `∂f/∂x` or `f_x`. In practice you differentiate in the usual way, treating the other variables as constants. For `f(x, y) = x^2 y + 3x y^3`:

- `f_x = 2xy + 3y^3` (treat `y` as a constant)
- `f_y = x^2 + 9xy^2` (treat `x` as a constant)

Geometrically, `f_x` is the slope of the surface as you walk in the `x` direction.

Second partial derivatives come in four kinds: `f_xx`, `f_yy` and the mixed `f_xy` and `f_yx`. For the example, `f_xy = 2x + 9y^2` and `f_yx = 2x + 9y^2`. They agree, and this is no accident: **Clairaut's theorem** (also called Schwarz's theorem) says the mixed partials are equal whenever they are continuous.

Near a point `(a, b)`, a smooth function is well approximated by its **tangent plane**:

`f(x, y) ≈ f(a, b) + f_x(a, b)(x - a) + f_y(a, b)(y - b)`

This **linear approximation** is the two-variable version of the tangent line and is used constantly in error estimates.

## The gradient and directional derivatives

Collect the partial derivatives into a vector, the **gradient**:

`∇f = (f_x, f_y)` (or `(f_x, f_y, f_z)` in three variables)

The gradient is the key object of multivariable differential calculus. The rate of change of `f` in the direction of a unit vector `u` is the **directional derivative**

`D_u f = ∇f · u`

Since a dot product equals `|∇f| |u| cos θ`, this is largest when `u` points the same way as `∇f`. Three facts follow:

- The gradient points in the direction of **steepest ascent**.
- Its length `|∇f|` is the maximum rate of increase.
- The gradient is perpendicular to the level curves (or level surfaces), because moving along a level curve does not change `f`.

These facts power the method of **gradient descent**, which minimises a function by repeatedly stepping a little in the direction `-∇f`.

## The chain rule

If `z = f(x, y)` and both `x` and `y` depend on `t`, the change in `z` collects contributions from both paths:

`dz/dt = f_x dx/dt + f_y dy/dt`

In vector form this is `dz/dt = ∇f · r'(t)`, where `r(t) = (x(t), y(t))` is the path. If `x` and `y` depend on two variables `s` and `t`, the same pattern gives `∂z/∂s = f_x ∂x/∂s + f_y ∂y/∂s`, and similarly for `t`. A tree diagram, with `z` at the top, `x` and `y` in the middle and `s`, `t` at the bottom, helps you list every path: multiply along each path and add the paths.

## Maxima and minima

At a smooth local maximum or minimum the surface is flat, so `∇f = 0`. Such points are **critical points**. As in one variable, not every critical point is an extreme: the surface may rise in one direction and fall in another, like a horse's saddle or a mountain pass. That is a **saddle point**.

The **second derivative test** classifies critical points using

`D = f_xx f_yy - (f_xy)^2`

| Condition at the critical point | Conclusion |
|---|---|
| `D > 0` and `f_xx > 0` | local minimum |
| `D > 0` and `f_xx < 0` | local maximum |
| `D < 0` | saddle point |
| `D = 0` | test is inconclusive |

To find the largest or smallest value of `f` subject to a constraint `g(x, y) = c`, the method of **Lagrange multipliers** solves `∇f = λ ∇g` together with the constraint. The idea: at the best point, the level curve of `f` just touches the constraint curve, so their gradients are parallel.

## Double and triple integrals

A **double integral** `∬_R f(x, y) dA` adds up `f` over a region `R` of the plane. As in one variable it is a limit of sums, now over small rectangles of area `ΔA`. If `f ≥ 0` it is the volume under the surface; with `f = 1` it is the area of `R`; with `f` a density it is a mass.

We compute double integrals as **iterated integrals**, integrating in one variable at a time. Over a rectangle `a ≤ x ≤ b`, `c ≤ y ≤ d`:

`∬_R f dA = ∫ from a to b [ ∫ from c to d f(x, y) dy ] dx`

**Fubini's theorem** says the order can be swapped for reasonable (for example continuous) functions. For non-rectangular regions the inner limits depend on the outer variable: over the triangle with `0 ≤ x ≤ 1`, `0 ≤ y ≤ x`, the inner integral in `y` runs from 0 to `x`. Drawing the region is the most important step.

**Polar coordinates** suit circles and discs. With `x = r cos θ`, `y = r sin θ`, the small area element becomes

`dA = r dr dθ`

The extra factor `r` appears because a small polar "rectangle" gets wider the further it is from the origin. Polar coordinates also give the famous result `∫ from -infinity to infinity of e^(-x^2) dx = √π`.

**Triple integrals** `∭_E f dV` work the same way over solid regions, with three nested integrals. Two coordinate systems help:

- **Cylindrical**: `(r, θ, z)` with `dV = r dz dr dθ`.
- **Spherical**: `(ρ, φ, θ)`, where `ρ` is distance from the origin and `φ` the angle from the positive `z`-axis, with `dV = ρ^2 sin φ dρ dφ dθ`.

These extra factors are examples of the **Jacobian**, the general scale factor for any change of variables.

## Vector fields, divergence and curl

A **vector field** assigns a vector to each point: wind velocity on a weather map, the gravitational field around the Earth, the electric field around a charge. In two dimensions we write `F = (P(x, y), Q(x, y))`; in three, `F = (P, Q, R)`.

The **line integral** `∫_C F · dr` adds up the component of `F` along a curve `C`. If `F` is a force, it is the **work** done moving along `C`. To compute it, parametrise the curve as `r(t)` for `a ≤ t ≤ b` and evaluate `∫ from a to b of F(r(t)) · r'(t) dt`.

A field is **conservative** if it is the gradient of some **potential function** `φ`, that is `F = ∇φ`. Then the line integral depends only on the endpoints:

`∫_C ∇φ · dr = φ(end) - φ(start)`

This is the Fundamental Theorem of Calculus for line integrals. Gravity is conservative, which is why potential energy makes sense. In the plane, on a region without holes, `F = (P, Q)` is conservative exactly when `∂Q/∂x = ∂P/∂y`.

Two derivatives measure the local behaviour of a field, both written with the "del" operator `∇ = (∂/∂x, ∂/∂y, ∂/∂z)`:

- **Divergence**: `div F = ∇ · F = P_x + Q_y + R_z`, a number. It measures how much the field spreads out from a point, like a source (positive) or a sink (negative).
- **Curl**: `curl F = ∇ × F = (R_y - Q_z, P_z - R_x, Q_x - P_y)`, a vector. It measures local rotation: a tiny paddle wheel placed in the flow spins about the curl's direction, at a rate proportional to its size.

Examples: the field `F = (x, y, z)` points straight outwards and has divergence 3 and curl 0. The field `F = (-y, x, 0)` circles the `z`-axis and has divergence 0 and curl `(0, 0, 2)`.

## Green's, Stokes' and the divergence theorems in outline

The Fundamental Theorem of Calculus says that integrating a derivative over an interval gives the values at the boundary. The three big theorems of vector calculus say the same thing in higher dimensions.

**Green's theorem** (in the plane). For a region `D` whose boundary `C` is traversed anticlockwise,

`∮_C (P dx + Q dy) = ∬_D (Q_x - P_y) dA`

The circulation around the edge equals the total "spin" inside. A neat consequence: taking `P = -y/2`, `Q = x/2` gives `Q_x - P_y = 1`, so the area of `D` is `(1/2) ∮ (x dy - y dx)`.

**Stokes' theorem** lifts Green's theorem to a curved surface `S` in space with boundary curve `C`:

`∮_C F · dr = ∬_S (curl F) · n dS`

where `n` is a unit normal, oriented to match the direction around `C` by the right-hand rule. The circulation around the rim equals the flux of curl through any surface spanning it.

**The divergence theorem** (Gauss's theorem) relates a closed surface `S` bounding a solid `E` to the inside:

`∯_S F · n dS = ∭_E div F dV`

The net outward flow through the surface equals the total source strength inside. This theorem turns Maxwell's equations of electromagnetism from integral form to differential form and back, and it expresses conservation laws: what flows out of a region must come from sources within it.

| Theorem | Boundary side | Interior side |
|---|---|---|
| FTC | `f(b) - f(a)` | `∫ f' dx` on `[a, b]` |
| Line integrals | `φ(end) - φ(start)` | `∫ ∇φ · dr` along a curve |
| Green | circulation round a plane curve | `∬ (Q_x - P_y) dA` |
| Stokes | circulation round a space curve | flux of curl through a surface |
| Divergence | flux out of a closed surface | `∭ div F dV` |

## Worked examples

**Example 1: gradient and directional derivative.** For `f(x, y) = x^2 y + 3x y^3` at `(1, 2)`:

1. `f_x = 2xy + 3y^3 = 4 + 24 = 28`; `f_y = x^2 + 9xy^2 = 1 + 36 = 37`. So `∇f(1, 2) = (28, 37)`.
2. Direction `u = (0.6, -0.8)` (a unit vector, since `0.36 + 0.64 = 1`): `D_u f = 28 × 0.6 + 37 × (-0.8) = 16.8 - 29.6 = -12.8`. The function decreases in that direction.
3. Maximum rate of increase: `|∇f| = √(28^2 + 37^2) = √2153 ≈ 46.4`, in the direction of `(28, 37)`.

**Example 2: the chain rule.** The temperature on a plate is `T = 100 - x^2 - 2y^2`. An ant walks around the unit circle, `x = cos t`, `y = sin t`. How fast does its temperature change at `t = π/4`?

1. `T_x = -2x`, `T_y = -4y`, `dx/dt = -sin t`, `dy/dt = cos t`.
2. `dT/dt = (-2x)(-sin t) + (-4y)(cos t) = 2 cos t sin t - 4 sin t cos t = -2 sin t cos t = -sin 2t`.
3. At `t = π/4`: `dT/dt = -sin(π/2) = -1` degree per unit time.

**Example 3: classifying critical points.** For `f(x, y) = x^3 - 3x + y^2`:

1. `f_x = 3x^2 - 3 = 0` gives `x = ±1`; `f_y = 2y = 0` gives `y = 0`. Critical points `(1, 0)` and `(-1, 0)`.
2. `f_xx = 6x`, `f_yy = 2`, `f_xy = 0`, so `D = 12x`.
3. At `(1, 0)`: `D = 12 > 0` and `f_xx = 6 > 0`, a local minimum.
4. At `(-1, 0)`: `D = -12 < 0`, a saddle point.

**Example 4: a double integral both ways.** Integrate `f(x, y) = xy` over the triangle `0 ≤ y ≤ x ≤ 1`.

1. Order `dy dx`: inner `∫ from 0 to x of xy dy = x · x^2/2 = x^3/2`; outer `∫ from 0 to 1 of x^3/2 dx = 1/8`.
2. Order `dx dy`: for fixed `y`, `x` runs from `y` to 1. Inner `∫ from y to 1 of xy dx = y (1 - y^2)/2`; outer `∫ from 0 to 1 of (y - y^3)/2 dy = (1/2)(1/2 - 1/4) = 1/8`.
3. Both orders agree, as Fubini's theorem promises.

**Example 5: Green's theorem for area.** Find the area of the ellipse `x = 3 cos t`, `y = 2 sin t`.

1. Area `= (1/2) ∮ (x dy - y dx)`, with `dx = -3 sin t dt` and `dy = 2 cos t dt`.
2. `x dy - y dx = (3 cos t)(2 cos t) + (2 sin t)(3 sin t) = 6` (using `cos^2 + sin^2 = 1`).
3. Area `= (1/2) ∫ from 0 to 2π of 6 dt = 6π`, matching the formula `πab` with `a = 3`, `b = 2`.

## Common mistakes

- Forgetting which variables are held constant in a partial derivative, especially after a substitution.
- Using a non-unit direction vector in `D_u f = ∇f · u`. Divide by its length first.
- Assuming `∇f = 0` means a maximum or minimum. It may be a saddle; use the second derivative test.
- Forgetting the factor `r` in `dA = r dr dθ`, or `ρ^2 sin φ` in spherical coordinates.
- Putting constant limits on an inner integral over a non-rectangular region. The inner limits usually depend on the outer variable.
- Mixing up divergence (a scalar) and curl (a vector).
- Ignoring orientation in Green's and Stokes' theorems. Reversing the direction around the curve flips the sign.

## Key terms

- **Partial derivative**: the rate of change of a multivariable function in one variable, others held fixed.
- **Gradient**: the vector `∇f` of partial derivatives; it points in the direction of steepest ascent.
- **Directional derivative**: `D_u f = ∇f · u`, the rate of change in the direction of a unit vector `u`.
- **Critical point**: a point where `∇f = 0` (or does not exist).
- **Double integral**: the integral of a function over a plane region, computed as an iterated integral.
- **Jacobian**: the scale factor for area or volume under a change of variables, such as `r` in polar coordinates.
- **Vector field**: an assignment of a vector to each point.
- **Line integral**: `∫_C F · dr`, the accumulated component of a field along a curve; work for a force field.
- **Conservative field**: a vector field equal to the gradient of a potential function.
- **Divergence**: `∇ · F`, the local outflow rate of a field.
- **Curl**: `∇ × F`, the local rotation of a field.
- **Green's, Stokes' and divergence theorems**: results equating an integral over a boundary to an integral of a derivative over the inside.

## Check yourself

1. Find the partial derivatives of `f(x, y) = e^(xy)`.
Answer: `f_x = y e^(xy)` and `f_y = x e^(xy)`.

2. At `(3, 4)`, in what direction does `f(x, y) = x^2 + y^2` increase fastest, and at what rate?
Answer: `∇f = (2x, 2y) = (6, 8)`. The direction is `(6, 8)`, or the unit vector `(0.6, 0.8)`, and the rate is `|∇f| = 10`.

3. Evaluate `∫ from 0 to 2 ∫ from 0 to 3 of (2x + y) dy dx`.
Answer: Inner integral: `6x + 9/2`. Outer: `∫ from 0 to 2 of (6x + 4.5) dx = 12 + 9 = 21`.

4. Find the divergence and curl of `F = (xy, yz, zx)`.
Answer: `div F = y + z + x`. `curl F = (0 - y, 0 - z, 0 - x) = (-y, -z, -x)`.

5. Show that `F = (2xy, x^2)` is conservative and find the work it does from `(0, 0)` to `(2, 3)`.
Answer: `∂Q/∂x = 2x = ∂P/∂y`, and `F = ∇(x^2 y)`. Work `= φ(2, 3) - φ(0, 0) = 4 × 3 - 0 = 12`.

6. Use spherical coordinates to find the volume of a ball of radius `R`.
Answer: `∫ from 0 to 2π ∫ from 0 to π ∫ from 0 to R of ρ^2 sin φ dρ dφ dθ = (R^3/3)(2)(2π) = 4πR^3/3`.

7. Use the divergence theorem to find the outward flux of `F = (x, y, z)` through the surface of the unit cube `[0, 1]^3`.
Answer: `div F = 3`, and the cube has volume 1, so the flux is `3 × 1 = 3`.

8. Use Green's theorem to evaluate `∮ (-y dx + x dy)` anticlockwise around the unit circle.
Answer: `Q_x - P_y = 1 - (-1) = 2`, so the integral is `2 × (area π) = 2π`.

## Sources and further reading
- [Matt Boelkins, Active Calculus](https://activecalculus.org): the multivariable volume, on functions of several variables, partial derivatives, gradients, optimisation and multiple integrals.
- [MIT OpenCourseWare](https://ocw.mit.edu): multivariable calculus (18.02), including vector fields, line integrals and the theorems of Green, Stokes and Gauss.
- [English Wikipedia](https://en.wikipedia.org): articles "Partial derivative", "Gradient", "Multiple integral", "Divergence", "Curl (mathematics)", "Green's theorem", "Stokes' theorem" and "Divergence theorem".
- [Wikibooks](https://en.wikibooks.org): the Calculus book's chapters on multivariable and differential calculus and on vector calculus.
- [ProofWiki](https://proofwiki.org): statements and proofs of Clairaut's theorem, Green's theorem and the divergence theorem.
