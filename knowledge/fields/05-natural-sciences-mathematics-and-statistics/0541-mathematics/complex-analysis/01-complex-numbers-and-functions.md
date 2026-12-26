---
title: Complex numbers and functions
subject: 0541/complex-analysis
order: 1
levels: [3, 6, 7]
sources: [wikipedia-en, wikibooks, proofwiki, active-calculus]
further_reading: [mit-ocw]
---
# Complex numbers and functions

The equation `x^2 = -1` has no real solution, because the square of a real number is never negative. Complex numbers add a new number `i` with `i^2 = -1`, and the result is far more than a trick. Every polynomial equation then has solutions, rotations in the plane become multiplications, and calculus with complex numbers turns out to be more elegant and more powerful than calculus with real numbers. Engineers use complex numbers for alternating current and signal processing, physicists need them for quantum mechanics, and mathematicians use complex analysis to evaluate real integrals and to study prime numbers. This lesson starts with arithmetic and the complex plane, moves through polar form, Euler's formula and roots of unity, and then outlines complex functions, the Cauchy–Riemann equations and contour integration.

## Complex arithmetic

A **complex number** has the form `z = a + bi`, where `a` and `b` are real numbers and `i^2 = -1`. We call `a` the **real part**, `Re z`, and `b` the **imaginary part**, `Im z`. Real numbers are the complex numbers with `b = 0`. Sixteenth-century Italian algebraists such as Cardano and Bombelli first used them, with suspicion, while solving cubic equations.

Arithmetic follows the usual rules of algebra, replacing `i^2` by `-1` whenever it appears.

- **Addition**: `(a + bi) + (c + di) = (a + c) + (b + d)i`.
- **Multiplication**: `(a + bi)(c + di) = (ac - bd) + (ad + bc)i`. For example `(3 + 2i)(1 - 4i) = 3 - 12i + 2i - 8i^2 = 11 - 10i`.
- **Powers of i** repeat in a cycle of four: `i, -1, -i, 1, i, ...`.

The **complex conjugate** of `z = a + bi` is `z̄ = a - bi`. Multiplying a number by its conjugate gives a non-negative real number:

`z z̄ = (a + bi)(a - bi) = a^2 + b^2`

This is the key to **division**: multiply top and bottom by the conjugate of the bottom.

`(3 + 2i)/(1 - 4i) = (3 + 2i)(1 + 4i) / ((1 - 4i)(1 + 4i)) = (3 + 12i + 2i + 8i^2)/17 = (-5 + 14i)/17`

The complex numbers form a **field** (all four operations work, except division by zero), but unlike the reals they cannot be ordered.

The **fundamental theorem of algebra** says that every non-constant polynomial with complex coefficients has a complex root. It follows that a polynomial of degree `n` factors completely into `n` linear factors. For example `x^2 + 1 = (x - i)(x + i)`, and the quadratic formula always works: `x^2 + 2x + 5 = 0` gives `x = (-2 ± √(-16))/2 = -1 ± 2i`. Roots of real polynomials that are not real come in conjugate pairs.

## The complex plane and polar form

Picture `z = a + bi` as the point `(a, b)` in a plane, called the **complex plane** or **Argand diagram**. The horizontal axis holds the real numbers and the vertical axis the purely imaginary ones. Addition is then vector addition, and the conjugate is the reflection in the real axis.

The **modulus** `|z| = √(a^2 + b^2)` is the distance from the origin. For example `|3 - 4i| = 5`. Note that `|z|^2 = z z̄`. The distance between two complex numbers `z` and `w` is `|z - w|`, so the equation `|z - 2i| = 3` describes a circle of radius 3 centred at `2i`.

The **argument** `arg z` is the angle from the positive real axis to the point, measured anticlockwise. Writing `r = |z|` and `θ = arg z` gives the **polar form**

`z = r (cos θ + i sin θ)`

The argument is only defined up to adding multiples of `2π`. The **principal argument** is the one in `(-π, π]`. Be careful with quadrants: `tan θ = b/a` alone cannot tell `1 + i` (angle `π/4`) from `-1 - i` (angle `-3π/4`).

Polar form makes multiplication beautiful. Using the angle-addition formulas from trigonometry:

`r_1 (cos θ_1 + i sin θ_1) × r_2 (cos θ_2 + i sin θ_2) = r_1 r_2 (cos(θ_1 + θ_2) + i sin(θ_1 + θ_2))`

**To multiply complex numbers, multiply the moduli and add the arguments.** Multiplying by `i` (modulus 1, argument `π/2`) rotates every point by a quarter turn. Division divides moduli and subtracts arguments. Repeating multiplication gives **De Moivre's theorem**:

`(cos θ + i sin θ)^n = cos(nθ) + i sin(nθ)`

So `(1 + i)^10 = (√2)^10 (cos(10π/4) + i sin(10π/4)) = 32 (cos(π/2) + i sin(π/2)) = 32i`, since `10π/4 = 2π + π/2`. Expanding the brackets would take far longer.

## Euler's formula

The power series for `e^x`, `cos x` and `sin x` (see the sequences and series lesson) converge for complex inputs too. Substitute `iθ` into the series for `e^x` and sort the terms using `i^2 = -1`, `i^3 = -i`, `i^4 = 1`:

`e^(iθ) = 1 + iθ - θ^2/2! - iθ^3/3! + θ^4/4! + ... = (1 - θ^2/2! + θ^4/4! - ...) + i(θ - θ^3/3! + ...)`

The two brackets are exactly the series for cosine and sine. This gives **Euler's formula**, published by Leonhard Euler in the eighteenth century:

`e^(iθ) = cos θ + i sin θ`

Consequences:

- Polar form becomes compact: `z = r e^(iθ)`. Multiplication rules are now ordinary exponent rules: `e^(iα) e^(iβ) = e^(i(α + β))`.
- Taking `θ = π` gives `e^(iπ) = -1`, often written `e^(iπ) + 1 = 0`, an identity linking five basic constants.
- As `θ` runs from 0 to `2π`, `e^(iθ)` travels once round the **unit circle**.
- Cosine and sine can be written with exponentials: `cos θ = (e^(iθ) + e^(-iθ))/2` and `sin θ = (e^(iθ) - e^(-iθ))/(2i)`. Many trigonometric identities become simple algebra this way.
- For a general complex number, `e^(x + iy) = e^x (cos y + i sin y)`. So `|e^z| = e^x`, and `e^z` repeats every time `y` increases by `2π`: the complex exponential is **periodic** with period `2πi`.

Electrical engineers use this daily: an alternating voltage `V cos(ωt)` is the real part of `V e^(iωt)`, which makes circuit calculations simple algebra.

## Roots of unity and complex roots

The **`n`-th roots of unity** are the solutions of `z^n = 1`. Write `z = r e^(iθ)`. Then `z^n = r^n e^(inθ) = 1` requires `r = 1` and `nθ` to be a multiple of `2π`. So the roots are

`ω_k = e^(2πik/n)` for `k = 0, 1, ..., n - 1`

There are exactly `n` of them, equally spaced round the unit circle, forming the corners of a regular `n`-sided polygon with one corner at 1.

| n | Roots |
|---|---|
| 2 | `1, -1` |
| 3 | `1`, `-1/2 + (√3/2) i`, `-1/2 - (√3/2) i` |
| 4 | `1, i, -1, -i` |

The roots of unity add up to zero (for `n ≥ 2`), because they are symmetric about the origin; algebraically, `1 + ω + ω^2 + ... + ω^(n-1) = (ω^n - 1)/(ω - 1) = 0` for `ω = e^(2πi/n)`. They are the foundation of the **discrete Fourier transform** used in signal processing.

The same method solves `z^n = w` for any non-zero `w`. Write `w = R e^(iφ)`. The `n` solutions all have modulus `R^(1/n)` and arguments `(φ + 2πk)/n` for `k = 0, ..., n - 1`. Every non-zero complex number has exactly `n` distinct `n`-th roots.

## Complex functions and analyticity

A **complex function** `f(z)` takes complex inputs to complex outputs. Writing `z = x + iy`, it splits into two real functions of two real variables:

`f(z) = u(x, y) + i v(x, y)`

For `f(z) = z^2`: `(x + iy)^2 = (x^2 - y^2) + i(2xy)`, so `u = x^2 - y^2` and `v = 2xy`. We cannot draw the graph (it would need four dimensions), so we picture `f` as a mapping that moves and stretches the plane. Squaring doubles every angle and squares every distance, wrapping the plane twice around the origin.

The **complex derivative** looks exactly like the real one:

`f'(z) = lim (h -> 0) [f(z + h) - f(z)] / h`

but now `h` is a complex number that can approach 0 from *any* direction in the plane, and the limit must be the same for all of them. This is a much stronger demand than in real calculus. A function with a complex derivative at every point of an open region is called **holomorphic** (or **analytic**) there. Polynomials, `e^z`, `sin z` and `cos z` are holomorphic everywhere, and the usual rules (sum, product, quotient, chain rule, `d/dz z^n = n z^(n-1)`, `d/dz e^z = e^z`) still hold.

**The Cauchy–Riemann equations.** Let `h` approach 0 along the real axis and then along the imaginary axis, and set the two answers equal. If `f = u + iv` is complex differentiable, then

`∂u/∂x = ∂v/∂y` and `∂u/∂y = -∂v/∂x`

Conversely, if `u` and `v` have continuous partial derivatives satisfying these equations on an open region, then `f` is holomorphic there.

- For `z^2`: `u_x = 2x = v_y` and `u_y = -2y = -v_x`. Holomorphic.
- For `z̄ = x - iy`: `u_x = 1` but `v_y = -1`. Not holomorphic anywhere, even though it is a perfectly smooth map of the plane.

Holomorphic functions have remarkable properties that real functions lack:

- A function holomorphic on a region has derivatives of every order there, and equals its own Taylor series near each point. (That is why "holomorphic" and "analytic" can be used interchangeably.)
- Its real and imaginary parts are **harmonic**: they satisfy Laplace's equation `u_xx + u_yy = 0`. This connects complex analysis to heat flow, electrostatics and fluid flow (see the partial differential equations lesson).
- **Liouville's theorem**: a function holomorphic on the whole plane and bounded must be constant. This gives one of the shortest proofs of the fundamental theorem of algebra.

## Contour integrals in outline

In complex analysis we integrate along curves in the plane, called **contours**. If a curve `γ` is parametrised as `z(t)` for `a ≤ t ≤ b`, then

`∫_γ f(z) dz = ∫ from a to b of f(z(t)) z'(t) dt`

The single most important example is the unit circle `z(t) = e^(it)`, `0 ≤ t ≤ 2π`, with `z'(t) = i e^(it)`. For a whole number `n`:

`∮ z^n dz = ∫ from 0 to 2π of i e^(i(n+1)t) dt`

which is 0 for every `n` except `n = -1`, where the integrand is the constant `i`, giving `2πi`. So `∮ dz/z = 2πi` around any circle centred at 0: this single non-zero value drives the whole theory.

The main results, in outline:

- **Cauchy's theorem**: if `f` is holomorphic on and inside a closed contour, then `∮ f(z) dz = 0`. (It is closely related to Green's theorem from multivariable calculus, combined with the Cauchy–Riemann equations.) As a result, contours can be deformed freely through regions where `f` is holomorphic without changing the integral.
- **Cauchy's integral formula**: if `f` is holomorphic on and inside a simple closed contour around `a`, then `f(a) = (1/(2πi)) ∮ f(z)/(z - a) dz`. The values on the boundary determine every value inside.
- **Residue theorem**: if `f` is holomorphic except at isolated points (**singularities**) inside the contour, then `∮ f(z) dz = 2πi × (sum of the residues)`, where the **residue** at a singularity is the coefficient of `1/(z - a)` in the expansion of `f` there. For a simple pole, the residue is `lim (z -> a) (z - a) f(z)`.

The residue theorem evaluates real integrals that resist ordinary methods. For example, `∫ from -infinity to infinity of dx/(1 + x^2)` can be found by closing the real line with a large semicircle in the upper half-plane. The only singularity inside is at `z = i`, with residue `1/(2i)`, so the integral is `2πi × 1/(2i) = π`. That agrees with the real-calculus answer `arctan(∞) - arctan(-∞) = π`, but the same technique handles far harder integrals.

## Worked examples

**Example 1: division.** Compute `(2 + i)/(1 - i)`.

1. Multiply top and bottom by the conjugate `1 + i`.
2. Top: `(2 + i)(1 + i) = 2 + 2i + i + i^2 = 1 + 3i`. Bottom: `(1 - i)(1 + i) = 1 + 1 = 2`.
3. Result: `1/2 + (3/2) i`.

**Example 2: a power with De Moivre.** Compute `(1 + √3 i)^6`.

1. Modulus: `√(1 + 3) = 2`. Argument: the point `(1, √3)` is in the first quadrant with `tan θ = √3`, so `θ = π/3`.
2. So `1 + √3 i = 2 e^(iπ/3)`, and the sixth power is `2^6 e^(i 6π/3) = 64 e^(2πi) = 64`.

**Example 3: cube roots.** Solve `z^3 = 8i`.

1. Polar form: `8i = 8 e^(iπ/2)`.
2. The roots have modulus `8^(1/3) = 2` and arguments `(π/2 + 2πk)/3` for `k = 0, 1, 2`, that is `π/6`, `5π/6` and `3π/2`.
3. In Cartesian form: `2 e^(iπ/6) = √3 + i`, `2 e^(i5π/6) = -√3 + i`, and `2 e^(i3π/2) = -2i`.
4. Check one: `(-2i)^3 = -8 i^3 = -8(-i) = 8i`.

**Example 4: Cauchy–Riemann.** Show that `f(z) = z^3` is holomorphic by checking the equations.

1. Expand `(x + iy)^3 = x^3 + 3i x^2 y - 3x y^2 - i y^3`. So `u = x^3 - 3xy^2` and `v = 3x^2 y - y^3`.
2. `u_x = 3x^2 - 3y^2` and `v_y = 3x^2 - 3y^2`: equal.
3. `u_y = -6xy` and `v_x = 6xy`, so `u_y = -v_x`.
4. The partial derivatives are continuous and satisfy both equations everywhere, so `z^3` is holomorphic on the whole plane.

**Example 5: a contour integral of a non-holomorphic function.** Compute `∮ z̄ dz` around the unit circle.

1. On the circle `z = e^(it)`, so `z̄ = e^(-it)` and `dz = i e^(it) dt`.
2. The integrand becomes `e^(-it) × i e^(it) = i`, so the integral is `∫ from 0 to 2π of i dt = 2πi`.
3. The answer is not 0. That does not contradict Cauchy's theorem, because `z̄` is not holomorphic. (On the unit circle, `z̄ = 1/z`, which explains why the answer matches `∮ dz/z`.)

## Common mistakes

- Writing `i^2 = 1` or forgetting to replace `i^2` by `-1` when multiplying.
- Dividing by "dividing the parts separately". Multiply by the conjugate of the denominator instead.
- Reading the argument straight from `arctan(b/a)` without checking the quadrant.
- Finding only one `n`-th root. A non-zero number always has `n` distinct `n`-th roots.
- Applying the real rule `√(ab) = √a √b` to negative numbers: `√(-1) √(-1) = i × i = -1`, not `√1 = 1`.
- Assuming every smooth-looking function of `z` is holomorphic. `z̄`, `|z|` and `Re z` are not.
- Using Cauchy's theorem when the function has a singularity inside the contour. Use the residue theorem instead.

## Key terms

- **Complex number**: a number `a + bi` with `a`, `b` real and `i^2 = -1`.
- **Complex conjugate**: `z̄ = a - bi`, the reflection of `z` in the real axis.
- **Modulus**: `|z| = √(a^2 + b^2)`, the distance from the origin.
- **Argument**: the angle of `z` from the positive real axis.
- **Polar form**: `z = r e^(iθ) = r (cos θ + i sin θ)`.
- **Euler's formula**: `e^(iθ) = cos θ + i sin θ`.
- **De Moivre's theorem**: `(cos θ + i sin θ)^n = cos nθ + i sin nθ`.
- **Root of unity**: a solution of `z^n = 1`; the `n` of them are `e^(2πik/n)`.
- **Holomorphic (analytic) function**: a function with a complex derivative at every point of an open region.
- **Cauchy–Riemann equations**: `u_x = v_y`, `u_y = -v_x`, the conditions for complex differentiability.
- **Contour integral**: an integral of a complex function along a curve in the plane.
- **Residue**: the coefficient of `1/(z - a)` in the expansion of a function about a singularity `a`.

## Check yourself

1. Find `|3 - 4i|` and the conjugate of `3 - 4i`.
Answer: `|3 - 4i| = √(9 + 16) = 5`; the conjugate is `3 + 4i`.

2. Simplify `i^2027`.
Answer: Powers of `i` repeat every 4. `2027 = 4 × 506 + 3`, so `i^2027 = i^3 = -i`.

3. Write `-2` in polar form.
Answer: Modulus 2, argument `π`: `-2 = 2 e^(iπ)`.

4. List the fourth roots of unity and check that they add to zero.
Answer: `1, i, -1, -i`; their sum is `1 + i - 1 - i = 0`.

5. Use Euler's formula to show that `cos θ = (e^(iθ) + e^(-iθ))/2`.
Answer: `e^(iθ) = cos θ + i sin θ` and `e^(-iθ) = cos θ - i sin θ` (cosine is even, sine is odd). Adding gives `2 cos θ`.

6. Is `f(z) = |z|^2` holomorphic?
Answer: No. `u = x^2 + y^2`, `v = 0`. The equations need `2x = 0` and `2y = 0`, which hold only at the origin, so `f` is not holomorphic on any open region.

7. Evaluate `∮ dz/(z - 1)` anticlockwise around the circle `|z| = 2`.
Answer: The only singularity, at `z = 1`, lies inside, with residue 1. The integral is `2πi`.

8. Solve `z^2 + 2z + 5 = 0`.
Answer: `z = (-2 ± √(4 - 20))/2 = (-2 ± 4i)/2 = -1 ± 2i`.

## Sources and further reading
- [English Wikipedia](https://en.wikipedia.org): articles "Complex number", "Euler's formula", "Root of unity", "Cauchy–Riemann equations", "Holomorphic function" and "Residue theorem".
- [Wikibooks](https://en.wikibooks.org): the Complex Analysis book, and the complex numbers chapters of the Algebra book.
- [ProofWiki](https://proofwiki.org): proofs of De Moivre's formula, Euler's formula, the Cauchy–Riemann equations and Cauchy's integral theorem.
- [MIT OpenCourseWare](https://ocw.mit.edu): the complex variables with applications course (18.04), with lecture notes on contour integration and residues.
- [Matt Boelkins, Active Calculus](https://activecalculus.org): background on Taylor series, used here to derive Euler's formula.
